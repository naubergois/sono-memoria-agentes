#!/usr/bin/env python3
"""Análise pré-registrada da T1 da nova tese (DESENHO-NOVA-TESE.md §6-§7). Só lê predições e métricas salvas; sem modelo.
Reaproveita, sem mudar, as funções estatísticas da amostra maior (analise_significancia.py, antes de `out = {}`).
Primário: FULL − H3 v2, rag, 3 benchmarks, Holm sobre 3. Segurança: EMemBench full, FULL − H3 v2 (família de 1).
Abstenção: acurácia "not answerable" de FULL contra C0/C1 (rag) e C1 (full) — M2 e M4 isolados não fazem parte da T1."""
import json, math
from pathlib import Path
import numpy as np
from scipy import stats

E = Path(__file__).resolve().parent
MAIN = Path("/Users/naubergois/Projetos/sono-memoria-agentes/experiments")
AM = MAIN / "2026-12-13_amostra_maior"
g = {"__file__": str(AM / "analise_significancia.py"), "__name__": "helpers"}
exec(open(AM / "analise_significancia.py").read().split("out = {}")[0], g)
load0, compare, classify, holm = g["load"], g["compare"], g["classify"], g["holm"]
boot_ci, perm_p = g["boot_ci"], g["perm_p"]
BENCH, MODES, METRIC, SEED, MARGIN, ZA = g["BENCH"], g["MODES"], g["METRIC"], g["SEED"], g["MARGIN"], g["ZA"]
NT_SYS = ("C0", "C1", "FULL")
EXP_N = {"emembench": 650, "memeye": 371, "memgallery": 298}


def nt_dir(system, bench, mode, s=None):
    if bench == "emembench":
        return E / f"emembench_s{s}" / f"nt_{mode}_{system}"
    return E / bench / f"nt_{mode}_{system}"


def load(system, bench, mode):
    if system == "H2 v5":
        V5 = Path("/Users/naubergois/Projetos/sono-memoria-agentes-v5/experiments/2026-12-15_h2v5")
        rows = {}
        dirs = [(f"seed{s_}", V5 / f"emembench_s{s_}" / f"sleep_{mode}") for s_ in (1, 2, 3, 4)] if bench == "emembench" else [("-", V5 / bench / f"sleep_{mode}")]
        for cl, d in dirs:
            for r in map(json.loads, open(d / "predictions.jsonl")):
                if bench == "emembench":
                    k = (cl, r["id"], r["difficulty"]); r["_cl"] = cl; r["_na"] = str(r.get("gt", "")).strip().lower() == "not answerable"
                else:
                    k = (r["task"], r["qa_index"]); r["_cl"] = r["task"]
                rows[k] = r
        return rows
    if system not in NT_SYS:
        return load0(system, bench, mode)
    rows = {}
    dirs = [(f"seed{s}", nt_dir(system, bench, mode, s)) for s in (1, 2, 3, 4)] if bench == "emembench" else [("-", nt_dir(system, bench, mode))]
    for cl, d in dirs:
        f = d / "predictions.jsonl"
        if not f.exists():
            continue
        for r in map(json.loads, open(f)):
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


def mean_of(system, bench, mode):
    rr = load(system, bench, mode)
    return len(rr), (float(np.mean([float(x[METRIC[bench][0]]) for x in rr.values()])) if rr else None)


def pooled(A_, B_, modes):
    res = []
    for mode in modes:
        zs, raws, cls = [], [], []
        for bench in BENCH:
            a, c, cl, *_ = arrays(A_, B_, bench, mode); d = a - c; raws.append(d); zs.append(d / d.std(ddof=1)); cls.append(cl)
        z = np.concatenate(zs); rng = np.random.default_rng(SEED); p = perm_p(z, rng); lo, hi = boot_ci(z, rng)
        est = np.array([d.mean() for d in raws]); se = np.array([d.std(ddof=1) / math.sqrt(len(d)) for d in raws]); w = 1 / se**2
        fixed = (w * est).sum() / w.sum(); Q = (w * (est - fixed)**2).sum(); df = len(est) - 1
        tau2 = max(0.0, (Q - df) / (w.sum() - (w**2).sum() / w.sum())); wr = 1 / (se**2 + tau2); mu = (wr * est).sum() / wr.sum(); smu = math.sqrt(1 / wr.sum())
        res.append(dict(mode=mode, z=float(z.mean()), lo=lo, hi=hi, p=p, meta=float(mu), meta_lo=float(mu - ZA * smu), meta_hi=float(mu + ZA * smu),
                        meta_p=float(2 * stats.norm.sf(abs(mu / smu))), tau2=float(tau2), per_bench={b: float(d.mean()) for b, d in zip(BENCH, raws)}))
    return res


