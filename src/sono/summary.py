"""H3 control: equal-cost offline "summarize-then-store" memory.

Offline phase (after the episode stream is ingested, before any question):
  1. every image is captioned once by the same VLM (shared caption cache with the caption-only baseline);
  2. consecutive units are grouped into chunks (never crossing a session boundary, <= chunk_input_tokens of
     caption-rendered text);
  3. ONE VLM generation call per chunk writes a summary with max_new_tokens = floor(store_ratio * full tokens
     of the chunk) - header tokens (v2 rule: the stored note INCLUDING its header must fit
     floor(store_ratio * full tokens of the chunk)); after generation the note is trimmed if it still exceeds
     that cap (full tokens = tokens the raw chunk occupies in the full-context baseline, visual tokens included);
  4. raw units and images are DISCARDED; only summaries are stored.
Query phase: either dense retrieval over summaries (MiniLM, the text channel of the dense-RAG baseline) or all
summaries in context (oldest dropped first if over the token budget).

The offline budget (see experiments/2026-12-11_h3_sumarizacao/ORCAMENTO.md) is the tuple
  (n_caption_calls, n_consolidation_calls, max consolidation generation tokens, stored-token ceiling)
and the future sleep cycle (H2) must run with the same tuple.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
from dataclasses import dataclass, asdict
from typing import Any, Dict, List, Optional, Sequence

import numpy as np

from .data import Unit
from .memory import BaseMemory, CAPTION_TMPL, CaptionOnlyMemory, Footprint, _unit_header

SUMMARY_PROMPT = (
    "You are consolidating the long-term memory of an assistant. Below is a chunk of past interaction "
    "(dialogue rounds or agent steps; images are given as captions). Rewrite it as a compact memory note of AT MOST "
    "{words} words, as terse bullet points in chronological order. Keep every concrete detail that could be asked "
    "later: names, dates, round/step ids, image ids, numbers and counts, colors, objects, positions, visible text, "
    "places, preferences, decisions and changes over time. Do not add anything that is not in the chunk.\n\n"
    "=== CHUNK ===\n{chunk}\n=== END ===\nMemory note:")


@dataclass
class SummaryBudget:
    store_ratio: float = 0.6          # stored tokens <= store_ratio * full-memory tokens  (>= 40 % reduction)
    chunk_input_tokens: int = 1500    # max caption-rendered input tokens per consolidation call
    min_new_tokens: int = 32
    version: str = "v2"               # v2: headers counted inside the stored-memory cap

    def max_new(self, chunk_full_tokens: int) -> int:
        return max(self.min_new_tokens, int(math.floor(self.store_ratio * chunk_full_tokens)))


def chunk_indices(sessions: Sequence[str], in_tokens: Sequence[int], max_in: int) -> List[List[int]]:
    """Greedy chronological chunking; a chunk never crosses a session change and stays <= max_in tokens
    (a single unit larger than max_in becomes its own chunk)."""
    chunks: List[List[int]] = []
    cur: List[int] = []
    tot = 0
    for i, (s, t) in enumerate(zip(sessions, in_tokens)):
        if cur and (s != sessions[cur[-1]] or tot + t > max_in):
            chunks.append(cur); cur, tot = [], 0
        cur.append(i); tot += t
    if cur:
        chunks.append(cur)
    return chunks


class SummaryMemory(BaseMemory):
    name = "summary"

    def __init__(self, vlm, budget: Optional[SummaryBudget] = None, token_budget: int = 16000,
                 retrieval: bool = True, text_emb=None, top_k: int = 3,
                 caption_cache: str = "data/cache/captions", summary_cache: str = "data/cache/summaries_v2",
                 captioner: Optional[CaptionOnlyMemory] = None):
        super().__init__(vlm, token_budget)
        self.budget = budget or SummaryBudget()
        self.retrieval, self.te, self.top_k = retrieval, text_emb, top_k
        self.cap = captioner or CaptionOnlyMemory(vlm, cache_dir=caption_cache)
        self.summary_cache = summary_cache
        self.summaries: List[Dict[str, Any]] = []
        self.offline = dict(n_caption_calls=0, caption_gen_tokens_cap=0, caption_s=0.0, n_caption_cached=0,
                            n_consolidation_calls=0, consolidation_prompt_tokens=0, consolidation_gen_tokens=0,
                            consolidation_gen_tokens_cap=0, consolidation_s=0.0, n_summary_cached=0,
                            full_tokens=0, store_token_ceiling=0, header_tokens=0, n_notes_trimmed=0,
                            budget_version=self.budget.version)

    # ---- helpers
    def _full_tokens(self, u: Unit) -> int:  # identical to FullContextMemory.store accounting
        return self.vlm.count_text_tokens(_unit_header(u)) + sum(self.vlm.image_tokens(p) + 12 for p in u.image_paths)

    def _caption_cost(self, path: str) -> float:
        key = hashlib.sha1(f"{os.path.abspath(path)}|{getattr(self.vlm,'image_max_side',0)}|{self.cap.CAPTION_PROMPT}".encode()).hexdigest()[:16]
        cp = os.path.join(self.cap.cache_dir, key + ".json")
        if os.path.exists(cp):
            try:
                return float(json.load(open(cp)).get("latency_s", 0.0))
            except Exception:
                return 0.0
        return -1.0

    def _render_in(self, u: Unit) -> str:
        txt = _unit_header(u)
        for iid, p in zip(u.image_ids, u.image_paths):
            txt += CAPTION_TMPL.format(image_id=iid, caption=self.cap.captions.get(p, ""))
        return txt

    def _summarize(self, chunk_text: str, max_new: int) -> Dict[str, Any]:
        prompt = SUMMARY_PROMPT.format(words=max(20, int(max_new * 0.7)), chunk=chunk_text)
        key = hashlib.sha1(f"{self.budget.version}|{getattr(self.vlm,'model_path','fake')}|{max_new}|{prompt}".encode()).hexdigest()[:20]
        os.makedirs(self.summary_cache, exist_ok=True)
        cp = os.path.join(self.summary_cache, key + ".json")
        fake = hasattr(self.vlm, "calls")  # EchoVLM (tests): never read/write the cache
        if os.path.exists(cp) and not fake:
            d = json.load(open(cp)); d["cached"] = True; return d
        g = self.vlm.chat([{"role": "user", "content": [{"type": "text", "text": prompt}]}], max_tokens=max_new)
        d = dict(summary=g.text, prompt_tokens=g.prompt_tokens, gen_tokens=g.generation_tokens, latency_s=g.latency_s,
                 max_new=max_new)
        if not fake:
            json.dump(d, open(cp, "w"))
        d["cached"] = False
        return d

    def _ntok(self, text: str) -> int:
        return self.vlm.count_text_tokens(text)

    def _trim_to(self, text: str, cap: int) -> str:
        """Shorten text so that it occupies at most `cap` tokens (deterministic, from the end)."""
        if cap <= 0:
            return ""
        tok = getattr(self.vlm, "tokenizer", None)
        if tok is not None:
            ids = tok.encode(text, add_special_tokens=False)
            if len(ids) <= cap:
                return text
            text = tok.decode(ids[:cap])
        while text and self._ntok(text) > cap:   # safety for tokenizers without decode / fake VLM
            text = text[:-max(1, len(text) // 20)]
        return text.rstrip()

    # ---- write
    def store(self, units: List[Unit], full_tokens: Optional[List[int]] = None):
        self.units = []  # raw units are not kept
        o = self.offline
        for u in units:
            for p in u.image_paths:
                c = self._caption_cost(p)
                self.cap.captions[p] = self.cap._caption(p)
                o["n_caption_calls"] += 1; o["caption_gen_tokens_cap"] += self.cap.caption_tokens
                if c >= 0:
                    o["n_caption_cached"] += 1; o["caption_s"] += c
        ft = full_tokens if full_tokens is not None else [self._full_tokens(u) for u in units]
        rin = [self._render_in(u) for u in units]
        tin = [self.vlm.count_text_tokens(t) for t in rin]
        chunks = chunk_indices([u.session_id for u in units], tin, self.budget.chunk_input_tokens)
        fp = Footprint()
        for ch in chunks:
            cft = sum(ft[i] for i in ch)
            first, last = units[ch[0]], units[ch[-1]]
            dates = first.date if first.date == last.date else f"{first.date} .. {last.date}"
            head = f"[memory note {first.uid} .. {last.uid}]" + (f" ({dates})" if dates.strip(" .") else "")
            note_cap = int(math.floor(self.budget.store_ratio * cft))       # v2: header included
            htok = self._ntok(head + "\n")
            if htok > note_cap:                                              # pathological: shorten the header
                head = self._trim_to(head, max(0, note_cap - 1)); htok = self._ntok(head + "\n")
            mx_new = max(1, min(self.budget.max_new(cft), note_cap - htok))
            d = self._summarize("\n\n".join(rin[i] for i in ch), mx_new)
            o["n_consolidation_calls"] += 1
            o["consolidation_prompt_tokens"] += int(d.get("prompt_tokens", 0))
            o["consolidation_gen_tokens"] += int(d.get("gen_tokens", 0))
            o["consolidation_gen_tokens_cap"] += mx_new
            o["consolidation_s"] += float(d.get("latency_s", 0.0))
            o["n_summary_cached"] += int(bool(d.get("cached")))
            summ = d["summary"].strip()
            text = head + "\n" + summ
            if self._ntok(text) > note_cap:                                   # hard guarantee of the cap
                summ = self._trim_to(summ, max(0, note_cap - htok))
                text = (head + "\n" + summ) if summ else head
                while self._ntok(text) > note_cap and summ:
                    summ = summ[:-1].rstrip(); text = (head + "\n" + summ) if summ else head
                if self._ntok(text) > note_cap:
                    text = self._trim_to(text, note_cap)
                o["n_notes_trimmed"] += 1
            ntok = self._ntok(text)
            assert ntok <= note_cap, (ntok, note_cap)
            o["header_tokens"] += htok
            self.summaries.append(dict(text=text, tokens=ntok, units=[units[i].uid for i in ch]))
            fp.items += 1; fp.bytes += len(text.encode()); fp.tokens += ntok
            o["full_tokens"] += cft
        o["caption_s"] += self.cap.caption_stats.get("caption_time_s", 0.0)
        o["store_token_ceiling"] = int(math.floor(self.budget.store_ratio * o["full_tokens"]))  # headers included (v2)
        if self.retrieval and self.te is not None and self.summaries:
            self.E = self.te.encode([s["text"] for s in self.summaries])
            fp.bytes += int(self.E.nbytes)
        self.fp = fp
        self.caption_stats = dict(self.cap.caption_stats)

    # ---- read
    def select(self, query: str) -> List[int]:
        idx = list(range(len(self.summaries)))
        if self.retrieval and self.te is not None and idx:
            s = self.E @ self.te.encode([query])[0]
            idx = sorted(np.argsort(-s)[: self.top_k].tolist())
        return idx

    def context_parts(self, query: str):
        idx = self.select(query)
        toks = [self.summaries[i]["tokens"] for i in idx]
        total, start = sum(toks), 0
        while total > self.token_budget and start < len(idx):
            total -= toks[start]; start += 1
        keep = idx[start:]
        text = "\n\n".join(self.summaries[i]["text"] for i in keep)
        return [{"type": "text", "text": text + "\n"}], dict(est_context_tokens=total, images_in_context=0,
                                                              dropped_images=0, dropped_units=start,
                                                              units_in_context=len(keep), retrieved=keep)

    def offline_report(self) -> Dict[str, Any]:
        d = dict(self.offline); d["budget"] = asdict(self.budget); d["stored_tokens"] = self.fp.tokens
        return d
