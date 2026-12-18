#!/usr/bin/env python3
"""Análise pré-registrada das etapas seguintes da nova tese (DESENHO-NOVA-TESE.md §6–§7): T2 (isolados), T3 (leave-one-out),
T4 (dentro do mecanismo, exploratório), secundário de abstenção (§7), imposto de reserva e FULLB completa (modo full de MemEye e Mem-Gallery, FULL e C1).
Só lê predições e métricas já gravadas; sem inferência, sem modelo.
Reaproveita, sem mudar, as funções estatísticas da amostra maior (analise_significancia.py, antes de "out = {}") e o
carregador de sistemas NT da análise da T1 (analise_nt_t1.py: nt_dir, load, arrays, mean_of), generalizado para qualquer sistema NT."""
import json, math, re
from pathlib import Path
import numpy as np
from scipy import stats

E = Path(__file__).resolve().parent
MAIN = Path("/Users/naubergois/Projetos/sono-memoria-agentes/experiments")
AM = MAIN / "2026-12-13_amostra_maior"
g = {"__file__": str(AM / "analise_significancia.py"), "__name__": "helpers"}
exec(open(AM / "analise_significancia.py").read().split("out = {}")[0], g)
load0, compare, classify, holm = g["load"], g["compare"], g["classify"], g["holm"]
BENCH, METRIC, SEED, MARGIN, ZA = g["BENCH"], g["METRIC"], g["SEED"], g["MARGIN"], g["ZA"]
V5 = Path("/Users/naubergois/Projetos/sono-memoria-agentes-v5/experiments/2026-12-15_h2v5")
B3 = ["emembench", "memeye", "memgallery"]
EM = ["emembench"]
_cache = {}


def nt_dir(system, bench, mode, s=None):
    if bench == "emembench":
        return E / f"emembench_s{s}" / f"nt_{mode}_{system}"
    return E / bench / f"nt_{mode}_{system}"


def dirs_of(system, bench, mode):
    return [(f"seed{s}", nt_dir(system, bench, mode, s)) for s in (1, 2, 3, 4)] if bench == "emembench" else [("-", nt_dir(system, bench, mode))]


def complete(system, bench, mode):
    """execução completa = metrics.json e predictions.jsonl em todas as pastas (execução completa exige as duas)"""
    return all((d / "metrics.json").exists() and (d / "predictions.jsonl").exists() for _, d in dirs_of(system, bench, mode))


def load(system, bench, mode):
    key = (system, bench, mode)
    if key in _cache:
        return _cache[key]
    rows = {}
    if system == "H2 v5":
        dirs = [(f"seed{s_}", V5 / f"emembench_s{s_}" / f"sleep_{mode}") for s_ in (1, 2, 3, 4)] if bench == "emembench" else [("-", V5 / bench / f"sleep_{mode}")]
        for cl, d in dirs:
            f = d / "predictions.jsonl"
            if not f.exists():
                continue
            for r in map(json.loads, open(f)):
                if bench == "emembench":
                    k = (cl, r["id"], r["difficulty"]); r["_cl"] = cl
                else:
                    k = (r["task"], r["qa_index"]); r["_cl"] = r["task"]
                rows[k] = r
    elif system in ("H3 v2", "H2 v4", "dense_rag", "full_context"):
        rows = load0(system, bench, mode)
    else:
        if complete(system, bench, mode):
            for cl, d in dirs_of(system, bench, mode):
                for r in map(json.loads, open(d / "predictions.jsonl")):
                    if bench == "emembench":
                        k = (cl, r["id"], r["difficulty"]); r["_cl"] = cl
                    else:
                        k = (r["task"], r["qa_index"]); r["_cl"] = r["task"]
                    rows[k] = r
    if bench == "emembench":
        for r in rows.values():
            r["_na"] = str(r.get("gt", "")).strip().lower() == "not answerable"
    _cache[key] = rows
    return rows


