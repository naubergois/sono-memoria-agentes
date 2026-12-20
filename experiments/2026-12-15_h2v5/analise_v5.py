#!/usr/bin/env python3
"""Análise pré-registrada da H2 v5 (DESENHO-V5.md §7): v5 − H3 v2, 6 testes primários (3 benchmarks × rag/full), Holm sobre os 6,
TOST ±0,05, bootstrap pareado 10 000 (semente 20261212) + IC em 2 níveis, agregado por modo (permutação padronizada + DerSimonian–Laird,
Holm nos 2 modos), secundário factuais × "not answerable" no EMemBench. Só lê predições e métricas salvas; sem modelo.
Reaproveita, sem mudar, as funções estatísticas da amostra maior (analise_significancia.py, antes de `out = {}`).
Critério de sucesso (declarado antes): v5 melhor que H3 v2 em >= 1 teste primário com Holm < 0,05 E agregado full sem diferença negativa significativa após Holm."""
import json, math
from pathlib import Path
import numpy as np
from scipy import stats

E = Path(__file__).resolve().parent
MAIN = Path("/Users/naubergois/Projetos/sono-memoria-agentes/experiments")
AM = MAIN / "2026-12-13_amostra_maior"
g = {"__file__": str(AM / "analise_significancia.py"), "__name__": "helpers"}
exec(open(AM / "analise_significancia.py").read().split("out = {}")[0], g)
load0, compare, classify, holm, boot_ci, perm_p = g["load"], g["compare"], g["classify"], g["holm"], g["boot_ci"], g["perm_p"]
BENCH, MODES, METRIC, SEED, MARGIN, ZA = g["BENCH"], g["MODES"], g["METRIC"], g["SEED"], g["MARGIN"], g["ZA"]


def load(system, bench, mode):
    if system != "H2 v5":
        return load0(system, bench, mode)
    rows = {}
    dirs = [(f"seed{s}", E / f"emembench_s{s}" / f"sleep_{mode}") for s in (1, 2, 3, 4)] if bench == "emembench" else [("-", E / bench / f"sleep_{mode}")]
    for cl, d in dirs:
        for r in map(json.loads, open(d / "predictions.jsonl")):
            if bench == "emembench":
                k = (cl, r["id"], r["difficulty"]); r["_cl"] = cl; r["_na"] = str(r.get("gt", "")).strip().lower() == "not answerable"
            else:
                k = (r["task"], r["qa_index"]); r["_cl"] = r["task"]
            rows[k] = r
    return rows


def arrays(A_, B_, bench, mode, metric=None):
    A, C = load(A_, bench, mode), load(B_, bench, mode)
    keys = sorted(set(A) & set(C), key=str); mk = metric or METRIC[bench][0]
    return (np.array([float(A[k][mk]) for k in keys]), np.array([float(C[k][mk]) for k in keys]),
            np.array([A[k]["_cl"] for k in keys]), [A[k] for k in keys], keys)


out = {}
# ---------------- 1) verificação de dados e orçamento
exp_n = {"emembench": 650, "memeye": 371, "memgallery": 298}
out["verificacao_n"] = [dict(system="H2 v5", bench=b, mode=m, n=len(load("H2 v5", b, m)), expected=exp_n[b], ok=len(load("H2 v5", b, m)) == exp_n[b])
                        for b in BENCH for m in MODES]
