#!/usr/bin/env python3
"""Testes de significância pareados a partir das predições salvas (sem novas execuções).
Compara H2 v4 com H3 v2 (principal), H2 v2, H2 v3, H2 v1 e Fase 1 (full_context, dense_rag), por benchmark e modo.
Reamostragem e permutação: 10 000 repetições, semente fixa 20261212."""
import json, math
from pathlib import Path
import numpy as np
from scipy import stats

E = Path(__file__).resolve().parent; X = E.parent
P1, H3, H1v, V2, V3 = (X / "2026-12-11_baselines_zero", X / "2026-12-11_h3_sumarizacao", X / "2026-12-11_h2_sono",
                       X / "2026-12-12_h2v2_sono", X / "2026-12-12_h2v3_sono")
B, SEED = 10000, 20261212
ZA, ZB = stats.norm.ppf(0.975), stats.norm.ppf(0.80)   # 1,960; 0,842


def path(system, bench, mode):
    if system == "H2 v4": return E / bench / f"sleep_{mode}" / "predictions.jsonl"
    if system == "H2 v3": return V3 / bench / f"sleep_{mode}" / "predictions.jsonl"
    if system == "H2 v2": return V2 / bench / f"sleep_{mode}" / "predictions.jsonl"
    if system == "H2 v1": return H1v / bench / f"sleep_{mode}" / "predictions.jsonl"
    if system == "H3 v2":
        return (H3 / "v1" / "memgallery" / f"summ_{mode}" / "predictions.jsonl") if bench == "memgallery" \
            else (H3 / bench / f"summ_{mode}" / "predictions.jsonl")
    base = "full_context" if mode == "full" else "dense_rag"
    if system == "Fase 1 (mesmo modo)": return P1 / bench / base / "predictions.jsonl"
    if system == "Fase 1 full": return P1 / bench / "full_context" / "predictions.jsonl"
    if system == "Fase 1 RAG": return P1 / bench / "dense_rag" / "predictions.jsonl"


def load(p, bench):
    rows = {}
    for r in map(json.loads, open(p)):
        k = (r["id"], r["difficulty"]) if bench == "emembench" else (r["task"], r["qa_index"])
        rows[k] = r
    return rows


def main_metric(bench):
    return {"emembench": ("score", "acc"), "memeye": ("em", "EM sem viés"), "memgallery": ("f1", "F1")}[bench]


def boot_ci(d, rng):
    idx = rng.integers(0, len(d), size=(B, len(d)))
    m = d[idx].mean(axis=1)
    return float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))


def perm_p(d, rng):
    obs = abs(d.mean())
    signs = rng.choice([-1.0, 1.0], size=(B, len(d)))
    m = np.abs((signs * d).mean(axis=1))
    return float((np.sum(m >= obs - 1e-12) + 1) / (B + 1))


def compare(a, b, binary):
    d = a - b
    rng = np.random.default_rng(SEED)
    lo, hi = boot_ci(d, rng)
    p = perm_p(d, rng) if np.any(d != 0) else 1.0
    n = len(d); sd = float(d.std(ddof=1))
    wins, losses, ties = int((d > 1e-12).sum()), int((d < -1e-12).sum()), int((np.abs(d) <= 1e-12).sum())
    out = dict(n=n, mean_a=float(a.mean()), mean_b=float(b.mean()), diff=float(d.mean()), lo=lo, hi=hi, p=p,
               sd=sd, mdd=(ZA + ZB) * sd / math.sqrt(n), wins=wins, losses=losses, ties=ties, mcnemar=None)
    if binary:
        nb, nc = wins, losses
        out["mcnemar"] = float(stats.binomtest(nb, nb + nc, 0.5).pvalue) if nb + nc else 1.0
        out["disc_a"], out["disc_b"] = nb, nc
    return out


def holm(ps):
    order = np.argsort(ps); m = len(ps); adj = np.empty(m); run = 0.0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, (m - rank) * ps[i])); adj[i] = run
    return adj.tolist()


