import math
import re
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tests"))

from sono.data import Unit  # noqa: E402
from sono.memory import FullContextMemory  # noqa: E402
from sono.sleep import SleepConfig, SleepMemory  # noqa: E402
from sono.summary import SummaryBudget, SummaryMemory  # noqa: E402
from sono.vlm import EchoVLM  # noqa: E402

VOC = ["red", "green", "blue", "zebra", "cat", "dog", "car", "tree", "number", "Paris"]


class _Emb:
    def encode(self, texts):
        v = np.array([[t.lower().count(w.lower()) for w in VOC] for t in texts], np.float32) + 1e-3
        return v / np.linalg.norm(v, axis=1, keepdims=True)


class _Verbose(EchoVLM):  # ignores the generation cap
    def chat(self, messages, max_tokens=None):
        g = super().chat(messages, max_tokens)
        g.text = "\n".join(f"- detail {k} about the episode" for k in range(200))
        return g


def _units():
    words = ["red", "green", "blue", "zebra", "cat", "dog"]
    us = []
    for i in range(30):
        w = words[i % 6]
        txt = f"user: the {w} {w} thing number {i} " * 3 + (" it appears possibly Paris 42" if i in (7, 19) else "")
        us.append(Unit(uid=f"D{i//5+1}:{i%5+1}", session_id=f"D{i//5+1}", date=f"2024-01-{i//5+1:02d}", text=txt))
    return us


def _mem(tmp, vlm, **kw):
    return SleepMemory(vlm, budget=SummaryBudget(chunk_input_tokens=150), text_emb=_Emb(),
                       caption_cache=str(tmp / "cap"), summary_cache=str(tmp / "sl"), **kw)


def test_sleep_budget_compliance_including_headers(tmp_path):
    us = _units(); vlm = _Verbose()
    m = _mem(tmp_path, vlm); m.store(us)
    full = FullContextMemory(vlm); full.store(us)
    h3 = SummaryMemory(vlm, budget=SummaryBudget(chunk_input_tokens=150), retrieval=False,
                       caption_cache=str(tmp_path / "c2"), summary_cache=str(tmp_path / "s2")); h3.store(us)
    o, o3 = m.offline_report(), h3.offline_report()
    assert m.fp.tokens <= math.floor(0.6 * full.fp.tokens)                       # stored incl. headers
    assert o["n_consolidation_calls"] <= o3["n_consolidation_calls"]               # calls <= H3
    assert o["consolidation_gen_tokens_cap"] <= o3["consolidation_gen_tokens_cap"]  # gen tokens <= H3
    assert o["n_caption_calls"] == o3["n_caption_calls"]
    assert o["budget_ok"] and o["n_replay_calls"] >= 1 and o["n_prototype_calls"] >= 1


def test_sleep_provenance_preserved(tmp_path):
    us = _units(); m = _mem(tmp_path, _Verbose()); m.store(us)
    covered = set()
    for s in m.summaries:
        p = s["provenance"]
        assert p["units"] and set(p["sessions"]) <= {u.session_id for u in us}
        covered |= set(p["units"])
        assert s["text"].startswith(f"[{s['kind']} ")
    assert covered == {u.uid for u in us}            # every episode traceable to at least one note
    # high-priority (surprising/uncertain) units are replayed
    rep = {uid for s in m.summaries if s["kind"] == "replay" for uid in s["units"]}
    assert {"D2:3", "D4:5"} & rep


def test_sleep_deterministic_and_ablation_flags(tmp_path):
    us = _units()
    a = _mem(tmp_path / "a", _Verbose()); a.store(us)
    b = _mem(tmp_path / "b", _Verbose()); b.store(us)
    assert [s["text"] for s in a.summaries] == [s["text"] for s in b.summaries]
    assert a.select("zebra") == b.select("zebra")
    u1 = _mem(tmp_path / "u1", _Verbose(), cfg=SleepConfig(prioritize=False, seed=3)); u1.store(us)
    u2 = _mem(tmp_path / "u2", _Verbose(), cfg=SleepConfig(prioritize=False, seed=3)); u2.store(us)
    assert [s["units"] for s in u1.summaries] == [s["units"] for s in u2.summaries]
    assert u1.offline_report()["budget_ok"]
    ng = _mem(tmp_path / "ng", _Verbose(), cfg=SleepConfig(graph=False), top_k=3); ng.store(us)
    assert len(ng.select("zebra")) == 3