out["pareamento"] = [dict(bench=b, mode=m, n_pares_v5_h3=len(arrays("H2 v5", "H3 v2", b, m)[0]), n_pares_v5_v4=len(arrays("H2 v5", "H2 v4", b, m)[0])) for b in BENCH for m in MODES]
am = json.load(open(AM / "analise_significancia.json"))
mem = []; custo = 0.0; rc = []
for bench in BENCH:
    st = fu = nc = nch3 = gen = gcap = anch = led = capcall = nrep = nproto = 0; caps_ok = budget_ok = True; fr = []; n_stores = 0
    for mode in ("rag", "full"):
        for cl, d in ([(f"s{s}", E / f"emembench_s{s}" / f"sleep_{mode}") for s in (1, 2, 3, 4)] if bench == "emembench" else [("-", E / bench / f"sleep_{mode}")]):
            m = json.load(open(d / "metrics.json")); custo += float(m.get("cost_usd") or 0)
            if mode == "full":   # a memória é a mesma do rag (cache); só verifica consistência de orçamento
                pass
            per = [m["memory_footprint_total"]["offline"]] if bench == "emembench" else [t["offline"] for t in m["per_task"].values()]
            if mode == "rag":
                for o in per:
                    n_stores += 1; st += o["stored_tokens"]; fu += o["full_tokens"]; caps_ok &= o["stored_tokens"] <= o["store_token_ceiling"]
                    budget_ok &= bool(o["budget_ok"]); nc += o["n_consolidation_calls"]; nch3 += o["h3_calls_budget"]; gcap += o["h3_gen_tokens_budget"]
                    gen += o["consolidation_gen_tokens_cap"] + o["anchor_tokens"] + o["ledger_tokens"]; capcall += o["n_caption_calls"]
                    anch += o["anchor_tokens"]; led += o["ledger_tokens"]; nrep += o["n_replay_calls"]; nproto += o["n_prototype_calls"]; fr.append(o["anchor_frac"])
    mem.append(dict(bench=bench, stored=st, full=fu, reducao=1 - st / fu, n_stores=n_stores, teto_ok=bool(caps_ok), budget_ok=bool(budget_ok), consol=nc, consol_h3=nch3,
                    gen=gen, gen_teto=gcap, caption=capcall, anchor_tokens=anch, ledger_tokens=led, replay_calls=nrep, proto_calls=nproto,
                    anchor_frac_min=min(fr), anchor_frac_max=max(fr), anchor_frac_mean=float(np.mean(fr))))
out["memoria_v5"] = mem
out["memoria_ref"] = [m for m in am["memoria"] if m.get("mode") == "rag" or m["system"] in ("dense_rag", "full_context")]
out["custo_usd_total"] = custo

# ---------------- 2) primários v5 − H3 v2
prim = []
for bench in BENCH:
    for mode in MODES:
        a, c, cl, rows, keys = arrays("H2 v5", "H3 v2", bench, mode)
        r = compare(a, c, cl, binary=(bench == "emembench"), cluster=True)
        r.update(bench=bench, mode=mode, metric=METRIC[bench][1], v4=float(arrays("H2 v4", "H3 v2", bench, mode)[0].mean())); prim.append(r)
for r, q in zip(prim, holm([r["p"] for r in prim])): r["p_holm6"] = q
for r, q in zip(prim, holm([r["p_tost"] for r in prim])): r["p_tost_holm6"] = q
for r in prim: r["classe"] = classify(r, r["p_holm6"])
out["primarios"] = prim
sec = []
for mode in MODES:
    a, c, cl, *_ = arrays("H2 v5", "H3 v2", "memeye", mode, "strict"); r = compare(a, c, cl, cluster=True); r.update(bench="memeye", mode=mode, metric="strict"); sec.append(r)
out["memeye_strict"] = sec


def pooled(A_, B_):
    res = []
    for mode in MODES:
        zs, raws = [], []
        for bench in BENCH:
            a, c, cl, *_ = arrays(A_, B_, bench, mode); d = a - c; raws.append(d); zs.append(d / d.std(ddof=1))
        z = np.concatenate(zs); rng = np.random.default_rng(SEED); p = perm_p(z, rng); lo, hi = boot_ci(z, rng)
        est = np.array([d.mean() for d in raws]); se = np.array([d.std(ddof=1) / math.sqrt(len(d)) for d in raws]); w = 1 / se**2
        fixed = (w * est).sum() / w.sum(); Q = (w * (est - fixed)**2).sum(); df = len(est) - 1
        tau2 = max(0.0, (Q - df) / (w.sum() - (w**2).sum() / w.sum())); wr = 1 / (se**2 + tau2); mu = (wr * est).sum() / wr.sum(); smu = math.sqrt(1 / wr.sum())
        rng2 = np.random.default_rng(SEED + 2); groups = []
        for bench, zz in zip(BENCH, zs):
            cl = arrays(A_, B_, bench, mode)[2]; groups.append([zz[cl == gg] for gg in sorted(set(cl))])
        reps = np.empty(3000)
        for b in range(3000):
            tot = cnt = 0
            for gs in groups:
                for gi in rng2.integers(0, len(gs), size=len(gs)):
                    x = gs[gi]; y = x[rng2.integers(0, len(x), size=len(x))]; tot += y.sum(); cnt += len(y)
            reps[b] = tot / cnt
        res.append(dict(mode=mode, z=float(z.mean()), lo=lo, hi=hi, p=p, meta=float(mu), meta_lo=float(mu - ZA * smu), meta_hi=float(mu + ZA * smu),
                        meta_p=float(2 * stats.norm.sf(abs(mu / smu))), tau2=float(tau2), c_lo=float(np.percentile(reps, 2.5)), c_hi=float(np.percentile(reps, 97.5)),
                        per_bench={b: float(d.mean()) for b, d in zip(BENCH, raws)}))
    for r, q in zip(res, holm([r["p"] for r in res])): r["p_holm_modos"] = q
    return res


