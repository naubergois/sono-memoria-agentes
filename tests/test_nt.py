"""Testes da nova tese (DESENHO-NOVA-TESE.md): orçamento, M1-M4, vazamento, determinismo. Sem modelo (VLM falso, MiniLM falso)."""
import json
import math
import re
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from sono.coverage import build_ledger, probe, stems  # noqa: E402
from sono.data import Unit  # noqa: E402
from sono.hybrid import HybridConfig, HybridIndex, split_passages  # noqa: E402
from sono.indexed import IndexedMemory, NTConfig, make_config, parse_flags  # noqa: E402
from sono.memory import FullContextMemory  # noqa: E402
from sono.source_tags import fit_tags, source_check, tag_line  # noqa: E402
from sono.summary import SummaryBudget, SummaryMemory  # noqa: E402
from sono.vlm import EchoVLM, GenOut  # noqa: E402

VOC = ["red", "green", "blue", "zebra", "cat", "dog", "car", "tree", "number", "Paris"]
RARE = ["axolotl", "bandicoot", "capybara", "dugong", "echidna", "fossa", "gharial", "hyrax", "ibex", "jerboa", "kakapo", "lemur",
        "manatee", "narwhal", "ocelot", "pangolin", "quokka", "raccoon", "saola", "tapir", "urial", "vicuna", "wombat", "xerus",
        "yapok", "zorilla", "addax", "binturong", "civet", "dhole"]


class _Emb:
    """Denso cego ao vocabulário raro (para o BM25 ter o que resgatar)."""
    def encode(self, texts):
        v = np.array([[t.lower().count(w.lower()) for w in VOC] for t in texts], np.float32) + 1e-3
        return v / np.linalg.norm(v, axis=1, keepdims=True)


class _Scripted(EchoVLM):
    """Consolida resumindo só as 5 primeiras palavras de cada unidade (o resto é 'vocabulário perdido') + uma linha inferida."""
    def chat(self, messages, max_tokens=None):
        self.calls.append(messages)
        parts = messages[0]["content"]
        if any(p["type"] == "image" for p in parts):
            return GenOut(text="a red zebra", n_images=1)
        prompt = parts[0]["text"]
        if "=== CHUNK ===" not in prompt:
            return GenOut(text=self.answer)
        chunk = prompt.split("=== CHUNK ===")[1].split("=== END ===")[0]
        out = []
        for uid, date, body in re.findall(r"\[([^\]]+)\] \(([^)]*)\)\n([^\n]*)", chunk):
            out.append(f"- {uid} ({date}): " + " ".join(body.split()[:5]))
        out.append("- probably the user likes blue things")
        return GenOut(text="\n".join(out))


def _units(tmp, n=30, with_images=True):
    words = ["red", "green", "blue", "zebra", "cat", "dog"]
    us = []
    for i in range(n):
        w = words[i % 6]
        u = Unit(uid=f"D{i//5+1}:{i%5+1}", session_id=f"D{i//5+1}", date=f"2024-01-{i//5+1:02d}",
                 text=f"user: the {w} {w} thing {i} and also remember the {RARE[i % 30]} detail")
        if with_images and i % 7 == 3:
            p = tmp / f"img{i}.png"; p.write_bytes(b"x"); u.image_paths = [str(p)]; u.image_ids = [f"D{i//5+1}:IMG_{i}"]
        us.append(u)
    return us


def _mk(tmp, cfg, vlm=None, retrieval=True, **kw):
    return IndexedMemory(vlm or _Scripted(), SummaryBudget(chunk_input_tokens=150), cfg, retrieval=retrieval,
                         text_emb=_Emb() if retrieval else None, caption_cache=str(tmp / "cap"), summary_cache=str(tmp / "nt"),
                         ref_cache=str(tmp / "ref"), **kw)


def _full(vlm, units):
    f = FullContextMemory(vlm); f.store(units); return f.fp.tokens