def test_sleep_full_context_drops_low_priority_first(tmp_path):
    us = _units(); m = _mem(tmp_path, _Verbose(), retrieval=False, token_budget=60); m.store(us)
    parts, info = m.context_parts("q")
    assert info["est_context_tokens"] <= 60 and info["dropped_units"] > 0
    kept = info["retrieved"]
    dropped = [i for i in range(len(m.summaries)) if i not in kept]
    assert min(m.summaries[i]["priority"] for i in kept) >= max(m.summaries[i]["priority"] for i in dropped) - 1e-9 \
        or len(kept) == 0


# ---------------------------------------------------------------- H2 v2
def _units_img():
    us = _units()
    for k, u in enumerate(us):
        u.image_ids = [f"{u.session_id}:IMG_{k:03d}"]
        u.image_paths = []          # ids only (no caption calls needed for the test)
        u.text += f" action=MOVE_LEFT" if k % 7 == 0 else ""
    return us


def _v2(tmp, vlm, **kw):
    return _mem(tmp, vlm, cfg=SleepConfig(version="h2v2", **kw))


def test_v2_budget_compliance(tmp_path):
    us = _units_img(); vlm = _Verbose()
    for sep in ("session", "label"):
        m = _v2(tmp_path / sep, vlm, separation=sep); m.store(us)
        full = FullContextMemory(vlm); full.store(us)
        h3 = SummaryMemory(vlm, budget=SummaryBudget(chunk_input_tokens=150), retrieval=False,
                           caption_cache=str(tmp_path / "c2"), summary_cache=str(tmp_path / "s2")); h3.store(us)
        o, o3 = m.offline_report(), h3.offline_report()
        assert m.fp.tokens <= math.floor(0.6 * sum(m._full_tokens(u) for u in us))
        assert o["n_consolidation_calls"] <= o3["n_consolidation_calls"]
        assert o["consolidation_gen_tokens_cap"] <= o3["consolidation_gen_tokens_cap"]
        assert o["budget_ok"] and o["key_tokens"] > 0


def test_v2_within_session_prototypes(tmp_path):
    m = _v2(tmp_path, _Verbose(), separation="session"); m.store(_units_img())
    for s in m.summaries:
        if s["kind"] == "proto":
            assert len(s["provenance"]["sessions"]) == 1


def test_v2_key_lines_keep_image_ids_and_actions(tmp_path):
    us = _units_img()
    m = _v2(tmp_path, _Verbose()); m.store(us)
    alltext = "\n".join(s["text"] for s in m.summaries)
    kept = sum(1 for u in us if u.image_ids[0] in alltext)
    assert kept >= 0.9 * len(us)
    assert "MOVE_LEFT" in alltext
    for s in m.summaries:           # key lines sit right after the header, before generated text
        lines = s["text"].split("\n")
        if len(lines) > 1:
            assert lines[1].startswith("- [") or lines[1].startswith("# session")


def test_v2_label_mode_groups_by_session(tmp_path):
    m = _v2(tmp_path, _Verbose(), separation="label"); m.store(_units_img())
    for s in m.summaries:
        if len(s["provenance"]["sessions"]) > 1:
            assert "# session" in s["text"]


def test_v2_same_session_neighbour(tmp_path):
    m = _v2(tmp_path, _Verbose()); m.store(_units_img())
    for q in ["red thing", "zebra Paris", "dog number 12"]:
        idx = m.select(q)
        assert len(idx) == 3


def test_v1_unchanged_by_v2_fields(tmp_path):
    us = _units(); vlm = _Verbose()
    a = _mem(tmp_path / "a", vlm); a.store(us)
    b = _mem(tmp_path / "b", vlm, cfg=SleepConfig(separation="label", key_frac=0.9, neighbor="similarity")); b.store(us)
    assert [s["text"] for s in a.summaries] == [s["text"] for s in b.summaries]


# ---------------------------------------------------------------- H2 v3
from sono.sleep import _BM25, _lex_tokens, _query_ids  # noqa: E402


