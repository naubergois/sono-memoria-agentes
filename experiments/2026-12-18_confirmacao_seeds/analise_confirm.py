#!/usr/bin/env python3
"""Análise pré-registrada da rodada confirmatória da nova tese com as seeds novas 5–8 do EMemBench
(experiments/2026-12-18_confirmacao_seeds/PREREGISTRO.md, commit 073669e). Só lê predições e métricas já gravadas;
sem inferência, sem modelo.
Reaproveita, sem mudar, as funções estatísticas da amostra maior (analise_significancia.py, antes de "out = {}"),
as mesmas usadas por ../2026-12-15_nova_tese/analise_nt_seguintes.py. Famílias, contrastes e critérios exatamente
como nas seções 5 e 6 do pré-registro."""
import json, re
from pathlib import Path
import numpy as np

E = Path(__file__).resolve().parent                      # pasta da confirmação (seeds 5–8)
NT = E.parent / "2026-12-15_nova_tese"                   # pasta da nova tese (seeds 1–4)
MAIN = Path("/Users/naubergois/Projetos/sono-memoria-agentes/experiments")
AM = MAIN / "2026-12-13_amostra_maior"
g = {"__file__": str(AM / "analise_significancia.py"), "__name__": "helpers"}
exec(open(AM / "analise_significancia.py").read().split("out = {}")[0], g)
load0, compare, classify, holm = g["load"], g["compare"], g["classify"], g["holm"]
MARGIN = g["MARGIN"]

SEEDS = {"5-8": (5, 6, 7, 8), "1-4": (1, 2, 3, 4)}
DIRNAME = {"H3 v2": "summ_{m}", "M1_h3": "nt_{m}_M1_h3", "C1": "nt_{m}_C1", "FULL": "nt_{m}_FULL"}


def nt1_dir(system, mode, s):
    """seeds 1–4: sistemas NT na pasta da nova tese; H3 v2 nas pastas da amostra maior (como load0)"""
    if system != "H3 v2":
        return NT / f"emembench_s{s}" / DIRNAME[system].format(m=mode)
    if s == 1:
        return MAIN / "2026-12-11_h3_sumarizacao" / "emembench" / f"summ_{mode}"
    return AM / f"emembench_s{s}" / f"summ_{mode}"


def run_dir(group, system, mode, s):
    if group == "5-8":
        return E / f"emembench_s{s}" / DIRNAME[system].format(m=mode)
    return nt1_dir(system, mode, s)


_cache = {}
def load(group, system, mode):
    key = (group, system, mode)
    if key in _cache:
        return _cache[key]
    rows = {}
    for s in SEEDS[group]:
        d = run_dir(group, system, mode, s)
        f = d / "predictions.jsonl"
        if not (f.exists() and (d / "metrics.json").exists()):
            continue
        for r in map(json.loads, open(f)):
            k = (f"seed{s}", r["id"], r["difficulty"]); r["_cl"] = f"seed{s}"
            r["_na"] = str(r.get("gt", "")).strip().lower() == "not answerable"
            rows[k] = r
    _cache[key] = rows
    return rows


def arrays(group, A_, B_, mode):
    A, C = load(group, A_, mode), load(group, B_, mode)
    keys = sorted(set(A) & set(C), key=str)
    return (np.array([float(A[k]["score"]) for k in keys]), np.array([float(C[k]["score"]) for k in keys]),
            np.array([A[k]["_cl"] for k in keys]), [A[k] for k in keys], keys, len(A), len(C))


def cmp(group, A_, B_, mode, grupo=None):
    a, c, cl, rows, keys, nA, nB = arrays(group, A_, B_, mode)
    if grupo is not None:
        na = np.array([x["_na"] for x in rows])
        m_ = na if grupo == "not answerable" else ~na
        a, c, cl = a[m_], c[m_], cl[m_]
    r = compare(a, c, cl, binary=True, cluster=True)
    r.update(A=A_, B=B_, mode=mode, grupo=grupo or "todas", seeds=group, n_A=nA, n_B=nB, pareadas=len(keys))
    if grupo == "factual":
        r["nao_inferior_margem_-0.05"] = bool(r["lo90"] > -MARGIN)
    return r


