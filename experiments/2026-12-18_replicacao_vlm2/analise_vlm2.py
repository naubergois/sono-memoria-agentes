#!/usr/bin/env python3
"""Análise pré-registrada da replicação da nova tese com o segundo VLM (mlx-community/gemma-3-4b-it-4bit).
Pré-registro: PREREGISTRO_VLM2.md (commit da98d03). Só lê predições e métricas já gravadas; sem inferência, sem modelo.
Reaproveita, sem mudar, as funções estatísticas da amostra maior (analise_significancia.py, antes de "out = {}"),
as mesmas usadas por ../2026-12-15_nova_tese/analise_nt_t1.py e ../2026-12-18_confirmacao_seeds/analise_confirm.py.
Famílias G1-G5, contrastes, correções e critérios de veredito exatamente como nas seções 6 e 7 do pré-registro.
Os resultados do Qwen3-VL-4B entram só como comparação descritiva (seção 4 do pré-registro)."""
import json, re
from pathlib import Path
import numpy as np

E = Path(__file__).resolve().parent                       # pasta da replicação (Gemma 3)
NT = E.parent / "2026-12-15_nova_tese"                   # nova tese, Qwen, seeds 1-4
CF = E.parent / "2026-12-18_confirmacao_seeds"           # confirmação, Qwen, seeds 5-8
MAIN = Path("/Users/naubergois/Projetos/sono-memoria-agentes/experiments")
AM = MAIN / "2026-12-13_amostra_maior"
g = {"__file__": str(AM / "analise_significancia.py"), "__name__": "helpers"}
exec(open(AM / "analise_significancia.py").read().split("out = {}")[0], g)
compare, classify, holm = g["compare"], g["classify"], g["holm"]
MARGIN = g["MARGIN"]
BENCH = ["emembench", "memeye", "memgallery"]
METRIC = g["METRIC"]
DIRNAME = {"H3 v2": "summ_{m}", "M1_h3": "nt_{m}_M1_h3", "C1": "nt_{m}_C1", "FULL": "nt_{m}_FULL"}
SEEDS = (1, 2, 3, 4)


def run_dirs(system, bench, mode):
    name = DIRNAME[system].format(m=mode)
    if bench == "emembench":
        return [(f"seed{s}", E / f"emembench_s{s}" / name) for s in SEEDS]
    return [("-", E / bench / name)]


_cache = {}
def load(system, bench, mode):
    key = (system, bench, mode)
    if key in _cache:
        return _cache[key]
    rows = {}
    for cl, d in run_dirs(system, bench, mode):
        f = d / "predictions.jsonl"
        if not (f.exists() and (d / "metrics.json").exists()):
            continue
        for r in map(json.loads, open(f)):
            if bench == "emembench":
                k = (cl, r["id"], r["difficulty"]); r["_cl"] = cl
                r["_na"] = str(r.get("gt", "")).strip().lower() == "not answerable"
            else:
                k = (r["task"], r["qa_index"]); r["_cl"] = r["task"]
            rows[k] = r
    _cache[key] = rows
    return rows


def arrays(A_, B_, bench, mode):
    A, C = load(A_, bench, mode), load(B_, bench, mode)
    keys = sorted(set(A) & set(C), key=str); mk = METRIC[bench][0]
    return (np.array([float(A[k][mk]) for k in keys]), np.array([float(C[k][mk]) for k in keys]),
            np.array([A[k]["_cl"] for k in keys]), [A[k] for k in keys], keys, len(A), len(C))


def cmp(A_, B_, bench, mode, grupo=None):
    a, c, cl, rows, keys, nA, nB = arrays(A_, B_, bench, mode)
    if grupo is not None:
        na = np.array([x["_na"] for x in rows])
        m_ = na if grupo == "not answerable" else ~na
        a, c, cl = a[m_], c[m_], cl[m_]
    r = compare(a, c, cl, binary=(bench == "emembench"), cluster=True)
    r.update(A=A_, B=B_, bench=bench, mode=mode, metric=METRIC[bench][1], grupo=grupo or "todas", n_A=nA, n_B=nB, pareadas=len(keys))
    if grupo == "factual":
        r["nao_inferior_margem_-0.05"] = bool(r["lo90"] > -MARGIN)
    return r


def holm_family(rows, fam):
    for r, q in zip(rows, holm([r["p"] for r in rows])):
        r["familia"] = fam; r["p_holm"] = q; r["classe"] = classify(r, q)
    return rows


