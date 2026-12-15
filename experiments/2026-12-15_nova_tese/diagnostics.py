#!/usr/bin/env python3
"""Diagnósticos offline do DESENHO-NOVA-TESE.md §8.4 (sem VLM, sem inferência, sem custo; nunca para ajustar parâmetros).
Usa só os caches existentes da H3 v2 (notas e legendas): o VLM é um stub que só tem tokenizador e FALHA se alguém tentar gerar.
 (a) fração de notas da H3 > 256 pedaços de palavra (MiniLM);   (b) T_full = texto + imagem por benchmark; ρ = 0,20 comporta originais?
 (c) perguntas "not answerable" no EMemBench (contagem, pelo gabarito, só aqui);   (d) fração de tarefas com registro M2 completo
 (proxy: contra as notas da H3, não as N_leve);   (e) recuperação da nota de evidência (pista `clue`) no top-3: densa × M1 (só diagnóstico).
 (f) verificação de que o cache da H3 v2 atende a referência de B_q (falha = a rodada teria que inferir; sinaliza erro de caminho).
Uso: SONO_DATA_ROOT=<projeto principal> python experiments/2026-12-15_nova_tese/diagnostics.py --out <json>
"""
import argparse, json, math, os, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
DROOT = Path(os.environ.get("SONO_DATA_ROOT", str(ROOT)))
os.environ.setdefault("HF_HUB_OFFLINE", "1")

import numpy as np  # noqa: E402
from sono.coverage import build_ledger  # noqa: E402
from sono.data import list_tasks, load_task  # noqa: E402
from sono.embed import TextEmbedder  # noqa: E402
from sono.hybrid import HybridConfig, HybridIndex  # noqa: E402
from sono.memory import _unit_header  # noqa: E402
from sono.summary import SummaryBudget, SummaryMemory  # noqa: E402
from sono.vlm import resize_for_vlm  # noqa: E402

MG4 = ["Academic_Animal_Pet_Research_Life", "Fashion_Personal_Care_Lifestyle_Shopping", "Home_Repair_Maintenance_Cleaning",
       "Landscape_Travel_Architecture_Nature"]
BENCH = dict(memeye=("data/raw/memeye/data/dialog", "data/raw/memeye/data/image"),
             memgallery=("data/raw/mem-gallery/data/dialog", "data/raw/mem-gallery/data/image"))