def arrays(A_, B_, bench, mode, metric=None):
    A, C = load(A_, bench, mode), load(B_, bench, mode)
    keys = sorted(set(A) & set(C), key=str); mk = metric or METRIC[bench][0]
    return (np.array([float(A[k][mk]) for k in keys]), np.array([float(C[k][mk]) for k in keys]),
            np.array([A[k]["_cl"] for k in keys]), [A[k] for k in keys], keys)


def mean_of(system, bench, mode):
    rr = load(system, bench, mode)
    return len(rr), (float(np.mean([float(x[METRIC[bench][0]]) for x in rr.values()])) if rr else None)


def cmp(A_, B_, bench, mode):
    a, c, cl, *_ = arrays(A_, B_, bench, mode)
    r = compare(a, c, cl, binary=(bench == "emembench"), cluster=True)
    r.update(A=A_, B=B_, bench=bench, mode=mode, metric=METRIC[bench][1], n_A=len(load(A_, bench, mode)), n_B=len(load(B_, bench, mode)))
    return r


def adj(rows, key="p_holm"):
    for r, q in zip(rows, holm([r["p"] for r in rows])):
        r[key] = q
    for r in rows:
        r["classe"] = classify(r, r[key])
    return rows


out = {"nota": "análise só de arquivos gravados; FULLB completa (retomada em 17/12/2026 21:37, terminada em 18/12/2026 02:35, UTC-3): modo full de MemEye e Mem-Gallery é secundário/descritivo e não reabre o critério do §7"}

# ---------------- 0) inventário, completude, rc, orçamento
inv = []
systems = set()
for d in list(E.glob("emembench_s*/*")) + list(E.glob("memeye/*")) + list(E.glob("memgallery/*")):
    m = re.match(r"nt_(rag|full)_(.+)", d.name)
    if m and d.is_dir():
        systems.add((m.group(2), m.group(1), "emembench" if d.parent.name.startswith("emembench") else d.parent.name))
chain = (E / "logs" / "chain.log").read_text() if (E / "logs" / "chain.log").exists() else ""
rc = {}
for m in re.finditer(r"^done (\S+) rc=(\d+) (\S+ \S+)", chain, re.M):
    rc[m.group(1)] = (int(m.group(2)), m.group(3))
fullb_log = (E / "logs" / "fullb.log").read_text() if (E / "logs" / "fullb.log").exists() else ""
for m in re.finditer(r"^done (\S+) rc=(\d+) (\S+ \S+)", fullb_log, re.M):
    rc[m.group(1)] = (int(m.group(2)), m.group(3))   # retomada da FULLB (17/12 21:37)
out["chain_etapas"] = [dict(kind=m.group(1), stage=m.group(2), rc=(int(m.group(3)) if m.group(3) else None), time=m.group(4))
                       for m in re.finditer(r"^CHAIN (start|done|abort) (\S+)(?: rc=(\d+))? (\S+ \S+)", chain, re.M)]