out["agregado_v5_h3"] = pooled("H2 v5", "H3 v2")
out["agregado_v5_v4"] = pooled("H2 v5", "H2 v4")      # descritivo
# ---------------- 3) critério de sucesso (declarado antes)
agg_full = [r for r in out["agregado_v5_h3"] if r["mode"] == "full"][0]
crit1 = [r for r in prim if r["classe"] == "melhor"]
crit2_perda = agg_full["p_holm_modos"] < 0.05 and agg_full["z"] < 0
out["criterio"] = dict(c1_algum_primario_melhor=bool(crit1), primarios_melhores=[(r["bench"], r["mode"]) for r in crit1],
                       c2_perda_agregado_full=bool(crit2_perda), agregado_full_z=agg_full["z"], agregado_full_p_holm=agg_full["p_holm_modos"],
                       sucesso=bool(crit1 and not crit2_perda))
# ---------------- 4) secundário: factuais × "not answerable" (EMemBench)
fn = []
for mode in MODES:
    for other in ("H3 v2", "H2 v4"):
        a, c, cl, rows, keys = arrays("H2 v5", other, "emembench", mode); na = np.array([x["_na"] for x in rows])
        for lab, m_ in [("factual", ~na), ("not answerable", na)]:
            r = compare(a[m_], c[m_]); r.update(mode=mode, contra=other, grupo=lab); fn.append(r)
    a, c, cl, rows, keys = arrays("H2 v4", "H3 v2", "emembench", mode); na = np.array([x["_na"] for x in rows])
    for lab, m_ in [("factual", ~na), ("not answerable", na)]:
        r = compare(a[m_], c[m_]); r.update(mode=mode, contra="v4 − H3 (referência)", grupo=lab); fn.append(r)
out["factual_vs_na"] = fn
# ---------------- 5) descritivos: v5 − v4 (6 testes, Holm), v5 contra Fase 1 (12 testes, Holm), sensibilidades
vs4 = []
for bench in BENCH:
    for mode in MODES:
        a, c, cl, *_ = arrays("H2 v5", "H2 v4", bench, mode); r = compare(a, c, cl, cluster=True); r.update(bench=bench, mode=mode, metric=METRIC[bench][1]); vs4.append(r)
for r, q in zip(vs4, holm([r["p"] for r in vs4])): r["p_holm6"] = q
for r in vs4: r["classe"] = classify(r, r["p_holm6"])
out["v5_vs_v4"] = vs4
base = []
for bench in BENCH:
    for mode in MODES:
        for bl in ("dense_rag", "full_context"):
            a, c, cl, *_ = arrays("H2 v5", bl, bench, mode); r = compare(a, c, cl); r.update(bench=bench, mode=mode, baseline=bl); base.append(r)
for r, q in zip(base, holm([r["p"] for r in base])): r["p_holm12"] = q
out["v5_vs_fase1"] = base
sens = {"emembench_por_episodio": [], "por_tarefa": []}
for mode in MODES:
    a, c, cl, *_ = arrays("H2 v5", "H3 v2", "emembench", mode)
    for s in sorted(set(cl)):
        r = compare(a[cl == s], c[cl == s]); r.update(mode=mode, grupo=s); sens["emembench_por_episodio"].append(r)
    for bench in ("memeye", "memgallery"):
        a, c, cl, *_ = arrays("H2 v5", "H3 v2", bench, mode)
        for t in sorted(set(cl)):
            r = compare(a[cl == t], c[cl == t]); r.update(mode=mode, bench=bench, grupo=t); sens["por_tarefa"].append(r)
out["sensibilidade"] = sens
cons = []
for bench in BENCH:
    for mode in MODES:
        row = dict(bench=bench, mode=mode)
        for s in ("H2 v5", "H2 v4", "H3 v2", "dense_rag", "full_context"):
            rr = load(s, bench, mode); row[s] = dict(n=len(rr), mean=float(np.mean([float(x[METRIC[bench][0]]) for x in rr.values()])))
        cons.append(row)
out["consolidada"] = cons
json.dump(out, open(E / "analise_v5.json", "w"), ensure_ascii=False, indent=1, default=float)
print("ok", out["criterio"])