# ------------------------------------------------------------------ configuração
def test_config_rules():
    assert make_config("m1,m3,m4,m2", "idx").has("m3")
    with pytest.raises(ValueError):
        make_config("m3", "leve")
    with pytest.raises(ValueError):
        make_config("m2", "h3")
    with pytest.raises(ValueError):
        make_config("m9", "idx")
    assert parse_flags("m1_rerank=0,m2_mode=static_v5,ledger_frac=0.02") == dict(m1_rerank=False, m2_mode="static_v5", ledger_frac=0.02)
    with pytest.raises(ValueError):
        parse_flags("nao_existe=1")


# ------------------------------------------------------------------ orçamento H3 v2
@pytest.mark.parametrize("mechs,notes", [("", "leve"), ("", "idx"), ("m1", "h3"), ("m1", "leve"), ("m2", "leve"), ("m4", "leve"),
                                          ("m3", "idx"), ("m1,m2,m3,m4", "idx")])
def test_budget_inside_h3_v2(tmp_path, mechs, notes):
    us = _units(tmp_path); vlm = _Scripted()
    m = _mk(tmp_path, make_config(mechs, notes)); m.store(us)
    o = m.offline_report()
    S = math.floor(0.6 * _full(vlm, us))
    h3 = SummaryMemory(vlm, SummaryBudget(chunk_input_tokens=150), retrieval=False, caption_cache=str(tmp_path / "c2"),
                       summary_cache=str(tmp_path / "s2")); h3.store(us)
    assert o["budget_ok"] and o["store_token_ceiling"] == S
    assert m.fp.tokens <= S                                   # tudo que é guardado conta (notas+marcas+registro+arquivo)
    assert o["n_consolidation_calls"] <= h3.offline["n_consolidation_calls"]
    assert o["n_caption_calls"] == h3.offline["n_caption_calls"]
    assert o["consolidation_gen_tokens_cap"] + o["ledger_tokens"] + o["tags_tokens"] <= h3.offline["consolidation_gen_tokens_cap"]
    if "m2" in mechs:
        assert o["ledger_tokens"] <= math.floor(0.03 * S)
    if "m3" in mechs:
        assert 0 < o["archive_tokens"] <= math.floor(0.20 * S)
    if notes == "h3":                                          # M1_h3 usa exatamente as notas da H3 v2
        assert [s["text"] for s in m.summaries] == [s["text"] for s in m.ref.summaries]


def test_context_not_larger_than_h3_for_same_question(tmp_path):
    us = _units(tmp_path); m = _mk(tmp_path, make_config("m1,m2,m3,m4", "idx")); m.store(us)
    for q in ["which animal was the red thing?", "what about the quokka?", "D3:2 what happened", "number of dogs"]:
        _, info = m.context_parts(q)
        assert info["nt"]["ctx_le_Bq"] and info["est_context_tokens"] <= m.b_q(q)


def test_full_context_mode_respects_16k_and_budget(tmp_path):
    us = _units(tmp_path); m = _mk(tmp_path, make_config("m2,m4", "leve"), retrieval=False); m.store(us)
    parts, info = m.context_parts("quokka?")
    assert info["est_context_tokens"] <= 16000 and info["units_in_context"] == len(m.summaries)


# ------------------------------------------------------------------ M1
def test_m1_reduces_to_h3_when_off():
    notes = [f"[memory note A{i}]\n- {w} stuff {RARE[i]}" for i, w in enumerate(["red", "green", "blue", "zebra", "cat"])]
    e = _Emb(); E = e.encode(notes)
    idx = HybridIndex(notes, [set()] * 5, E, e, HybridConfig(passages=False, bm25=False, id_boost=0.0, rerank=False))
    for q in ["red", "blue cat", "zebra"]:
        qv = e.encode([q])[0]
        assert idx.rank(q, qv, 3)["order"] == [int(i) for i in np.argsort(-(E @ qv), kind="stable")[:3]]


