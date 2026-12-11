"""Zero baselines for visual episodic memory.

FullContextMemory  - stores every unit (text + raw images); answers with everything that fits the token budget.
DenseRAGMemory     - stores units + text (MiniLM) and image (SigLIP2) embeddings; retrieves top-k units (multimodal).
CaptionOnlyMemory  - captions every image with the VLM at write time, keeps captions only (images discarded).

Truncation policy (FullContext / CaptionOnly): keep chronological order; if the estimated prompt exceeds the
budget, first replace the OLDEST images by the placeholder "[image omitted]", then drop the OLDEST units' text.
"""
from __future__ import annotations

import hashlib
import json
import os
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple

import numpy as np

from .data import Unit

MM_IMAGE_TMPL = "\nimage:\nimage_id: {image_id}\nimage_content:\n"  # Mem-Gallery MMMemoryDialoguePrompt
CAPTION_TMPL = "\nimage:\nimage_id: {image_id}\nimage_caption: {caption}\n"


@dataclass
class Footprint:
    items: int = 0           # stored units
    images: int = 0          # stored raw images
    bytes: int = 0           # bytes persisted by the memory (text utf-8 + image files + embeddings)
    tokens: int = 0          # tokens needed to put the whole store in context (text + visual tokens estimate)

    def as_dict(self):
        return dict(items=self.items, images=self.images, bytes=self.bytes, tokens=self.tokens)


def _unit_header(u: Unit) -> str:
    return f"[{u.uid}] ({u.date})\n{u.text}"


class BaseMemory:
    name = "base"

    def __init__(self, vlm, token_budget: int = 24000):
        self.vlm = vlm
        self.token_budget = token_budget
        self.units: List[Unit] = []
        self.fp = Footprint()

    def store(self, units: List[Unit]):
        raise NotImplementedError

    def context_parts(self, query: str) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
        raise NotImplementedError


class FullContextMemory(BaseMemory):
    name = "full_context"

    def store(self, units):
        self.units = list(units)
        fp = Footprint(items=len(units))
        for u in units:
            fp.bytes += len(u.text.encode())
            fp.tokens += self.vlm.count_text_tokens(_unit_header(u))
            for p in u.image_paths:
                fp.images += 1
                fp.bytes += os.path.getsize(p)
                fp.tokens += self.vlm.image_tokens(p) + 12
        self.fp = fp

    def _render(self, units: List[Unit], keep_img: List[List[bool]]):
        parts, toks, n_img = [], 0, 0
        for u, keeps in zip(units, keep_img):
            txt = _unit_header(u)
            for iid, p, k in zip(u.image_ids, u.image_paths, keeps):
                txt += MM_IMAGE_TMPL.format(image_id=iid)
                if k:
                    parts.append({"type": "text", "text": txt}); txt = ""
                    parts.append({"type": "image", "path": p}); toks += self.vlm.image_tokens(p); n_img += 1
                else:
                    txt += "[image omitted]\n"
            if txt:
                parts.append({"type": "text", "text": txt + "\n"})
        return parts, toks, n_img

    def context_parts(self, query, units: Optional[List[Unit]] = None):
        units = list(self.units if units is None else units)
        text_tok = [self.vlm.count_text_tokens(_unit_header(u)) + 12 * len(u.image_paths) for u in units]
        img_tok = [[self.vlm.image_tokens(p) for p in u.image_paths] for u in units]
        keep = [[True] * len(u.image_paths) for u in units]
        total = sum(text_tok) + sum(sum(x) for x in img_tok)
        dropped_img = dropped_units = 0
        # 1) drop oldest images
        for i in range(len(units)):
            for j in range(len(keep[i])):
                if total <= self.token_budget:
                    break
                keep[i][j] = False; total -= img_tok[i][j]; dropped_img += 1
        # 2) drop oldest units
        start = 0
        while total > self.token_budget and start < len(units):
            total -= text_tok[start] + sum(t for t, k in zip(img_tok[start], keep[start]) if k)
            start += 1; dropped_units += 1
        parts, _, n_img = self._render(units[start:], keep[start:])
        return parts, dict(est_context_tokens=total, images_in_context=n_img, dropped_images=dropped_img,
                           dropped_units=dropped_units, units_in_context=len(units) - start)