out = {}
# ---------------- 0) verificação de dados
ver = []
for sysn in NT_SYS:
    for bench in BENCH:
        for mode in MODES:
            n = len(load(sysn, bench, mode))
            if n or (sysn != "C0" and mode == "full" and bench == "emembench"):
                ver.append(dict(system=sysn, bench=bench, mode=mode, n=n, expected=EXP_N[bench], ok=n == EXP_N[bench]))
out["verificacao_n"] = ver
pair = []
for bench in BENCH:
    for mode in MODES:
        for s in NT_SYS:
            if len(load(s, bench, mode)):
                for ref in ("H3 v2", "H2 v4", "H2 v5", "dense_rag", "full_context"):
                    try:
                        pair.append(dict(bench=bench, mode=mode, system=s, ref=ref, n_pares=len(arrays(s, ref, bench, mode)[0]), n_ref=len(load(ref, bench, mode))))
                    except Exception as e:
                        pair.append(dict(bench=bench, mode=mode, system=s, ref=ref, erro=str(e)[:80]))
out["pareamento"] = pair

# ---------------- 1) primários FULL − H3 v2 (rag, 3 testes, Holm)
prim = []
for bench in BENCH:
    a, c, cl, *_ = arrays("FULL", "H3 v2", bench, "rag")
    r = compare(a, c, cl, binary=(bench == "emembench"), cluster=True); r.update(bench=bench, mode="rag", metric=METRIC[bench][1])
    for s in ("C0", "C1"):
        r[s] = mean_of(s, bench, "rag")[1]
    prim.append(r)
for r, q in zip(prim, holm([r["p"] for r in prim])): r["p_holm3"] = q
for r, q in zip(prim, holm([r["p_tost"] for r in prim])): r["p_tost_holm3"] = q
for r in prim: r["classe"] = classify(r, r["p_holm3"])
out["primarios"] = prim

# ---------------- 2) segurança: EMemBench full, FULL − H3 v2 (família de 1)
a, c, cl, *_ = arrays("FULL", "H3 v2", "emembench", "full")
saf = compare(a, c, cl, binary=True, cluster=True); saf.update(bench="emembench", mode="full")
saf["p_holm1"] = saf["p"]; saf["classe"] = classify(saf, saf["p_holm1"])
for s in ("C1",):
    saf[s] = mean_of(s, "emembench", "full")[1]
out["seguranca_emembench_full"] = saf

# ---------------- 3) imposto de reserva: C0 − H3 e C1 − H3 (descritivo)
tax = []
for s in ("C0", "C1"):
    for bench in BENCH:
        for mode in ("rag", "full"):
            if len(load(s, bench, mode)):
                a, c, cl, *_ = arrays(s, "H3 v2", bench, mode); r = compare(a, c, cl, cluster=True); r.update(system=s, bench=bench, mode=mode); tax.append(r)
out["imposto_reserva"] = tax
# FULL contra C0/C1 (descritivo)
fc = []
for s in ("C0", "C1"):
    for bench in BENCH:
        for mode in ("rag", "full"):
            if len(load(s, bench, mode)) and len(load("FULL", bench, mode)):
                a, c, cl, *_ = arrays("FULL", s, bench, mode); r = compare(a, c, cl, cluster=True); r.update(contra=s, bench=bench, mode=mode); fc.append(r)
out["full_vs_controles"] = fc

# ---------------- 4) abstenção: EMemBench "not answerable" e factuais
abst = []
for mode, ctrls in (("rag", ("C0", "C1")), ("full", ("C1",))):
    for s in ctrls:
        a, c, cl, rows, keys = arrays("FULL", s, "emembench", mode); na = np.array([x["_na"] for x in rows])
        for lab, m_ in [("not answerable", na), ("factual", ~na)]:
            r = compare(a[m_], c[m_], cl[m_], cluster=True); r.update(mode=mode, contra=s, grupo=lab, n_na=int(na.sum())); abst.append(r)