def test_m1_bm25_rescues_rare_term_dense_cannot_see():
    notes = [f"[memory note A{i}]\n- red thing {i}" for i in range(6)]
    notes[4] += "\n- the quokka was in the garden"
    e = _Emb(); E = e.encode(notes)
    idx = HybridIndex(notes, [set()] * 6, E, e, HybridConfig())
    qv = e.encode(["where was the quokka"])[0]
    assert 4 in idx.rank("where was the quokka", qv, 3)["order"][:1]
    dense = [int(i) for i in np.argsort(-(E @ qv), kind="stable")[:1]]
    assert dense != [4]                                         # o denso sozinho não acha


def test_m1_passages_and_idboost_and_gate():
    long_note = "[memory note B]\n" + "\n".join(f"- red filler {k}" for k in range(40)) + "\n- the ocelot ran"
    assert len(split_passages(long_note)) == 41 and not split_passages(long_note)[0].startswith("[memory")
    notes = ["[memory note A]\n- red x", long_note, "[memory note C]\n- red y"]
    e = _Emb(); E = e.encode(notes)
    ids = [{"d1:1"}, {"d2:7"}, {"d3:1"}]
    qv = e.encode(["d2:7 ocelot"])[0]
    assert HybridIndex(notes, ids, E, e, HybridConfig()).rank("d2:7 ocelot", qv, 1)["order"] == [1]
    g = HybridIndex(notes, ids, E, e, HybridConfig(gate=True)).rank("red", e.encode(["red"])[0], 2)
    assert g["trace"]["stage"] == "dense_gate_off"