class TokVLM:
    """Stub: tokenizador real do Qwen3-VL e contagem de tokens visuais real; qualquer geração levanta erro."""
    def __init__(self, model_path):
        from transformers import AutoTokenizer
        self.model_path = model_path; self.tokenizer = AutoTokenizer.from_pretrained(model_path)
        self.image_max_side = 384; self.cache_dir = str(DROOT / "data/cache/img")
    def count_text_tokens(self, t): return len(self.tokenizer.encode(t, add_special_tokens=False))
    def image_tokens(self, p): return resize_for_vlm(p, self.cache_dir, self.image_max_side)[1]
    def chat(self, *a, **k): raise RuntimeError("cache miss (inferência bloqueada no diagnóstico)")


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); a = ap.parse_args()
    vlm = TokVLM(str(DROOT / "models/Qwen3-VL-4B-Instruct-4bit"))
    te = TextEmbedder(str(DROOT / "models/all-MiniLM-L6-v2"))
    wp = te.m.tokenizer
    res = dict(note="diagnóstico; H3 v2 em cache; nada aqui ajusta parâmetros", benchmarks={})
    for bench, (dd, ii) in BENCH.items():
        paths = list_tasks(str(DROOT / dd), bench)
        if bench == "memgallery":
            paths = [p for p in paths if Path(p).stem in MG4]
        agg = dict(tasks=0, cache_miss_tasks=[], notes=0, notes_gt256=0, T_full=0, T_text=0, T_img=0, ledger_complete=0, ledger_tasks=0,
                   ledger_kept_frac=[], q_clue=0, hit_dense=0, hit_m1=0, hit_m1_nopass=0, n_q=0, archive_img_cost=[], units_with_img=0, units=0)
        for p in paths:
            task = load_task(p, str(DROOT / ii), bench)
            mem = SummaryMemory(vlm, SummaryBudget(), retrieval=True, text_emb=te, top_k=3,
                                caption_cache=str(DROOT / "data/cache/captions"), summary_cache=str(DROOT / "data/cache/summaries_v2"))
            try:
                mem.store(task.units)
            except RuntimeError:
                agg["cache_miss_tasks"].append(task.name); continue
            agg["tasks"] += 1; agg["n_q"] += len(task.qas)
            notes = [s["text"] for s in mem.summaries]
            agg["notes"] += len(notes)
            agg["notes_gt256"] += sum(len(wp(t)["input_ids"]) > 256 for t in notes)
            tt = sum(vlm.count_text_tokens(_unit_header(u)) for u in task.units)
            ti = sum(vlm.image_tokens(p_) + 12 for u in task.units for p_ in u.image_paths)
            agg["T_text"] += tt; agg["T_img"] += ti; agg["T_full"] += tt + ti
            agg["units"] += len(task.units); agg["units_with_img"] += sum(bool(u.image_paths) for u in task.units)
            S = math.floor(0.6 * (tt + ti))
            raw = [mem._render_in(u) for u in task.units]
            led = build_ledger(raw, notes, "diag", math.floor(0.03 * S), vlm.count_text_tokens)
            agg["ledger_tasks"] += 1; agg["ledger_complete"] += int(led["complete"])
            agg["ledger_kept_frac"].append(len(led["kept"]) / max(1, led["n_lost"]))
            # (e) recuperação da nota de evidência: densa × M1 (as notas da H3; sem ajuste)
            ids = [set(x.lower() for i, u in enumerate(task.units) if u.uid in set(s["units"]) for x in [u.uid] + list(u.image_ids)) for s in mem.summaries]
            E = np.asarray(mem.E, np.float32)
            hy = HybridIndex(notes, ids, E, te, HybridConfig())
            hn = HybridIndex(notes, ids, E, te, HybridConfig(passages=False, rerank=False))
            for qa in task.qas:
                clue = qa.get("clue")
                clue = [clue] if isinstance(clue, str) else list(clue or [])
                gold = {j for j, s in enumerate(mem.summaries) if set(clue) & set(s["units"])}
                if not gold:
                    continue
                q = qa.get("question", ""); qv = np.asarray(te.encode([q])[0], np.float32)
                agg["q_clue"] += 1
                agg["hit_dense"] += int(bool(gold & set(np.argsort(-(E @ qv))[:3].tolist())))
                agg["hit_m1"] += int(bool(gold & set(hy.rank(q, qv, 3)["order"])))
                agg["hit_m1_nopass"] += int(bool(gold & set(hn.rank(q, qv, 3)["order"])))
        k = agg
        k["frac_notes_gt256"] = k["notes_gt256"] / max(1, k["notes"])
        k["frac_img_tokens"] = k["T_img"] / max(1, k["T_full"])
        k["rho020_tokens"] = int(0.2 * 0.6 * k["T_full"])
        k["ledger_complete_frac"] = k["ledger_complete"] / max(1, k["ledger_tasks"])
        k["ledger_kept_frac_mean"] = float(np.mean(k["ledger_kept_frac"])) if k["ledger_kept_frac"] else None
        del k["ledger_kept_frac"], k["archive_img_cost"]
        for m in ("dense", "m1", "m1_nopass"):
            k[f"recall_top3_{m}"] = k[f"hit_{m}"] / max(1, k["q_clue"])
        res["benchmarks"][bench] = k
    # (c) EMemBench: "not answerable" pelo gabarito (só contagem)
    import glob
    na = tot = 0
    for f in glob.glob(str(DROOT / "data/raw/emembench/generated_qa/seed*/*/DIF_*/qa.jsonl")):
        d = f.split("DIF_")[1].split("/")[0]
        if d not in ("-1", "50"):
            continue
        for ln in open(f):
            r = json.loads(ln); tot += 1; g = r.get("gt", "")
            na += int(isinstance(g, str) and "not answerable" in g.lower())
    res["emembench"] = dict(n_questions_found=tot, n_not_answerable=na)
    json.dump(res, open(a.out, "w"), indent=1, ensure_ascii=False)
    print(json.dumps(res, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