out = {"nota": "análise pré-registrada (PREREGISTRO_VLM2.md, commit da98d03) da replicação com o segundo VLM, gemma-3-4b-it-4bit",
       "preregistro_commit": "da98d03", "modelo": "mlx-community/gemma-3-4b-it-4bit"}

# ---------------- 0) execução, inventário, pareamento, caches
log = (E / "logs" / "vlm2.log").read_text()
done = [(m.group(1), int(m.group(2)), m.group(3)) for m in re.finditer(r"^done (\S+) rc=(\d+) (\S+ \S+)", log, re.M)]
starts = re.findall(r"^start (\S+) (\S+ \S+)", log, re.M)
out["execucao"] = dict(fim=[l for l in log.splitlines() if l.startswith("VLM2_ALL_DONE")],
                       starts=len(starts), done=len(done),
                       done_rc_diferente_0=[dict(run=d[0], rc=d[1], at=d[2]) for d in done if d[1] != 0],
                       aborts=[l for l in log.splitlines() if l.startswith("ABORT")])
inv = []
PLAN = [(b, s, "rag") for b in ("memeye", "memgallery") for s in ("H3 v2", "M1_h3", "C1", "FULL")] + \
       [(f"emembench_s{s_}", s, m_) for s_ in SEEDS for s, m_ in (("H3 v2", "rag"), ("H3 v2", "full"), ("M1_h3", "rag"), ("C1", "rag"), ("FULL", "rag"), ("FULL", "full"))]
for benchdir, sysn, mode in PLAN:
    d = E / benchdir / DIRNAME[sysn].format(m=mode)
    row = dict(dir=str(d.relative_to(E)), system=sysn, mode=mode, metrics=(d / "metrics.json").exists(), predictions=(d / "predictions.jsonl").exists())
    if row["metrics"]:
        m = json.load(open(d / "metrics.json"))
        per = [m["by_difficulty"][k]["footprint"]["offline"] for k in sorted(m["by_difficulty"])] if "by_difficulty" in m else [t["offline"] for t in m["per_task"].values()]
        row.update(model=(m.get("config") or {}).get("model"), n_questions=m["n_questions"], primary=m["primary"],
                   n_pred=sum(1 for _ in open(d / "predictions.jsonl")), wall_clock_s=m.get("wall_clock_s"),
                   por_unidade=[dict(stored=o["stored_tokens"], full=o["full_tokens"], teto=o["store_token_ceiling"], budget_ok=o.get("budget_ok"),
                                     reducao=1 - o["stored_tokens"] / o["full_tokens"], ref_cache_miss=o.get("n_ref_cache_miss"),
                                     n_caption_calls=o.get("n_caption_calls"), n_caption_cached=o.get("n_caption_cached"),
                                     n_summary_cached=o.get("n_summary_cached")) for o in per])
    inv.append(row)
out["inventario"] = inv
out["inventario_resumo"] = dict(esperadas=len(PLAN), com_metrics=sum(r["metrics"] for r in inv), com_predictions=sum(r["predictions"] for r in inv),
                                modelos=sorted({r.get("model") for r in inv if r.get("model")}),
                                n_pred_diferente_n_questions=[r["dir"] for r in inv if r.get("n_pred") != r.get("n_questions")])
nt_units = [(r["dir"], u) for r in inv if r["system"] != "H3 v2" and r["metrics"] for u in r["por_unidade"]]
out["cache_referencia"] = dict(n_unidades_nt=len(nt_units), n_ref_cache_miss_total=sum((u["ref_cache_miss"] or 0) for _, u in nt_units),
                              unidades_com_miss=[d for d, u in nt_units if (u["ref_cache_miss"] or 0) != 0],
                              legendas=[dict(dir=r["dir"], caption_calls=sum(u["n_caption_calls"] or 0 for u in r["por_unidade"]),
                                             caption_cached=sum(u["n_caption_cached"] or 0 for u in r["por_unidade"])) for r in inv if r["metrics"]])

pair = []
for bench in BENCH:
    for mode in ("rag", "full"):
        ks = {s: set(load(s, bench, mode)) for s in ("H3 v2", "M1_h3", "C1", "FULL") if len(load(s, bench, mode))}
        if not ks:
            continue
        base = ks["H3 v2"]
        pair.append(dict(bench=bench, mode=mode, n={s: len(v) for s, v in ks.items()}, mesmas_chaves=all(v == base for v in ks.values()),
                         mesmo_gt=all(load(s, bench, mode)[k].get("gt") == load("H3 v2", bench, mode)[k].get("gt") for s in ks for k in ks[s])))
