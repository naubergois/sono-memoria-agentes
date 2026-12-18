"""Local VLM backend (MLX / mlx-vlm on Apple Silicon). No network calls at inference time."""
from __future__ import annotations

import hashlib
import os
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional

from PIL import Image

PATCH = 32  # Qwen3-VL: patch 16 x spatial merge 2 -> one visual token per 32x32 px


def resize_for_vlm(src: str, cache_dir: str, max_side: int) -> tuple[str, int]:
    """Resize image so the long side <= max_side and both sides are multiples of PATCH.

    Returns (cached_path, estimated_visual_tokens). Deterministic; cached by (path, max_side).
    """
    os.makedirs(cache_dir, exist_ok=True)
    key = hashlib.sha1(f"{os.path.abspath(src)}|{max_side}".encode()).hexdigest()[:16]
    out = os.path.join(cache_dir, f"{key}.png")
    if os.path.exists(out):
        with Image.open(out) as im:
            w, h = im.size
        return out, (w // PATCH) * (h // PATCH)
    with Image.open(src) as im:
        im = im.convert("RGB")
        w, h = im.size
        s = min(1.0, max_side / max(w, h))
        nw = max(PATCH, int(round(w * s / PATCH)) * PATCH)
        nh = max(PATCH, int(round(h * s / PATCH)) * PATCH)
        im = im.resize((nw, nh), Image.BICUBIC)
        im.save(out)
    return out, (nw // PATCH) * (nh // PATCH)


@dataclass
class GenOut:
    text: str
    prompt_tokens: int = 0
    generation_tokens: int = 0
    latency_s: float = 0.0
    peak_memory_gb: float = 0.0
    n_images: int = 0
    extra: Dict[str, Any] = field(default_factory=dict)


class MLXVLM:
    """Thin wrapper over mlx_vlm.generate with interleaved text/image chat messages.

    messages: [{"role": "system"|"user"|"assistant", "content": str | [ {"type":"text","text":...} | {"type":"image","path":...} ]}]
    """

    def __init__(self, model_path: str, image_max_side: int = 384, cache_dir: str = "data/cache/img",
                 max_tokens: int = 128, temperature: float = 0.0):
        from mlx_vlm import load
        self.model_path = model_path
        self.model, self.processor = load(model_path)
        self.tokenizer = getattr(self.processor, "tokenizer", self.processor)
        # Fallback minimo (replicacao 2o VLM, Gemma 3): so atua se o processor nao tiver chat_template.
        # Se o processor ja tem chat_template (ex.: Qwen3-VL-4B), nada muda.
        if not getattr(self.processor, "chat_template", None):
            _tpl = getattr(getattr(self.processor, "tokenizer", None), "chat_template", None)
            if not _tpl:
                import json
                _ct = Path(model_path) / "chat_template.json"
                if _ct.exists():
                    _tpl = json.loads(_ct.read_text(encoding="utf-8")).get("chat_template")
            if _tpl:
                self.processor.chat_template = _tpl
        self.image_max_side = image_max_side
        self.cache_dir = cache_dir
        self.max_tokens = max_tokens
        self.temperature = temperature

    def count_text_tokens(self, text: str) -> int:
        return len(self.tokenizer.encode(text, add_special_tokens=False))

    def image_tokens(self, path: str) -> int:
        return resize_for_vlm(path, self.cache_dir, self.image_max_side)[1]

    def _prepare(self, messages: List[Dict[str, Any]]):
        images: List[str] = []
        hf_msgs = []
        for m in messages:
            c = m["content"]
            if isinstance(c, str):
                hf_msgs.append({"role": m["role"], "content": [{"type": "text", "text": c}]})
                continue
            parts = []
            for p in c:
                if p["type"] == "text":
                    parts.append({"type": "text", "text": p["text"]})
                elif p["type"] == "image":
                    rp, _ = resize_for_vlm(p["path"], self.cache_dir, self.image_max_side)
                    images.append(rp)
                    parts.append({"type": "image"})
            hf_msgs.append({"role": m["role"], "content": parts})
        prompt = self.processor.apply_chat_template(hf_msgs, add_generation_prompt=True, tokenize=False)
        return prompt, images

    def chat(self, messages: List[Dict[str, Any]], max_tokens: Optional[int] = None) -> GenOut:
        from mlx_vlm import generate
        import mlx.core as mx
        prompt, images = self._prepare(messages)
        t0 = time.perf_counter()
        kw = {}
        pss = os.environ.get("SONO_PREFILL_STEP_SIZE")  # chunked prefill: lowers peak GPU memory on long prompts
        if pss:
            kw["prefill_step_size"] = int(pss)
        if os.environ.get("SONO_CLEAR_CACHE") == "1":
            mx.clear_cache()
        res = generate(self.model, self.processor, prompt, image=images or None,
                       max_tokens=max_tokens or self.max_tokens, temperature=self.temperature, verbose=False, **kw)
        dt = time.perf_counter() - t0
        text = res.text if hasattr(res, "text") else str(res)
        out = GenOut(text=text.strip(), latency_s=dt, n_images=len(images),
                     prompt_tokens=int(getattr(res, "prompt_tokens", 0) or 0),
                     generation_tokens=int(getattr(res, "generation_tokens", 0) or 0),
                     peak_memory_gb=float(getattr(res, "peak_memory", 0.0) or 0.0))
        try:
            mx.clear_cache()
        except Exception:
            pass
        return out


class EchoVLM:
    """Deterministic fake backend for tests (no model)."""

    def __init__(self, answer: str = "A"):
        self.answer = answer
        self.calls: List[List[Dict[str, Any]]] = []
        self.image_max_side = 384

    def count_text_tokens(self, text: str) -> int:
        return max(1, len(text) // 4)

    def image_tokens(self, path: str) -> int:
        return 144

    def chat(self, messages, max_tokens=None) -> GenOut:
        self.calls.append(messages)
        n_img = sum(1 for m in messages if not isinstance(m["content"], str) for p in m["content"] if p["type"] == "image")
        return GenOut(text=self.answer, n_images=n_img)