COMP = ["H3 v2", "H2 v2", "H2 v3", "H2 v1", "Fase 1 full", "Fase 1 RAG"]
BENCH = ["emembench", "memeye", "memgallery"]
MODES = ["rag", "full"]
res = []   # rows
diffs = {}  # (bench, mode, comp, metric) -> standardized differences for pooling
for bench in BENCH:
    for mode in MODES:
        A = load(path("H2 v4", bench, mode), bench)
        keys = sorted(A)
        mk, mname = main_metric(bench)
        metrics = [(mk, mname, bench == "emembench")]
        if bench == "memeye":
            metrics.append(("strict", "strict", True))
        for comp in COMP:
            C = load(path(comp, bench, mode), bench)
            assert set(C) == set(keys), (bench, mode, comp, len(C), len(keys))
            for mkey, name, binary in metrics:
                a = np.array([float(A[k][mkey]) for k in keys]); c = np.array([float(C[k][mkey]) for k in keys])
                r = compare(a, c, binary)
                r.update(bench=bench, mode=mode, comp=comp, metric=name)
                res.append(r)
                d = a - c
                diffs[(bench, mode, comp, name)] = d / d.std(ddof=1) if d.std(ddof=1) > 0 else d

# Holm across the 3 benchmarks, per mode and metric, for H2 v4 vs H3 v2
for mode in MODES:
    for name in ["acc", "EM sem viés", "F1", "strict"]:
        rows = [r for r in res if r["mode"] == mode and r["comp"] == "H3 v2" and r["metric"] == name]
        if rows:
            for r, q in zip(rows, holm([r["p"] for r in rows])):
                r["p_holm_bench"] = q

for mode in MODES:
    for name in ["acc", "EM sem viés", "F1", "strict"]:
        for comp in COMP:
            rows = [r for r in res if r["mode"] == mode and r["comp"] == comp and r["metric"] == name]
            for r, q in zip(rows, holm([r["p"] for r in rows]) if rows else []):
                r["p_holm_all"] = q

# ---- pooled: stratified sign-flip on standardized per-question differences (strata = benchmark)
pooled = []
for mode in MODES:
    for comp in COMP:
        parts = [diffs[(b, mode, comp, main_metric(b)[1])] for b in BENCH]
        raw = []
        for b in BENCH:
            A = load(path("H2 v4", b, mode), b); C = load(path(comp, b, mode), b)
            mk = main_metric(b)[0]; ks = sorted(A)
            raw.append(np.array([float(A[k][mk]) - float(C[k][mk]) for k in ks]))
        z = np.concatenate(parts)
        rng = np.random.default_rng(SEED)
        # stratified permutation keeps each benchmark's questions together in sign assignment? Use independent signs per question
        p = perm_p(z, rng)
        lo, hi = boot_ci(z, rng)
        # random-effects meta-analysis (DerSimonian-Laird) over raw mean differences
        est = np.array([d.mean() for d in raw]); se = np.array([d.std(ddof=1) / math.sqrt(len(d)) for d in raw])
        w = 1 / se**2; fixed = (w * est).sum() / w.sum()
        Q = (w * (est - fixed)**2).sum(); dfree = len(est) - 1
        tau2 = max(0.0, (Q - dfree) / (w.sum() - (w**2).sum() / w.sum()))
        wr = 1 / (se**2 + tau2); mu = (wr * est).sum() / wr.sum(); smu = math.sqrt(1 / wr.sum())
        pooled.append(dict(mode=mode, comp=comp, z=float(z.mean()), lo=lo, hi=hi, p=p,
                           meta=float(mu), meta_lo=float(mu - ZA * smu), meta_hi=float(mu + ZA * smu),
                           meta_p=float(2 * stats.norm.sf(abs(mu / smu))), tau2=float(tau2), Q=float(Q),
                           per_bench={b: float(d.mean()) for b, d in zip(BENCH, raw)}))
for mode in MODES:
    rows = [r for r in pooled if r["mode"] == mode and r["comp"] == "H3 v2"]
    # Holm across the two modes for the pooled H2 v4 vs H3 test
for r, q in zip([r for r in pooled if r["comp"] == "H3 v2"], holm([r["p"] for r in pooled if r["comp"] == "H3 v2"])):
    r["p_holm_modes"] = q

