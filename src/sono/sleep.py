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

PROTO_PROMPT_V2 = (
    "You are the sleep-consolidation process of an assistant's long-term memory. Below are related past episodes "
    "(dialogue rounds or agent steps; images are given as captions with their image_id). Write ONE episodic memory note "
    "of AT MOST {words} words as terse bullets, one per episode, each starting with the episode id in brackets exactly as "
    "written in the input (plus the image id it shows, if any), e.g. '[{ex}] ...'. Keep the concrete details that distinguish each episode "
    "(names exactly as said in the dialogue, numbers, counts, colors, objects, positions, visible text, actions, "
    "decisions). Do NOT write a generic 'common pattern' line. Episodes marked [PRIORITY] are surprising or uncertain: "
    "keep all their details; [routine] ones may be compressed. Do not invent anything.\n\n"
    "=== EPISODES ===\n{chunk}\n=== END ===\nMemory note:")
REPLAY_PROMPT_V2 = REPLAY_PROMPT.replace("one or more per episode with its id/date,",
                                         "one or more per episode starting with its episode id in brackets exactly as written in the input (plus its image id, if any),")

_STOP = set("""the a an and or of to in on at for with from by as is are was were be been it its this that these those
there here i you he she we they me my your his her our their what which who when where how not no yes can could would
should will just also very so but if then than into about over under up down out more most some any all each other such
only own same too s t don now image image_id image_caption caption user assistant photo photograph shows visible
background featuring features""".split())
_TOK = re.compile(r"[A-Za-z][A-Za-z'\-]{2,}|\d[\d.,:/%-]*")
_ACT = re.compile(r"action=([A-Z_]+)")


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
    # ---- H2 v2 (ANALISE_ERROS.md): ignored when version == "h2v1"
    separation: str = "session"      # "session": prototypes never cross sessions (H1 pattern separation)
    #                                  "label": cross-session prototypes allowed, lines grouped/labelled by session+date
    key_frac: float = 0.35           # share of each note's generated budget reserved for deterministic key lines
    neighbor: str = "session"        # retrieval 1-hop expansion: "session" (same-session temporal) | "similarity"
    # ---- H2 v3 (experiments/2026-12-12_h2v3_sono/DESENHO.md): ignored unless version == "h2v3"
    key_frac_v3: float = 0.20        # smaller key-line share; lines carry short copied caption/text snippets
    key_min_per_ep_v3: int = 10      # floor per episode (room for ids + action)
    rrf_k: int = 60                  # reciprocal rank fusion constant (Cormack et al. 2009), fixed a priori
    bm25_k1: float = 1.2             # standard BM25 parameters, fixed a priori
    bm25_b: float = 0.75
    id_boost: float = 1.0            # added to the fused score of notes containing an id cited in the question
    # ---- H2 v4 (experiments/2026-12-12_h2v4_sono/DESENHO.md): ignored unless version == "h2v4"
    bm25_idf_min: float = 2.0        # BM25 idf a query term must reach (and match >=1 note) to switch fusion on
    # ---- ablations (experiments/2026-12-14_ablacoes/DESENHO.md); defaults reproduce v1-v4 exactly
    replay_force: bool = False       # merge prototype clusters until ceil(replay_frac*N_h3) calls are left for replay
    replay_order: str = "priority"   # "priority" (surprise/uncertainty order) | "random" (seeded uniform order)
    cluster_mode: str = "sim"        # "sim" (similarity prototypes) | "h3chunks" (no prototypes: H3 chunks as notes)
    prune_lines: bool = True         # homeostatic pruning of redundant lines
    keylines: bool = True            # v2+ deterministic key lines
    cap_v4: bool = True              # v4 shorten-before-drop cap (False = v2 cap)
    fusion: bool = True              # v3/v4 BM25+RRF fusion and cited-id boost

    @property
    def v2(self) -> bool:
        return self.version != "h2v1"

    @property
    def v3(self) -> bool:
        return self.version == "h2v3"

    @property
    def v4(self) -> bool:
        return self.version == "h2v4"