out["pareamento"] = pair

# níveis por sistema
niv = []
for bench in BENCH:
    for mode in ("rag", "full"):
        for s in ("H3 v2", "M1_h3", "C1", "FULL"):
            rr = load(s, bench, mode)
            if not rr:
                continue
            mk = METRIC[bench][0]
            row = dict(bench=bench, mode=mode, system=s, n=len(rr), mean=float(np.mean([float(x[mk]) for x in rr.values()])))
            if bench == "emembench":
                na = [float(x["score"]) for x in rr.values() if x["_na"]]; fa = [float(x["score"]) for x in rr.values() if not x["_na"]]
                row.update(n_na=len(na), acc_na=float(np.mean(na)) if na else None, n_fact=len(fa), acc_fact=float(np.mean(fa)) if fa else None)
            niv.append(row)
out["niveis"] = niv

# ---------------- 1) famílias pré-registradas (seção 6)
G1 = holm_family([cmp("FULL", "H3 v2", b, "rag") for b in BENCH], "G1")
r2 = cmp("FULL", "H3 v2", "emembench", "full"); r2["familia"] = "G2"; r2["p_holm"] = r2["p"]; r2["classe"] = classify(r2, r2["p"])
G2 = [r2]
G3 = holm_family([cmp("M1_h3", "H3 v2", b, "rag") for b in BENCH], "G3")
G4 = holm_family([cmp("FULL", "C1", b, "rag") for b in BENCH], "G4")
G5 = holm_family([cmp(A_, B_, "emembench", mode, "not answerable") for A_, B_, mode in
                  (("FULL", "C1", "rag"), ("FULL", "H3 v2", "rag"), ("FULL", "H3 v2", "full"))], "G5")
FAC = []
for A_, B_, mode in (("FULL", "C1", "rag"), ("FULL", "H3 v2", "rag"), ("FULL", "H3 v2", "full")):
    r = cmp(A_, B_, "emembench", mode, "factual"); r["familia"] = "factuais (não inferioridade, sem Holm)"; r["classe"] = classify(r, r["p"]); FAC.append(r)
DESC = []
for A_, B_ in (("C1", "H3 v2"), ("M1_h3", "C1"), ("M1_h3", "FULL")):
    for b in BENCH:
        r = cmp(A_, B_, b, "rag"); r["familia"] = "descritivo (p sem Holm)"; r["classe"] = classify(r, r["p"]); DESC.append(r)
out["familias"] = dict(G1=G1, G2=G2, G3=G3, G4=G4, G5=G5, factuais=FAC, descritivos=DESC)

# ---------------- 2) orçamento, redução e contexto (item 4 do critério da seção 7)
bud = []
for r in inv:
    if not r["metrics"]:
        continue
    d = E / r["dir"]
    viol = nctx = 0; ctxs = []
    for p in map(json.loads, open(d / "predictions.jsonl")):
        cx = p.get("context") or {}; nt = cx.get("nt") or {}
        if nt.get("ctx_le_Bq") is not None:
            nctx += 1; viol += int(not nt["ctx_le_Bq"])
        if cx.get("est_context_tokens") is not None:
            ctxs.append(cx["est_context_tokens"])
    units = r["por_unidade"]
    row = dict(dir=r["dir"], system=r["system"], mode=r["mode"], n_unidades=len(units),
               budget_ok_todas=all(bool(u["budget_ok"]) and u["stored"] <= u["teto"] for u in units) if r["system"] != "H3 v2" else None,
               reducao_min=min(u["reducao"] for u in units), reducao_max=max(u["reducao"] for u in units),
               reducao_agregada=1 - sum(u["stored"] for u in units) / sum(u["full"] for u in units),
               stored=sum(u["stored"] for u in units), full=sum(u["full"] for u in units),
               ctx_checked=nctx, ctx_gt_Bq=viol, ctx_mean=float(np.mean(ctxs)) if ctxs else None)
    if r["mode"] == "full" and r["system"] == "FULL":
        s_ = int(r["dir"].split("/")[0].replace("emembench_s", ""))
        h3 = {}
        for p in map(json.loads, open(E / f"emembench_s{s_}" / "summ_full" / "predictions.jsonl")):
            h3[(p["id"], p["difficulty"])] = (p.get("context") or {}).get("est_context_tokens")
        gt_ = eq = miss = 0; diffs = []
        for p in map(json.loads, open(d / "predictions.jsonl")):
            c = (p.get("context") or {}).get("est_context_tokens"); h = h3.get((p["id"], p["difficulty"]))
            if h is None or c is None:
                miss += 1; continue
            gt_ += int(c > h); eq += int(c == h); diffs.append(c - h)
        row.update(full_q_ctx_maior_que_h3=gt_, full_q_ctx_igual_h3=eq, full_sem_par=miss,
                   full_ctx_menos_h3_max=max(diffs) if diffs else None, h3_full_ctx_mean=float(np.mean([v for v in h3.values() if v is not None])))
    bud.append(row)