def families(group):
    res = {}
    # F1 tese (rag), F2 segurança (full), F3 busca híbrida
    for fam, A_, B_, mode in (("F1", "FULL", "H3 v2", "rag"), ("F2", "FULL", "H3 v2", "full"), ("F3", "M1_h3", "H3 v2", "rag")):
        r = cmp(group, A_, B_, mode); r["familia"] = fam
        r["p_holm"] = holm([r["p"]])[0]; r["classe"] = classify(r, r["p_holm"]); res[fam] = [r]
    # F4 atribuição: FULL − C1 rag e full (Holm sobre 2)
    f4 = []
    for mode in ("rag", "full"):
        r = cmp(group, "FULL", "C1", mode); r["familia"] = "F4"; f4.append(r)
    for r, q in zip(f4, holm([r["p"] for r in f4])):
        r["p_holm"] = q; r["classe"] = classify(r, q)
    res["F4"] = f4
    # F5 abstenção, "not answerable" (Holm sobre 4)
    f5 = []
    for A_, B_, mode in (("FULL", "C1", "rag"), ("FULL", "C1", "full"), ("FULL", "H3 v2", "rag"), ("FULL", "H3 v2", "full")):
        r = cmp(group, A_, B_, mode, "not answerable"); r["familia"] = "F5"; f5.append(r)
    for r, q in zip(f5, holm([r["p"] for r in f5])):
        r["p_holm"] = q; r["classe"] = classify(r, q)
    res["F5"] = f5
    # factuais: não inferioridade, sem Holm
    fac = []
    for A_, B_ in (("FULL", "C1"), ("FULL", "H3 v2")):
        for mode in ("rag", "full"):
            r = cmp(group, A_, B_, mode, "factual"); r["familia"] = "factuais (não inferioridade, sem Holm)"
            r["classe"] = classify(r, r["p"]); fac.append(r)
    res["factuais"] = fac
    # descritivos fora das famílias
    desc = []
    for A_, B_, mode in (("M1_h3", "C1", "rag"), ("M1_h3", "FULL", "rag"), ("C1", "H3 v2", "rag"), ("C1", "H3 v2", "full")):
        if len(load(group, A_, mode)) and len(load(group, B_, mode)):
            r = cmp(group, A_, B_, mode); r["familia"] = "descritivo (p sem Holm)"; r["classe"] = classify(r, r["p"]); desc.append(r)
    res["descritivos"] = desc
    return res


out = {"nota": "análise pré-registrada (PREREGISTRO.md, commit 073669e) das seeds 5–8; seeds 1–4 só como comparação descritiva",
       "preregistro_commit": "073669e"}

# ---------------- 0) execução, inventário, contagens
log = (E / "logs" / "confirm.log").read_text()
rc = {m.group(1): (int(m.group(2)), m.group(3)) for m in re.finditer(r"^done (\S+) rc=(\d+) (\S+ \S+)", log, re.M)}
out["execucao"] = dict(fim=[l for l in log.splitlines() if l.startswith("CONFIRM_ALL_DONE")],
                       n_done=len(rc), rc_diferente_0=sorted(k for k, v in rc.items() if v[0] != 0),
                       abort="ABORT" in log)
inv = []
for s in SEEDS["5-8"]:
    for sysn, mode in (("H3 v2", "rag"), ("H3 v2", "full"), ("M1_h3", "rag"), ("C1", "rag"), ("FULL", "rag"), ("C1", "full"), ("FULL", "full")):
        d = run_dir("5-8", sysn, mode, s); rel = str(d.relative_to(E))
        row = dict(dir=rel, seed=s, system=sysn, mode=mode, metrics=(d / "metrics.json").exists(),
                   predictions=(d / "predictions.jsonl").exists(), rc=rc.get(rel, (None, None))[0], done_at=rc.get(rel, (None, None))[1])
        if row["metrics"]:
            m = json.load(open(d / "metrics.json"))
            row.update(n_questions=m["n_questions"], primary=m["primary"], wall_clock_s=m.get("wall_clock_s"), cost_usd=m.get("cost_usd"),
                       model=(m.get("config") or {}).get("model") or (m.get("env") or {}).get("model"))
            per = []
            for k in sorted(m["by_difficulty"]):
                o = m["by_difficulty"][k]["footprint"]["offline"]
                per.append(dict(dificuldade=k, stored=o["stored_tokens"], full=o["full_tokens"], teto=o["store_token_ceiling"],
                                budget_ok=o.get("budget_ok"), reducao=1 - o["stored_tokens"] / o["full_tokens"],
                                ref_cache_miss=o.get("n_ref_cache_miss")))
            row["por_dificuldade"] = per
        inv.append(row)
out["inventario"] = inv