for sysn, mode, bench in sorted(systems):
    for cl, d in dirs_of(sysn, bench, mode):
        if not d.exists():
            continue
        rel = str(d.relative_to(E))
        f = d / "predictions.jsonl"
        n = sum(1 for _ in open(f)) if f.exists() else 0
        has_m = (d / "metrics.json").exists()
        row = dict(dir=rel, system=sysn, bench=bench, mode=mode, n_pred=n, metrics=has_m,
                   rc=rc.get(rel, (None, None))[0], done_at=rc.get(rel, (None, None))[1])
        if has_m:
            m = json.load(open(d / "metrics.json"))
            per = [m["by_difficulty"][k]["footprint"]["offline"] for k in m["by_difficulty"]] if bench == "emembench" else [t["offline"] for t in m["per_task"].values()]
            row.update(budget_ok_all=all(bool(o["budget_ok"]) and o["stored_tokens"] <= o["store_token_ceiling"] for o in per),
                       budget_ok_flag=m.get("budget_ok_all_tasks"),
                       stored=sum(o["stored_tokens"] for o in per), full=sum(o["full_tokens"] for o in per),
                       ref_cache_miss=sum(o["n_ref_cache_miss"] for o in per),
                       ledger_complete=(sum(1 for o in per if o.get("ledger_complete")) if any(o.get("ledger_complete") is not None for o in per) else None),
                       n_tasks=len(per), archive_units=sum(o.get("archive_units", 0) for o in per), archive_images=sum(o.get("archive_images", 0) for o in per),
                       tags_dropped=sum(o.get("tags_dropped", 0) for o in per), n_lines=sum(o.get("n_lines", 0) for o in per),
                       pointer_fallback=sum(o.get("n_pointer_fallback", 0) for o in per),
                       notes=per[0].get("nt_notes"), mechs=per[0].get("nt_mechs"),
                       wall_clock_s=m.get("wall_clock_s"), cost_usd=m.get("cost_usd"))
            row["reduction"] = 1 - row["stored"] / row["full"]
            viol = nctx = nq = nrr = nrr_img = nev = 0; ctxs = []; bqs = []
            for r in map(json.loads, open(f)):
                cx = r.get("context") or {}; nt = cx.get("nt") or {}
                if nt.get("ctx_le_Bq") is not None:
                    nctx += 1; viol += int(not nt["ctx_le_Bq"])
                nq += 1; rr_ = nt.get("reread") or []; nrr += int(len(rr_) > 0); nrr_img += int(nt.get("n_reread_images") or 0)
                nev += int(bool(nt.get("evidence")))
                if cx.get("est_context_tokens") is not None: ctxs.append(cx["est_context_tokens"])
                if nt.get("B_q") is not None: bqs.append(nt["B_q"])
            row.update(ctx_checked=nctx, ctx_gt_Bq=viol, q_with_reread=nrr, n_reread_images=nrr_img, q_with_evidence=nev, n_q=nq,
                       ctx_mean=float(np.mean(ctxs)) if ctxs else None, Bq_mean=float(np.mean(bqs)) if bqs else None)
        inv.append(row)
out["inventario"] = inv
out["inventario_resumo"] = dict(
    completas=sum(1 for r in inv if r["metrics"]), parciais=[dict(dir=r["dir"], n_pred=r["n_pred"]) for r in inv if not r["metrics"]],
    rc_diferente_0=[r["dir"] for r in inv if r["rc"] not in (0, None)], sem_rc_no_chain=[r["dir"] for r in inv if r["rc"] is None],
    budget_ok_falso=[r["dir"] for r in inv if r["metrics"] and not r["budget_ok_all"]],
    reducao_menor_40=[dict(dir=r["dir"], reduction=r["reduction"]) for r in inv if r["metrics"] and r["reduction"] < 0.40],
    ctx_gt_Bq=[dict(dir=r["dir"], n=r["ctx_gt_Bq"]) for r in inv if r["metrics"] and r["ctx_gt_Bq"]],
    ref_cache_miss=[r["dir"] for r in inv if r["metrics"] and r["ref_cache_miss"]],
    custo_total_usd=sum(float(r.get("cost_usd") or 0) for r in inv if r["metrics"]))

EXP = {}
def want(stage, sysn, mode, benches):
    for b in benches:
        EXP.setdefault(stage, []).append((sysn, mode, b))
want("M1H3", "M1_h3", "rag", B3)
for s in ("M1_leve", "M3"): want("T2", s, "rag", B3)
for s in ("M2", "M4"):
    want("T2", s, "rag", EM); want("T2", s, "full", EM)