out["orcamento_contexto"] = bud

fc_units = [(r["dir"], u) for r in inv if r["system"] in ("FULL", "C1") and r["metrics"] for u in r["por_unidade"]]
c4_budget = all(bool(u["budget_ok"]) and u["stored"] <= u["teto"] for _, u in fc_units)
c4_red = all(u["reducao"] >= 0.40 for _, u in fc_units)
ragq = [r for r in bud if r["mode"] == "rag" and r["system"] in ("FULL", "C1", "M1_h3")]
c4_rag = all(r["ctx_gt_Bq"] == 0 and r["ctx_checked"] > 0 for r in ragq)
fullq = [r for r in bud if r["mode"] == "full" and r["system"] == "FULL"]
full_done = len(fullq) == 4
c4_full = full_done and all(r["full_q_ctx_maior_que_h3"] == 0 and r["full_sem_par"] == 0 for r in fullq)
c4 = c4_budget and c4_red and c4_rag and c4_full

# ---------------- 3) critérios pré-registrados (seção 7)
g1_em = [r for r in G1 if r["bench"] == "emembench"][0]
c1_ = g1_em["diff"] > 0 and g1_em["p_holm"] < 0.05
c2_ = not any(r["diff"] < 0 and r["p_holm"] < 0.05 for r in G1)
g2 = G2[0]
c3_ = full_done and not (g2["diff"] < 0 and g2["p_holm"] < 0.05)
em_equiv = g1_em["lo"] >= -MARGIN and g1_em["hi"] <= MARGIN
em_pior = g1_em["diff"] < 0 and g1_em["p_holm"] < 0.05
if c1_ and c2_ and c3_ and c4:
    tese = "replicada"
elif em_equiv or em_pior or (not c2_) or (full_done and not c3_) or (not c4):
    tese = "não replicada"
else:
    tese = "inconclusiva"
n_g1_melhor = sum(r["classe"] == "melhor" for r in G1)
forte = tese == "replicada" and n_g1_melhor >= 2
g3_em = [r for r in G3 if r["bench"] == "emembench"][0]
g3_equiv = g3_em["lo"] >= -MARGIN and g3_em["hi"] <= MARGIN
g3_pior = g3_em["diff"] < 0 and g3_em["p_holm"] < 0.05
if g3_em["diff"] > 0 and g3_em["p_holm"] < 0.05:
    bh = "replicada"
elif g3_equiv or g3_pior:
    bh = "não replicada"
else:
    bh = "inconclusiva"
na_c1 = [r for r in G5 if (r["A"], r["B"], r["mode"]) == ("FULL", "C1", "rag")][0]
fac_c1 = [r for r in FAC if (r["A"], r["B"], r["mode"]) == ("FULL", "C1", "rag")][0]
ab_a = na_c1["diff"] > 0 and na_c1["p_holm"] < 0.05
ab_b = fac_c1["nao_inferior_margem_-0.05"]
na_equiv = na_c1["lo"] >= -MARGIN and na_c1["hi"] <= MARGIN
na_pior = na_c1["diff"] < 0 and na_c1["p_holm"] < 0.05
if ab_a and ab_b:
    abst = "replicada"
elif na_equiv or na_pior or (not ab_b):
    abst = "não replicada"
else:
    abst = "inconclusiva"
