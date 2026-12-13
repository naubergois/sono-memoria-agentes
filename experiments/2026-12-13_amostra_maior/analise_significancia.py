#!/usr/bin/env python3
"""Análise pré-registrada (DESENHO.md, seção 6) da rodada da amostra maior. Só lê predições e métricas salvas (sem modelo).
Bootstrap pareado e permutação com troca de sinal: 10 000 repetições, semente 20261212. Une o seed 1 do EMemBench (rodadas anteriores)."""
import json, math, sys
from pathlib import Path
import numpy as np
from scipy import stats

E = Path(__file__).resolve().parent; X = E.parent
P1, H3D, V4D = X / "2026-12-11_baselines_zero", X / "2026-12-11_h3_sumarizacao", X / "2026-12-12_h2v4_sono"
B, SEED, MARGIN = 10000, 20261212, 0.05
ZA, ZB = stats.norm.ppf(0.975), stats.norm.ppf(0.80)
BENCH, MODES = ["emembench", "memeye", "memgallery"], ["rag", "full"]
METRIC = {"emembench": ("score", "acurácia"), "memeye": ("em", "EM sem viés"), "memgallery": ("f1", "F1")}
SYS_DIR = {"H2 v4": ("sleep_{m}", "sono"), "H3 v2": ("summ_{m}", "sum")}


def run_dirs(system, bench, mode):
    """lista de (cluster, pasta) onde estão as predições do sistema"""
    name = {"H2 v4": f"sleep_{mode}", "H3 v2": f"summ_{mode}", "dense_rag": "dense_rag", "full_context": "full_context"}[system]
    if bench == "emembench":
        old = {"H2 v4": V4D / "emembench" / name, "H3 v2": H3D / "emembench" / name}.get(system, P1 / "emembench" / name)
        return [("seed1", old)] + [(f"seed{s}", E / f"emembench_s{s}" / name) for s in (2, 3, 4)]
    return [("-", E / bench / name)]


def load(system, bench, mode):
    rows = {}
    for cl, d in run_dirs(system, bench, mode):
        for r in map(json.loads, open(d / "predictions.jsonl")):
            if bench == "emembench":
                k = (cl, r["id"], r["difficulty"]); r["_cl"] = cl
                r["_na"] = str(r.get("gt", "")).strip().lower() == "not answerable"
            else:
                k = (r["task"], r["qa_index"]); r["_cl"] = r["task"]
            rows[k] = r
    return rows


def boot_ci(d, rng, lvl=95):
    idx = rng.integers(0, len(d), size=(B, len(d))); m = d[idx].mean(axis=1)
    a = (100 - lvl) / 2
    return float(np.percentile(m, a)), float(np.percentile(m, 100 - a))


def perm_p(d, rng):
    obs = abs(d.mean()); signs = rng.choice([-1.0, 1.0], size=(B, len(d)))
    return float((np.sum(np.abs((signs * d).mean(axis=1)) >= obs - 1e-12) + 1) / (B + 1))


def cluster_boot(d, cl, rng):
    """bootstrap em dois níveis: reamostra grupos (cenário/episódio) e depois perguntas dentro de cada grupo"""
    groups = [d[cl == c] for c in sorted(set(cl))]; k = len(groups)
    out = np.empty(B)
    for b in range(B):
        sel = rng.integers(0, k, size=k); tot = 0.0; cnt = 0
        for g in sel:
            x = groups[g]; y = x[rng.integers(0, len(x), size=len(x))]; tot += y.sum(); cnt += len(y)
        out[b] = tot / cnt
    return float(np.percentile(out, 2.5)), float(np.percentile(out, 97.5)), k


def tost(diff, se):
    pa = 1 - stats.norm.cdf((diff + MARGIN) / se); pb = stats.norm.cdf((diff - MARGIN) / se)
    return float(max(pa, pb))


def holm(ps):
    ps = np.asarray(ps, float); order = np.argsort(ps); m = len(ps); adj = np.empty(m); run = 0.0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, (m - rank) * ps[i])); adj[i] = run
    return adj.tolist()


