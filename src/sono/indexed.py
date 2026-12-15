"""Nova tese (DESENHO-NOVA-TESE.md): memória comprimida com busca híbrida (M1), registro de cobertura (M2), índice hipocampal (M3)
e monitoramento da fonte (M4), no orçamento da H3 v2.

`IndexedMemory(SummaryMemory)`. Famílias de notas (`cfg.notes`), §3.1 do desenho:
  h3   : as próprias notas da H3 v2 (cache existente; sem reserva) -- só M1 (`M1_h3`);
  leve : notas regeradas com teto (1 - 0,06)·0,6·T_chunk (reserva 3 % registro + 3 % marcas) -- C0, M2, M4, M1_leve;
  idx  : teto (1 - 0,06 - 0,20)·0,6·T_chunk (e a reserva de 20 % para o arquivo de originais) -- C1, M3, FULL, leave-one-out.
Memória guardada total (notas com marcas + registro + arquivo de originais) <= S = floor(0,6·T_full); chamadas de consolidação
= as da H3; tokens gerados (+ marcas + registro) <= teto da H3; contexto da consulta <= B_q = contexto que a H3 v2 monta para a
mesma pergunta (calculado com o texto da pergunta e as notas da H3 em cache). `store()` só recebe unidades (sem perguntas).

Decisões de implementação (o desenho é omisso ou ambíguo; nenhuma muda critério):
 * ponteiros = ids já presentes no texto da nota (uid/sufixo de uid/id de imagem), resolvidos dentro do pedaço da nota, com
   recurso léxico (maior sobreposição de palavras de conteúdo, >= 2) quando a linha não cita ids; ocupam 0 token extra;
 * releitura: candidatos em ordem de escore híbrido (RRF denso + BM25), incluindo os que cabem no resíduo (pula o que não cabe);
 * o arquivo não guarda as legendas oficiais do dataset (não fazem parte da contabilidade de T_full), só texto e imagem;
 * modo full: sem recuperação não há releitura; as notas entram até 16 000 tokens como na H3.
"""
from __future__ import annotations

import math
import re
from dataclasses import asdict, dataclass, field
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

import numpy as np

from .coverage import build_ledger, probe, static_v5_text, stems
from .data import Unit
from .hybrid import HybridConfig, HybridIndex
from .memory import CAPTION_TMPL, Footprint, _unit_header
from .sleep import _BM25, _ACT, _lex_tokens
from .source_tags import content_tokens, fit_tags, is_item, source_check, tag_line
from .summary import SummaryBudget, SummaryMemory, chunk_indices

MECHS = ("m1", "m2", "m3", "m4")
RESERVE = {"h3": 0.0, "leve": 0.06, "idx": 0.26}    # ledger 0,03 + tags 0,03 (+ archive 0,20)


@dataclass
class NTConfig:
    mechs: Tuple[str, ...] = ()
    notes: str = "leve"                      # h3 | leve | idx
    ledger_frac: float = 0.03
    tags_frac: float = 0.03
    archive_frac: float = 0.20
    evidence_tokens: int = 40
    ground_min: float = 0.50
    version: str = "nt1"
    # --- M1 (ablações)
    m1_rerank: bool = True
    m1_passages: bool = True
    m1_gate: bool = False
    m1_idboost: bool = True
    m1_bm25: bool = True
    m1_order: str = "chrono"                 # chrono | relevance
    # --- M2
    m2_mode: str = "probe"                   # probe | static_v5 | placebo
    # --- M3
    m3_text: bool = True
    m3_images: bool = True
    m3_unlimited: bool = False               # teto do índice: fora de S, sem alegação de custo
    # --- M4
    m4_visible: bool = True
    m4_shuffle: bool = False                 # placebo: marcas embaralhadas

    def has(self, m: str) -> bool:
        return m in self.mechs

    def validate(self):
        bad = [m for m in self.mechs if m not in MECHS]
        if bad or self.notes not in RESERVE:
            raise ValueError(f"mecanismos/família inválidos: {self.mechs} {self.notes}")
        if self.notes == "h3" and any(m in self.mechs for m in ("m2", "m3", "m4")):
            raise ValueError("a família h3 não tem reserva: só M1 é permitido (M1_h3)")
        if self.has("m3") and self.notes != "idx":
            raise ValueError("M3 exige a família idx (reserva do arquivo)")
        return self