ABLATIONS = {   # name -> SleepConfig overrides on top of H2 v4 (pre-registered in experiments/2026-12-14_ablacoes)
    "replay_prio": dict(replay_force=True, replay_order="priority"),
    "replay_rand": dict(replay_force=True, replay_order="random"),
    "sep_off": dict(separation="none"),
    "no_prio": dict(prioritize=False),
    "no_proto": dict(cluster_mode="h3chunks"),
    "no_graph": dict(graph=False),
    "no_prune": dict(prune_lines=False, prune="oldest"),
    "no_keylines": dict(keylines=False),
    "no_capv4": dict(cap_v4=False),
    "no_bm25": dict(fusion=False),
}


def apply_ablation(cfg: "SleepConfig", name: str = "", seed: int = None) -> "SleepConfig":
    from dataclasses import replace
    if not name or name == "none":
        return cfg
    if name not in ABLATIONS:
        raise ValueError(f"unknown ablation {name}")
    cfg = replace(cfg, **ABLATIONS[name])
    return replace(cfg, seed=seed) if seed is not None else cfg


def _z(x: np.ndarray) -> np.ndarray:
    s = x.std()
    return (x - x.mean()) / s if s > 1e-8 else x * 0


_ENT = re.compile(r"\b(?:\d[\d.,:/-]*|[A-Z][a-zA-Z]{3,})\b")


def _entities(text: str) -> set:
    return set(_ENT.findall(text))


def _jacc(a: set, b: set) -> float:
    return len(a & b) / max(1, len(a | b))


_LEX = re.compile(r"[a-z0-9]+(?:[:=_][a-z0-9]+)*")
_STEP = re.compile(r"\bsteps?\s+(\d+)", re.I)


def _lex_tokens(text: str) -> List[str]:
    """Lexical tokens for BM25: compound ids kept whole (d9:img_001, t=113) plus their parts."""
    out = []
    for t in _LEX.findall(text.lower()):
        parts = re.split(r"[:=]", t)
        for x in ([t] + parts if len(parts) > 1 else [t]):
            if (len(x) >= 2 or x.isdigit()) and x not in _STOP:
                out.append(x)
    return out


def _query_ids(query: str) -> set:
    """Ids a question may cite: compound tokens plus EMemBench 'step N' -> t=N / frame_tN (fixed rule)."""
    ids = {t for t in _LEX.findall(query.lower()) if re.search(r"[:=_]", t)}
    for n_ in _STEP.findall(query):
        ids |= {f"t={n_}", f"frame_t{n_}"}
    return ids


