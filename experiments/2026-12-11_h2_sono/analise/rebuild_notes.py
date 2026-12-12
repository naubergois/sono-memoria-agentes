#!/usr/bin/env python3
"""Reconstruct the stored notes of H3 v2 and H2 deterministically from caches (no generation allowed)."""
import json, os, sys, hashlib
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "src")); os.chdir(ROOT)
os.environ["HF_HUB_OFFLINE"] = "1"; os.environ["TOKENIZERS_PARALLELISM"] = "false"
from sono.data import load_task
from sono.memory import CaptionOnlyMemory
from sono.summary import SummaryMemory, SummaryBudget
from sono.sleep import SleepMemory, SleepConfig
from sono.embed import TextEmbedder
from transformers import AutoTokenizer

OUT = ROOT / "experiments/2026-12-11_h2_sono/analise/notes"; OUT.mkdir(parents=True, exist_ok=True)
MISS = []

from sono.vlm import MLXVLM
class TokVLM(MLXVLM):  # real backend, but generation is forbidden (analysis only)
    def __init__(self):
        super().__init__(str(ROOT / "models/Qwen3-VL-4B-Instruct-4bit"), image_max_side=384, cache_dir=str(ROOT / "data/cache/img"))
    def count_text_tokens(self, t): return len(self.tokenizer.encode(t, add_special_tokens=False))
    def image_tokens(self, p):
        from sono.vlm import resize_for_vlm
        return resize_for_vlm(p, str(ROOT / "data/cache/img"), 384)[1]
    def chat(self, *a, **k):
        MISS.append(1); raise RuntimeError("cache miss: generation not allowed in analysis")

def captioner():
    return CaptionOnlyMemory(TokVLM(), cache_dir=str(ROOT / "data/cache/captions"))

BENCH = {
 "memgallery": (ROOT/"data/raw/mem-gallery/data/dialog", ROOT/"data/raw/mem-gallery/data/image",
                "Academic_Animal_Pet_Research_Life Fashion_Personal_Care_Lifestyle_Shopping Home_Repair_Maintenance_Cleaning Landscape_Travel_Architecture_Nature".split()),
 "memeye": (ROOT/"data/raw/memeye/data/dialog", ROOT/"data/raw/memeye/data/image", None),
}
import sono.embed as _emb
_emb._device = lambda: "cpu"  # analysis only: avoid GPU memory contention with the user's jobs
te = TextEmbedder(str(ROOT / "models/all-MiniLM-L6-v2"))
for bench, (dd, im, tasks) in BENCH.items():
    for p in sorted(dd.glob("*.json")):
        if tasks and p.stem not in tasks: continue
        if not tasks and (p.stem.endswith("_Open") or p.stem.startswith("concat_")): continue
        if (OUT / f"{bench}__{p.stem}.json").exists():
            print("skip", bench, p.stem, flush=True); continue
        t = load_task(str(p), str(im), bench)
        # Mem-Gallery was not rerun for v2 (v1 == v2 there): its notes are in the v1 cache with the pre-version key
        sc = str(ROOT / ("data/cache/summaries" if bench == "memgallery" else "data/cache/summaries_v2"))
        h3 = SummaryMemory(TokVLM(), SummaryBudget(), retrieval=False, captioner=captioner(), summary_cache=sc)
        if bench == "memgallery":
            import sono.summary as SM
            _orig = h3._summarize
            def _summ(chunk_text, max_new, h3=h3):
                prompt = SM.SUMMARY_PROMPT.format(words=max(20, int(max_new * 0.7)), chunk=chunk_text)
                key = hashlib.sha1(f"{h3.vlm.model_path}|{max_new}|{prompt}".encode()).hexdigest()[:20]
                cp = os.path.join(sc, key + ".json")
                if not os.path.exists(cp):
                    MISS.append(1); raise RuntimeError("cache miss " + key)
                d = json.load(open(cp)); d["cached"] = True; return d
            h3._summarize = _summ
        if bench == "memgallery":
            # v1 allocation: max_new = max(32, floor(0.6*chunk full tokens)), headers not subtracted
            import math
            for u in t.units:
                for q in u.image_paths: h3.cap.captions[q] = h3.cap._caption(q)
            ft = [h3._full_tokens(u) for u in t.units]; rin = [h3._render_in(u) for u in t.units]
            tin = [h3._ntok(x) for x in rin]
            from sono.summary import chunk_indices
            from sono.memory import Footprint, _unit_header
            h3.summaries = []; fp = Footprint()
            for ch in chunk_indices([u.session_id for u in t.units], tin, 1500):
                cft = sum(ft[i] for i in ch); mx = max(32, int(math.floor(0.6 * cft)))
                d = h3._summarize("\n\n".join(rin[i] for i in ch), mx)
                first, last = t.units[ch[0]], t.units[ch[-1]]
                dates = first.date if first.date == last.date else f"{first.date} .. {last.date}"
                head = f"[memory note {first.uid} .. {last.uid}]" + (f" ({dates})" if dates.strip(" .") else "")
                text = head + "\n" + d["summary"].strip()
                h3.summaries.append(dict(text=text, tokens=h3._ntok(text), units=[t.units[i].uid for i in ch]))
                fp.items += 1; fp.tokens += h3._ntok(text)
            h3.fp = fp
        else:
            h3.store(t.units)
        h2 = SleepMemory(TokVLM(), SummaryBudget(), cfg=SleepConfig(), retrieval=False, text_emb=te, captioner=captioner(), summary_cache=str(ROOT/"data/cache/sleep_h2"))
        h2.store(t.units)
        units = [dict(uid=u.uid, session_id=u.session_id, date=u.date, text=u.text, rendered=h2._render_in(u)) for u in t.units]
        json.dump(dict(task=t.name, units=units, sessions=sorted({u.session_id for u in t.units}),
                       h3=h3.summaries, h2=h2.summaries, h2_adj=[{str(k): v for k, v in d.items()} for d in h2.adj],
                       h2_offline=h2.offline_report(), h3_offline=h3.offline_report()),
                  open(OUT / f"{bench}__{t.name}.json", "w"), ensure_ascii=False, indent=1)
        print(bench, t.name, len(t.units), "h3 notes", len(h3.summaries), h3.fp.tokens, "h2 notes", len(h2.summaries), h2.fp.tokens, flush=True)
print("cache misses:", len(MISS))
