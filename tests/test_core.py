import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from sono.data import load_task  # noqa: E402
from sono.memory import CaptionOnlyMemory, DenseRAGMemory, FullContextMemory  # noqa: E402
from sono.vlm import EchoVLM, resize_for_vlm  # noqa: E402
from sono import scoring  # noqa: E402


def _fixture(tmp_path):
    img_dir = tmp_path / "image" / "T"
    img_dir.mkdir(parents=True)
    for i, c in enumerate([(255, 0, 0), (0, 255, 0), (0, 0, 255)]):
        Image.new("RGB", (500, 300), c).save(img_dir / f"D1_IMG_00{i+1}.jpg")
    dlg = tmp_path / "dialog"
    dlg.mkdir()
    rounds = [{"round": f"D1:{i+1}", "user": f"message {i+1}", "assistant": "ok",
               "image_id": [f"D1:IMG_00{i+1}"], "input_image": [f"../image/T/D1_IMG_00{i+1}.jpg"],
               "image_caption": [f"color {i}"]} for i in range(3)]
    rounds.append({"round": "D1:4", "user": "no image here", "assistant": "fine"})
    d = {"character_profile": {"name": "Ana"}, "multi_session_dialogues": [{"session_id": "D1", "date": "2024-01-01", "dialogues": rounds}],
         "human-annotated QAs": [{"point": "FR", "question": "what?", "answer": "message 1"}]}
    p = dlg / "T.json"
    p.write_text(json.dumps(d))
    return load_task(str(p), str(tmp_path / "image"), "memgallery")


def test_load_and_paths(tmp_path):
    t = _fixture(tmp_path)
    assert len(t.units) == 4 and len(t.qas) == 1
    assert Path(t.units[0].image_paths[0]).exists()
    assert t.units[0].text.startswith("user (Ana): message 1")


def test_resize_multiple_of_patch(tmp_path):
    t = _fixture(tmp_path)
    p, n = resize_for_vlm(t.units[0].image_paths[0], str(tmp_path / "c"), 384)
    w, h = Image.open(p).size
    assert w % 32 == 0 and h % 32 == 0 and max(w, h) <= 384 and n == (w // 32) * (h // 32)


def test_full_context_truncation_drops_oldest_images_first(tmp_path):
    t = _fixture(tmp_path)
    m = FullContextMemory(EchoVLM(), token_budget=10_000)
    m.store(t.units)
    parts, info = m.context_parts("q")
    assert info["images_in_context"] == 3 and info["dropped_units"] == 0
    m.token_budget = info["est_context_tokens"] - 100  # force dropping exactly one image (144 tok each)
    parts, info = m.context_parts("q")
    assert info["dropped_images"] == 1 and info["images_in_context"] == 2
    assert "[image omitted]" in parts[0]["text"]  # the oldest one


def test_caption_only_stores_no_images(tmp_path):
    t = _fixture(tmp_path)
    m = CaptionOnlyMemory(EchoVLM("a red square"), cache_dir=str(tmp_path / "cap"))
    m.store(t.units)
    parts, info = m.context_parts("q")
    assert all(p["type"] == "text" for p in parts) and "a red square" in parts[0]["text"]
    assert m.fp.images == 0 and m.caption_stats["n_captioned"] == 3


class _FakeText:
    def encode(self, texts):
        v = np.array([[1.0 if "message 2" in t else 0.0, 1.0] for t in texts], np.float32)
        return v / np.linalg.norm(v, axis=1, keepdims=True)


def test_dense_rag_retrieves_relevant_unit(tmp_path):
    t = _fixture(tmp_path)
    m = DenseRAGMemory(EchoVLM(), _FakeText(), None, top_k=1)
    m.store(t.units)
    idx = m.retrieve("message 2")
    assert [m.units[i].uid for i in idx] == ["D1:2"]


def test_official_scorers_import():
    ev = scoring.memeye_evaluator()
    assert ev.extract_choice("B. because", {"A", "B", "C", "D"}) == "B"
    assert ev.f1_score("the red car", "red car") == 1.0
    es = scoring.emembench_eval_score()
    assert es.eval_score("12", "12", "Int") == 1.0
