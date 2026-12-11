"""Loaders for dialog-style multimodal memory benchmarks (Mem-Gallery and MemEye share one JSON schema)."""
from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional


@dataclass
class Unit:
    """One stored episode unit (= one dialogue round, possibly with images)."""
    uid: str
    session_id: str
    date: str
    text: str
    image_paths: List[str] = field(default_factory=list)
    image_ids: List[str] = field(default_factory=list)
    captions: List[str] = field(default_factory=list)  # dataset-provided captions (not used by our caption-only baseline)


@dataclass
class Task:
    name: str
    benchmark: str
    units: List[Unit]
    qas: List[Dict[str, Any]]
    profile: Dict[str, Any]
    dialog_path: str


def _resolve(img: str, dialog_dir: str, image_root: str) -> str:
    if os.path.isabs(img):
        return img
    if img.startswith("../"):
        return os.path.normpath(os.path.join(dialog_dir, img))
    return os.path.normpath(os.path.join(image_root, img))


def load_task(dialog_path: str, image_root: str, benchmark: str) -> Task:
    with open(dialog_path, encoding="utf-8") as f:
        d = json.load(f)
    prof = d.get("character_profile", {}) or {}
    name = prof.get("name") if benchmark == "memgallery" else None
    speaker_a = f"user ({name})" if name else "user"
    dialog_dir = os.path.dirname(os.path.abspath(dialog_path))
    units: List[Unit] = []
    for s in d.get("multi_session_dialogues", []):
        sid, date = s.get("session_id", ""), s.get("date", "")
        for r in s.get("dialogues", []):
            parts = []
            if r.get("user"):
                parts.append(f"{speaker_a}: {r['user']}")
            if r.get("assistant"):
                parts.append(f"assistant: {r['assistant']}")
            imgs = [_resolve(p, dialog_dir, image_root) for p in (r.get("input_image") or [])]
            ids = list(r.get("image_id") or [])
            if len(ids) < len(imgs):  # MemEye has no image_id: synthesize stable ids from the round id
                ids = ids + [f"{r.get('round','')}:IMG_{i+1}" for i in range(len(ids), len(imgs))]
            units.append(Unit(uid=r.get("round", f"{sid}:{len(units)}"), session_id=sid, date=date,
                              text="\n".join(parts), image_paths=imgs, image_ids=ids,
                              captions=list(r.get("image_caption") or [])))
    task = Path(dialog_path).stem
    return Task(name=task, benchmark=benchmark, units=units, qas=list(d.get("human-annotated QAs", [])),
                profile=prof, dialog_path=dialog_path)


def list_tasks(dialog_dir: str, benchmark: str) -> List[str]:
    out = []
    for p in sorted(Path(dialog_dir).glob("*.json")):
        n = p.stem
        if benchmark == "memeye" and (n.endswith("_Open") or n.endswith("_open") or n.startswith("concat_")):
            continue  # MCQ variants of the 8 base tasks only
        out.append(str(p))
    return out