fams = [r for r in abst if r["grupo"] == "not answerable"]
for r, q in zip(fams, holm([r["p"] for r in fams])): r["p_holm_abst"] = q
out["abstencao_full_vs_controles"] = abst
abst_h3 = []
for mode in ("rag", "full"):
    for s in ("FULL", "C0", "C1", "H2 v4", "H2 v5"):
        if len(load(s, "emembench", mode)):
            a, c, cl, rows, keys = arrays(s, "H3 v2", "emembench", mode); na = np.array([x["_na"] for x in rows])
            for lab, m_ in [("not answerable", na), ("factual", ~na)]:
                r = compare(a[m_], c[m_]); r.update(mode=mode, system=s, grupo=lab, contra="H3 v2", n_na=int(na.sum())); abst_h3.append(r)
out["abstencao_vs_h3_descritivo"] = abst_h3
# nível absoluto em NA e factuais
lvl = []
for mode in ("rag", "full"):
    for s in ("H3 v2", "C0", "C1", "FULL", "H2 v5"):
        rr = load(s, "emembench", mode)
        if rr:
            na = [float(x["score"]) for x in rr.values() if x.get("_na", str(x.get("gt", "")).strip().lower() == "not answerable")]
            fa = [float(x["score"]) for x in rr.values() if not x.get("_na", str(x.get("gt", "")).strip().lower() == "not answerable")]
            lvl.append(dict(mode=mode, system=s, n_na=len(na), acc_na=float(np.mean(na)), n_fact=len(fa), acc_fact=float(np.mean(fa))))
out["niveis_abstencao"] = lvl

# ---------------- 5) agregado padronizado (secundário) FULL − H3 v2
out["agregado_full_h3_rag"] = pooled("FULL", "H3 v2", ["rag"])

# ---------------- 6) orçamento e contexto
bud = []
for sysn in NT_SYS:
    for bench in BENCH:
        for mode in ("rag", "full"):
            dirs = ([nt_dir(sysn, bench, mode, s) for s in (1, 2, 3, 4)] if bench == "emembench" else [nt_dir(sysn, bench, mode)])
            st = fu = nc = nch3 = gen = gcap = led = tag = arch = miss = 0; ok = True; stores = 0; seen = set(); ctx_viol = n_ctx = 0; n_q_img = 0
            n_reread = 0; n_ev = 0; n_trim = 0; ctxs = []; bqs = []; wall = 0.0; cost = 0.0; lats = []; ptoks = []; drops = 0
            found = False
            for d in dirs:
                if not (d / "metrics.json").exists():
                    continue
                found = True
                m = json.load(open(d / "metrics.json")); wall += m["wall_clock_s"]; cost += float(m.get("cost_usd") or 0)
                if bench == "emembench":
                    per = [m["by_difficulty"][k]["footprint"]["offline"] for k in m["by_difficulty"]]
                else:
                    per = [t["offline"] for t in m["per_task"].values()]
                if mode == "rag":       # memória é a mesma no full (cache); conta só no rag
                    for o in per:
                        stores += 1; st += o["stored_tokens"]; fu += o["full_tokens"]; ok &= bool(o["budget_ok"]) and o["stored_tokens"] <= o["store_token_ceiling"]
                        nc += o["n_consolidation_calls"]; nch3 += o["h3_calls_budget"]; gcap += o["h3_gen_tokens_budget"]
                        gen += o["consolidation_gen_tokens_cap"] + o["ledger_tokens"] + o["tags_tokens"]
                        led += o["ledger_tokens"]; tag += o["tags_tokens"]; arch += o["archive_tokens"]; miss += o["n_ref_cache_miss"]
                for r in map(json.loads, open(d / "predictions.jsonl")):
                    cx = r.get("context") or {}
                    nt = cx.get("nt") or {}
                    if nt.get("ctx_le_Bq") is not None:
                        n_ctx += 1; ctx_viol += int(not nt["ctx_le_Bq"])
                    n_q_img += int(cx.get("images_in_context", 0) > 0); n_reread += len(nt.get("reread") or []); n_ev += int(bool(nt.get("evidence")))
                    n_trim += int(nt.get("trimmed_for_Bq", 0) > 0); drops += int(cx.get("dropped_units", 0) > 0)
                    ctxs.append(cx.get("est_context_tokens", 0))
                    if nt.get("B_q") is not None: bqs.append(nt["B_q"])
                    lats.append(r["latency_s"] if "latency_s" in r else r.get("call_latency_s", 0.0))
                    if "call_prompt_tokens" in r: ptoks.append(r["call_prompt_tokens"])
                    elif r.get("calls"): ptoks.append(float(np.mean([c["prompt_tokens"] for c in r["calls"]])))
            if found:
                bud.append(dict(system=sysn, bench=bench, mode=mode, stores=stores, stored=st, full=fu, reducao=(1 - st / fu) if fu else None, budget_ok=bool(ok),
                                consol=nc, consol_h3=nch3, gen=gen, gen_teto=gcap, ledger=led, tags=tag, archive=arch, ref_cache_miss=miss,
                                n_ctx_checked=n_ctx, ctx_gt_Bq=ctx_viol, ctx_mean=float(np.mean(ctxs)) if ctxs else None, bq_mean=float(np.mean(bqs)) if bqs else None,
                                q_with_reread_imgs=n_q_img, n_reread=n_reread, q_with_evidence=n_ev, q_trimmed_Bq=n_trim, q_dropped_full=drops,
                                lat_mean_s=float(np.mean(lats)) if lats else None, prompt_tokens_mean=float(np.mean(ptoks)) if ptoks else None,
                                wall_s=wall, cost_usd=cost, n_q=len(ctxs)))