want("T2", "C0", "full", EM)
for s in ("FULL-M1", "FULL-M3"): want("T3", s, "rag", B3)
for s in ("FULL-M2", "FULL-M4"): want("T3", s, "rag", EM)
for s in ("M1_norerank", "M1_nopass", "M1_gate", "M1_noid", "M1_relorder", "M3_text", "M3_img", "M3_unlim"): want("T4", s, "rag", B3)
for s in ("M2_static", "M2_placebo", "M4_hidden", "M4_shuffle"): want("T4", s, "rag", EM)
for s in ("FULL", "C1"):
    want("FULLB", s, "full", ["memgallery"]); want("FULLB", s, "full", ["memeye"])
esp = {}
for stage, lst in EXP.items():
    esp[stage] = []
    for sysn, mode, b in lst:
        rs = [r for r in inv if (r["system"], r["mode"], r["bench"]) == (sysn, mode, b)]
        if not rs: st = "ausente"
        elif all(r["metrics"] for r in rs) and (b != "emembench" or len(rs) == 4): st = "completa"
        else: st = "parcial"
        esp[stage].append(dict(system=sysn, mode=mode, bench=b, status=st, n_dirs=len(rs)))
out["execucoes_esperadas"] = esp

niv = []
for s in sorted({r["system"] for r in inv}) + ["H3 v2"]:
    for b in B3:
        for mode in ("rag", "full"):
            n, mu = mean_of(s, b, mode)
            if n: niv.append(dict(system=s, bench=b, mode=mode, n=n, mean=mu))
out["niveis"] = niv

# ---------------- 1) T2: mecanismos isolados
t2 = []
def add(lst, A_, B_, b, mode, fam, **kw):
    r = cmp(A_, B_, b, mode); r.update(familia=fam, **kw); lst.append(r); return r
for b in B3: add(t2, "M1_h3", "H3 v2", b, "rag", "T2_M1_h3", mecanismo="M1")
for b in B3: add(t2, "M1_leve", "C0", b, "rag", "T2_M1_leve", mecanismo="M1")
for b in B3: add(t2, "M3", "C1", b, "rag", "T2_M3", mecanismo="M3")
for b in EM: add(t2, "M2", "C0", b, "rag", "T2_M2", mecanismo="M2")
for b in EM: add(t2, "M4", "C0", b, "rag", "T2_M4", mecanismo="M4")
for fam in sorted({r["familia"] for r in t2}):
    adj([r for r in t2 if r["familia"] == fam])
out["t2_isolados"] = t2
t2d = []
for s in ("M2", "M4"): add(t2d, s, "C0", "emembench", "full", "desc")
for s, ref in (("M1_leve", "H3 v2"), ("M3", "H3 v2"), ("M2", "H3 v2"), ("M4", "H3 v2")):
    for b in (B3 if s in ("M1_leve", "M3") else EM):
        for mode in (("rag", "full") if s in ("M2", "M4") else ("rag",)):
            add(t2d, s, ref, b, mode, "desc")
for r in t2d: r["classe"] = classify(r, r["p"]); r["nota"] = "descritivo, p sem Holm"
out["t2_descritivo"] = t2d

# ---------------- 2) T3: leave-one-out, FULL − (FULL−Mk)
t3 = []
for mk, benches in (("M1", B3), ("M2", EM), ("M3", B3), ("M4", EM)):
    for b in benches:
        if complete(f"FULL-{mk}", b, "rag"):
            add(t3, "FULL", f"FULL-{mk}", b, "rag", f"T3_{mk}", mecanismo=mk)
for fam in sorted({r["familia"] for r in t3}):
    adj([r for r in t3 if r["familia"] == fam])
for r, q in zip(t3, holm([r["p"] for r in t3])): r["p_holm_todos_T3"] = q
out["t3_leave_one_out"] = t3
out["t3_ablacoes"] = {mk: {b: complete(f"FULL-{mk}", b, "rag") for b in B3} for mk in ("M1", "M2", "M3", "M4")}