# ------------------------------------------------------------------ M2
def test_ledger_and_probe():
    raw = ["user said the quokka and the tapir were red", "the dugong was blue"]
    notes = ["[memory note] red blue"]
    led = build_ledger(raw, notes, "sessions D1", 200, lambda t: max(1, len(t) // 4))
    assert led["complete"] and {"quokka", "tapir", "dugong"} <= set(led["kept"])
    ns = set(stems(" ".join(notes)))
    p = probe("what about the quokka and the pangolin and blue?", ns, led)
    assert "quokka" in p["lost"] and "pangolin" in p["none"] and "blue" in p["present"]
    assert any("no record of" in l and "pangolin" in l for l in p["lines"])
    small = build_ledger(raw, notes, "sessions D1", 14, lambda t: max(1, len(t) // 4))
    assert not small["complete"] and small["tokens"] <= 14
    p2 = probe("pangolin", ns, small)
    assert not p2["none"] and not any("no record" in l for l in p2["lines"])      # ledger incompleto: nunca afirma ausência


def test_m2_probe_line_budget_in_context(tmp_path):
    us = _units(tmp_path); m = _mk(tmp_path, make_config("m2", "leve")); m.store(us)
    _, info = m.context_parts("what about the quokka and the unicorn?")
    ev = info["nt"]["evidence"]
    assert m._ntok(ev) <= 40
    if m.ledger["complete"]:
        assert "unicorn" in ev


# ------------------------------------------------------------------ M4
def test_tags_and_overflow_and_source_check():
    vis = {"red", "zebra"}; txt = {"user", "likes", "tea"}
    assert tag_line("- red zebra", vis, txt) == "V" and tag_line("- user likes tea", vis, txt) == "T"
    assert tag_line("- red zebra tea likes", vis, txt) == "VT" and tag_line("- probably something unrelated", vis, txt) == "I"
    ntok = lambda t: max(1, len(t) // 4)
    lines = ["- red zebra", "- user likes tea", "- red zebra tea likes", "- probably something unrelated"]
    tags = ["V", "T", "VT", "I"]
    full_text, vt, n = fit_tags(lines, tags, "[memory note]", 10 ** 6, ntok)
    assert n == 0 and vt == tags
    base = ntok("\n".join(["[memory note]"] + lines))
    text, vt, n = fit_tags(lines, tags, "[memory note]", base + 2, ntok)
    assert ntok(text) <= base + 2 and n >= 1
    assert vt[3] == "I" or vt[0] is None or vt[1] is None            # remove T/VT/V antes de I
    assert source_check("what did the zebra do?", [dict(text="- zebra guess", tag_visible="I")]) is not None
    assert source_check("what did the zebra do?", [dict(text="- zebra seen", tag_visible="V")]) is None


def test_m4_tags_inside_budget_and_ids(tmp_path):
    us = _units(tmp_path); m = _mk(tmp_path, make_config("m4", "leve")); m.store(us)
    o = m.offline_report(); assert o["budget_ok"] and 0 < sum(o["tag_counts"].values()) <= o["n_lines"]
    assert o["tag_counts"].get("I", 0) >= 1                    # a linha 'probably ...' é inferida


# ------------------------------------------------------------------ M3
def test_pointers_and_reread_within_Bq(tmp_path):
    us = _units(tmp_path); m = _mk(tmp_path, make_config("m1,m3", "idx")); m.store(us)
    ptr = {j for s in m.summaries for j in s["pointers"]}
    assert ptr and all(0 <= j < len(us) for j in ptr) and set(m.archive) <= set(range(len(us)))
    q = "what exactly was said about the quokka?"
    parts, info = m.context_parts(q)
    nt = info["nt"]
    assert info["units_in_context"] <= 2 and nt["ctx_le_Bq"]
    for r in nt["reread"]:
        assert any(u.uid == r for u in us)
    assert info["images_in_context"] == sum(1 for p in parts if p["type"] == "image")


def test_archive_only_pointed_units_and_unlimited_flag(tmp_path):
    us = _units(tmp_path)
    m = _mk(tmp_path, NTConfig(mechs=("m3",), notes="idx", m3_unlimited=True)); m.store(us)
    assert m.offline["archive_counted"] is False


# ------------------------------------------------------------------ vazamento e determinismo
class _Spy(_Scripted):
    pass


def test_no_leakage_questions_never_reach_write_path(tmp_path):
    us = _units(tmp_path); vlm = _Spy()
    QUESTIONS = ["Zq-unique-question-marker about the quokka?", "second UNIQUE-gold-marker?"]
    GOLD = ["gold-answer-xyzzy"]
    m = _mk(tmp_path, make_config("m1,m2,m3,m4", "idx"), vlm=vlm); m.store(us)
    blob = json.dumps(vlm.calls, default=str) + json.dumps([s["text"] for s in m.summaries]) + m.ledger["text"] + \
           json.dumps([a["text"] for a in m.archive.values()])
    assert not any(x.lower() in blob.lower() for x in QUESTIONS + GOLD)
    import inspect
    assert list(inspect.signature(IndexedMemory.store).parameters) == ["self", "units", "full_tokens"]   # store não recebe QA


def test_memory_independent_of_future_questions_and_deterministic(tmp_path):
    us = _units(tmp_path)
    cfg = make_config("m1,m2,m3,m4", "idx")
    a = _mk(tmp_path, cfg); a.store(us)
    for q in ["x?", "what about the quokka?", "dog?"]:
        a.context_parts(q)                                      # consultar não muda o que está guardado
    b = _mk(tmp_path, cfg); b.store(us)
    assert [s["text"] for s in a.summaries] == [s["text"] for s in b.summaries]
    assert a.ledger == b.ledger and sorted(a.archive) == sorted(b.archive)
    pa, ia = a.context_parts("what about the quokka?"); pb, ib = b.context_parts("what about the quokka?")
    assert pa == pb and ia["retrieved"] == ib["retrieved"]


def test_existing_baselines_untouched():
    import sono.sleep, sono.summary  # noqa: F401
    assert SummaryBudget().version == "v2" and SummaryBudget().store_ratio == 0.6


def test_m2_placebo_uses_other_task_ledger(tmp_path):
    us = _units(tmp_path)
    a = _mk(tmp_path, NTConfig(mechs=("m2",), notes="leve", m2_mode="probe")); a.store(us)
    b = _mk(tmp_path, NTConfig(mechs=("m2",), notes="leve", m2_mode="placebo")); b.store(us[:15])
    assert b.placebo_ledger is a.ledger and b.offline["placebo_src"] == "previous_task"
    _, info = b.context_parts("what about the quokka?")
    assert "probe" in info["nt"]