cont = []
for group in ("5-8", "1-4"):
    for s in SEEDS[group]:
        rows = {k: r for k, r in load(group, "H3 v2", "rag").items() if k[0] == f"seed{s}"}
        per = {}
        for dif in (-1, 50):
            rr = [r for k, r in rows.items() if k[2] == dif]
            per[f"DIF_{dif}"] = dict(perguntas=len(rr), not_answerable=sum(r["_na"] for r in rr))
        cont.append(dict(seeds=group, seed=s, perguntas=len(rows), not_answerable=sum(r["_na"] for r in rows.values()), por_dificuldade=per))
out["contagens"] = cont

# pareamento: todos os sistemas com as mesmas chaves dentro do grupo
pair = {}
for group in ("5-8", "1-4"):
    for mode in ("rag", "full"):
        ks = {s: set(load(group, s, mode)) for s in ("H3 v2", "M1_h3", "C1", "FULL") if len(load(group, s, mode))}
        base = ks["H3 v2"]
        pair[f"{group}_{mode}"] = dict(n={s: len(v) for s, v in ks.items()}, mesmas_chaves=all(v == base for v in ks.values()),
                                       mesmo_gt=all(load(group, s, mode)[k].get("gt") == load(group, "H3 v2", mode)[k].get("gt") for s in ks for k in ks[s]))
out["pareamento"] = pair

# ---------------- 1) famílias pré-registradas, seeds 5–8; seeds 1–4 descritivo
F58 = families("5-8"); F14 = families("1-4")
out["seeds_5_8"] = F58
out["seeds_1_4_descritivo"] = F14

# níveis por seed e por sistema
niv = []
for group in ("5-8", "1-4"):
    for s in SEEDS[group]:
        for sysn, mode in (("H3 v2", "rag"), ("M1_h3", "rag"), ("C1", "rag"), ("FULL", "rag"), ("H3 v2", "full"), ("C1", "full"), ("FULL", "full")):
            rr = [r for k, r in load(group, sysn, mode).items() if k[0] == f"seed{s}"]
            if rr:
                na = [float(r["score"]) for r in rr if r["_na"]]; fa = [float(r["score"]) for r in rr if not r["_na"]]
                niv.append(dict(seeds=group, seed=s, system=sysn, mode=mode, n=len(rr), acc=float(np.mean([float(r["score"]) for r in rr])),
                                n_na=len(na), acc_na=float(np.mean(na)) if na else None, n_fact=len(fa), acc_fact=float(np.mean(fa)) if fa else None))
out["niveis_por_seed"] = niv
pool = []
for group in ("5-8", "1-4"):
    for sysn, mode in (("H3 v2", "rag"), ("M1_h3", "rag"), ("C1", "rag"), ("FULL", "rag"), ("H3 v2", "full"), ("C1", "full"), ("FULL", "full")):
        rr = load(group, sysn, mode)
        if rr:
            na = [float(r["score"]) for r in rr.values() if r["_na"]]; fa = [float(r["score"]) for r in rr.values() if not r["_na"]]
            pool.append(dict(seeds=group, system=sysn, mode=mode, n=len(rr), acc=float(np.mean([float(r["score"]) for r in rr.values()])),
                             n_na=len(na), acc_na=float(np.mean(na)) if na else None, n_fact=len(fa), acc_fact=float(np.mean(fa)) if fa else None))
out["niveis_agrupados"] = pool

# ---------------- 2) orçamento, redução e contexto (item 4 do critério), seeds 5–8
bud = []
for r in inv:
    if r["system"] == "H3 v2" or not r["metrics"]:
        continue
    d = E / r["dir"]
    viol = nctx = 0; ctxs = []
    for p in map(json.loads, open(d / "predictions.jsonl")):
        cx = p.get("context") or {}; nt = cx.get("nt") or {}
        if nt.get("ctx_le_Bq") is not None:
            nctx += 1; viol += int(not nt["ctx_le_Bq"])
        ctxs.append(cx.get("est_context_tokens"))
    row = dict(dir=r["dir"], seed=r["seed"], system=r["system"], mode=r["mode"],
               budget_ok_todas_dif=all(bool(x["budget_ok"]) and x["stored"] <= x["teto"] for x in r["por_dificuldade"]),
               reducao_min_dif=min(x["reducao"] for x in r["por_dificuldade"]),
               reducao_agregada=1 - sum(x["stored"] for x in r["por_dificuldade"]) / sum(x["full"] for x in r["por_dificuldade"]),
               por_dificuldade=r["por_dificuldade"], rag_ctx_checked=nctx, rag_ctx_gt_Bq=viol,
               ctx_mean=float(np.mean([c for c in ctxs if c is not None])) if ctxs else None)
    if r["mode"] == "full":
        h3 = {}
        for p in map(json.loads, open(run_dir("5-8", "H3 v2", "full", r["seed"]) / "predictions.jsonl")):
            h3[(p["id"], p["difficulty"])] = (p.get("context") or {}).get("est_context_tokens")
        gt_ = eq = miss = 0; diffs = []
        for p in map(json.loads, open(d / "predictions.jsonl")):
            c = (p.get("context") or {}).get("est_context_tokens"); h = h3.get((p["id"], p["difficulty"]))
            if h is None or c is None:
                miss += 1; continue
            gt_ += int(c > h); eq += int(c == h); diffs.append(c - h)
        row.update(full_q_ctx_maior_que_h3=gt_, full_q_ctx_igual_h3=eq, full_sem_par=miss, full_ctx_menos_h3_max=max(diffs) if diffs else None,
                   h3_full_ctx_mean=float(np.mean([v for v in h3.values() if v is not None])))
    bud.append(row)