f = lambda x, n=3: "—" if x is None else f"{x:+.{n}f}" if n else str(x)
pf = lambda p: "—" if p is None else ("<0,001" if p < 0.001 else f"{p:.3f}".replace(".", ","))
out = ["# Testes de significância — H2 v4 contra H3 v2 e demais sistemas (2026-12-12)", "",
       "Tudo calculado a partir das `predictions.jsonl` salvas, com as perguntas pareadas por id (`(id, dificuldade)` no EMemBench, "
       "`(tarefa, qa_index)` no MemEye e no Mem-Gallery). Nenhuma execução nova. Script: `significancia.py`. "
       f"Bootstrap pareado e permutação por troca de sinal com {B} repetições, semente {SEED}. "
       "McNemar exato (binomial) só para métricas binárias (EMemBench acc — 1 valor parcial de 0,556 em 161 — e MemEye strict). "
       "O EM do MemEye é a média de 4 rotações (0, 0,25, 0,5, 1), então não é binário e não recebe McNemar. "
       "Vitórias/derrotas/empates: perguntas em que a métrica da H2 v4 é maior / menor / igual à do outro sistema. "
       "Holm: 'p Holm (3 benchmarks)' corrige os 3 testes H2 v4 vs H3 v2 de cada modo e métrica; 'p Holm (todas as comparações)' corrige os mesmos 3 benchmarks dentro de cada comparação. "
       "Diferença mínima detectável (DMD) = (1,960 + 0,842)·DP das diferenças pareadas / √n (teste bilateral α = 0,05, poder 80 %).", "",
       "Fase 1: `full_context` e `dense_rag` (RAG denso); cada um é comparado com a H2 v4 nos dois modos.", ""]
for mode in MODES:
    out += [f"## Modo {mode}", ""]
    for name in ["acc", "EM sem viés", "strict", "F1"]:
        rows = [r for r in res if r["mode"] == mode and r["metric"] == name]
        if not rows: continue
        out += [f"### {rows[0]['bench'] if name in ('acc','F1') else 'memeye'} — {name}", "",
                "| Comparação (H2 v4 − X) | N | H2 v4 | X | Diferença | IC 95 % bootstrap | p permutação | p Holm (3 benchmarks) | p Holm (todas as comparações) | p McNemar | Vitórias / derrotas / empates | DMD |",
                "|---|---|---|---|---|---|---|---|---|---|---|---|"]

        for r in rows:
            out.append(f"| {r['bench']} vs {r['comp']} | {r['n']} | {r['mean_a']:.3f} | {r['mean_b']:.3f} | {f(r['diff'])} | "
                       f"[{f(r['lo'])}; {f(r['hi'])}] | {pf(r['p'])} | {pf(r.get('p_holm_bench'))} | {pf(r.get('p_holm_all'))} | {pf(r['mcnemar'])} | "
                       f"{r['wins']} / {r['losses']} / {r['ties']} | {r['mdd']:.3f} |")
        out.append("")
out += ["## Análise agregada dos três benchmarks, por modo", "",
        "Permutação estratificada: diferenças por pergunta padronizadas pelo DP das diferenças de cada benchmark e depois "
        "reunidas; troca de sinal por pergunta. Meta-análise de efeitos aleatórios (DerSimonian–Laird) sobre as diferenças "
        "médias brutas de cada benchmark (escalas diferentes: acc, EM, F1 — interpretar com cautela).", "",
        "| Modo | Comparação | Média padronizada | IC 95 % | p permutação estratificada | p Holm (2 modos, só vs H3) | Meta-análise RE: diferença | IC 95 % | p | τ² |",
        "|---|---|---|---|---|---|---|---|---|---|"]
for r in pooled:
    out.append(f"| {r['mode']} | H2 v4 − {r['comp']} | {f(r['z'])} | [{f(r['lo'])}; {f(r['hi'])}] | {pf(r['p'])} | {pf(r.get('p_holm_modes'))} | "
               f"{f(r['meta'])} | [{f(r['meta_lo'])}; {f(r['meta_hi'])}] | {pf(r['meta_p'])} | {r['tau2']:.4f} |")
json.dump(dict(rows=res, pooled=pooled), open(E / "significancia.json", "w"), ensure_ascii=False, indent=1, default=float)
(E / "significancia_tabelas.md").write_text("\n".join(out) + "\n")
print("\n".join(out))