class CaptionOnlyMemory(FullContextMemory):
    name = "caption_only"
    CAPTION_PROMPT = ("Describe this image for a long-term memory log in 2-4 sentences. Include visible objects, "
                      "people, colors, counts, positions, any visible text or numbers, and the type of image.")

    def __init__(self, vlm, token_budget: int = 24000, cache_dir: str = "data/cache/captions", caption_tokens: int = 96):
        super().__init__(vlm, token_budget)
        self.cache_dir = cache_dir
        self.caption_tokens = caption_tokens
        self.captions: Dict[str, str] = {}
        self.caption_stats = dict(n_captioned=0, n_cached=0, caption_time_s=0.0)

    def _caption(self, path: str) -> str:
        os.makedirs(self.cache_dir, exist_ok=True)
        key = hashlib.sha1(f"{os.path.abspath(path)}|{getattr(self.vlm,'image_max_side',0)}|{self.CAPTION_PROMPT}".encode()).hexdigest()[:16]
        cp = os.path.join(self.cache_dir, key + ".json")
        if os.path.exists(cp):
            self.caption_stats["n_cached"] += 1
            return json.load(open(cp))["caption"]
        out = self.vlm.chat([{"role": "user", "content": [{"type": "image", "path": path},
                                                           {"type": "text", "text": self.CAPTION_PROMPT}]}],
                            max_tokens=self.caption_tokens)
        self.caption_stats["n_captioned"] += 1
        self.caption_stats["caption_time_s"] += out.latency_s
        json.dump({"path": path, "caption": out.text, "latency_s": out.latency_s}, open(cp, "w"))
        return out.text

    def store(self, units):
        self.units = list(units)
        fp = Footprint(items=len(units))
        for u in units:
            for p in u.image_paths:
                self.captions[p] = self._caption(p)
            txt = self._render_unit(u)
            fp.bytes += len(txt.encode())
            fp.tokens += self.vlm.count_text_tokens(txt)
        self.fp = fp

    def _render_unit(self, u):
        txt = _unit_header(u)
        for iid, p in zip(u.image_ids, u.image_paths):
            txt += CAPTION_TMPL.format(image_id=iid, caption=self.captions.get(p, ""))
        return txt

    def context_parts(self, query, units=None):
        units = list(self.units if units is None else units)
        toks = [self.vlm.count_text_tokens(self._render_unit(u)) for u in units]
        total, start = sum(toks), 0
        while total > self.token_budget and start < len(units):
            total -= toks[start]; start += 1
        text = "\n\n".join(self._render_unit(u) for u in units[start:])
        return [{"type": "text", "text": text + "\n"}], dict(est_context_tokens=total, images_in_context=0,
                                                              dropped_images=0, dropped_units=start,
                                                              units_in_context=len(units) - start)


def _z(x: np.ndarray) -> np.ndarray:
    s = x.std()
    return (x - x.mean()) / s if s > 1e-8 else x * 0


class DenseRAGMemory(FullContextMemory):
    """Dense multimodal RAG (MemEye SRAG-MM style: top_k=10, text weight 0.5, image weight 0.5).

    Scores are z-normalised per channel across units; units without images get a neutral image score (0).
    Retrieved units are presented in chronological order with their raw images.
    """
    name = "dense_rag"

    def __init__(self, vlm, text_emb, img_emb, top_k: int = 10, w_text: float = 0.5, w_img: float = 0.5,
                 token_budget: int = 24000):
        super().__init__(vlm, token_budget)
        self.te, self.ie = text_emb, img_emb
        self.top_k, self.w_text, self.w_img = top_k, w_text, w_img
        self.last_retrieved: List[str] = []

    def store(self, units):
        super().store(units)  # raw store is the same as full context
        self.T = self.te.encode([u.text for u in units]) if units else np.zeros((0, 1), np.float32)
        paths = [p for u in units for p in u.image_paths]
        self.owner = [i for i, u in enumerate(units) for _ in u.image_paths]
        self.I = self.ie.encode_images(paths) if (paths and self.ie is not None) else None
        self.fp.bytes += int(self.T.nbytes + (self.I.nbytes if self.I is not None else 0))

    def retrieve(self, query: str) -> List[int]:
        n = len(self.units)
        st = self.T @ self.te.encode([query])[0]
        si = np.zeros(n, np.float32); has = np.zeros(n, bool)
        if self.I is not None and len(self.owner):
            q = self.ie.encode_texts([query])[0]
            sims = self.I @ q
            si_full = np.full(n, -np.inf, np.float32)
            for k, o in enumerate(self.owner):
                si_full[o] = max(si_full[o], sims[k])
            has = np.isfinite(si_full)
            si[has] = _z(si_full[has])
        score = self.w_text * _z(st) + self.w_img * si
        top = sorted(np.argsort(-score)[: self.top_k].tolist())
        self.last_retrieved = [self.units[i].uid for i in top]
        return top

    def context_parts(self, query, units=None):
        idx = self.retrieve(query)
        parts, info = super().context_parts(query, [self.units[i] for i in idx])
        info["retrieved"] = self.last_retrieved
        return parts, info
