"""H2: offline sleep cycle for visual episodic memory, run under exactly the H3 v2 budget.

After the episode stream is ingested (before any question):
  0. Captions: one per image, same cache and prompt as H3 / caption-only (same N_cap).
  1. Replay prioritisation: every unit gets a priority p = z(surprise) + z(uncertainty) + z(detail), where
       surprise    = mean(1 - max cos to the previous W units, 1 - mean cos to its 5 nearest units)   (novelty)
       uncertainty = rate of hedging words in its captions/text ("appears", "possibly", ...)          (proxy;
                     VLM log-probs are not exposed cheaply by mlx-vlm generate)
       detail      = density of numbers / capitalised tokens (fact-bearing content).
     Weight w = 1 + 0.5*tanh(p) in [0.5, 1.5]; prioritize=False -> w = 1 and replay units drawn uniformly (seeded).
  2. Consolidation: similar units are grouped (greedy similarity clustering, never > chunk_input_tokens of input per
     group, across sessions) into PROTOTYPE notes written by the VLM; the remaining call budget is spent on REPLAY
     notes that re-read the highest-priority units in detail. Generation tokens are allocated to notes in proportion
     to sum(full_tokens * w) of their units, so high-priority episodes get more detail, low-priority ones are
     compressed more. An episodic GRAPH links notes (temporal adjacency, embedding similarity, shared entities).
  3. Homeostatic pruning with provenance: redundant lines (high token overlap with a line kept in a higher-priority
     note) are pruned, each note is hard-capped, and every note keeps provenance (unit ids, sessions, dates).

Budget (ORCAMENTO.md, v2), computed per task against the H3 v2 reference on the same units:
  calls <= N_cons(H3), sum(max_new_tokens) <= G_cons(H3), stored tokens incl. headers <= floor(0.6 * T_full).
Query: retrieval variant returns 3 notes (top-2 by MiniLM + best 1-hop graph neighbour; graph=False -> top-3);
all-in-context variant uses every note up to 16k tokens, dropping lowest-priority notes first (prune="priority").
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import random
import re
from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Optional

import numpy as np

from .data import Unit
from .memory import Footprint, _unit_header
from .summary import SummaryBudget, SummaryMemory, chunk_indices

HEDGES = ("appears", "appear", "seems", "seem", "possibly", "likely", "maybe", "perhaps", "unclear", "might",
          "could be", "probably", "approximately", "partially", "blurry", "difficult to", "not sure", "uncertain")

PROTO_PROMPT = (
    "You are the sleep-consolidation process of an assistant's long-term memory. Below are SIMILAR past episodes "
    "(dialogue rounds or agent steps, possibly from different sessions; images are given as captions). Write ONE "
    "semantic memory note of AT MOST {words} words: first one line with the common pattern, then terse bullets per "
    "episode with its id/date and the details that distinguish it from the others (names, numbers, counts, colors, "
    "objects, positions, visible text, preferences, changes). Episodes marked [PRIORITY] are surprising or uncertain: "
    "keep all their details. Episodes marked [routine] may be compressed to a few words. Do not invent anything.\n\n"
    "=== EPISODES ===\n{chunk}\n=== END ===\nMemory note:")
REPLAY_PROMPT = (
    "You are the sleep-replay process of an assistant's long-term memory. Below are the most surprising/uncertain "
    "past episodes (images are given as captions). Re-read them and write a DETAILED episodic note of AT MOST {words} "
    "words: terse bullets, one or more per episode with its id/date, keeping every concrete fact that could be asked "
    "later (names, numbers, counts, colors, objects, positions, visible text, decisions). Do not invent anything.\n\n"
    "=== EPISODES ===\n{chunk}\n=== END ===\nEpisodic note:")


@dataclass
class SleepConfig:
    prioritize: bool = True          # replay prioritisation on/off (off = uniform weights + uniform replay)
    graph: bool = True               # episodic graph used at retrieval on/off
    prune: str = "priority"          # "priority" (drop/trim low-priority first) | "oldest"
    replay_frac: float = 0.25        # target share of the call budget spent on replay notes
    replay_gain: float = 0.5         # extra token weight of a replayed unit (fraction of its own weight)
    window: int = 20                 # surprise look-back window (units)
    taus: tuple = (0.8, 0.7, 0.6, 0.5, 0.4, 0.3, 0.2, 0.0, -1.0)
    min_note_tokens: int = 16
    seed: int = 0
    version: str = "h2v1"


def _z(x: np.ndarray) -> np.ndarray:
    s = x.std()
    return (x - x.mean()) / s if s > 1e-8 else x * 0


_ENT = re.compile(r"\b(?:\d[\d.,:/-]*|[A-Z][a-zA-Z]{3,})\b")


def _entities(text: str) -> set:
    return set(_ENT.findall(text))


def _jacc(a: set, b: set) -> float:
    return len(a & b) / max(1, len(a | b))


class SleepMemory(SummaryMemory):
    name = "sleep"

    def __init__(self, vlm, budget: Optional[SummaryBudget] = None, cfg: Optional[SleepConfig] = None,
                 token_budget: int = 16000, retrieval: bool = True, text_emb=None, top_k: int = 3,
                 caption_cache: str = "data/cache/captions", summary_cache: str = "data/cache/sleep_h2",
                 captioner=None):
        super().__init__(vlm, budget, token_budget, retrieval, text_emb, top_k, caption_cache, summary_cache, captioner)
        self.cfg = cfg or SleepConfig()
        if text_emb is None:
            raise ValueError("SleepMemory needs a text embedder (MiniLM) for priorities, clustering and the graph")
        self.offline.update(n_prototype_calls=0, n_replay_calls=0, h3_calls_budget=0, h3_gen_tokens_budget=0,
                            n_lines_pruned=0, n_graph_edges=0, cluster_tau=None, budget_ok=None)
        self.priority: List[float] = []

    # ---------------------------------------------------------------- priorities
    def _priorities(self, rin: List[str], E: np.ndarray) -> np.ndarray:
        n = len(rin)
        S = E @ E.T
        sur1 = np.ones(n, np.float32)
        for i in range(1, n):
            lo = max(0, i - self.cfg.window)
            sur1[i] = 1.0 - float(S[i, lo:i].max())
        S2 = S.copy(); np.fill_diagonal(S2, -np.inf)
        k = min(5, max(1, n - 1))
        top = -np.sort(-S2, axis=1)[:, :k] if n > 1 else np.zeros((n, 1))
        sur2 = 1.0 - top.mean(axis=1)
        surprise = 0.5 * (sur1 + sur2)
        low = [t.lower() for t in rin]
        unc = np.array([sum(t.count(h) for h in HEDGES) / max(1.0, len(t.split()) / 50.0) for t in low], np.float32)
        det = np.array([len(_ENT.findall(t)) / max(1, len(t.split())) for t in rin], np.float32)
        return _z(surprise) + _z(unc) + _z(det)

    # ---------------------------------------------------------------- clustering
    @staticmethod
    def _cluster(E: np.ndarray, tin: List[int], max_in: int, tau: float) -> List[List[int]]:
        cl: List[List[int]] = []; cen: List[np.ndarray] = []; tok: List[int] = []
        for i in range(len(tin)):
            best, bs = -1, -2.0
            for c in range(len(cl)):
                if tok[c] + tin[i] > max_in:
                    continue
                s = float(cen[c] @ E[i])
                if s >= tau and s > bs:
                    best, bs = c, s
            if best < 0:
                cl.append([i]); cen.append(E[i].copy()); tok.append(tin[i])
            else:
                cl[best].append(i); tok[best] += tin[i]
                v = E[cl[best]].mean(axis=0); cen[best] = v / max(1e-6, np.linalg.norm(v))
        return cl

    # ---------------------------------------------------------------- generation
    def _gen(self, prompt_tmpl: str, chunk_text: str, max_new: int) -> Dict[str, Any]:
        prompt = prompt_tmpl.format(words=max(12, int(max_new * 0.7)), chunk=chunk_text)
        key = hashlib.sha1(f"{self.cfg.version}|{getattr(self.vlm,'model_path','fake')}|{max_new}|{prompt}".encode()).hexdigest()[:20]
        os.makedirs(self.summary_cache, exist_ok=True)
        cp = os.path.join(self.summary_cache, key + ".json")
        fake = hasattr(self.vlm, "calls")
        if os.path.exists(cp) and not fake:
            d = json.load(open(cp)); d["cached"] = True; return d
        g = self.vlm.chat([{"role": "user", "content": [{"type": "text", "text": prompt}]}], max_tokens=max_new)
        d = dict(summary=g.text, prompt_tokens=g.prompt_tokens, gen_tokens=g.generation_tokens, latency_s=g.latency_s,
                 max_new=max_new)
        if not fake:
            json.dump(d, open(cp, "w"))
        d["cached"] = False
        return d

    def _h3_reference(self, units, rin, tin, ft):
        """Exact H3 v2 call and generation-token budget on the same units (reference for equal cost)."""
        chunks = chunk_indices([u.session_id for u in units], tin, self.budget.chunk_input_tokens)
        G = 0
        for ch in chunks:
            cft = sum(ft[i] for i in ch)
            first, last = units[ch[0]], units[ch[-1]]
            dates = first.date if first.date == last.date else f"{first.date} .. {last.date}"
            head = f"[memory note {first.uid} .. {last.uid}]" + (f" ({dates})" if dates.strip(" .") else "")
            cap = int(math.floor(self.budget.store_ratio * cft))
            G += max(1, min(self.budget.max_new(cft), cap - self._ntok(head + "\n")))
        return chunks, G

    # ---------------------------------------------------------------- write
    def store(self, units: List[Unit], full_tokens: Optional[List[int]] = None):
        self.units = []
        o, cfg = self.offline, self.cfg
        for u in units:
            for p in u.image_paths:
                c = self._caption_cost(p)
                self.cap.captions[p] = self.cap._caption(p)
                o["n_caption_calls"] += 1; o["caption_gen_tokens_cap"] += self.cap.caption_tokens
                if c >= 0:
                    o["n_caption_cached"] += 1; o["caption_s"] += c
        o["caption_s"] += self.cap.caption_stats.get("caption_time_s", 0.0)
        n = len(units)
        ft = list(full_tokens) if full_tokens is not None else [self._full_tokens(u) for u in units]
        rin = [self._render_in(u) for u in units]
        tin = [self._ntok(t) for t in rin]
        T_full = int(sum(ft)); S = int(math.floor(self.budget.store_ratio * T_full))
        o["full_tokens"] = T_full; o["store_token_ceiling"] = S
        h3_chunks, G_h3 = self._h3_reference(units, rin, tin, ft)
        N_h3 = len(h3_chunks)
        o["h3_calls_budget"], o["h3_gen_tokens_budget"] = N_h3, G_h3
        fp = Footprint()
        if n == 0:
            self.fp = fp; return
        E = np.asarray(self.te.encode(rin), np.float32)
        E = E / np.maximum(1e-6, np.linalg.norm(E, axis=1, keepdims=True))
        pr = self._priorities(rin, E) if cfg.prioritize else np.zeros(n, np.float32)
        w = 1.0 + 0.5 * np.tanh(pr)
        self.priority = pr.tolist()
        # ---- clustering under the call budget
        max_in = self.budget.chunk_input_tokens
        R_target = int(math.ceil(cfg.replay_frac * N_h3)) if N_h3 > 1 else 0
        clusters, tau_used = None, None
        for tau in cfg.taus:
            cl = self._cluster(E, tin, max_in, tau)
            if len(cl) <= N_h3 - R_target:
                clusters, tau_used = cl, tau; break
        if clusters is None:
            cl = self._cluster(E, tin, max_in, -1.0)
            if len(cl) <= N_h3:
                clusters, tau_used = cl, -1.0
            else:  # fallback: the H3 chunks themselves (still prioritised token allocation + graph)
                clusters, tau_used = [list(c) for c in h3_chunks], "h3_chunks"
        o["cluster_tau"] = tau_used
        R = max(0, N_h3 - len(clusters))
        # ---- replay selection (priority order, or seeded uniform order)
        order = list(np.argsort(-pr, kind="stable")) if cfg.prioritize else \
            random.Random(cfg.seed).sample(range(n), n)
        replay: List[List[int]] = []
        cur, tot = [], 0
        for i in order:
            if len(replay) >= R:
                break
            if cur and tot + tin[i] > max_in:
                replay.append(sorted(cur)); cur, tot = [], 0
                if len(replay) >= R:
                    break
            cur.append(int(i)); tot += tin[i]
        if cur and len(replay) < R:
            replay.append(sorted(cur))
        items = [("proto", sorted(c)) for c in clusters] + [("replay", r) for r in replay]
        # ---- headers (compact provenance in context; full provenance kept as metadata)
        heads = []
        for k, (kind, idx) in enumerate(items):
            us = [units[i] for i in idx]
            d0, d1 = min(u.date for u in us), max(u.date for u in us)
            dr = (d0 if d0 == d1 else f"{d0}..{d1}") if d0 else ""
            heads.append(f"[{kind} {k}: {us[0].uid} .. {us[-1].uid}; {len(us)} eps" + (f"; {dr}" if dr else "") + "]")
        htoks = [self._ntok(h + "\n") for h in heads]
        avail = max(0, min(S - sum(htoks), G_h3))
        wt = []
        for kind, idx in items:
            s_ = sum(ft[i] * w[i] for i in idx)
            wt.append(s_ * (cfg.replay_gain if kind == "replay" else 1.0))
        W = sum(wt) or 1.0
        alloc = [int(math.floor(avail * x / W)) for x in wt]
        # ---- generate
        notes = []
        for k, ((kind, idx), head, htok, mx) in enumerate(zip(items, heads, htoks, alloc)):
            if mx < 1:
                text, d = head, dict(summary="", prompt_tokens=0, gen_tokens=0, latency_s=0.0, cached=False)
            else:
                body = []
                for i in idx:
                    tag = "[PRIORITY] " if w[i] >= 1.2 else ("[routine] " if w[i] <= 0.8 else "")
                    body.append(tag + rin[i])
                d = self._gen(PROTO_PROMPT if kind == "proto" else REPLAY_PROMPT, "\n\n".join(body), mx)
                o["n_consolidation_calls"] += 1
                o["n_prototype_calls" if kind == "proto" else "n_replay_calls"] += 1
                o["consolidation_prompt_tokens"] += int(d.get("prompt_tokens", 0))
                o["consolidation_gen_tokens"] += int(d.get("gen_tokens", 0))
                o["consolidation_gen_tokens_cap"] += mx
                o["consolidation_s"] += float(d.get("latency_s", 0.0))
                o["n_summary_cached"] += int(bool(d.get("cached")))
                text = None
            us = [units[i] for i in idx]
            notes.append(dict(kind=kind, head=head, htok=htok, cap=htok + mx, body=(d["summary"] or "").strip(),
                              idx=idx, priority=float(np.mean([pr[i] for i in idx])),
                              provenance=dict(units=[u.uid for u in us], sessions=sorted({u.session_id for u in us}),
                                              dates=sorted({u.date for u in us if u.date}))))
        # ---- homeostatic pruning: redundant lines, low-priority notes first
        kept_lines: List[set] = []
        for nt in sorted(notes, key=lambda x: -x["priority"]):
            out = []
            for ln in nt["body"].split("\n"):
                ts = set(re.findall(r"\w+", ln.lower()))
                if len(ts) >= 4 and any(_jacc(ts, k_) >= 0.8 for k_ in kept_lines):
                    o["n_lines_pruned"] += 1; continue
                out.append(ln)
                if len(ts) >= 4:
                    kept_lines.append(ts)
            nt["body"] = "\n".join(out).strip()
        self.summaries = []
        for nt in notes:
            text = nt["head"] + ("\n" + nt["body"] if nt["body"] else "")
            if self._ntok(text) > nt["cap"]:
                body = self._trim_to(nt["body"], max(0, nt["cap"] - nt["htok"]))
                text = nt["head"] + ("\n" + body if body else "")
                while self._ntok(text) > nt["cap"] and body:
                    body = body[:-1].rstrip(); text = nt["head"] + ("\n" + body if body else "")
                if self._ntok(text) > nt["cap"]:
                    text = self._trim_to(text, nt["cap"])
                o["n_notes_trimmed"] += 1
            ntok = self._ntok(text)
            o["header_tokens"] += nt["htok"]
            self.summaries.append(dict(text=text, tokens=ntok, units=nt["provenance"]["units"], kind=nt["kind"],
                                       provenance=nt["provenance"], priority=nt["priority"],
                                       first=min(nt["idx"]), last=max(nt["idx"])))
            fp.items += 1; fp.tokens += ntok
            fp.bytes += len(text.encode()) + len(json.dumps(nt["provenance"]).encode())
        # ---- episodic graph over notes
        self.E = np.asarray(self.te.encode([s["text"] for s in self.summaries]), np.float32)
        self.E = self.E / np.maximum(1e-6, np.linalg.norm(self.E, axis=1, keepdims=True))
        m = len(self.summaries)
        self.adj = [dict() for _ in range(m)]
        sim = self.E @ self.E.T
        ents = [_entities(s["text"]) for s in self.summaries]
        spans = [set(s["provenance"]["units"]) for s in self.summaries]
        for a in range(m):
            nb = [b for b in np.argsort(-sim[a]) if b != a][:2]
            for b in range(m):
                if a == b:
                    continue
                wgt = 0.0
                ia, ib = self.summaries[a], self.summaries[b]
                if spans[a] & spans[b] or abs(ia["first"] - ib["last"]) <= 1 or abs(ib["first"] - ia["last"]) <= 1:
                    wgt += 1.0                                   # temporal / shared episodes
                if b in nb and sim[a, b] >= 0.5:
                    wgt += float(sim[a, b])                      # similarity
                if len(ents[a] & ents[b]) >= 3:
                    wgt += 0.5                                   # shared entities
                if wgt > 0:
                    self.adj[a][b] = wgt
        o["n_graph_edges"] = sum(len(x) for x in self.adj) // 2
        fp.bytes += int(self.E.nbytes) + 16 * o["n_graph_edges"]
        o["budget_ok"] = bool(fp.tokens <= S and o["n_consolidation_calls"] <= N_h3
                              and o["consolidation_gen_tokens_cap"] <= G_h3)
        assert o["budget_ok"], (fp.tokens, S, o["n_consolidation_calls"], N_h3, o["consolidation_gen_tokens_cap"], G_h3)
        self.fp = fp
        self.caption_stats = dict(self.cap.caption_stats)

    # ---------------------------------------------------------------- read
    def select(self, query: str) -> List[int]:
        m = len(self.summaries)
        if not self.retrieval:
            return sorted(range(m), key=lambda i: self.summaries[i]["first"])
        s = self.E @ np.asarray(self.te.encode([query])[0], np.float32)
        rank = [int(i) for i in np.argsort(-s, kind="stable")]
        if not self.cfg.graph or self.top_k < 2:
            pick = rank[: self.top_k]
        else:
            pick = rank[: self.top_k - 1]
            while len(pick) < min(self.top_k, m):
                cand = {}
                for a in pick:
                    for b, wgt in self.adj[a].items():
                        if b not in pick:
                            cand[b] = max(cand.get(b, -9), float(s[b]) + 0.1 * wgt)
                if not cand:
                    pick.append(next(i for i in rank if i not in pick)); continue
                pick.append(max(cand, key=lambda b: (cand[b], -b)))
        return sorted(pick, key=lambda i: self.summaries[i]["first"])

    def context_parts(self, query: str):
        idx = self.select(query)
        total = sum(self.summaries[i]["tokens"] for i in idx)
        drop = []
        if total > self.token_budget:
            order = sorted(idx, key=lambda i: (self.summaries[i]["priority"], i)) if self.cfg.prune == "priority" \
                else sorted(idx, key=lambda i: self.summaries[i]["first"])
            for i in order:
                if total <= self.token_budget:
                    break
                drop.append(i); total -= self.summaries[i]["tokens"]
        keep = [i for i in idx if i not in set(drop)]
        text = "\n\n".join(self.summaries[i]["text"] for i in keep)
        return [{"type": "text", "text": text + "\n"}], dict(est_context_tokens=total, images_in_context=0,
                                                              dropped_images=0, dropped_units=len(drop),
                                                              units_in_context=len(keep), retrieved=keep)

    def offline_report(self) -> Dict[str, Any]:
        d = super().offline_report(); d["sleep_cfg"] = asdict(self.cfg)
        d["n_prototypes"] = sum(1 for s in self.summaries if s["kind"] == "proto")
        d["n_replay_notes"] = sum(1 for s in self.summaries if s["kind"] == "replay")
        return d
