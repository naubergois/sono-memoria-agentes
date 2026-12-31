#!/usr/bin/env python3
"""Post-hoc (NOT pre-registered) contrasts in retrieval mode: FULL - M1_h3 and FULL - H2 v5.
Reads saved predictions only; no model is run. Statistics (bootstrap, permutation, Holm, two-level CI, classes)
are the unchanged functions of experiments/2026-12-13_amostra_maior/analise_significancia.py.
Holm is applied over the three benchmarks of each contrast and VLM; seeds 5-8 is a single test.
Usage: python3 experiments/2026-12-31_contrastes_posthoc/analise_posthoc.py   (from the repository root)"""
import json
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
R = HERE.parent
SIG = R / "2026-12-13_amostra_maior" / "analise_significancia.py"
g = {"__file__": str(SIG), "__name__": "helpers"}
exec(SIG.read_text(encoding="utf-8").split("out = {}")[0], g)
compare, classify, holm, METRIC = g["compare"], g["classify"], g["holm"], g["METRIC"]
BENCH = ("emembench", "memeye", "memgallery")
NT, V5 = "2026-12-15_nova_tese", "2026-12-15_h2v5"
V2, V3, CF = "2026-12-18_replicacao_vlm2", "2026-12-19_replicacao_vlm3", "2026-12-18_confirmacao_seeds"


def load(root, bench, run, seeds):
    dirs = [(f"seed{s}", R / root / f"emembench_s{s}" / run) for s in seeds] if bench == "emembench" else [(None, R / root / bench / run)]
    rows = {}
    for cl, d in dirs:
        for r in map(json.loads, open(d / "predictions.jsonl", encoding="utf-8")):
            k = (cl, r["id"], r["difficulty"]) if bench == "emembench" else (r["task"], r["qa_index"])
            assert k not in rows, k
            rows[k] = (float(r[METRIC[bench][0]]), cl or r["task"])
    return rows


def contrast(a, b, bench, seeds):
    A, B = load(*a[:1], bench, a[1], seeds), load(*b[:1], bench, b[1], seeds)
    assert set(A) == set(B), (a, b, bench, len(A), len(B))
    ks = sorted(A, key=str)
    r = compare(np.array([A[k][0] for k in ks]), np.array([B[k][0] for k in ks]), np.array([A[k][1] for k in ks]), cluster=True)
    return dict(bench=bench, **r)


def family(vlm, A, B, a, b, benches=BENCH, seeds=(1, 2, 3, 4)):
    rows = [dict(vlm=vlm, seeds="%d-%d" % (seeds[0], seeds[-1]), A=A, B=B, mode="rag", **contrast(a, b, x, seeds)) for x in benches]
    for r, q in zip(rows, holm([r["p"] for r in rows])):
        r["p_holm"] = q
        r["classe"] = classify(r, q)
    return rows


out = {"nota": "post hoc, nao pre-registrado"}
F, M, H = "nt_rag_FULL", "nt_rag_M1_h3", "summ_rag"
out["full_vs_m1h3"] = (family("Qwen3-VL-4B", "FULL", "M1_h3", (NT, F), (NT, M))
                       + family("Qwen3-VL-4B", "FULL", "M1_h3", (CF, F), (CF, M), ("emembench",), (5, 6, 7, 8))
                       + family("Gemma 3 4B", "FULL", "M1_h3", (V2, F), (V2, M))
                       + family("Ministral-3-3B", "FULL", "M1_h3", (V3, F), (V3, M)))
out["full_vs_h2v5"] = family("Qwen3-VL-4B", "FULL", "H2 v5", (NT, F), (V5, "sleep_rag"))
# sanity check: the same loader must reproduce the published FULL - H3 v2 contrasts
out["controle_full_vs_h3"] = family("Gemma 3 4B", "FULL", "H3 v2", (V2, F), (V2, H)) + family("Ministral-3-3B", "FULL", "H3 v2", (V3, F), (V3, H))
for v, root, f in (("Gemma 3 4B", V2, "analise_vlm2.json"), ("Ministral-3-3B", V3, "analise_vlm3.json")):
    pub = {x["bench"]: x for x in json.load(open(R / root / f, encoding="utf-8"))["familias"]["G1"]}
    for r in out["controle_full_vs_h3"]:
        if r["vlm"] == v:
            assert all(abs(r[k] - pub[r["bench"]][k]) < 1e-9 for k in ("diff", "lo", "hi", "p_holm")), (v, r["bench"])
# H2 v5 - H3 v2: Holm over the three rag tests only (published family: six tests, rag + full)
v5 = [x for x in json.load(open(R / V5 / "analise_v5.json", encoding="utf-8"))["primarios"] if x["mode"] == "rag"]
out["h2v5_vs_h3_holm3_rag"] = [dict(bench=x["bench"], diff=x["diff"], p=x["p"], p_holm6=x["p_holm6"], p_holm3=q) for x, q in zip(v5, holm([x["p"] for x in v5]))]
json.dump(out, open(HERE / "analise_posthoc.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
for k in ("full_vs_m1h3", "full_vs_h2v5"):
    for r in out[k]:
        print(f"{r['A']}-{r['B']:6s} {r['vlm']:14s} s{r['seeds']} {r['bench']:10s} n={r['n']} {r['mean_a']:.4f} {r['mean_b']:.4f} {r['diff']:+.4f} [{r['lo']:+.4f}; {r['hi']:+.4f}] 2n[{r['c_lo']:+.4f}; {r['c_hi']:+.4f}] p={r['p']:.4f} holm={r['p_holm']:.4f} {r['classe']}")
print(out["h2v5_vs_h3_holm3_rag"])