def _v3(tmp, vlm, **kw):
    return _mem(tmp, vlm, cfg=SleepConfig(version="h2v3", **kw))


def test_v3_budget_compliance_and_smaller_key_share(tmp_path):
    us = _units_img(); vlm = _Verbose()
    m3 = _v3(tmp_path / "v3", vlm); m3.store(us)
    m2 = _v2(tmp_path / "v2", vlm); m2.store(us)
    h3 = SummaryMemory(vlm, budget=SummaryBudget(chunk_input_tokens=150), retrieval=False,
                       caption_cache=str(tmp_path / "c2"), summary_cache=str(tmp_path / "s2")); h3.store(us)
    o, o3 = m3.offline_report(), h3.offline_report()
    assert m3.fp.tokens <= math.floor(0.6 * sum(m3._full_tokens(u) for u in us))
    assert o["n_consolidation_calls"] <= o3["n_consolidation_calls"]
    assert o["consolidation_gen_tokens_cap"] <= o3["consolidation_gen_tokens_cap"]
    assert o["n_caption_calls"] == o3["n_caption_calls"]
    assert o["budget_ok"] and o["key_tokens"] > 0


def test_v3_key_lines_are_copied_snippets_with_ids(tmp_path):
    us = _units_img()
    m = _v3(tmp_path, _Verbose()); m.store(us)
    alltext = "\n".join(s["text"] for s in m.summaries)
    assert sum(1 for u in us if u.image_ids[0] in alltext) >= 0.9 * len(us)
    assert "MOVE_LEFT" in alltext
    src = " ".join(u.text for u in us)
    for s in m.summaries:
        for ln in s["text"].split("\n")[1:]:
            if ln.startswith("- [") and "]: " in ln:
                snip = ln.split("]: ", 1)[1].split(" / ")[0].strip("…").strip()
                snip = re.sub(r"^MOVE_LEFT\s*", "", snip)
                if snip:
                    assert " ".join(snip.split()[:3]) in " ".join(src.split())   # copied, not generated


def test_lex_tokens_and_query_ids():
    t = _lex_tokens("See D9:IMG_001 and t=113")
    assert "d9:img_001" in t and "img_001" in t and "t=113" in t and "113" in t
    assert _query_ids("What is the action at step 113?") >= {"t=113", "frame_t113"}
    assert "d9:img_001" in _query_ids("Which image, D9:IMG_001 or D9:IMG_002?")
    bm = _BM25([["a", "b"], ["c", "zebra"], []], 1.2, 0.75)
    assert bm.scores(["zebra"]).argmax() == 1


def test_v3_hybrid_retrieval_boosts_cited_id(tmp_path):
    us = _units_img()
    m = _v3(tmp_path, _Verbose()); m.store(us)
    target = us[23].image_ids[0]
    idx = m.select(f"What is shown in {target}?")
    assert len(idx) == 3
    assert any(us[23].uid in m.summaries[i]["units"] for i in idx)


def test_v2_unchanged_by_v3_fields(tmp_path):
    us = _units_img(); vlm = _Verbose()
    a = _v2(tmp_path / "a", vlm); a.store(us)
    b = _v2(tmp_path / "b", vlm, key_frac_v3=0.9, rrf_k=1, id_boost=5.0); b.store(us)
    assert [s["text"] for s in a.summaries] == [s["text"] for s in b.summaries]
    for q in ["red thing", "zebra Paris", f"{us[23].image_ids[0]}"]:
        assert a.select(q) == b.select(q)


# ---------------------------------------------------------------- H2 v4
def _v4(tmp, vlm, **kw):
    return _mem(tmp, vlm, cfg=SleepConfig(version="h2v4", **kw))


def _units_long_ids():
    us = _units_img()
    for k, u in enumerate(us):      # long MemEye-style ids make the key-line prefixes expensive
        u.uid = f"BRAND_S{k // 5 + 1}:R{k % 5 + 1}"; u.session_id = f"BRAND_S{k // 5 + 1}"
        u.image_ids = [f"CC{k // 5 + 1}:IMG_{k:03d}", f"CC{k // 5 + 1}:IMG_{k + 100:03d}"]
    return us