def compare(a, b, cl=None, binary=False, seed=SEED, cluster=False):
    d = a - b; n = len(d); rng = np.random.default_rng(seed)
    lo, hi = boot_ci(d, rng); lo90, hi90 = boot_ci(d, rng, 90)
    sd = float(d.std(ddof=1)) if n > 1 else 0.0
    p = perm_p(d, rng) if np.any(d != 0) else 1.0
    se = sd / math.sqrt(n) if sd > 0 else 1e-9
    w, l = int((d > 1e-12).sum()), int((d < -1e-12).sum())
    r = dict(n=n, mean_a=float(a.mean()), mean_b=float(b.mean()), diff=float(d.mean()), lo=lo, hi=hi, lo90=lo90, hi90=hi90,
             p=p, sd=sd, mdd=(ZA + ZB) * sd / math.sqrt(n), wins=w, losses=l, ties=n - w - l,
             p_tost=tost(float(d.mean()), se), mcnemar=float(stats.binomtest(w, w + l, 0.5).pvalue) if (w + l) else 1.0)
    if cluster and cl is not None:
        clo, chi, k = cluster_boot(d, np.asarray(cl), np.random.default_rng(seed + 1))
        r.update(c_lo=clo, c_hi=chi, k=k)
    return r


def classify(r, p_adj):
    if p_adj < 0.05: return "melhor" if r["diff"] > 0 else "pior"
    if r["lo"] >= -MARGIN and r["hi"] <= MARGIN: return "equivalente"
    return "inconclusivo"


def arrays(sysA, sysB, bench, mode, metric=None):
    A, C = load(sysA, bench, mode), load(sysB, bench, mode)
    keys = sorted(set(A) & set(C), key=str)
    mk = metric or METRIC[bench][0]
    a = np.array([float(A[k][mk]) for k in keys]); c = np.array([float(C[k][mk]) for k in keys])
    return a, c, np.array([A[k]["_cl"] for k in keys]), [A[k] for k in keys], keys, len(A), len(C)


out = {}
# ------------------------------------------------------------------ 1) verificação
verif = []
exp_n = {"emembench": 650, "memeye": 371, "memgallery": 298}
for system in ["H2 v4", "H3 v2", "dense_rag", "full_context"]:
    for bench in BENCH:
        for mode in (MODES if system in ("H2 v4", "H3 v2") else ["-"]):
            rows = load(system, bench, "rag" if mode == "-" else mode)
            nq = len(rows)
            ok_full = {"memeye": 96, "memgallery": 60}.get(bench, exp_n[bench]) if system == "full_context" else exp_n[bench]
            verif.append(dict(system=system, bench=bench, mode=mode, n=nq, expected=ok_full, ok=(nq == ok_full)))
out["verificacao_n"] = verif

# orçamento e redução de memória
def offline_of(d, bench):
    m = json.load(open(d / "metrics.json"))
    return m, (m["memory_footprint_total"].get("offline") if bench == "emembench" else m["offline_cost_total"])

mem = []
for bench in BENCH:
    for system in ["H2 v4", "H3 v2"]:
        for mode in MODES:
            st = fu = nc = nch3 = gen = key = gcap = cap = 0; budget_ok = True; n_ok = 0; n_stores = 0; caps_ok = True
            for cl, d in run_dirs(system, bench, mode):
                m, off = offline_of(d, bench)
                if bench == "emembench":
                    per = [off]
                else:
                    per = [t["offline"] for t in m["per_task"].values()]
                for o in per:
                    n_stores += 1
                    st += o["stored_tokens"]; fu += o["full_tokens"]
                    ceil = o["store_token_ceiling"]; caps_ok &= o["stored_tokens"] <= ceil
                    cap += o["n_caption_calls"]
                    nc += o["n_consolidation_calls"]; gen += o["consolidation_gen_tokens"] + (o.get("key_tokens") or 0)
                    if system == "H2 v4":
                        budget_ok &= bool(o.get("budget_ok", True)); nch3 += o["h3_calls_budget"]; gcap += o["h3_gen_tokens_budget"]
            mem.append(dict(bench=bench, system=system, mode=mode, stored=st, full=fu, reducao=1 - st / fu, n_stores=n_stores,
                            teto_ok=bool(caps_ok), budget_ok=bool(budget_ok), consol=nc, consol_h3=nch3, gen=gen, gen_teto=gcap, caption=cap))
    for system in ["dense_rag", "full_context"]:
        tk = 0
        for cl, d in run_dirs(system, bench, "rag"):
            tk += json.load(open(d / "metrics.json"))["memory_footprint_total"]["tokens"]
        mem.append(dict(bench=bench, system=system, mode="-", stored=tk))