def parse_flags(s: str) -> Dict[str, Any]:
    """'m1_rerank=0,m2_mode=static_v5' -> dict tipado conforme NTConfig."""
    out: Dict[str, Any] = {}
    for kv in [x for x in (s or "").split(",") if x.strip()]:
        k, v = kv.split("=", 1); k = k.strip(); v = v.strip()
        if k not in NTConfig.__dataclass_fields__:
            raise ValueError(f"flag desconhecida: {k}")
        cur = getattr(NTConfig(), k)
        out[k] = (v.lower() in ("1", "true", "yes", "on")) if isinstance(cur, bool) else type(cur)(v)
    return out


def make_config(mechs: str, notes: str, flags: str = "") -> NTConfig:
    ms = tuple(m for m in (mechs or "").replace(" ", "").split(",") if m)
    return NTConfig(mechs=ms, notes=notes, **parse_flags(flags)).validate()


_UIDTOK = re.compile(r"[a-z0-9]+(?:[:=_][a-z0-9]+)*")


class IndexedMemory(SummaryMemory):
    name = "indexed"
    _PREV_LEDGER: Optional[Dict[str, Any]] = None      # só para o placebo do M2 (registro da tarefa anterior no processo)

    def __init__(self, vlm, budget: Optional[SummaryBudget] = None, cfg: Optional[NTConfig] = None, token_budget: int = 16000,
                 retrieval: bool = True, text_emb=None, top_k: int = 3, caption_cache: str = "data/cache/captions",
                 summary_cache: str = "data/cache/nt_notes", ref_cache: str = "data/cache/summaries_v2", captioner=None):
        super().__init__(vlm, budget, token_budget, retrieval, text_emb, top_k, caption_cache, summary_cache, captioner)
        self.cfg = (cfg or NTConfig()).validate()
        self.ref_cache = ref_cache
        if (self.cfg.has("m1") or self.cfg.has("m3")) and retrieval and text_emb is None:
            raise ValueError("M1/M3 precisam do embedder de texto (MiniLM)")
        self.ref: Optional[SummaryMemory] = None
        self.hyb: Optional[HybridIndex] = None
        self.ledger: Dict[str, Any] = dict(text="", kept=[], complete=False, n_lost=0, tokens=0, note_stems=[])
        self.note_stems: Set[str] = set()
        self.placebo_ledger: Optional[Dict[str, Any]] = None
        self.archive: Dict[int, Dict[str, Any]] = {}       # índice da unidade -> original retido
        self.units_all: List[Unit] = []
        self.offline.update(version=self.cfg.version, nt_notes=self.cfg.notes, nt_mechs=list(self.cfg.mechs), nt_cfg=asdict(self.cfg),
                            n_replay_calls=0, budget_ok=None, h3_calls_budget=0, h3_gen_tokens_budget=0, ledger_tokens=0, tags_tokens=0,
                            tags_dropped=0, archive_tokens=0, archive_units=0, archive_images=0, archive_counted=True,
                            ledger_complete=None, ledger_lost_terms=0, n_ref_cache_miss=0, n_pointer_fallback=0, n_lines=0,
                            tag_counts={}, stored_tokens=0)

    # ------------------------------------------------------------------ write
    def _caption_all(self, units: List[Unit]):
        o = self.offline
        for u in units:
            for p in u.image_paths:
                c = self._caption_cost(p)
                self.cap.captions[p] = self.cap._caption(p)
                o["n_caption_calls"] += 1; o["caption_gen_tokens_cap"] += self.cap.caption_tokens
                if c >= 0:
                    o["n_caption_cached"] += 1; o["caption_s"] += c
        o["caption_s"] += self.cap.caption_stats.get("caption_time_s", 0.0)

    def _resolve_line(self, line: str, chunk: List[int], units: List[Unit], toks_cache: Dict[int, Set[str]]) -> Tuple[List[int], bool]:
        toks = set(_UIDTOK.findall(line.lower()))
        hit = []
        for i in chunk:
            u = units[i]
            keys = {u.uid.lower(), u.uid.lower().split(":")[-1]} | {x.lower() for x in u.image_ids}
            if toks & keys:
                hit.append(i)
        if hit:
            return hit, False
        lt = content_tokens(line)
        best, bo = None, 1
        for i in chunk:
            ov = len(lt & toks_cache[i])
            if ov > bo:
                best, bo = i, ov
        return ([best] if best is not None else []), True

    def store(self, units: List[Unit], full_tokens: Optional[List[int]] = None):
        cfg, o = self.cfg, self.offline
        self.units = []; self.units_all = list(units)
        self._caption_all(units)
        ft = list(full_tokens) if full_tokens is not None else [self._full_tokens(u) for u in units]
        rin = [self._render_in(u) for u in units]
        tin = [self._ntok(t) for t in rin]
        chunks = chunk_indices([u.session_id for u in units], tin, self.budget.chunk_input_tokens)
        T_full = int(sum(ft)); S = int(math.floor(self.budget.store_ratio * T_full))
        o["full_tokens"] = T_full; o["store_token_ceiling"] = S
        # --- referência H3 v2 (cache existente): B_q, N_h3, G_h3 e, na família h3, as próprias notas
        self.ref = SummaryMemory(self.vlm, self.budget, self.token_budget, retrieval=self.retrieval, text_emb=self.te, top_k=self.top_k,
                                 caption_cache=self.cap.cache_dir, summary_cache=self.ref_cache, captioner=self.cap)
        self.ref.store(units, full_tokens=ft)
        ro = self.ref.offline
        N_h3, G_h3 = int(ro["n_consolidation_calls"]), int(ro["consolidation_gen_tokens_cap"])
        o["h3_calls_budget"], o["h3_gen_tokens_budget"] = N_h3, G_h3
        o["n_ref_cache_miss"] = int(ro["n_consolidation_calls"] - ro["n_summary_cached"])
        toks_cache = {i: content_tokens(rin[i]) for i in range(len(units))}
        vis_src = {i: " ".join(self.cap.captions.get(p, "") for p in units[i].image_paths) for i in range(len(units))}

        notes: List[Dict[str, Any]] = []
        if cfg.notes == "h3":
            for ci, (ch, sm) in enumerate(zip(chunks, self.ref.summaries)):
                notes.append(dict(text=sm["text"], tokens=sm["tokens"], units=sm["units"], idx=ch, first=ci, lines=[], pointers=[]))
            for k in ("n_consolidation_calls", "consolidation_prompt_tokens", "consolidation_gen_tokens", "consolidation_gen_tokens_cap",
                      "consolidation_s", "n_summary_cached", "header_tokens", "n_notes_trimmed"):
                o[k] = ro[k]
        else:
            r = RESERVE[cfg.notes]; ratio_gen = self.budget.store_ratio * (1.0 - r)
            ratio_tag = self.budget.store_ratio * (1.0 - r + (cfg.tags_frac if cfg.has("m4") and cfg.m4_visible else 0.0))
            for ci, ch in enumerate(chunks):
                cft = sum(ft[i] for i in ch)
                first, last = units[ch[0]], units[ch[-1]]
                dates = first.date if first.date == last.date else f"{first.date} .. {last.date}"
                head = f"[memory note {first.uid} .. {last.uid}]" + (f" ({dates})" if dates.strip(" .") else "")
                gen_cap = int(math.floor(ratio_gen * cft))
                htok = self._ntok(head + "\n")
                if htok > gen_cap:
                    head = self._trim_to(head, max(0, gen_cap - 1)); htok = self._ntok(head + "\n")
                mx_new = max(1, min(max(self.budget.min_new_tokens, gen_cap), gen_cap - htok))
                d = self._summarize("\n\n".join(rin[i] for i in ch), mx_new)
                o["n_consolidation_calls"] += 1; o["consolidation_prompt_tokens"] += int(d.get("prompt_tokens", 0))
                o["consolidation_gen_tokens"] += int(d.get("gen_tokens", 0)); o["consolidation_gen_tokens_cap"] += mx_new
                o["consolidation_s"] += float(d.get("latency_s", 0.0)); o["n_summary_cached"] += int(bool(d.get("cached")))
                summ = d["summary"].strip()
                text = head + "\n" + summ
                if self._ntok(text) > gen_cap:
                    summ = self._trim_to(summ, max(0, gen_cap - htok))
                    text = (head + "\n" + summ) if summ else head
                    while self._ntok(text) > gen_cap and summ:
                        summ = summ[:-1].rstrip(); text = (head + "\n" + summ) if summ else head
                    if self._ntok(text) > gen_cap:
                        text = self._trim_to(text, gen_cap)
                    o["n_notes_trimmed"] += 1
                o["header_tokens"] += htok
                body = [l for l in text.split("\n")[1:] if is_item(l)]
                lines: List[Dict[str, Any]] = []
                for l in body:
                    ptr, fb = self._resolve_line(l, ch, units, toks_cache)
                    o["n_pointer_fallback"] += int(fb)
                    lines.append(dict(text=l, units=ptr, tag=None, tag_visible=None))
                o["n_lines"] += len(lines)
                # --- M4: marcas de origem
                if cfg.has("m4") and lines:
                    for ln in lines:
                        src_u = ln["units"] or ch
                        vis = set().union(*[content_tokens(vis_src[i]) for i in src_u]) if src_u else set()
                        txt = set().union(*[content_tokens(units[i].text) for i in src_u]) if src_u else set()
                        ln["tag"] = tag_line(ln["text"], vis, txt, cfg.ground_min)
                    if cfg.m4_shuffle:        # placebo: marcas permutadas de forma determinística entre as linhas
                        tg = [ln["tag"] for ln in lines]; rot = (ci % max(1, len(tg) - 1)) + 1 if len(tg) > 1 else 0
                        tg = tg[rot:] + tg[:rot]
                        for ln, t in zip(lines, tg):
                            ln["tag"] = t
                    for ln in lines:
                        ln["tag_visible"] = ln["tag"] if cfg.m4_visible else None
                    if cfg.m4_visible:
                        untagged = self._ntok("\n".join([text.split("\n")[0]] + [l["text"] for l in lines]))
                        tag_cap = min(int(math.floor(ratio_tag * cft)), untagged + int(math.floor(cfg.tags_frac * self.budget.store_ratio * cft)))
                        text, vis_tags, nrem = fit_tags([l["text"] for l in lines], [l["tag"] for l in lines], text.split("\n")[0], tag_cap, self._ntok)
                        o["tags_dropped"] += nrem
                        for ln, t in zip(lines, vis_tags):
                            ln["tag_visible"] = t
                        o["tags_tokens"] += max(0, self._ntok(text) - self._ntok("\n".join([text.split("\n")[0]] + [l["text"] for l in lines])))
                    for ln in lines:
                        if ln["tag"]:
                            o["tag_counts"][ln["tag"]] = o["tag_counts"].get(ln["tag"], 0) + 1
                ntok = self._ntok(text)
                ptrs = sorted({i for ln in lines for i in ln["units"]})
                notes.append(dict(text=text, tokens=ntok, units=[units[i].uid for i in ch], idx=list(ch), first=ci,
                                  lines=lines, pointers=ptrs))
        self.summaries = notes
        for sm in notes:
            sm["provenance"] = dict(sessions=sorted({units[i].session_id for i in sm["idx"]}))
        self.note_stems = set()
        for sm in notes:
            self.note_stems |= set(stems(sm["text"]))

        fp = Footprint()
        for sm in notes:
            fp.items += 1; fp.bytes += len(sm["text"].encode()); fp.tokens += sm["tokens"]
        notes_tokens = fp.tokens
        # --- M2: registro de cobertura
        if cfg.has("m2"):
            L = max(0, min(int(math.floor(cfg.ledger_frac * S)), G_h3 - o["consolidation_gen_tokens_cap"] - o["tags_tokens"]))
            raw = [rin[i] + "\n" + vis_src[i] for i in range(len(units))]
            sess = list(dict.fromkeys(f"{u.session_id}" + (f"({u.date})" if u.date else "") for u in units))
            agent = any(_ACT.search(t) for t in rin)
            head = (f"steps {units[0].uid} .. {units[-1].uid}" if agent else "sessions " + ", ".join(sess)) if units else "empty"
            if cfg.m2_mode == "static_v5":
                txt = static_v5_text(" ".join(rin), units[0].uid, units[-1].uid, sess, agent)
                txt = self._trim_to(txt, L)
                self.ledger = dict(text=txt, kept=[], complete=False, n_lost=0, tokens=self._ntok(txt) if txt else 0, note_stems=[])
            else:
                self.ledger = build_ledger(raw, [sm["text"] for sm in notes], head, L, self._ntok)
            fp.tokens += self.ledger["tokens"]; fp.bytes += len(self.ledger["text"].encode())
            if cfg.m2_mode == "placebo":
                self.placebo_ledger = IndexedMemory._PREV_LEDGER
                o["placebo_src"] = "previous_task" if self.placebo_ledger is not None else "own_ledger_fallback"
            IndexedMemory._PREV_LEDGER = self.ledger
            o["ledger_tokens"] = self.ledger["tokens"]; o["ledger_complete"] = bool(self.ledger["complete"]); o["ledger_lost_terms"] = self.ledger["n_lost"]
        # --- M3: arquivo de originais retidos
        if cfg.has("m3"):
            self._build_archive(units, chunks, notes, rin, vis_src, S, fp)
        # --- índices derivados (metadado de consulta; fora de S)
        if self.retrieval and self.te is not None and notes:
            self.E = np.asarray(self.te.encode([s["text"] for s in notes]), np.float32)
            fp.bytes += int(self.E.nbytes)
            if cfg.has("m1"):
                ids = []
                for sm in notes:
                    s_ = set()
                    for i in sm["idx"]:
                        s_.add(units[i].uid.lower()); s_ |= {x.lower() for x in units[i].image_ids}
                    ids.append(s_)
                hc = HybridConfig(passages=cfg.m1_passages, bm25=cfg.m1_bm25, rerank=cfg.m1_rerank, gate=cfg.m1_gate, id_boost=1.0 if cfg.m1_idboost else 0.0)
                self.hyb = HybridIndex([s["text"] for s in notes], ids, self.E, self.te, hc)
                fp.bytes += self.hyb.nbytes
        # --- contabilidade e asserts de orçamento
        extra_gen = o["tags_tokens"] + o["ledger_tokens"]
        o["stored_tokens"] = fp.tokens
        cap_total = S + (o["archive_tokens"] if not o["archive_counted"] else 0)    # arquivo ilimitado: fora de S (declarado)
        o["budget_ok"] = bool(fp.tokens <= cap_total and o["n_consolidation_calls"] <= N_h3
                              and o["consolidation_gen_tokens_cap"] + extra_gen <= G_h3)
        o["notes_tokens"] = notes_tokens
        assert o["budget_ok"], (fp.tokens, cap_total, o["n_consolidation_calls"], N_h3, o["consolidation_gen_tokens_cap"], extra_gen, G_h3)
        self.fp = fp
        self.caption_stats = dict(self.cap.caption_stats)

    # ------------------------------------------------------------------ M3: arquivo
    def _build_archive(self, units, chunks, notes, rin, vis_src, S, fp):
        cfg, o = self.cfg, self.offline
        n = len(units)
        docs = [content_tokens(rin[i] + "\n" + vis_src[i]) for i in range(n)]
        df: Dict[str, int] = {}
        for d in docs:
            for t in d:
                df[t] = df.get(t, 0) + 1
        idf = {t: math.log((n + 1) / (c + 0.5)) for t, c in df.items()}
        note_of = {}
        for ci, ch in enumerate(chunks):
            for i in ch:
                note_of[i] = ci
        cand = []
        for i in range(n):
            nt = content_tokens(notes[note_of[i]]["text"])
            tot = sum(idf[t] for t in docs[i])
            gap = (sum(idf[t] for t in docs[i] if t not in nt) / tot) if tot > 0 else 0.0
            u = units[i]
            c_txt = self._ntok(_unit_header(u)) if cfg.m3_text else 0
            c_img = sum(self.vlm.image_tokens(p) + 12 for p in u.image_paths) if cfg.m3_images else 0
            cost = c_txt + c_img
            if cost <= 0 or gap <= 0:
                continue
            cand.append((gap / cost, -i, i, gap, c_txt, c_img))
        cand.sort(reverse=True)
        budget = int(math.floor(cfg.archive_frac * S)) if not cfg.m3_unlimited else 10 ** 12
        used = 0
        for _, _, i, gap, c_txt, c_img in cand:
            if used + c_txt + c_img > budget:
                continue
            used += c_txt + c_img
            u = units[i]
            self.archive[i] = dict(uid=u.uid, date=u.date, text=(_unit_header(u) if cfg.m3_text else f"[{u.uid}] ({u.date})"),
                                   images=list(zip(u.image_ids, u.image_paths)) if cfg.m3_images else [],
                                   c_txt=c_txt, c_img=c_img, gap=gap)
        o["archive_tokens"] = used; o["archive_units"] = len(self.archive)
        o["archive_images"] = sum(len(a["images"]) for a in self.archive.values())
        o["archive_counted"] = not cfg.m3_unlimited
        if not cfg.m3_unlimited:
            fp.tokens += used
        import os
        fp.images += o["archive_images"]
        fp.bytes += sum(len(a["text"].encode()) + sum(os.path.getsize(p) for _, p in a["images"] if os.path.exists(p)) for a in self.archive.values())
        self._arch_idx = sorted(self.archive)
        if self.retrieval and self.te is not None and self._arch_idx:
            self._arch_E = np.asarray(self.te.encode([self.archive[i]["text"] + "\n" + " ".join(self.cap.captions.get(p, "") for _, p in self.archive[i]["images"])
                                                      for i in self._arch_idx]), np.float32)
            fp.bytes += int(self._arch_E.nbytes)
        self._arch_tok = {i: _lex_tokens(self.archive[i]["text"] + " " + " ".join(self.cap.captions.get(p, "") for _, p in self.archive[i]["images"]))
                          for i in self._arch_idx}

    # ------------------------------------------------------------------ read
    def _select_notes(self, query: str, qvec, k: int) -> Tuple[List[int], Dict[str, Any]]:
        m = len(self.summaries)
        if not self.retrieval:
            return list(range(m)), {}
        if self.cfg.has("m1") and self.hyb is not None:
            r = self.hyb.rank(query, qvec, k)
            return r["order"], r["trace"]
        s = self.E @ qvec
        return [int(i) for i in np.argsort(-s)[:k]], dict(stage="dense")

    def _evidence(self, query: str, sel: List[int]) -> Tuple[str, Dict[str, Any]]:
        cfg, lines, tr = self.cfg, [], {}
        if cfg.has("m2") and query:
            if cfg.m2_mode == "static_v5":
                lines.append(self.ledger["text"])
            elif cfg.m2_mode == "placebo":
                # placebo (desenho §6 T4): registro de OUTRA tarefa (a anterior no mesmo processo, ordem fixa), mesmo formato/tamanho
                pr = probe(query, self.note_stems, self.placebo_ledger or self.ledger)
                tr["probe"] = {k: pr[k] for k in ("present", "lost", "none", "unknown")}
                lines += pr["lines"]
            else:
                pr = probe(query, self.note_stems, self.ledger)
                tr["probe"] = {k: pr[k] for k in ("present", "lost", "none", "unknown")}
                lines += pr["lines"]
        if cfg.has("m4") and query:
            items = [dict(text=ln["text"], tag_visible=ln["tag_visible"]) for i in sel for ln in self.summaries[i]["lines"]]
            s = source_check(query, items)
            if s:
                lines.append(s)
            tr["source_check"] = bool(s)
        txt = "\n".join(lines)
        if txt and self._ntok(txt) > cfg.evidence_tokens:
            txt = self._trim_to(txt, cfg.evidence_tokens)
        return txt, tr

    def b_q(self, query: str) -> int:
        """B_q(q): tokens do contexto que a H3 v2 monta para a mesma pergunta (só texto da pergunta + notas da H3 em cache)."""
        return int(self.ref.context_parts(query)[1]["est_context_tokens"])

    def context_parts(self, query: str):
        cfg = self.cfg
        k = min(self.top_k, 2) if cfg.has("m3") else self.top_k
        qvec = None
        if self.retrieval:
            qvec = np.asarray(self.te.encode([query])[0], np.float32)
        order, trace = self._select_notes(query, qvec, k)
        if self.retrieval:
            sel = list(order) if cfg.m1_order == "relevance" and cfg.has("m1") else sorted(order, key=lambda i: self.summaries[i]["first"])
            if cfg.m1_order == "relevance" and cfg.has("m1"):
                sel = list(reversed(order))          # melhor por último
        else:
            sel = list(range(len(self.summaries)))
        texts = {i: self.summaries[i]["text"] for i in sel}
        ntoks = {i: self.summaries[i]["tokens"] for i in sel}
        ev, etr = self._evidence(query, sel if self.retrieval else sel)
        etok = self._ntok(ev + "\n") if ev else 0
        dropped, trimmed = 0, 0
        if self.retrieval:
            Bq = self.b_q(query)
            excess = sum(ntoks.values()) + etok - Bq
            for i in reversed(order):                  # corta a cauda da nota de menor posição primeiro (regra fixa)
                if excess <= 0:
                    break
                cut = min(excess, ntoks[i]); new = ntoks[i] - cut
                texts[i] = self._trim_to(texts[i], new) if new > 0 else ""
                ntoks[i] = self._ntok(texts[i]) if texts[i] else 0
                excess = sum(ntoks.values()) + etok - Bq; trimmed += 1
            sel = [i for i in sel if texts[i]]
        else:
            Bq = None
            total = sum(ntoks.values()) + etok
            while total > self.token_budget and sel:
                total -= ntoks[sel[0]]; dropped += 1; sel = sel[1:]
        note_txt = "\n\n".join(texts[i] for i in sel)
        text = note_txt + ("\n\n" + ev if ev else "")
        total = sum(ntoks[i] for i in sel) + etok
        parts_img: List[Dict[str, Any]] = []
        reread: List[str] = []
        n_img = 0
        if cfg.has("m3") and self.retrieval and self._arch_idx:
            resid = Bq - total
            cand = sorted({j for i in sel for j in self.summaries[i]["pointers"] if j in self.archive})
            if cand and resid > 0:
                pos = {j: p for p, j in enumerate(self._arch_idx)}
                dn = np.array([float(self._arch_E[pos[j]] @ qvec) for j in cand])
                pool_tok = [self._arch_tok[j] for j in cand]
                bm = _BM25(pool_tok, 1.2, 0.75); lx = bm.scores(_lex_tokens(query))
                from .hybrid import _ranks
                f = 1.0 / (61 + _ranks(dn)) + 1.0 / (61 + _ranks(lx, lx <= 0))
                ranked = [cand[x] for x in sorted(range(len(cand)), key=lambda x: (-f[x], cand[x]))]
                chosen = []
                for j in ranked:
                    a = self.archive[j]
                    lab = f"[original {a['uid']}]\n{a['text']}\n" if self.cfg.m3_text else f"[original {a['uid']}]\n"
                    cost = self._ntok(lab) + sum(self.vlm.image_tokens(p) + 12 for _, p in a["images"])
                    if cost <= resid:
                        chosen.append(j); resid -= cost
                for j in sorted(chosen):
                    a = self.archive[j]
                    text += ("\n\nRe-read originals pointed by the notes:\n" if not reread else "\n") + (f"[original {a['uid']}]\n{a['text']}\n" if self.cfg.m3_text else f"[original {a['uid']}]\n")
                    total += self._ntok(f"[original {a['uid']}]\n{a['text']}\n" if self.cfg.m3_text else f"[original {a['uid']}]\n")
                    reread.append(a["uid"])
                    for iid, p in a["images"]:
                        parts_img += [{"type": "text", "text": f"\n[original image {iid}]"}, {"type": "image", "path": p}]
                        total += self.vlm.image_tokens(p) + 12; n_img += 1
        parts = [{"type": "text", "text": text + "\n"}] + parts_img
        info = dict(est_context_tokens=total, images_in_context=n_img, dropped_images=0, dropped_units=dropped, units_in_context=len(sel),
                    retrieved=sel, nt=dict(B_q=Bq, ctx_le_Bq=(None if Bq is None else bool(total <= Bq)), evidence=ev, trace=trace,
                                           trimmed_for_Bq=trimmed, reread=reread, n_reread_images=n_img, **etr))
        return parts, info

    def offline_report(self) -> Dict[str, Any]:
        d = super().offline_report(); d["nt_cfg"] = asdict(self.cfg)
        d["n_notes"] = len(self.summaries); d["stored_tokens"] = self.fp.tokens
        return d