ISO = {"M1": ("M1_leve", "C0"), "M2": ("M2", "C0"), "M3": ("M3", "C1"), "M4": ("M4", "C0")}
leit = []
for r in t3:
    mk, b = r["mecanismo"], r["bench"]
    iso = [x for x in t2 if x["A"] == ISO[mk][0] and x["B"] == ISO[mk][1] and x["bench"] == b and x["mode"] == "rag"][0]
    concorda = (iso["diff"] > 0) if r["diff"] > 0 else (iso["diff"] < 0)
    if r["p_holm"] < 0.05 and r["diff"] > 0 and iso["diff"] > 0: L = "contribui"
    elif r["p_holm"] < 0.05 and r["diff"] < 0: L = "atrapalha"
    elif r["lo"] >= -MARGIN and r["hi"] <= MARGIN: L = "dispensável/equivalente"
    else: L = "inconclusivo"
    row = dict(mecanismo=mk, bench=b, loo_diff=r["diff"], loo_lo=r["lo"], loo_hi=r["hi"], loo_p_holm=r["p_holm"], loo_classe=r["classe"],
               iso=f"{ISO[mk][0]} − {ISO[mk][1]}", iso_diff=iso["diff"], iso_p_holm=iso["p_holm"], iso_classe=iso["classe"], isolado_concorda_sinal=bool(concorda), leitura=L)
    if mk == "M1":
        i2 = [x for x in t2 if x["A"] == "M1_h3" and x["bench"] == b][0]
        row.update(iso2="M1_h3 − H3 v2", iso2_diff=i2["diff"], iso2_p_holm=i2["p_holm"], iso2_classe=i2["classe"])
    leit.append(row)
out["leitura_mecanismos"] = leit

# ---------------- 3) T4: dentro do mecanismo (exploratório), variante − mecanismo completo isolado
t4 = []
T4 = [("M1", "M1_leve", ["M1_norerank", "M1_nopass", "M1_gate", "M1_noid", "M1_relorder"], B3),
      ("M2", "M2", ["M2_static", "M2_placebo"], EM),
      ("M3", "M3", ["M3_text", "M3_img", "M3_unlim"], B3),
      ("M4", "M4", ["M4_hidden", "M4_shuffle"], EM)]
for mk, base, vars_, benches in T4:
    for v in vars_:
        for b in benches:
            if complete(v, b, "rag"):
                add(t4, v, base, b, "rag", f"T4_{mk}", mecanismo=mk, variante=v)
for fam in sorted({r["familia"] for r in t4}):
    adj([r for r in t4 if r["familia"] == fam])
out["t4_variantes"] = t4
out["t4_variantes_existentes"] = {v: {b: complete(v, b, "rag") for b in B3} for _, _, vs, _ in T4 for v in vs}
t4d = []
for v, ref in (("M2_static", "C0"), ("M2_placebo", "C0"), ("M4_hidden", "C0"), ("M4_shuffle", "C0"), ("M2_static", "M2_placebo")):
    if complete(v, "emembench", "rag"):
        add(t4d, v, ref, "emembench", "rag", "desc")
for r in t4d: r["classe"] = classify(r, r["p"])
out["t4_descritivo"] = t4d
out["m3_unlim_reducao"] = [dict(dir=r["dir"], reduction=r["reduction"], stored=r["stored"], full=r["full"], archive_units=r["archive_units"]) for r in inv if r["system"] == "M3_unlim"]

# ---------------- 4) secundário de abstenção (EMemBench, rag e full)
def cmp_grp(A_, B_, mode, grupo):
    a, c, cl, rows, keys = arrays(A_, B_, "emembench", mode); na = np.array([x["_na"] for x in rows])
    m_ = na if grupo == "not answerable" else ~na
    r = compare(a[m_], c[m_], cl[m_], binary=True, cluster=True)
    r.update(A=A_, B=B_, mode=mode, grupo=grupo, n_grupo=int(m_.sum()))
    r["nao_inferior_margem_-0.05"] = bool(r["lo90"] > -MARGIN)
    return r