out["criterios"] = dict(
    tese=dict(veredito=tese, replicacao_forte=bool(forte), n_G1_melhor=int(n_g1_melhor),
              i_G1_emembench_maior_holm_menor_005=bool(c1_), ii_G1_nenhum_pior=bool(c2_),
              iii_G2_full_feito=bool(full_done), iii_G2_full_nao_pior=bool(c3_),
              iv_orcamento_reducao_contexto=bool(c4), iv_budget_ok=bool(c4_budget), iv_reducao_ge_40=bool(c4_red),
              iv_rag_ctx_le_Bq=bool(c4_rag), iv_full_ctx_le_h3=bool(c4_full),
              G1_emembench_equivalente=bool(em_equiv), G1_emembench_significativamente_pior=bool(em_pior)),
    busca_hibrida=dict(veredito=bh, G3_emembench_maior_holm_menor_005=bool(g3_em["diff"] > 0 and g3_em["p_holm"] < 0.05),
                       G3_emembench_equivalente=bool(g3_equiv), G3_emembench_significativamente_pior=bool(g3_pior)),
    abstencao=dict(veredito=abst, G5_FULL_C1_rag_NA_maior_holm_menor_005=bool(ab_a), factuais_FULL_C1_rag_nao_inferior=bool(ab_b),
                   G5_FULL_C1_rag_NA_equivalente=bool(na_equiv), G5_FULL_C1_rag_NA_significativamente_pior=bool(na_pior)))

# ---------------- 4) comparação descritiva com o Qwen3-VL-4B (não entra nos testes)
qw = {}
t1 = json.load(open(NT / "analise_nt_t1.json"))
for r in t1["primarios"]:
    qw[("G1", "FULL", "H3 v2", r["bench"], "rag")] = r
r = t1["seguranca_emembench_full"]; qw[("G2", "FULL", "H3 v2", "emembench", "full")] = r
seg = json.load(open(NT / "analise_nt_seguintes.json"))
for r in seg["t2_isolados"]:
    if r.get("A") == "M1_h3" or r.get("system") == "M1_h3":
        qw[("G3", "M1_h3", "H3 v2", r.get("bench"), r.get("mode", "rag"))] = r
cf = json.load(open(CF / "analise_confirm.json"))
desc = []
for fam in ("G1", "G2", "G3", "G4", "G5", "factuais"):
    for r in out["familias"][fam]:
        row = dict(familia=fam, A=r["A"], B=r["B"], bench=r["bench"], mode=r["mode"], grupo=r["grupo"],
                   gemma=dict(diff=r["diff"], lo=r["lo"], hi=r["hi"], p=r["p"], p_holm=r.get("p_holm"), classe=r["classe"]))
        q = qw.get((fam, r["A"], r["B"], r["bench"], r["mode"]))
        if q is not None and r["grupo"] == "todas":
            row["qwen_seeds_1_4"] = dict(diff=q["diff"], lo=q["lo"], hi=q["hi"], p=q["p"], p_holm=q.get("p_holm3", q.get("p_holm")), classe=q.get("classe"))
        desc.append(row)
# Qwen seeds 5-8 (EMemBench) ao lado, das famílias correspondentes
q58 = {}
for fam_c, fam_g in (("F1", "G1"), ("F2", "G2"), ("F3", "G3")):
    for r in cf["seeds_5_8"][fam_c]:
        q58[(fam_g, r["A"], r["B"], r["mode"], "todas")] = r
for r in cf["seeds_5_8"]["F4"]:
    if r["mode"] == "rag":
        q58[("G4", r["A"], r["B"], "rag", "todas")] = r
for r in cf["seeds_5_8"]["F5"]:
    q58[("G5", r["A"], r["B"], r["mode"], "not answerable")] = r
for r in cf["seeds_5_8"]["factuais"]:
    q58[("factuais", r["A"], r["B"], r["mode"], "factual")] = r
for row in desc:
    q = q58.get((row["familia"], row["A"], row["B"], row["mode"], row["grupo"]))
    if q is not None and row["bench"] == "emembench":
        row["qwen_seeds_5_8"] = dict(diff=q["diff"], lo=q["lo"], hi=q["hi"], p=q["p"], p_holm=q.get("p_holm"), classe=q.get("classe"))
out["comparacao_descritiva_qwen"] = desc
out["qwen_t2_isolados_chaves"] = [sorted(r.keys()) for r in seg["t2_isolados"][:2]]

json.dump(out, open(E / "analise_vlm2.json", "w"), ensure_ascii=False, indent=1, default=float)
print("ok")