out["memoria"] = mem

# reprodutibilidade: perguntas antigas reexecutadas
repro = []
for bench, oldp in [("memeye", lambda s, m: (V4D if s == "H2 v4" else H3D) / "memeye" / (f"sleep_{m}" if s == "H2 v4" else f"summ_{m}")),
                    ("memgallery", lambda s, m: (V4D / "memgallery" / f"sleep_{m}") if s == "H2 v4" else (H3D / "v1" / "memgallery" / f"summ_{m}"))]:
    for s in ["H2 v4", "H3 v2"]:
        for m in MODES:
            new = load(s, bench, m); old = {(r["task"], r["qa_index"]): r for r in map(json.loads, open(oldp(s, m) / "predictions.jsonl"))}
            mk = METRIC[bench][0]; same = sum(abs(float(new[k][mk]) - float(old[k][mk])) < 1e-9 for k in old); 
            repro.append(dict(bench=bench, system=s, mode=m, n_old=len(old), identicas=same,
                              media_antiga=float(np.mean([float(old[k][mk]) for k in old])), media_nova=float(np.mean([float(new[k][mk]) for k in old]))))
out["reprodutibilidade"] = repro

# ------------------------------------------------------------------ 2) testes primários (H2 v4 − H3 v2)
prim = []
for bench in BENCH:
    for mode in MODES:
        a, c, cl, rows, keys, na, nc_ = arrays("H2 v4", "H3 v2", bench, mode)
        r = compare(a, c, cl, binary=(bench == "emembench"), cluster=True)
        r.update(bench=bench, mode=mode, metric=METRIC[bench][1]); prim.append(r)
for r, q in zip(prim, holm([r["p"] for r in prim])): r["p_holm6"] = q
for r, q in zip(prim, holm([r["p_tost"] for r in prim])): r["p_tost_holm6"] = q
for mode in MODES:
    rows_ = [r for r in prim if r["mode"] == mode]
    for r, q in zip(rows_, holm([r["p"] for r in rows_])): r["p_holm_modo"] = q
for r in prim:
    r["classe"] = classify(r, r["p_holm6"])
    r["equiv_tost90"] = bool(r["lo90"] >= -MARGIN and r["hi90"] <= MARGIN)
out["primarios"] = prim
# secundária: MemEye strict
sec = []
for mode in MODES:
    a, c, cl, rows, keys, *_ = arrays("H2 v4", "H3 v2", "memeye", mode, "strict")
    r = compare(a, c, cl, binary=True, cluster=True); r.update(bench="memeye", mode=mode, metric="strict"); sec.append(r)
out["secundarios_memeye_strict"] = sec

