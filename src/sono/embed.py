"""Embedders for dense RAG: MiniLM (text) and SigLIP2 (image<->text). Local weights only."""
from __future__ import annotations

from typing import List

import numpy as np


def _device():
    import torch
    return "mps" if torch.backends.mps.is_available() else "cpu"


class TextEmbedder:
    def __init__(self, path: str):
        from sentence_transformers import SentenceTransformer
        self.m = SentenceTransformer(path, device=_device())
        self.dim = self.m.get_sentence_embedding_dimension()

    def encode(self, texts: List[str]) -> np.ndarray:
        return np.asarray(self.m.encode(texts, batch_size=32, normalize_embeddings=True, show_progress_bar=False), dtype=np.float32)


class SiglipEmbedder:
    def __init__(self, path: str):
        import torch
        from transformers import AutoModel, AutoProcessor
        self.torch = torch
        self.dev = _device()
        self.model = AutoModel.from_pretrained(path).to(self.dev).eval()
        self.proc = AutoProcessor.from_pretrained(path)
        self.dim = None

    def _norm(self, x):
        if not isinstance(x, self.torch.Tensor):  # newer transformers may return a ModelOutput
            x = getattr(x, "pooler_output", None) if getattr(x, "pooler_output", None) is not None else x[0]
        x = x.float()
        x = x / x.norm(dim=-1, keepdim=True).clamp_min(1e-6)
        return x.cpu().numpy().astype(np.float32)

    def encode_images(self, paths: List[str]) -> np.ndarray:
        from PIL import Image
        outs = []
        for i in range(0, len(paths), 8):
            ims = [Image.open(p).convert("RGB") for p in paths[i:i + 8]]
            inp = self.proc(images=ims, return_tensors="pt").to(self.dev)
            with self.torch.no_grad():
                outs.append(self._norm(self.model.get_image_features(**inp)))
        return np.concatenate(outs) if outs else np.zeros((0, 768), np.float32)

    def encode_texts(self, texts: List[str]) -> np.ndarray:
        inp = self.proc(text=texts, padding="max_length", max_length=64, truncation=True, return_tensors="pt").to(self.dev)
        with self.torch.no_grad():
            return self._norm(self.model.get_text_features(**inp))