class _BM25:
    def __init__(self, docs: List[List[str]], k1: float, b: float):
        self.k1, self.b = k1, b
        self.tf = [{} for _ in docs]
        for d, tf in zip(docs, self.tf):
            for t in d:
                tf[t] = tf.get(t, 0) + 1
        self.dl = np.array([len(d) for d in docs], np.float32)
        self.avg = float(self.dl.mean()) if len(docs) else 1.0
        df: Dict[str, int] = {}
        for tf in self.tf:
            for t in tf:
                df[t] = df.get(t, 0) + 1
        N = len(docs)
        self.idf = {t: math.log(1 + (N - c + 0.5) / (c + 0.5)) for t, c in df.items()}

    def scores(self, q: List[str]) -> np.ndarray:
        out = np.zeros(len(self.tf), np.float32)
        for t in set(q):
            if t not in self.idf:
                continue
            for j, tf in enumerate(self.tf):
                f = tf.get(t, 0)
                if f:
                    out[j] += self.idf[t] * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * self.dl[j] / max(1e-6, self.avg)))
        return out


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
    def _gen(self, prompt_tmpl: str, chunk_text: str, max_new: int, ex: str = "") -> Dict[str, Any]:
        prompt = prompt_tmpl.format(words=max(12, int(max_new * 0.7)), chunk=chunk_text, ex=ex)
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

    # ---------------------------------------------------------------- v2 helpers
    @staticmethod
    def _cluster_sessions(E, tin, sess, max_in, tau):
        """Pattern separation: greedy similarity clustering run independently inside each session."""
        out, order = [], []
        for sid in dict.fromkeys(sess):
            ids = [i for i, x in enumerate(sess) if x == sid]
            for c in SleepMemory._cluster(E[ids], [tin[i] for i in ids], max_in, tau):
                out.append([ids[j] for j in c])
        return out

    def _key_vocab(self, units, rin):
        """Document frequency of candidate detail tokens over the task (rare = low df)."""
        df: Dict[str, int] = {}
        toks = []
        for t in rin:
            ts = []
            for w_ in _TOK.findall(t):
                lw = w_.lower().strip("'-.,:/")
                if len(lw) < 3 or lw in _STOP:
                    continue
                ts.append((lw, w_))
            toks.append(ts)
            for lw in {a for a, _ in ts}:
                df[lw] = df.get(lw, 0) + 1
        return df, toks

    def _key_line(self, u, toks_u, df, n, budget_tok, with_date):
        """Deterministic key line: episode id, image ids, action, rarest detail tokens (copied, not generated)."""
        imgs = [i for i in u.image_ids if not i.startswith("frame_")]
        acts = _ACT.findall(u.text)
        base = f"- [{u.uid}" + (f" | {', '.join(dict.fromkeys(imgs))}" if imgs else "") + "]"
        if with_date and u.date:
            base += f" ({u.date})"
        if acts:
            base += " " + " ".join(acts)
        seen, cand = set(), []
        skip = {a.lower() for a in acts} | {x.lower() for x in imgs} | {u.uid.lower()}
        for lw, w_ in toks_u:
            if lw in seen or lw in skip or lw.startswith("action") or lw in u.uid.lower() \
                    or re.fullmatch(r"\d+:\d+", lw) or lw.startswith("img_"):
                continue
            seen.add(lw)
            idf = math.log((n + 1) / (df.get(lw, 0) + 0.5))
            bonus = 1.5 if (w_[0].isdigit() or w_[0].isupper()) else 0.0
            cand.append((idf + bonus, len(cand), w_))
        cand.sort(key=lambda x: (-x[0], x[1]))
        line = base
        if self._ntok(base) >= budget_tok:
            return line
        picked = []
        for _, pos, w_ in cand:
            trial = base + ": " + " ".join(w for _, w in sorted(picked + [(pos, w_)]))
            if self._ntok(trial) > budget_tok:
                break
            picked.append((pos, w_))
        if picked:
            line = base + ": " + " ".join(w for _, w in sorted(picked))
        return line

    def _snippet_line(self, u, rin_u, df, n, budget_tok, with_date):
        """v3 key line: ids + action + the densest short clause(s) copied verbatim from the caption/text."""
        imgs = [i for i in u.image_ids if not i.startswith("frame_")]
        acts = _ACT.findall(u.text)
        base = f"- [{u.uid}" + (f" | {', '.join(dict.fromkeys(imgs))}" if imgs else "") + "]"
        if with_date and u.date:
            base += f" ({u.date})"
        if acts:
            base += " " + " ".join(acts)
        if self._ntok(base) >= budget_tok:
            return base
        lines = []
        for ln in rin_u.split("\n")[1:]:
            l2 = ln.strip()
            if not l2 or l2 in ("image:",) or l2.startswith("image_id:"):
                continue
            l2 = re.sub(r"^image_caption:\s*", "img: ", l2)
            l2 = re.sub(r"^step \d+: action=[A-Z_]+; reason=[^;]*;\s*", "", l2)
            l2 = re.sub(r"^user \(([^)]+)\):\s*", r"\1: ", l2)
            l2 = re.sub(r"^(user|assistant):\s*", "", l2)
            lines.append(l2)
        clauses = [c.strip() for ln in lines for c in re.split(r"(?<=[.!?;])\s+", ln) if len(c.strip()) > 3]
        def wsc(w_):
            lw = w_.lower().strip("'-.,:/()\"")
            if len(lw) < 3 or lw in _STOP:
                return 0.0
            return math.log((n + 1) / (df.get(lw, 0) + 0.5)) + (1.5 if (w_[0].isdigit() or w_[0].isupper()) else 0.0)

        def score(c):
            seen, sc = set(), 0.0
            for w_ in c.split():
                lw = w_.lower().strip("'-.,:/()\"")
                if lw in seen:
                    continue
                seen.add(lw); sc += wsc(w_)
            return sc / math.sqrt(max(1, self._ntok(c)))
        ranked = sorted(range(len(clauses)), key=lambda k: (-score(clauses[k]), k))
        picked: List[int] = []
        for k in ranked:
            trial = base + ": " + " / ".join(clauses[j] for j in sorted(picked + [k]))
            if self._ntok(trial) <= budget_tok:
                picked.append(k)
            elif not picked:   # best clause alone does not fit: copy its densest contiguous word window
                words = clauses[k].split(); sc = [wsc(x) for x in words]
                for L in range(len(words) - 1, 0, -1):
                    st = max(range(len(words) - L + 1), key=lambda j: (sum(sc[j:j + L]), -j))
                    cand = " ".join(words[st:st + L])
                    if self._ntok(base + ": …" + cand + "…") <= budget_tok:
                        return base + ": " + ("…" if st > 0 else "") + cand + "…"
                return base
        return base + (": " + " / ".join(clauses[j] for j in sorted(picked)) if picked else "")

    def _key_block(self, idx, units, w, ft, df, toks, key_tok, label):
        """Key lines for one note, within key_tok tokens (shares proportional to full_tokens*w)."""
        idx = sorted(idx)
        sess = list(dict.fromkeys(units[i].session_id for i in idx))
        multi_date = len({units[i].date for i in idx}) > 1
        tot = sum(ft[i] * w[i] for i in idx) or 1.0
        n = len(units)
        lines = []
        for sid in sess:
            mem_ = [i for i in idx if units[i].session_id == sid]
            if label and len(sess) > 1:
                ds = sorted({units[i].date for i in mem_ if units[i].date})
                lines.append(f"# session {sid}" + (f" ({ds[0]}{'..' + ds[-1] if len(ds) > 1 else ''})" if ds else ""))
            for i in mem_:
                share = max(4, int(key_tok * ft[i] * w[i] / tot))
                wd = multi_date and not (label and len(sess) > 1)
                if self.cfg.v3:
                    share = max(4, int(key_tok * ft[i] * w[i] / tot))
                    lines.append(self._snippet_line(units[i], self._rin[i], df, n, share, with_date=wd))
                else:
                    lines.append(self._key_line(units[i], toks[i], df, n, share, with_date=wd))
        block = "\n".join(lines)
        if self.cfg.v4 and self.cfg.cap_v4:
            return self._cap_block_v4(lines, key_tok)
        # hard cap: drop rare tokens of the lowest-weight lines first, then whole lines
        while lines and self._ntok(block) > key_tok:
            j = min(range(len(lines)), key=lambda k: (":" not in lines[k], len(lines[k])))
            if ": " in lines[j] and not lines[j].startswith("# "):
                lines[j] = lines[j].rsplit(" ", 1)[0] if lines[j].count(" ") > lines[j].split(": ")[0].count(" ") + 1 \
                    else lines[j].split(": ")[0]
            else:
                lines.pop(j)
            block = "\n".join(lines)
        return block

    @staticmethod
    def _merge_for_replay(clusters, sess, tin, target):
        """Ablation 'forced replay': merge temporally adjacent clusters (same session first, then smallest input)
        until at most `target` prototypes remain, freeing calls for replay notes. Call/token budget unchanged."""
        cl = sorted([sorted(c) for c in clusters], key=lambda c: c[0])
        while len(cl) > max(1, target):
            best = None
            for j in range(len(cl) - 1):
                cost = (0 if sess[cl[j][-1]] == sess[cl[j + 1][0]] else 1, sum(tin[i] for i in cl[j] + cl[j + 1]), j)
                if best is None or cost < best:
                    best = cost
            j = best[2]
            cl[j:j + 2] = [sorted(cl[j] + cl[j + 1])]
        return cl

    def _cap_block_v4(self, lines, key_tok):
        """v4 hard cap: trim rare words from the longest line first until every line is its prefix
        '- [uid | ids] (date) ACTIONS'; only then drop whole lines (last first)."""
        def has_words(l):
            return not l.startswith("# ") and "]" in l and ": " in l.split("]", 1)[1]
        while lines and self._ntok("\n".join(lines)) > key_tok:
            cand = [k for k in range(len(lines)) if has_words(lines[k])]
            if cand:
                j = max(cand, key=lambda k: (self._ntok(lines[k]), -k))
                pre, words = lines[j].rsplit(": ", 1)
                ws = words.split(" ")
                lines[j] = pre if len(ws) <= 1 else pre + ": " + " ".join(ws[:-1])
            else:
                lines.pop()
        while lines and lines[-1].startswith("# "):
            lines.pop()
        return "\n".join(lines)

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
        self._rin = rin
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
        sess = [u.session_id for u in units]
        sep = cfg.v2 and cfg.separation == "session"
        clf = (lambda tau: self._cluster_sessions(E, tin, sess, max_in, tau)) if sep else \
            (lambda tau: self._cluster(E, tin, max_in, tau))
        for tau in (cfg.taus if cfg.cluster_mode == "sim" else ()):
            cl = clf(tau)
            if len(cl) <= N_h3 - R_target:
                clusters, tau_used = cl, tau; break
        if clusters is None and cfg.cluster_mode == "h3chunks":
            clusters, tau_used = [list(c) for c in h3_chunks], "h3_chunks_ablation"
        if clusters is None:
            cl = clf(-1.0)
            if len(cl) <= N_h3:
                clusters, tau_used = cl, -1.0
            else:  # fallback: the H3 chunks themselves (still prioritised token allocation + graph)
                clusters, tau_used = [list(c) for c in h3_chunks], "h3_chunks"
        if cfg.replay_force and R_target > 0 and len(clusters) > N_h3 - R_target:
            clusters = self._merge_for_replay(clusters, sess, tin, max(1, N_h3 - R_target))
            o["n_forced_merges"] = 1
        o["cluster_tau"] = tau_used
        R = max(0, N_h3 - len(clusters))
        # ---- replay selection (priority order, or seeded uniform order)
        order = list(np.argsort(-pr, kind="stable")) if (cfg.prioritize and cfg.replay_order == "priority") else \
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
        if cfg.v2:
            df, ktoks = self._key_vocab(units, rin)
        o.setdefault("key_tokens", 0)
        for k, ((kind, idx), head, htok, mx) in enumerate(zip(items, heads, htoks, alloc)):
            keyb = ""
            if cfg.v2 and cfg.keylines and mx >= 1 and not (cfg.replay_force and kind == "replay"):
                kf, kmin = (cfg.key_frac_v3, cfg.key_min_per_ep_v3) if cfg.v3 else (cfg.key_frac, 8)
                ktarget = max(int(kf * mx), min(mx, kmin * len(idx)))   # at least room for ids + action
                keyb = self._key_block(idx, units, w, ft, df, ktoks, min(mx, ktarget),
                                       label=(cfg.separation == "label"))
                kt = self._ntok(keyb + "\n") if keyb else 0
                o["key_tokens"] += kt
                mx = max(0, mx - kt)
                if mx < cfg.min_note_tokens:
                    mx = 0
            if mx < 1:
                text, d = head, dict(summary="", prompt_tokens=0, gen_tokens=0, latency_s=0.0, cached=False)
            else:
                body = []
                for i in idx:
                    tag = "[PRIORITY] " if w[i] >= 1.2 else ("[routine] " if w[i] <= 0.8 else "")
                    body.append(tag + rin[i])
                if cfg.v2:
                    tmpl = PROTO_PROMPT_V2 if kind == "proto" else REPLAY_PROMPT_V2
                else:
                    tmpl = PROTO_PROMPT if kind == "proto" else REPLAY_PROMPT
                u0 = units[idx[0]]
                im0 = [x for x in (getattr(u0, "image_ids", None) or []) if not str(x).startswith("frame_")]
                ex = u0.uid + (f" | {im0[0]}" if im0 else "")
                d = self._gen(tmpl, "\n\n".join(body), mx, ex=ex)
                o["n_consolidation_calls"] += 1
                o["n_prototype_calls" if kind == "proto" else "n_replay_calls"] += 1
                o["consolidation_prompt_tokens"] += int(d.get("prompt_tokens", 0))
                o["consolidation_gen_tokens"] += int(d.get("gen_tokens", 0))
                o["consolidation_gen_tokens_cap"] += mx
                o["consolidation_s"] += float(d.get("latency_s", 0.0))
                o["n_summary_cached"] += int(bool(d.get("cached")))
                text = None
            us = [units[i] for i in idx]
            notes.append(dict(kind=kind, head=head, htok=htok, keyb=keyb,
                              cap=htok + mx + (self._ntok(keyb + "\n") if keyb else 0), body=(d["summary"] or "").strip(),
                              idx=idx, priority=float(np.mean([pr[i] for i in idx])),
                              provenance=dict(units=[u.uid for u in us], sessions=sorted({u.session_id for u in us}),
                                              dates=sorted({u.date for u in us if u.date}))))
        # ---- homeostatic pruning: redundant lines, low-priority notes first
        kept_lines: List[set] = []
        for nt in (sorted(notes, key=lambda x: -x["priority"]) if cfg.prune_lines else []):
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
            hd = nt["head"] + ("\n" + nt["keyb"] if nt.get("keyb") else "")
            hk = self._ntok(hd + "\n")
            text = hd + ("\n" + nt["body"] if nt["body"] else "")
            if self._ntok(text) > nt["cap"]:
                body = self._trim_to(nt["body"], max(0, nt["cap"] - hk))
                text = hd + ("\n" + body if body else "")
                while self._ntok(text) > nt["cap"] and body:
                    body = body[:-1].rstrip(); text = hd + ("\n" + body if body else "")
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
        if cfg.v3 or cfg.v4:   # lexical index over key lines + provenance ids (uids, image ids)
            self._note_ids = []
            docs = []
            for nt, sm in zip(notes, self.summaries):
                ids = set()
                for i in nt["idx"]:
                    ids.add(units[i].uid.lower()); ids |= {x.lower() for x in units[i].image_ids}
                self._note_ids.append(ids)
                docs.append(_lex_tokens((nt.get("keyb") or "") + "\n" + " ".join(sorted(ids))))
            self._bm25 = _BM25(docs, cfg.bm25_k1, cfg.bm25_b)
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
        if self.cfg.v3:
            s = self._fused(query, s)
        elif self.cfg.v4:
            trig = self._bm25_trigger(query) if self.cfg.fusion else dict(on=False, cited=[], rare=[], ablated=True)
            self.last_bm25 = trig
            if trig["on"]:
                s = self._fused(query, s)
        rank = [int(i) for i in np.argsort(-s, kind="stable")]
        if not self.cfg.graph or self.top_k < 2:
            pick = rank[: self.top_k]
        else:
            pick = rank[: self.top_k - 1]
            while len(pick) < min(self.top_k, m):
                cand = {}
                same = self.cfg.v2 and self.cfg.neighbor == "session"
                for a in pick:
                    nbrs = ({b: self.adj[a].get(b, 0.0) for b in range(m) if b != a}.items() if same
                            else self.adj[a].items())
                    for b, wgt in nbrs:
                        if same and not self._temporal_same_session(a, b):
                            continue          # v2: same-session temporal neighbour only
                        if b not in pick:
                            cand[b] = max(cand.get(b, -9), float(s[b]) + 0.1 * wgt)
                if not cand:
                    pick.append(next(i for i in rank if i not in pick)); continue
                pick.append(max(cand, key=lambda b: (cand[b], -b)))
        return sorted(pick, key=lambda i: self.summaries[i]["first"])

    def _bm25_trigger(self, query: str) -> Dict[str, Any]:
        """v4: fusion only if the question cites an id held by a note, or has a term with BM25 idf >= bm25_idf_min
        that occurs in at least one note's lexical document."""
        cited = sorted(i for i in _query_ids(query) if any(i in ids for ids in self._note_ids))
        rare = sorted({t for t in _lex_tokens(query) if len(t) >= 3 and not t.isdigit()
                       and self._bm25.idf.get(t, 0.0) >= self.cfg.bm25_idf_min})
        return dict(on=bool(cited or rare), cited=cited, rare=rare)

    def _fused(self, query: str, sem: np.ndarray) -> np.ndarray:
        """v3: RRF of semantic and BM25 ranks (equal weights, k fixed) + boost for notes holding a cited id.
        Returned scores are rescaled to [0, 1] so the neighbour rule's +0.1*edge weight keeps its v2 meaning."""
        m = len(sem); k = self.cfg.rrf_k
        lex = self._bm25.scores(_lex_tokens(query))
        rs = np.empty(m); rs[np.argsort(-sem, kind="stable")] = np.arange(m)
        rl = np.empty(m); rl[np.argsort(-lex, kind="stable")] = np.arange(m)
        rl[lex <= 0] = m                      # no lexical match: worst rank
        f = 1.0 / (k + 1 + rs) + 1.0 / (k + 1 + rl)
        cited = _query_ids(query)
        self.last_cited = sorted(cited)
        if cited:
            f = f + self.cfg.id_boost * np.array([float(bool(cited & ids)) for ids in self._note_ids])
        return (f / f.max()).astype(np.float32) if f.max() > 0 else f.astype(np.float32)

    def _temporal_same_session(self, a: int, b: int) -> bool:
        ia, ib = self.summaries[a], self.summaries[b]
        if not set(ia["provenance"]["sessions"]) & set(ib["provenance"]["sessions"]):
            return False
        return bool(set(ia["units"]) & set(ib["units"])) or abs(ia["first"] - ib["last"]) <= 1 \
            or abs(ib["first"] - ia["last"]) <= 1 or self._adjacent_in_session(a, b)

    def _adjacent_in_session(self, a: int, b: int) -> bool:
        """Notes a, b are consecutive (in unit order) among the notes of a shared session."""
        sa = set(self.summaries[a]["provenance"]["sessions"]) & set(self.summaries[b]["provenance"]["sessions"])
        for sid in sa:
            ids = sorted((i for i, s in enumerate(self.summaries) if sid in s["provenance"]["sessions"]),
                         key=lambda i: self.summaries[i]["first"])
            pa, pb = ids.index(a), ids.index(b)
            if abs(pa - pb) == 1:
                return True
        return False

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
        info = dict(est_context_tokens=total, images_in_context=0, dropped_images=0, dropped_units=len(drop),
                    units_in_context=len(keep), retrieved=keep)
        if self.cfg.v4 and self.retrieval:
            info["bm25"] = getattr(self, "last_bm25", None)
        return [{"type": "text", "text": text + "\n"}], info

    def offline_report(self) -> Dict[str, Any]:
        d = super().offline_report(); d["sleep_cfg"] = asdict(self.cfg)
        d["n_prototypes"] = sum(1 for s in self.summaries if s["kind"] == "proto")
        d["n_replay_notes"] = sum(1 for s in self.summaries if s["kind"] == "replay")
        return d