abst = []
for A_, B_, mode in (("FULL", "C0", "rag"), ("FULL", "C1", "rag"), ("FULL", "C0", "full"), ("FULL", "C1", "full"),
                     ("M2", "C0", "rag"), ("M4", "C0", "rag"), ("M2", "C0", "full"), ("M4", "C0", "full"),
                     ("M2", "C1", "rag"), ("M4", "C1", "rag")):
    for grupo in ("not answerable", "factual"):
        if len(load(A_, "emembench", mode)) and len(load(B_, "emembench", mode)):
            abst.append(cmp_grp(A_, B_, mode, grupo))
na_rows = [r for r in abst if r["grupo"] == "not answerable" and not (r["B"] == "C1" and r["A"] in ("M2", "M4"))]
PRIM = {("FULL", "C1", "rag"), ("M2", "C0", "rag"), ("M4", "C0", "rag"), ("FULL", "C1", "full")}
for r in na_rows:
    r["na_familia_principal"] = (r["A"], r["B"], r["mode"]) in PRIM
fam4 = [r for r in na_rows if r["na_familia_principal"]]
for r, q in zip(fam4, holm([r["p"] for r in fam4])): r["p_holm4"] = q
for r, q in zip(na_rows, holm([r["p"] for r in na_rows])): r["p_holm_todas_NA"] = q
rag4 = [r for r in na_rows if r["mode"] == "rag" and (r["A"], r["B"]) in {("FULL", "C0"), ("FULL", "C1"), ("M2", "C0"), ("M4", "C0")}]
for r, q in zip(rag4, holm([r["p"] for r in rag4])): r["p_holm4_rag"] = q
for r in na_rows:
    if "p_holm4" in r: r["classe_holm4"] = classify(r, r["p_holm4"])
out["abstencao"] = abst
out["abstencao_familia_principal"] = sorted("/".join(x) for x in PRIM)
lvl = []
for mode in ("rag", "full"):
    for s in ("H3 v2", "C0", "C1", "FULL", "M2", "M4", "FULL-M2", "FULL-M4", "M2_static", "M2_placebo", "M4_hidden", "M4_shuffle", "H2 v5"):
        rr = load(s, "emembench", mode)
        if rr:
            na = [float(x["score"]) for x in rr.values() if x["_na"]]; fa = [float(x["score"]) for x in rr.values() if not x["_na"]]
            lvl.append(dict(mode=mode, system=s, n_na=len(na), acc_na=float(np.mean(na)) if na else None, n_fact=len(fa), acc_fact=float(np.mean(fa)) if fa else None))
out["niveis_abstencao"] = lvl
ab3 = []
for s in ("M2", "M4", "FULL"):
    for mode in ("rag", "full"):
        if len(load(s, "emembench", mode)):
            for grupo in ("not answerable", "factual"):
                ab3.append(cmp_grp(s, "H3 v2", mode, grupo))
out["abstencao_vs_h3_descritivo"] = ab3

# ---------------- 5) imposto de reserva: C0 − H3 v2 e C1 − H3 v2
tax = []
for s in ("C0", "C1"):
    for b in B3:
        for mode in ("rag", "full"):
            if len(load(s, b, mode)):
                r = cmp(s, "H3 v2", b, mode); r["classe"] = classify(r, r["p"]); tax.append(r)
out["imposto_reserva"] = tax

