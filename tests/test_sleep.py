import math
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