out["orcamento_contexto"] = bud

fullc = [r for r in inv if r["system"] in ("FULL", "C1") and r["metrics"]]
c4_budget = all(bool(x["budget_ok"]) and x["stored"] <= x["teto"] for r in fullc for x in r["por_dificuldade"])
c4_red = all(x["reducao"] >= 0.40 for r in fullc for x in r["por_dificuldade"])
ragq = [r for r in bud if r["mode"] == "rag"]
c4_rag = all(r["rag_ctx_gt_Bq"] == 0 and r["rag_ctx_checked"] > 0 for r in ragq)
fullq = [r for r in bud if r["mode"] == "full" and r["system"] in ("FULL", "C1")]
c4_full = all(r["full_q_ctx_maior_que_h3"] == 0 and r["full_sem_par"] == 0 for r in fullq)
c4 = c4_budget and c4_red and c4_rag and c4_full

# ---------------- 3) critérios pré-registrados (seção 6), só seeds 5–8
f1 = F58["F1"][0]; f2 = F58["F2"][0]; f3 = F58["F3"][0]
c1_ = f1["diff"] > 0 and f1["p_holm"] < 0.05
c2_ = not (f1["diff"] < 0 and f1["p_holm"] < 0.05)
c3_ = not (f2["diff"] < 0 and f2["p_holm"] < 0.05)
f1_equiv = f1["lo"] >= -MARGIN and f1["hi"] <= MARGIN
f1_pior = f1["diff"] < 0 and f1["p_holm"] < 0.05
if c1_ and c2_ and c3_ and c4:
    tese = "confirmada"
elif f1_equiv or f1_pior or (not c3_) or (not c4):
    tese = "não confirmada"
else:
    tese = "inconclusiva"
bh = "confirmada" if (f3["diff"] > 0 and f3["p_holm"] < 0.05) else "não confirmada"
na_c1_rag = [r for r in F58["F5"] if (r["A"], r["B"], r["mode"]) == ("FULL", "C1", "rag")][0]
fac_c1_rag = [r for r in F58["factuais"] if (r["A"], r["B"], r["mode"]) == ("FULL", "C1", "rag")][0]
ab_a = na_c1_rag["diff"] > 0 and na_c1_rag["p_holm"] < 0.05
ab_b = fac_c1_rag["nao_inferior_margem_-0.05"]
abst = "confirmada" if (ab_a and ab_b) else "não confirmada"
out["criterios"] = dict(
    tese=dict(veredito=tese, i_F1_maior_p_menor_005=bool(c1_), ii_F1_nao_pior=bool(c2_), iii_F2_full_nao_pior=bool(c3_),
              iv_orcamento_reducao_contexto=bool(c4), iv_budget_ok=bool(c4_budget), iv_reducao_ge_40=bool(c4_red),
              iv_rag_ctx_le_Bq=bool(c4_rag), iv_full_ctx_le_h3=bool(c4_full),
              F1_equivalente=bool(f1_equiv), F1_significativamente_pior=bool(f1_pior)),
    busca_hibrida=dict(veredito=bh, F3_maior_p_menor_005=bool(f3["diff"] > 0 and f3["p_holm"] < 0.05),
                       nota="o pré-registro só define 'confirmada' para a busca híbrida; qualquer outro caso é registrado como 'não confirmada'"),
    abstencao=dict(veredito=abst, F5_FULL_C1_rag_NA_maior_holm_menor_005=bool(ab_a), factuais_FULL_C1_rag_nao_inferior=bool(ab_b),
                   nota="o pré-registro só define 'confirmada' para a abstenção; qualquer outro caso é registrado como 'não confirmada'"))

json.dump(out, open(E / "analise_confirm.json", "w"), ensure_ascii=False, indent=1, default=float)
print("ok")