# ---------------- 6) FULLB completa: modo full de MemEye e Mem-Gallery, FULL e C1
# O desenho (§7) define o primário só em rag e o secundário de segurança só no EMemBench full; o modo full de MemEye e
# Mem-Gallery aparece só no plano de execução (§8.5, "se o primário for promissor") e não tem família de testes declarada.
# Por isso: FULL − H3 v2 e FULL − C1 por benchmark, p sem Holm (fora de família), classe com o p sem ajuste; Holm sobre os
# 2 benchmarks de cada contraste só como sensibilidade. Não entra no critério de sucesso.
fb_runs = ["memgallery/nt_full_FULL", "memeye/nt_full_FULL", "memgallery/nt_full_C1", "memeye/nt_full_C1"]
fb = dict(completa=all(complete(s_, b_, "full") for s_ in ("FULL", "C1") for b_ in ("memeye", "memgallery")),
          historico="FULLB iniciada 2026-12-16 22:46:05 (chain.log); memgallery/nt_full_FULL terminou 23:26:13; memeye/nt_full_FULL "
                    "interrompida pelo desligamento do Mac mini; retomada 2026-12-17 21:37:29 (fullb.log, skip memgallery/nt_full_FULL); "
                    "terminada 2026-12-18 02:35:21 (FULLB_DONE)",
          fullb_log=[l for l in fullb_log.splitlines() if l.strip()],
          papel="secundário/descritivo; o critério de sucesso do §7 usa só o primário em rag e o EMemBench full")
fb["execucoes"] = []
for rel in fb_runs:
    row = [r for r in inv if r["dir"] == rel]
    if row:
        r = row[0]
        fb["execucoes"].append({k: r.get(k) for k in ("dir", "n_pred", "metrics", "rc", "done_at", "budget_ok_all", "budget_ok_flag", "stored", "full",
                                                     "reduction", "ref_cache_miss", "ctx_mean", "q_with_reread", "n_reread_images", "q_with_evidence",
                                                     "wall_clock_s", "cost_usd", "notes", "mechs")})
# contexto no modo full: o código não calcula B_q (ctx_le_Bq = null); confere pergunta a pergunta contra o contexto da H3 v2 full (como na T1)
def _rows(f):
    d = {}
    for l in open(f):
        x = json.loads(l); d[(x["task"], x["qa_index"])] = x
    return d
fb["contexto_vs_h3_full"] = []
for b_ in ("memeye", "memgallery"):
    h = _rows(AM / b_ / "summ_full" / "predictions.jsonl")
    for s_ in ("FULL", "C1"):
        x = _rows(E / b_ / f"nt_full_{s_}" / "predictions.jsonl")
        ks = sorted(set(x) & set(h))
        cx = lambda r: (r.get("context") or {}).get("est_context_tokens", 0)
        fb["contexto_vs_h3_full"].append(dict(bench=b_, system=s_, n=len(x), n_pareado=len(ks),
                                             ctx_maior_que_H3=sum(cx(x[k]) > cx(h[k]) for k in ks),
                                             ctx_mean=float(np.mean([cx(x[k]) for k in x])), h3_ctx_mean=float(np.mean([cx(h[k]) for k in h])),
                                             ctx_max=max(cx(x[k]) for k in x),
                                             q_dropped_units=sum(((x[k].get("context") or {}).get("dropped_units", 0) or 0) > 0 for k in x),
                                             h3_q_dropped_units=sum(((h[k].get("context") or {}).get("dropped_units", 0) or 0) > 0 for k in h)))
comp = []
for ref in ("H3 v2", "C1"):
    rs = []
    for b_ in ("memeye", "memgallery"):
        if complete("FULL", b_, "full") and (ref == "H3 v2" or complete("C1", b_, "full")) and len(load(ref, b_, "full")):
            r = cmp("FULL", ref, b_, "full"); r["familia"] = f"FULLB_FULL_vs_{ref}"; rs.append(r)
    for r, q in zip(rs, holm([r["p"] for r in rs])):
        r["p_holm2_sensibilidade"] = q
    for r in rs:
        r["classe"] = classify(r, r["p"]); r["classe_holm2_sensibilidade"] = classify(r, r["p_holm2_sensibilidade"])
        r["nota"] = "sem família declarada no desenho; classe pelo p sem ajuste"
    comp += rs