def _keyed(m):
    out = set()
    for s in m.summaries:
        for ln in s["text"].split("\n")[1:]:
            mm = re.match(r"- \[([^\]|]+?)(?:\s*\|[^\]]*)?\]", ln)
            if mm:
                out.add((id(s), mm.group(1).strip()))
    return sum(1 for s in m.summaries for u in s["units"] if (id(s), u) in out), sum(len(s["units"]) for s in m.summaries)


def test_v4_budget_compliance(tmp_path):
    us = _units_img(); vlm = _Verbose()
    m = _v4(tmp_path / "v4", vlm); m.store(us)
    h3 = SummaryMemory(vlm, budget=SummaryBudget(chunk_input_tokens=150), retrieval=False,
                       caption_cache=str(tmp_path / "c2"), summary_cache=str(tmp_path / "s2")); h3.store(us)
    o, o3 = m.offline_report(), h3.offline_report()
    assert m.fp.tokens <= math.floor(0.6 * sum(m._full_tokens(u) for u in us))
    assert o["n_consolidation_calls"] <= o3["n_consolidation_calls"]
    assert o["consolidation_gen_tokens_cap"] <= o3["consolidation_gen_tokens_cap"]
    assert o["n_caption_calls"] == o3["n_caption_calls"]
    assert o["budget_ok"] and o["key_tokens"] > 0


def test_v4_shortens_lines_before_dropping():
    m = SleepMemory(EchoVLM(), text_emb=_Emb(), cfg=SleepConfig(version="h2v4"))
    lines = [f"- [BRAND_S1:R{k} | CC1:IMG_00{k}]: " + " ".join(f"word{k}x{j}" for j in range(12)) for k in range(5)]
    pre = [l.split("]: ")[0] + "]" for l in lines]
    cap = m._ntok("\n".join(pre)) + 2
    out = m._cap_block_v4(list(lines), cap).split("\n")
    assert len(out) == 5 and m._ntok("\n".join(out)) <= cap     # every episode keeps its prefix
    out2 = m._cap_block_v4(list(lines), m._ntok("\n".join(pre[:3])))
    assert out2.split("\n") == pre[:3]                            # only then whole lines are dropped
    m2 = SleepMemory(EchoVLM(), text_emb=_Emb(), cfg=SleepConfig(version="h2v2"))
    assert m2._key_block is not None   # v2 path untouched (exercised in test_v3_v4_fields_do_not_change_v2_v3)


def test_v4_keeps_more_key_lines_than_v2_with_long_ids(tmp_path):
    us = _units_long_ids(); vlm = _Verbose()
    m2 = _v2(tmp_path / "v2", vlm); m2.store(us)
    m4 = _v4(tmp_path / "v4", vlm); m4.store(us)
    k2, n2 = _keyed(m2); k4, n4 = _keyed(m4)
    assert k4 >= k2 and n4 == n2      # prefixes alone may exceed a tiny toy cap; never fewer lines than v2


def test_v4_bm25_only_when_triggered(tmp_path):
    us = _units_img()
    m = _v4(tmp_path, _Verbose()); m.store(us)
    q = "red green blue"                         # common words only: dense retrieval as in v2
    idx = m.select(q)
    assert not m.last_bm25["on"]
    s = m.E @ np.asarray(m.te.encode([q])[0], np.float32)
    assert int(np.argmax(s)) in idx
    target = us[23].image_ids[0]                 # cited id held by a note: fusion + id boost
    idx = m.select(f"What is shown in {target}?")
    assert m.last_bm25["on"] and target.lower() in m.last_bm25["cited"]
    assert any(us[23].uid in m.summaries[i]["units"] for i in idx)
    _, info = m.context_parts("red green blue")
    assert info["bm25"]["on"] is False


def test_v3_v4_fields_do_not_change_v2_v3(tmp_path):
    us = _units_long_ids(); vlm = _Verbose()
    for mk in (_v2, _v3):
        a = mk(tmp_path / f"{mk.__name__}a", vlm); a.store(us)
        b = mk(tmp_path / f"{mk.__name__}b", vlm, bm25_idf_min=0.0); b.store(us)
        assert [s["text"] for s in a.summaries] == [s["text"] for s in b.summaries]
        for q in ["red thing", "zebra Paris", us[23].image_ids[0]]:
            assert a.select(q) == b.select(q)
            assert "bm25" not in a.context_parts(q)[1]