# ------------------------------------------------------------------ 3) agregado
pooled = []
for mode in MODES:
    zs, raws, ids = [], [], []
    for bench in BENCH:
        a, c, cl, *_ = arrays("H2 v4", "H3 v2", bench, mode); d = a - c
        raws.append(d); zs.append(d / d.std(ddof=1))
    z = np.concatenate(zs); rng = np.random.default_rng(SEED)
    p = perm_p(z, rng); lo, hi = boot_ci(z, rng)
    est = np.array([d.mean() for d in raws]); se = np.array([d.std(ddof=1) / math.sqrt(len(d)) for d in raws])
    w = 1 / se**2; fixed = (w * est).sum() / w.sum(); Q = (w * (est - fixed)**2).sum(); df = len(est) - 1
    tau2 = max(0.0, (Q - df) / (w.sum() - (w**2).sum() / w.sum()))
    wr = 1 / (se**2 + tau2); mu = (wr * est).sum() / wr.sum(); smu = math.sqrt(1 / wr.sum())
    # sensibilidade: bootstrap em dois níveis dentro de cada benchmark, z fixo
    rng2 = np.random.default_rng(SEED + 2); groups = []
    for bench, zz in zip(BENCH, zs):
        a, c, cl, *_ = arrays("H2 v4", "H3 v2", bench, mode)
        groups.append([zz[cl == g] for g in sorted(set(cl))])
    reps = np.empty(3000)
    for b in range(3000):
        tot = cnt = 0
        for gs in groups:
            for g in rng2.integers(0, len(gs), size=len(gs)):
                x = gs[g]; y = x[rng2.integers(0, len(x), size=len(x))]; tot += y.sum(); cnt += len(y)
        reps[b] = tot / cnt
    pooled.append(dict(mode=mode, z=float(z.mean()), lo=lo, hi=hi, p=p, meta=float(mu), meta_lo=float(mu - ZA * smu), meta_hi=float(mu + ZA * smu),
                       meta_p=float(2 * stats.norm.sf(abs(mu / smu))), tau2=float(tau2), Q=float(Q),
                       c_lo=float(np.percentile(reps, 2.5)), c_hi=float(np.percentile(reps, 97.5)),
                       per_bench={b: float(d.mean()) for b, d in zip(BENCH, raws)}))
for r, q in zip(pooled, holm([r["p"] for r in pooled])): r["p_holm_modos"] = q
out["agregado"] = pooled

# ------------------------------------------------------------------ 4) sensibilidade
sens = {"emembench_por_episodio": [], "emembench_factual_vs_na": [], "por_tarefa": []}
for mode in MODES:
    a, c, cl, rows, keys, *_ = arrays("H2 v4", "H3 v2", "emembench", mode)
    for s in sorted(set(cl)):
        m_ = cl == s; r = compare(a[m_], c[m_]); r.update(mode=mode, grupo=s); sens["emembench_por_episodio"].append(r)
    na = np.array([x["_na"] for x in rows])
    for lab, m_ in [("factual", ~na), ("não respondível", na)]:
        r = compare(a[m_], c[m_]); r.update(mode=mode, grupo=lab); sens["emembench_factual_vs_na"].append(r)
    for bench in ["memeye", "memgallery"]:
        a, c, cl, *_ = arrays("H2 v4", "H3 v2", bench, mode)
        for t in sorted(set(cl)):
            m_ = cl == t; r = compare(a[m_], c[m_]); r.update(mode=mode, bench=bench, grupo=t); sens["por_tarefa"].append(r)
out["sensibilidade"] = sens

# ------------------------------------------------------------------ 5) tabela consolidada (sistemas e baselines)
cons = []
for bench in BENCH:
    for mode in MODES:
        row = dict(bench=bench, mode=mode, metric=METRIC[bench][1])
        for s in ["H2 v4", "H3 v2", "dense_rag", "full_context"]:
            rows_ = load(s, bench, mode); mk = METRIC[bench][0]
            row[s] = dict(n=len(rows_), mean=float(np.mean([float(r[mk]) for r in rows_.values()])))
        cons.append(row)
out["consolidada"] = cons
base = []
for sysx in ["H2 v4", "H3 v2"]:
    for bench in BENCH:
        for mode in MODES:
            for bl in ["dense_rag", "full_context"]:
                a, c, cl, *_ = arrays(sysx, bl, bench, mode)
                r = compare(a, c, cl); r.update(sistema=sysx, bench=bench, mode=mode, baseline=bl, metric=METRIC[bench][1]); base.append(r)
    fam = [r for r in base if r["sistema"] == sysx]
    for r, q in zip(fam, holm([r["p"] for r in fam])): r["p_holm12"] = q
out["contra_baselines"] = base
json.dump(out, open(E / "analise_significancia.json", "w"), ensure_ascii=False, indent=1, default=float)
print("ok", len(prim), len(base))