desc = []
for ref in ("H2 v4", "H2 v5"):
    for b_ in ("memeye", "memgallery"):
        if complete("FULL", b_, "full") and len(load(ref, b_, "full")):
            r = cmp("FULL", ref, b_, "full"); r["classe"] = classify(r, r["p"]); r["nota"] = "descritivo, p sem Holm"; desc.append(r)
for b_ in ("memeye", "memgallery"):
    if complete("C1", b_, "full") and len(load("H3 v2", b_, "full")):
        r = cmp("C1", "H3 v2", b_, "full"); r["classe"] = classify(r, r["p"]); r["nota"] = "imposto de reserva no modo full, descritivo"; desc.append(r)
fb["comparacoes"] = comp
fb["comparacoes_descritivas"] = desc
fb["niveis"] = [dict(system=s_, bench=b_, n=mean_of(s_, b_, "full")[0], mean=mean_of(s_, b_, "full")[1])
                for b_ in ("memeye", "memgallery") for s_ in ("FULL", "C1", "H3 v2", "H2 v4", "H2 v5") if len(load(s_, b_, "full"))]
fb["niveis_rag_referencia"] = [dict(system=s_, bench=b_, n=mean_of(s_, b_, "rag")[0], mean=mean_of(s_, b_, "rag")[1])
                              for b_ in ("memeye", "memgallery") for s_ in ("FULL", "C1", "H3 v2") if len(load(s_, b_, "rag"))]
# EMemBench full (secundário de segurança já decidido na T1), só para juntar o quadro do modo full
fb["emembench_full_referencia_T1"] = {k: json.load(open(E / "analise_nt_t1.json"))["seguranca_emembench_full"].get(k) for k in ("n", "mean_a", "mean_b", "diff", "lo", "hi", "p", "classe", "c_lo", "c_hi")}
out["fullb"] = fb


# ---------------- 8) checagens de identidade entre variantes (descritivo)
def _preds(system, bench, mode):
    out_ = []
    for _, d in dirs_of(system, bench, mode):
        out_ += [json.loads(l) for l in open(d / "predictions.jsonl")]
    return out_
ident = []
for A_, B_, benches in (("M2_placebo", "M2", EM), ("M4_hidden", "C0", EM), ("M4_hidden", "M4", EM), ("M1_noid", "M1_leve", B3),
                        ("M3_img", "M3", B3), ("M3_text", "M3", B3), ("M4_shuffle", "M4", EM)):
    for b in benches:
        if not (complete(A_, b, "rag") and complete(B_, b, "rag")):
            continue
        pa, pb = _preds(A_, b, "rag"), _preds(B_, b, "rag")
        ans = (lambda r: r.get("pred", r.get("answer")))
        nt = (lambda r: (r.get("context") or {}).get("nt") or {})
        ident.append(dict(A=A_, B=B_, bench=b, n=len(pa),
                          mesma_resposta=sum(ans(x) == ans(y) for x, y in zip(pa, pb)),
                          mesma_recuperacao=sum((x.get("context") or {}).get("retrieved") == (y.get("context") or {}).get("retrieved") for x, y in zip(pa, pb)),
                          mesma_releitura=sum(nt(x).get("reread") == nt(y).get("reread") for x, y in zip(pa, pb)),
                          mesma_evidencia=sum(nt(x).get("evidence") == nt(y).get("evidence") for x, y in zip(pa, pb))))
out["identidade_variantes"] = ident

# ---------------- 7) veredito T1 (mantido)
t1 = json.load(open(E / "analise_nt_t1.json"))
out["veredito_T1"] = t1.get("criterio")
out["t1_primarios"] = [{k: r.get(k) for k in ("bench", "diff", "lo", "hi", "p", "p_holm3", "classe", "c_lo", "c_hi")} for r in t1["primarios"]]

json.dump(out, open(E / "analise_nt_seguintes.json", "w"), ensure_ascii=False, indent=1, default=float)
print("ok")
