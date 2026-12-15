"""M1 (DESENHO-NOVA-TESE.md §4.1): busca híbrida em duas etapas sobre as notas guardadas.

Etapa 1 (recall): RRF (k = 60, pesos iguais) de três rankings de notas -- (a) denso da nota (idêntico ao da H3),
(b) denso por passagem (maior similaridade entre as passagens da nota), (c) BM25 sobre o TEXTO INTEIRO da nota -- mais o
reforço de id citado (regra da v3/v4). Fica com as K_c = 8 melhores candidatas.
Etapa 2 (reordenação): escore de evidência da nota = maior escore de passagem, onde o escore da passagem é o RRF entre o rank
denso e o rank BM25 dentro do conjunto de passagens das candidatas; desempate pelo escore da etapa 1.
Sem gatilho (o gatilho idf >= 2,0 da v4 é a ablação `gate`). O contexto continua com k notas, em ordem cronológica
(a ordem por relevância é a ablação `order`). Hiperparâmetros fixados no desenho; nada é ajustado em dados de teste.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any, Dict, List, Sequence, Set

import numpy as np

from .sleep import _BM25, _lex_tokens, _query_ids


@dataclass
class HybridConfig:
    rrf_k: int = 60
    bm25_k1: float = 1.2
    bm25_b: float = 0.75
    id_boost: float = 1.0          # 0 desliga (ablação)
    k_cand: int = 8
    passage_words: int = 48
    passages: bool = True          # ablação: sem passagens
    bm25: bool = True              # ablação: sem BM25 (com passages=False e id_boost=0 reduz à H3 densa)
    rerank: bool = True            # ablação: sem reordenação (etapa 2)
    gate: bool = False             # ablação: gatilho da v4 (id citado ou termo de idf >= gate_idf)
    gate_idf: float = 2.0


def split_passages(note_text: str, max_words: int = 48) -> List[str]:
    """Cada linha do corpo da nota é uma passagem (o cabeçalho `[memory note ...]` fica de fora); linhas longas
    viram janelas de <= max_words palavras, sem sobreposição."""
    out: List[str] = []
    lines = [l.strip() for l in note_text.split("\n") if l.strip()]
    if lines and lines[0].startswith("[memory note"):
        lines = lines[1:]
    for ln in lines:
        w = ln.split()
        if len(w) <= max_words:
            out.append(ln)
        else:
            out += [" ".join(w[i:i + max_words]) for i in range(0, len(w), max_words)]
    return out


def _ranks(scores: np.ndarray, worst_mask: np.ndarray = None) -> np.ndarray:
    r = np.empty(len(scores)); r[np.argsort(-scores, kind="stable")] = np.arange(len(scores))
    if worst_mask is not None:
        r[worst_mask] = len(scores)
    return r


class HybridIndex:
    def __init__(self, notes: Sequence[str], note_ids: Sequence[Set[str]], note_emb: np.ndarray, te, cfg: HybridConfig = None):
        self.cfg = cfg or HybridConfig()
        self.notes, self.note_ids, self.E = list(notes), [set(x) for x in note_ids], np.asarray(note_emb, np.float32)
        self.passages: List[str] = []; self.p_note: List[int] = []
        if self.cfg.passages:
            for i, t in enumerate(self.notes):
                for p in split_passages(t, self.cfg.passage_words):
                    self.passages.append(p); self.p_note.append(i)
        self.p_note_arr = np.asarray(self.p_note, int)
        self.P = np.asarray(te.encode(self.passages), np.float32) if self.passages else np.zeros((0, self.E.shape[1] if self.E.size else 1), np.float32)
        self.p_tok = [_lex_tokens(p) for p in self.passages]
        self.bm25 = _BM25([_lex_tokens(t) for t in self.notes], self.cfg.bm25_k1, self.cfg.bm25_b)
        self.nbytes = int(self.P.nbytes)

    # ------------------------------------------------------------------ gate (ablação v4)
    def _gate_on(self, query: str, cited_in_note: bool) -> bool:
        rare = [t for t in _lex_tokens(query) if len(t) >= 3 and not t.isdigit() and self.bm25.idf.get(t, 0.0) >= self.cfg.gate_idf]
        return bool(cited_in_note or rare)

    def rank(self, query: str, qvec: np.ndarray, k: int) -> Dict[str, Any]:
        """Retorna dict(order=[índices de nota, melhor primeiro], trace=...)."""
        c, m = self.cfg, len(self.notes)
        if m == 0:
            return dict(order=[], trace={})
        qvec = np.asarray(qvec, np.float32)
        sn = self.E @ qvec
        cited = _query_ids(query)
        cited_note = np.array([float(bool(cited & ids)) for ids in self.note_ids])
        trace: Dict[str, Any] = dict(cited=sorted(cited & set().union(*self.note_ids)) if self.note_ids else [])
        if c.gate and not self._gate_on(query, bool(cited_note.any())):
            order = [int(i) for i in np.argsort(-sn, kind="stable")[:k]]
            trace.update(stage="dense_gate_off")
            return dict(order=order, trace=trace)
        lex = self.bm25.scores(_lex_tokens(query))
        f = 1.0 / (c.rrf_k + 1 + _ranks(sn))
        if c.bm25:
            f = f + 1.0 / (c.rrf_k + 1 + _ranks(lex, lex <= 0))
        if c.passages and len(self.passages):
            ps = self.P @ qvec
            sp = np.full(m, -np.inf, np.float32)
            np.maximum.at(sp, self.p_note_arr, ps)
            sp[np.isinf(sp)] = sn[np.isinf(sp)]
            f = f + 1.0 / (c.rrf_k + 1 + _ranks(sp))
        f = f + c.id_boost * cited_note
        cand = [int(i) for i in np.argsort(-f, kind="stable")[: max(c.k_cand, k)]]
        trace.update(stage="hybrid", cand=cand)
        if not (c.rerank and c.passages and len(self.passages)):
            return dict(order=cand[:k], trace=trace)
        pool = [j for j, n in enumerate(self.p_note) if n in set(cand)]
        if not pool:
            return dict(order=cand[:k], trace=trace)
        pd = self.P[pool] @ qvec
        bm = _BM25([self.p_tok[j] for j in pool], c.bm25_k1, c.bm25_b)
        pl = bm.scores(_lex_tokens(query))
        rrf = 1.0 / (c.rrf_k + 1 + _ranks(pd)) + (1.0 / (c.rrf_k + 1 + _ranks(pl, pl <= 0)) if c.bm25 else 0.0)
        evid = {n: 0.0 for n in cand}
        for j, s in zip(pool, rrf):
            evid[self.p_note[j]] = max(evid[self.p_note[j]], float(s))
        fin = sorted(cand, key=lambda n: (-(evid[n] + c.id_boost * cited_note[n]), -float(f[n]), n))
        trace.update(evidence={int(n): round(evid[n], 6) for n in cand})
        return dict(order=fin[:k], trace=trace)