out["orcamento"] = bud
# referência H3 v2: contexto médio e latência
ref = []
for bench in BENCH:
    for mode in MODES:
        dirs = ([(MAIN / "2026-12-11_h3_sumarizacao" / "emembench" / f"summ_{mode}")] + [AM / f"emembench_s{s}" / f"summ_{mode}" for s in (2, 3, 4)]) if bench == "emembench" else [AM / bench / f"summ_{mode}"]
        ctxs, lats, pt = [], [], []
        for d in dirs:
            for r in map(json.loads, open(d / "predictions.jsonl")):
                ctxs.append((r.get("context") or {}).get("est_context_tokens", 0))
                lats.append(r["latency_s"] if "latency_s" in r else r.get("call_latency_s", 0.0))
        ref.append(dict(system="H3 v2", bench=bench, mode=mode, ctx_mean=float(np.mean(ctxs)), lat_mean_s=float(np.mean(lats)), n=len(ctxs)))
out["contexto_h3"] = ref

# ---------------- 7) mecanismos: uso (descritivo, das predições do FULL)
mech = []
for bench in BENCH:
    for mode in ("rag", "full"):
        rows = load("FULL", bench, mode)
        if not rows:
            continue
        cnt = dict(bench=bench, mode=mode, n=len(rows), evidence=0, probe_no_record=0, probe_lost=0, source_check=0, reread_q=0, reread_units=0, reread_imgs=0,
                   units_in_ctx_mean=0.0, trimmed=0)
        for r in rows.values():
            cx = r.get("context") or {}; nt = cx.get("nt") or {}
            ev = nt.get("evidence") or ""
            cnt["evidence"] += int(bool(ev)); cnt["probe_no_record"] += int("no record of" in ev); cnt["probe_lost"] += int("seen but not kept" in ev)
            cnt["source_check"] += int(bool(nt.get("source_check")))
            rr = nt.get("reread") or []; cnt["reread_q"] += int(len(rr) > 0); cnt["reread_units"] += len(rr); cnt["reread_imgs"] += int(nt.get("n_reread_images") or 0)
            cnt["units_in_ctx_mean"] += cx.get("units_in_context", 0); cnt["trimmed"] += int(nt.get("trimmed_for_Bq", 0) > 0)
        cnt["units_in_ctx_mean"] /= len(rows); mech.append(cnt)
