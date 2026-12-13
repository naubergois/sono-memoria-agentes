"""Ablation flags (experiments/2026-12-14_ablacoes/DESENHO.md): budget kept, defaults reproduce v4, each flag acts."""
import math
from dataclasses import replace

import pytest

from test_sleep import _Emb, _mem, _units, _Verbose  # noqa: F401
from sono.memory import FullContextMemory
from sono.sleep import ABLATIONS, SleepConfig, SleepMemory, apply_ablation
from sono.vlm import EchoVLM

V4 = SleepConfig(version="h2v4")


def _store(tmp, name="", seed=None, units=None):
    us = units or _units()
    m = _mem(tmp / (name or "v4") / str(seed), _Verbose(), cfg=apply_ablation(V4, name, seed))
    m.store(us)
    return m, us


def test_apply_ablation_defaults_and_unknown():
    assert apply_ablation(V4, "") == V4 and apply_ablation(V4, "none") == V4
    with pytest.raises(ValueError):
        apply_ablation(V4, "bogus")
    c = apply_ablation(V4, "replay_rand", seed=3)
    assert c.replay_force and c.replay_order == "random" and c.seed == 3 and c.version == "h2v4"


def test_new_default_fields_do_not_change_v4(tmp_path):
    a, _ = _store(tmp_path)
    b = _mem(tmp_path / "b", _Verbose(), cfg=replace(V4, replay_force=False, replay_order="priority", cluster_mode="sim",
                                                    prune_lines=True, keylines=True, cap_v4=True, fusion=True))
    b.store(_units())
    assert [s["text"] for s in a.summaries] == [s["text"] for s in b.summaries]


@pytest.mark.parametrize("name", sorted(ABLATIONS))
def test_every_ablation_keeps_budget(tmp_path, name):
    m, us = _store(tmp_path, name, seed=1)
    full = FullContextMemory(_Verbose()); full.store(us)
    o = m.offline_report()
    assert o["budget_ok"] and m.fp.tokens <= math.floor(0.6 * full.fp.tokens)
    assert o["n_consolidation_calls"] <= o["h3_calls_budget"]
    assert o["consolidation_gen_tokens_cap"] <= o["h3_gen_tokens_budget"]
    assert o["sleep_cfg"]["version"] == "h2v4"


def test_forced_replay_frees_calls_and_random_order_differs(tmp_path):
    base, _ = _store(tmp_path)
    pr, _ = _store(tmp_path, "replay_prio")
    o0, o1 = base.offline_report(), pr.offline_report()
    target = math.ceil(V4.replay_frac * o1["h3_calls_budget"])
    assert o1["n_replay_notes"] >= min(1, target) and o1["n_replay_calls"] >= 1 and o0["n_replay_calls"] <= o1["n_replay_calls"]
    reps = {}
    for s in (0, 1, 2):
        m, _ = _store(tmp_path, "replay_rand", seed=s)
        reps[s] = tuple(sorted(u for x in m.summaries if x["kind"] == "replay" for u in x["units"]))
    rp = tuple(sorted(u for x in pr.summaries if x["kind"] == "replay" for u in x["units"]))
    assert len(set(reps.values()) | {rp}) >= 2          # random replay picks other episodes than priority


def test_merge_for_replay_prefers_same_session():
    cl = [[0], [1], [2], [3]]
    out = SleepMemory._merge_for_replay(cl, ["a", "a", "b", "b"], [5, 5, 5, 5], 2)
    assert out == [[0, 1], [2, 3]]


def test_sep_off_allows_cross_session_prototypes(tmp_path):
    m, us = _store(tmp_path, "sep_off")
    v4, _ = _store(tmp_path)
    cross = lambda mm: sum(1 for s in mm.summaries if s["kind"] == "proto" and len(s["provenance"]["sessions"]) > 1)
    assert cross(v4) == 0 and cross(m) >= 1


def test_no_proto_uses_h3_chunks(tmp_path):
    m, _ = _store(tmp_path, "no_proto")
    assert m.offline_report()["cluster_tau"] == "h3_chunks_ablation"


def test_no_keylines_and_no_prune(tmp_path):
    m, _ = _store(tmp_path, "no_keylines")
    assert m.offline_report()["key_tokens"] == 0
    p, _ = _store(tmp_path, "no_prune")
    assert p.offline_report()["n_lines_pruned"] == 0


def test_no_capv4_uses_v2_cap():
    m = SleepMemory(EchoVLM(), text_emb=_Emb(), cfg=apply_ablation(V4, "no_capv4"))
    m4 = SleepMemory(EchoVLM(), text_emb=_Emb(), cfg=V4)
    lines = [f"- [D{i}:1 | D{i}:IMG_00{i}] ACT: alpha beta gamma delta epsilon" for i in range(1, 9)]
    assert m4._cap_block_v4(list(lines), 40) != "\n".join(lines)
    assert not (m.cfg.v4 and m.cfg.cap_v4)


def test_no_bm25_never_fuses(tmp_path):
    m, _ = _store(tmp_path, "no_bm25")
    m.retrieval = True
    m.select("what about Paris 42 in D2:3?")
    assert m.last_bm25["on"] is False and m.last_bm25.get("ablated")
