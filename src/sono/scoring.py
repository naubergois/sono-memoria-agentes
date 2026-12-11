"""Official scoring functions, imported from the benchmark repos in third_party/ (not re-implemented)."""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TP = ROOT / "third_party"


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, str(path))
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def memeye_evaluator():
    """MemEye benchmark/evaluator.py: extract_choice (MCQ), and the Mem-Gallery F1/EM/BLEU formulas it ports exactly."""
    return _load("memeye_evaluator", TP / "MemEye" / "benchmark" / "evaluator.py")


def emembench_eval_score():
    """EMemBench visual_game/eval_score.py: ANLS/numeric/list scoring + NA-aware dataset F1."""
    return _load("emembench_eval_score", TP / "EMemBench" / "visual_game" / "eval_score.py")


def memgallery_prompt(name: str) -> str:
    return (TP / "Mem-Gallery" / "benchmark" / "prompt" / name).read_text(encoding="utf-8").strip()


def memeye_prompt(name: str) -> str:
    return (TP / "MemEye" / "benchmark" / "prompt" / name).read_text(encoding="utf-8").strip()
