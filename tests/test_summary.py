import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tests"))

from test_core import _fixture  # noqa: E402
from sono.data import Unit  # noqa: E402
from sono.memory import FullContextMemory  # noqa: E402
from sono.summary import SummaryBudget, SummaryMemory, chunk_indices  # noqa: E402
from sono.vlm import EchoVLM  # noqa: E402


class _BowEmb:
    """Tiny deterministic bag-of-words embedder for tests."""
    VOC = ["red", "green", "blue", "zebra", "message", "ok"]

    def encode(self, texts):
        v = np.array([[t.lower().count(w) for w in self.VOC] for t in texts], np.float32) + 1e-3
        return v / np.linalg.norm(v, axis=1, keepdims=True)


def _mem(tmp_path, vlm, **kw):
    return SummaryMemory(vlm, caption_cache=str(tmp_path / "cap"), summary_cache=str(tmp_path / "sum"), **kw)


def test_chunking_respects_sessions_and_budget():
    ch = chunk_indices(["a", "a", "a", "b", "b"], [5, 5, 5, 5, 20], max_in=10)
    assert ch == [[0, 1], [2], [3], [4]]
    assert sorted(i for c in ch for i in c) == list(range(5))


def test_budget_max_new():
    b = SummaryBudget(store_ratio=0.6, min_new_tokens=32)
    assert b.max_new(1000) == 600 and b.max_new(10) == 32


def test_summary_memory_discards_raw_and_counts_offline_cost(tmp_path):
    t = _fixture(tmp_path)
    vlm = EchoVLM("short note")
    m = _mem(tmp_path, vlm, retrieval=False, budget=SummaryBudget(chunk_input_tokens=10_000))
    m.store(t.units)
    full = FullContextMemory(vlm); full.store(t.units)
    assert m.units == [] and m.fp.images == 0            # raw units/images discarded
    o = m.offline_report()
    assert o["n_caption_calls"] == 3                      # one caption per stored image
    assert o["n_consolidation_calls"] == len(m.summaries) == 1
    assert o["full_tokens"] == full.fp.tokens
    assert o["consolidation_gen_tokens_cap"] == int(0.6 * full.fp.tokens) - o["header_tokens"]  # v2: headers in the cap
    assert o["header_tokens"] > 0 and o["budget_version"] == "v2"
    assert m.fp.tokens <= o["store_token_ceiling"]        # stored memory within the H3/H2 ceiling
    # the consolidation prompt saw captions, not raw images
    consol = vlm.calls[-1][0]["content"]
    assert all(p["type"] == "text" for p in consol) and "image_caption" in consol[0]["text"]
    parts, info = m.context_parts("what?")
    assert parts[0]["text"].startswith("[memory note D1:1 .. D1:4]") and info["images_in_context"] == 0


def test_summary_rag_retrieves_relevant_note(tmp_path):
    units = [Unit(uid=f"u{i}", session_id=f"s{i}", date="", text=(w + " ") * 40) for i, w in enumerate(["red red", "zebra zebra", "blue blue"])]

    class _Echo(EchoVLM):
        def chat(self, messages, max_tokens=None):
            g = super().chat(messages, max_tokens)
            g.text = messages[-1]["content"][0]["text"].split("=== CHUNK ===")[1].split("=== END ===")[0]
            return g
    m = _mem(tmp_path, _Echo(), retrieval=True, text_emb=_BowEmb(), top_k=1)
    m.store(units)
    assert len(m.summaries) == 3                          # sessions never merged
    parts, info = m.context_parts("zebra")
    assert "zebra" in parts[0]["text"] and info["retrieved"] == [1]


def test_v2_stored_tokens_including_headers_within_cap(tmp_path):
    """v2 rule: stored memory INCLUDING note headers <= floor(0.6 * T_full), even if the VLM ignores max_tokens."""
    import math

    class _Verbose(EchoVLM):  # returns a long summary regardless of the generation cap
        def chat(self, messages, max_tokens=None):
            g = super().chat(messages, max_tokens)
            g.text = "detail " * 400
            return g
    units = []
    for i in range(12):
        units.append(Unit(uid=f"D{i//4+1}:{i%4+1}", session_id=f"D{i//4+1}", date="2024-01-0%d" % (i // 4 + 1),
                          text=f"user: message number {i} with some content " * 3))
    units.append(Unit(uid="tiny", session_id="D9", date="", text="x"))  # tiny chunk: header may exceed its own cap
    vlm = _Verbose()
    m = _mem(tmp_path, vlm, retrieval=False, budget=SummaryBudget(chunk_input_tokens=120))
    m.store(units)
    full = FullContextMemory(vlm); full.store(units)
    o = m.offline_report()
    assert len(m.summaries) > 3
    assert o["full_tokens"] == full.fp.tokens
    assert m.fp.tokens <= math.floor(0.6 * full.fp.tokens)
    assert o["store_token_ceiling"] == math.floor(0.6 * full.fp.tokens)
    assert o["n_notes_trimmed"] >= 1
    # every stored note individually respects its chunk cap, so the total is guaranteed too
    for s_ in m.summaries:
        assert s_["tokens"] == vlm.count_text_tokens(s_["text"])