out["uso_mecanismos"] = mech
# ledgers por tarefa
led = []
for sysn in NT_SYS:
    for bench in BENCH:
        dirs = ([nt_dir(sysn, bench, "rag", s) for s in (1, 2, 3, 4)] if bench == "emembench" else [nt_dir(sysn, bench, "rag")])
        per = []
        for d in dirs:
            if (d / "metrics.json").exists():
                m = json.load(open(d / "metrics.json"))
                per += [m["by_difficulty"][k]["footprint"]["offline"] for k in m["by_difficulty"]] if bench == "emembench" else [t["offline"] for t in m["per_task"].values()]
        if per:
            led.append(dict(system=sysn, bench=bench, n_tasks=len(per), ledger_complete=sum(bool(o.get("ledger_complete")) for o in per),
                            tags_dropped=sum(o.get("tags_dropped", 0) for o in per), n_lines=sum(o.get("n_lines", 0) for o in per),
                            tag_counts={k: sum(o.get("tag_counts", {}).get(k, 0) for o in per) for k in ("V", "T", "VT", "I")},
                            archive_units=sum(o.get("archive_units", 0) for o in per), archive_images=sum(o.get("archive_images", 0) for o in per),
                            pointer_fallback=sum(o.get("n_pointer_fallback", 0) for o in per), notes_trimmed=sum(o.get("n_notes_trimmed", 0) for o in per),
                            notes_tokens=sum(o.get("notes_tokens", 0) for o in per), stored=sum(o["stored_tokens"] for o in per)))
out["ledger_tags"] = led

# ---------------- 8) critério pré-registrado e condicionais
c_i = any(r["classe"] == "melhor" for r in prim)
c_ii = not any(r["classe"] == "pior" for r in prim)
c_iii = saf["classe"] != "pior"
rag_b = [b for b in bud if b["mode"] == "rag"]
c_iv_budget = all(b["budget_ok"] for b in bud) and all(b["reducao"] >= 0.40 for b in rag_b)
c_iv_ctx = all(b["ctx_gt_Bq"] == 0 for b in bud)
c_iv = c_iv_budget and c_iv_ctx
refuted = all(r["classe"] in ("equivalente", "pior") for r in prim)
# abstenção: melhora significativa FULL vs controle e não inferior em factuais (H-M2/H-M4) -- só FULL na T1
abst_ok = any(r.get("p_holm_abst", 1) < 0.05 and r["diff"] > 0 for r in fams)
out["criterio"] = dict(i_algum_primario_melhor=bool(c_i), primarios_melhores=[r["bench"] for r in prim if r["classe"] == "melhor"],
                       ii_nenhum_primario_pior=bool(c_ii), iii_emembench_full_nao_pior=bool(c_iii), iv_orcamento=bool(c_iv_budget), iv_contexto_le_Bq=bool(c_iv_ctx),
                       apoiada=bool(c_i and c_ii and c_iii and c_iv), refutada=bool(refuted),
                       classes_primarios={r["bench"]: r["classe"] for r in prim}, classe_seguranca=saf["classe"], abstencao_melhora_significativa=bool(abst_ok))
c1h3 = []
for bench in BENCH:
    a, c, cl, *_ = arrays("C1", "H3 v2", bench, "rag"); r = compare(a, c, cl, cluster=True); r.update(bench=bench); c1h3.append(r)
for r, q in zip(c1h3, holm([r["p"] for r in c1h3])): r["p_holm3"] = q
for r in c1h3: r["classe"] = classify(r, r["p_holm3"])
out["c1_vs_h3_rag"] = c1h3
c1_null = all(r["classe"] in ("equivalente", "pior") for r in c1h3)
out["condicionais"] = dict(full_pior_ou_equivalente_em_todos=bool(refuted), c1_pior_ou_equivalente_em_todos=bool(c1_null),
                           t3_t4_bloqueados=bool(refuted and c1_null))
# comparadores descritivos
cons = []
for bench in BENCH:
    for mode in MODES:
        row = dict(bench=bench, mode=mode)
        for s in ("H3 v2", "H2 v4", "H2 v5", "dense_rag", "full_context", "C0", "C1", "FULL"):
            try:
                n, mu = mean_of(s, bench, mode)
                if n: row[s] = dict(n=n, mean=mu)
            except Exception:
                pass
        cons.append(row)
out["consolidada"] = cons
# fração do hiato H3 -> dense_rag fechada (descritivo), rag
gap = []
for bench in BENCH:
    h = mean_of("H3 v2", bench, "rag")[1]; dn = mean_of("dense_rag", bench, "rag")[1]; f = mean_of("FULL", bench, "rag")[1]
    gap.append(dict(bench=bench, h3=h, dense=dn, full=f, frac_fechada=((f - h) / (dn - h)) if dn != h else None))
out["hiato"] = gap
json.dump(out, open(E / "analise_nt_t1.json", "w"), ensure_ascii=False, indent=1, default=float)
print("ok")
