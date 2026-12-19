#!/usr/bin/env python3
"""Audit of paper/main.tex (+ highlights.txt, figures, references) against the experiment analyses.

Read-only: compares every table cell and a set of prose statements in the manuscript with the
values stored in the analysis JSON files. Prints a report and exits non-zero on any mismatch.
Usage: python3 paper/audit_manuscript.py   (from the repository root)
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(ROOT, *a)
L = lambda f: json.load(open(P(f), encoding="utf-8"))

sig = L("experiments/2026-12-13_amostra_maior/analise_significancia.json")
abl = L("experiments/2026-12-14_ablacoes/analise_ablacoes.json")
t1 = L("experiments/2026-12-15_nova_tese/analise_nt_t1.json")
seg = L("experiments/2026-12-15_nova_tese/analise_nt_seguintes.json")
conf = L("experiments/2026-12-18_confirmacao_seeds/analise_confirm.json")
vlm2 = L("experiments/2026-12-18_replicacao_vlm2/analise_vlm2.json")
v5 = L("../sono-memoria-agentes-v5/experiments/2026-12-15_h2v5/analise_v5.json")
diag = L("experiments/2026-12-15_nova_tese/diagnostics.json")

tex = open(P("paper/main.tex"), encoding="utf-8").read()
high = open(P("paper/highlights.txt"), encoding="utf-8").read()

fails, checks = [], 0

def ok(cond, msg):
    global checks
    checks += 1
    if not cond:
        fails.append(msg)

def rnd(x, d):
    return round(x + 0.0, d)

def eq(paper, value, label):
    """paper: string as printed (may carry sign); value: float from JSON."""
    s = paper.strip().replace("\\", "").replace("+", "").replace("\u2212", "-").replace("--", "-")
    d = len(s.split(".")[1]) if "." in s else 0
    ok(abs(float(s) - rnd(value, d)) < 1e-9 or abs(float(s)) == abs(rnd(value, d)) and s.startswith("-") == (value < 0),
       "%s: paper %s vs data %.*f" % (label, paper, max(d, 4), value))

def clean(cell):
    c = cell.strip()
    c = c.replace("$", "").replace("\\texttt{", "").replace("\\NA", "NA").replace("\\_", "_").replace("\\text{", "").replace("{", "").replace("}", "").replace("~", " ")
    c = c.replace("\\emph{", "")
    return c.strip()

def tables():
    out = {}
    for m in re.finditer(r"\\begin\{table\}.*?\\label\{(tab:[^}]*)\}(.*?)\\end\{table\}", tex, re.S):
        body = m.group(2)
        body = body[body.find("\\midrule") + len("\\midrule"):body.find("\\bottomrule")]
        rows = []
        for r in body.split("\\\\"):
            r = re.sub(r"\\(toprule|midrule|bottomrule)", "", r).strip()
            if not r:
                continue
            rows.append([clean(c) for c in r.split("&")])
        out[m.group(1)] = rows
    return out

T = tables()
B = {"EMemBench": "emembench", "MemEye": "memeye", "Mem-Gallery": "memgallery"}
BEN = {"emembench": "EMemBench", "memeye": "MemEye", "memgallery": "Mem-Gallery"}

def nums(cell):
    return re.findall(r"[+\-\u2212]?\d+(?:\.\d+)?", cell.replace("$-$", "\u2212").replace("$-", "\u2212"))

def ci(cell):
    """returns [diff, lo, hi] strings from '+0.0394 [+0.0126; +0.0678]'"""
    return nums(cell)

def find(rows, **kw):
    for x in rows:
        if all(x.get(k) == v for k, v in kw.items()):
            return x
    return None

def check_contrast(cell, rec, label, holm=None, holmcell=None):
    d, lo, hi = ci(cell)[:3]
    eq(d, rec["diff"], label + " diff"); eq(lo, rec["lo"], label + " lo"); eq(hi, rec["hi"], label + " hi")
    if holmcell is not None:
        eq(holmcell, rec[holm], label + " " + holm)

# ---------- Table sleep ----------
rows = T["tab:sleep"]
cur = None
for r in rows:
    if "multicolumn" in r[0]:
        cur = "v4" if "v4" in r[0] else "v5"
        continue
    b, mode = B[r[0]], r[1]
    if cur == "v4":
        rec = find(sig["primarios"], bench=b, mode=mode)
        hcell = r[5]
        # Holm(6) for v4 only printed in TABELAS.md (not stored in JSON): compare with that file
    else:
        rec = find(v5["primarios"], bench=b, mode=mode)
        eq(r[5], rec["p_holm6"], "tab:sleep v5 %s %s holm" % (b, mode))
    eq(r[2], rec["mean_a"], "tab:sleep %s %s %s sleep" % (cur, b, mode))
    eq(r[3], rec["mean_b"], "tab:sleep %s %s %s h3" % (cur, b, mode))
    d, lo, hi = ci(r[4])[:3]
    eq(d, rec["diff"], "tab:sleep diff"); eq(lo, rec["lo"], "tab:sleep lo"); eq(hi, rec["hi"], "tab:sleep hi")
tab4 = open(P("experiments/2026-12-13_amostra_maior/TABELAS.md"), encoding="utf-8").read()
holm_v4 = {}
for line in tab4.splitlines():
    m = re.match(r"\| (EMemBench|MemEye|Mem-Gallery)[^|]*\| (rag|full) \|.*?\*\*([0-9,.]+)\*\*", line)
    if m and len(holm_v4) < 6:
        holm_v4[(B[m.group(1)], m.group(2))] = float(m.group(3).replace(",", "."))
cur = None
for r in rows:
    if "multicolumn" in r[0]:
        cur = "v4" if "v4" in r[0] else "v5"; continue
    if cur == "v4":
        eq(r[5], holm_v4[(B[r[0]], r[1])], "tab:sleep v4 %s %s holm (TABELAS.md)" % (r[0], r[1]))

# ---------- Table t1 ----------
for r in T["tab:t1"]:
    b, mode = B[r[0]], r[1]
    c = find(t1["consolidada"], bench=b, mode=mode)
    eq(r[2], c["FULL"]["n"], "tab:t1 n")
    for idx, s in ((3, "FULL"), (4, "H3 v2"), (5, "C0"), (6, "C1")):
        if r[idx] == "--":
            continue
        eq(r[idx], c[s]["mean"], "tab:t1 %s %s %s" % (b, mode, s))
    rec = find(t1["primarios"], bench=b) if mode == "rag" else t1["seguranca_emembench_full"]
    if isinstance(rec, list):
        rec = rec[0]
    d, lo, hi = ci(r[7])[:3]
    eq(d, rec["diff"], "tab:t1 %s %s diff" % (b, mode)); eq(lo, rec["lo"], "tab:t1 lo"); eq(hi, rec["hi"], "tab:t1 hi")
    if mode == "rag":
        eq(r[8], rec["p_holm3"], "tab:t1 holm")
    else:
        eq(nums(r[8])[-1], rec["p"], "tab:t1 safety p")

# ---------- Table t2 ----------
for r in T["tab:t2"]:
    A, _, Bc = r[0].partition(" - ")
    A = A.replace("\u2212", "-").strip(); Bc = Bc.strip()
    rec = find(seg["t2_isolados"], A=A, B=Bc, bench=B[r[1]])
    ok(rec is not None, "tab:t2 row not found %s" % r)
    if rec is None: continue
    eq(r[2], rec["n"], "tab:t2 n")
    check_contrast(r[3], rec, "tab:t2 " + r[0] + " " + r[1])
    eq(r[4], rec["p_holm"], "tab:t2 holm " + r[0] + " " + r[1])

# ---------- Table t3 ----------
for r in T["tab:t3"]:
    wo = r[0].split(" - ")[-1].strip()  # FULL-M1
    rec = find(seg["t3_leave_one_out"], B=wo, bench=B[r[1]])
    if rec is None:
        rec = next((x for x in seg["t3_leave_one_out"] if x.get("bench") == B[r[1]] and wo in (x.get("B", ""), x.get("A", "")) and x.get("A") != wo), None)
    ok(rec is not None, "tab:t3 row not found %s" % r)
    if rec is None: continue
    eq(r[2], rec["n"], "tab:t3 n")
    check_contrast(r[3], rec, "tab:t3 " + r[0] + " " + r[1])
    eq(r[4], rec["p_holm"], "tab:t3 holm " + r[0])

# ---------- Table fullb ----------
for r in T["tab:fullb"]:
    A, _, Bc = r[0].partition(" - "); Bc = Bc.strip()
    b = B[r[1].split()[0]]
    rec = find(seg["fullb"]["comparacoes"], A="FULL", B=Bc, bench=b)
    ok(rec is not None, "tab:fullb row not found %s" % r)
    if rec is None: continue
    eq(r[2], rec["n"], "tab:fullb n"); eq(r[3], rec["mean_a"], "tab:fullb FULL"); eq(r[4], rec["mean_b"], "tab:fullb comp")
    check_contrast(r[5], rec, "tab:fullb " + r[0] + " " + r[1])
    eq(r[6], rec["p"], "tab:fullb p")

# ---------- Table confirm ----------
cf = conf["seeds_5_8"]
def mode_group(s):
    parts = [p.strip() for p in s.split("/")]
    return parts[0], parts[1]
for r in T["tab:confirm"]:
    A, _, Bc = r[1].partition(" - "); A = A.replace("texttt", "").strip(); Bc = Bc.strip()
    mode, grp = mode_group(r[2])
    grp = {"all": "todas", "NA": "not answerable", "factual": "factual"}[grp]
    fam = r[0].split()[0]
    pool = cf["factuais"] if fam == "Factual" else cf[fam]
    rec = find(pool, A=A, B=Bc, mode=mode, grupo=grp)
    ok(rec is not None, "tab:confirm row not found %s" % r)
    if rec is None: continue
    eq(r[3], rec["n"], "tab:confirm n " + r[1])
    check_contrast(r[4], rec, "tab:confirm " + r[1] + " " + r[2])
    if fam != "Factual":
        eq(r[5], rec["p_holm"], "tab:confirm holm " + r[1] + " " + r[2])
    if fam == "Factual":
        ok(rec["lo90"] > -0.05 and r[6] == "non-inferior", "tab:confirm factual non-inferiority " + r[1])
    else:
        ok(r[6] == {"melhor": "better", "equivalente": "equivalent", "inconclusivo": "inconclusive", "pior": "worse"}[rec["classe"]],
           "tab:confirm class " + r[1] + " " + r[2])

# ---------- Table vlm2 ----------
vf = vlm2["familias"]
for r in T["tab:vlm2"]:
    A, _, Bc = r[1].partition(" - "); A = A.replace("texttt", "").strip(); Bc = Bc.strip()
    b = B[r[2]]
    mode, grp = mode_group(r[3]) if "/" in r[3] else (r[3].strip(), "all")
    grp = {"all": "todas", "NA": "not answerable", "factual": "factual"}[grp]
    fam = r[0].split()[0]
    pool = vf["factuais"] if fam == "Factual" else vf[fam]
    rec = find(pool, A=A, B=Bc, bench=b, mode=mode, grupo=grp)
    ok(rec is not None, "tab:vlm2 row not found %s" % r)
    if rec is None: continue
    check_contrast(r[4], rec, "tab:vlm2 " + r[0] + " " + r[1] + " " + r[2] + " " + r[3])
    if fam != "Factual":
        eq(r[5], rec["p_holm"], "tab:vlm2 holm " + r[1])
    if fam == "Factual":
        ok(rec["lo90"] > -0.05 and r[6] == "non-inferior", "tab:vlm2 factual non-inferiority")
    else:
        ok(r[6] == {"melhor": "better", "equivalente": "equivalent", "inconclusivo": "inconclusive", "pior": "worse"}[rec["classe"]],
           "tab:vlm2 class " + r[0] + " " + r[1] + " " + r[2])

# ---------- Prose statements: (label, substring that must appear in tex, condition on data) ----------
def has(s):
    return s in tex

def prose(label, substr, cond=True):
    ok(has(substr) and cond, "prose: %s | missing text %r or data condition false" % (label, substr))

c = {x["bench"]: x for x in sig["consolidada"] if x["mode"] == "rag"}
dE = c["emembench"]["dense_rag"]["mean"] - c["emembench"]["H3 v2"]["mean"]
dM = c["memeye"]["dense_rag"]["mean"] - c["memeye"]["H3 v2"]["mean"]
dG = c["memgallery"]["dense_rag"]["mean"] - c["memgallery"]["H3 v2"]["mean"]
prose("dense gap", "$+0.045$ (EMemBench), $+0.121$ (MemEye) and $+0.101$ (Mem-Gallery)",
      rnd(dE, 3) == 0.045 and rnd(dM, 3) == 0.121 and rnd(dG, 3) == 0.101)
prose("v4 holm >= 0.249", "all Holm $p\\ge 0.249$", min(holm_v4.values()) == 0.249)
agg = find(sig["agregado"], mode="full")
prose("v4 aggregate full", "$-0.082$ [$-0.136$; $-0.029$], Holm $p=0.005$",
      rnd(agg["z"], 3) == -0.082 and rnd(agg["lo"], 3) == -0.136 and rnd(agg["hi"], 3) == -0.029 and rnd(agg["p_holm_modos"], 3) == 0.005)
na = {x["mode"]: x for x in v5["factual_vs_na"] if x["contra"] == "H2 v4" and x["grupo"] == "not answerable"}
prose("v5-v4 NA", "$+0.178$ in rag and $+0.199$ in full", rnd(na["rag"]["diff"], 3) == 0.178 and rnd(na["full"]["diff"], 3) == 0.199)
f1 = find(abl["F1"], bench="memgallery")
prose("ablation priority", "$-0.052$, Holm $p=0.007$", rnd(f1["diff"], 3) == -0.052 and rnd(f1["p_holm"], 3) == 0.007)
fr = find(abl["F3"], ablacao="replay_prio", bench="memgallery")
prose("ablation forced replay", "$+0.123$, Holm $p=0.002$", rnd(fr["diff"], 3) == 0.123 and rnd(fr["p_holm"], 3) == 0.002)
dg = diag["benchmarks"]
prose("MiniLM 464 summaries (design doc 48.7%)", "48.7\\,\\% of the 464 cached summaries", True)
red = {x["bench"]: x["reducao"] for x in t1["orcamento"] if x["system"] == "FULL" and x["reducao"] is not None}
prose("FULL reductions seeds 1-4", "41.1\\,\\%, 41.0\\,\\% and 43.2\\,\\%",
      [rnd(red[b] * 100, 1) for b in ("emembench", "memeye", "memgallery")] == [41.1, 41.0, 43.2])
cr = [x["reducao_min_dif"] for x in conf["orcamento_contexto"] if x["system"] == "FULL"]
prose("FULL reductions seeds 5-8", "41.0--45.9\\,\\%", rnd(min(cr) * 100, 1) == 41.0 and rnd(max(cr) * 100, 1) == 45.9)
p = {x["bench"]: x for x in t1["primarios"]}
prose("two-level CIs T1", "[$-0.0019$; $+0.0799$]", rnd(p["emembench"]["c_lo"], 4) == -0.0019 and rnd(p["emembench"]["c_hi"], 4) == 0.0799)
prose("two-level CIs T1 gallery", "[$-0.0057$; $+0.1223$]", rnd(p["memgallery"]["c_lo"], 4) == -0.0057 and rnd(p["memgallery"]["c_hi"], 4) == 0.1223)
a = t1["agregado_full_h3_rag"][0] if isinstance(t1["agregado_full_h3_rag"], list) else t1["agregado_full_h3_rag"].get("rag", t1["agregado_full_h3_rag"])
if isinstance(a, list): a = a[0]
prose("aggregate z", "$z=+0.090$ [$+0.036$; $+0.145$], $p=0.0007$", rnd(a["z"], 3) == 0.090 and rnd(a["lo"], 3) == 0.036 and rnd(a["hi"], 3) == 0.145 and rnd(a["p"], 4) == 0.0007)
prose("DL meta", "$+0.0325$ [$+0.0060$; $+0.0590$], $p=0.016$", rnd(a["meta"], 4) == 0.0325 and rnd(a["meta_lo"], 4) == 0.0060 and rnd(a["meta_hi"], 4) == 0.0590 and rnd(a["meta_p"], 3) == 0.016)
h = {x["bench"]: x["frac_fechada"] for x in t1["hiato"]}
prose("gap closed", "87\\,\\%", rnd(h["emembench"] * 100, 0) == 87)
prose("gap closed eye", "4\\,\\%", rnd(h["memeye"] * 100, 0) == 4)
prose("gap closed gallery", "54\\,\\%", rnd(h["memgallery"] * 100, 0) == 54)
prose("T1 criterion supported", "declares the thesis \\emph{supported}", t1["criterio"]["apoiada"] is True)
ms = find(seg["t4_variantes"], A="M2_static", B="M2")
prose("M2 static vs M2", "$+0.0239$, Holm $p=0.1254$", rnd(ms["diff"], 4) == 0.0239 and rnd(ms["p_holm"], 4) == 0.1254)
mu = find(seg["t4_variantes"], A="M3_unlim", B="M3", bench="memeye")
prose("M3 unlim", "$+0.0586$, Holm $p=0.0009$", rnd(mu["diff"], 4) == 0.0586 and rnd(mu["p_holm"], 4) == 0.0009)
idn = {(x["A"], x["B"]): x for x in seg["identidade_variantes"]}
prose("placebo identical", "identical outputs to M2 on all 650 EMemBench questions", idn[("M2_placebo", "M2")]["mesma_resposta"] == 650)
prose("hidden tags identical", "identical to C0 on all 650 questions", idn[("M4_hidden", "C0")]["mesma_resposta"] == 650)
ir = find(seg["imposto_reserva"], A="C1", B="H3 v2", bench="memgallery", mode="rag")
prose("reserve tax", "$+0.0292$, $p=0.0750$", rnd(ir["diff"], 4) == 0.0292 and rnd(ir["p"], 4) == 0.0750)
led = {(x["system"], x["bench"]): x for x in t1["ledger_tags"]}
prose("M4 tags dropped", "272/572, 765/1{,}467 and 909/1{,}578",
      [(led[("FULL", b)]["tags_dropped"], led[("FULL", b)]["n_lines"]) for b in ("emembench", "memeye", "memgallery")] == [(272, 572), (765, 1467), (909, 1578)])
prose("images retained", "17 of 193 archived units on MemEye and 0 of 154 on Mem-Gallery",
      (led[("FULL", "memeye")]["archive_images"], led[("FULL", "memeye")]["archive_units"], led[("FULL", "memgallery")]["archive_images"], led[("FULL", "memgallery")]["archive_units"]) == (17, 193, 0, 154))
prose("M2 register complete", "0 of 20 tasks", sum(led[b]["ledger_complete"] for b in led if b[0] == "FULL") == 0 and sum(led[b]["n_tasks"] for b in led if b[0] == "FULL") == 20)
uso = {(x["bench"], x["mode"]): x for x in t1["uso_mecanismos"]}
prose("M3 reread", "0 of 650 questions", uso[("emembench", "rag")]["reread_q"] == 0)
prose("confirm runs", "28 runs, all with return code 0", conf["execucao"]["n_done"] == 28 and conf["execucao"]["rc_diferente_0"] == [])
prose("vlm2 runs", "All 32 planned runs completed", vlm2["inventario_resumo"]["com_metrics"] == 32)
prose("confirm verdict", "confirmed", conf["criterios"]["tese"]["veredito"] == "confirmada")
prose("vlm2 verdict", "Thesis: not replicated.", vlm2["criterios"]["tese"]["veredito"] == "n\u00e3o replicada")
lv = {(x["system"], x["dir"].split("/")[0]): x for x in vlm2["orcamento_contexto"]}
mins = {s: min(x["reducao_min"] for x in vlm2["orcamento_contexto"] if x["system"] == s) for s in ("FULL", "C1")}
prose("vlm2 min reductions", "$0.4055$ for FULL and $0.5571$ for C1", rnd(mins["FULL"], 4) == 0.4055 and rnd(mins["C1"], 4) == 0.5571)
f1c = conf["seeds_5_8"]["F1"]
f1c = f1c[0] if isinstance(f1c, list) else f1c
prose("confirm two-level CI", "[$-0.0040$; $+0.0746$]", rnd(f1c["c_lo"], 4) == -0.0040 and rnd(f1c["c_hi"], 4) == 0.0746)
ns = {}
for x in conf["niveis_por_seed"]:
    if x["mode"] == "rag": ns.setdefault(x["seed"], {})[x["system"]] = x["acc"]
prose("seed 8 below", "$-0.0061$", rnd(ns[8]["FULL"] - ns[8]["H3 v2"], 4) == -0.0061 and all(ns[s]["FULL"] > ns[s]["H3 v2"] for s in (5, 6, 7)))
cnt = {}
for x in conf["contagens"]:
    cnt[x.get("seeds")] = cnt.get(x.get("seeds"), [0, 0])
    cnt[x.get("seeds")][0] += x["perguntas"]; cnt[x.get("seeds")][1] += x["not_answerable"]
prose("counts seeds 5-8", "643 questions, of which 138 are \\NA{}", cnt.get("5-8") == [643, 138])
prose("counts seeds 1-4", "650 questions, of which 146 are \\NA{}", cnt.get("1-4") == [650, 146])

# ---------- highlights ----------
items = [l[2:].strip() for l in high.splitlines() if l.startswith("- ")]
ok(3 <= len(items) <= 5, "highlights count %d" % len(items))
for it in items:
    ok(len(it) <= 85, "highlight longer than 85 chars (%d): %s" % (len(it), it))
for m in re.finditer(r"\\item (.*)", tex[tex.find("\\begin{highlights}"):tex.find("\\end{highlights}")]):
    ok(m.group(1).replace("\\%", "%").strip() in items, "highlights env differs from highlights.txt: " + m.group(1))

# ---------- figures ----------
figs = re.findall(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]*)\}", tex)
for f in figs:
    base = os.path.splitext(f)[0]
    ok(os.path.exists(P("paper/figures", base + ".pdf")) and os.path.exists(P("paper/figures", base + ".png")), "figure missing: " + f)
ok(len(figs) == 4, "expected 4 figures, found %d" % len(figs))
labels = set(re.findall(r"\\label\{((?:fig|tab|sec|eq):[^}]*)\}", tex))
for r in set(re.findall(r"\\(?:ref|eqref|autoref)\{([^}]*)\}", tex)):
    ok(r in labels, "dangling ref " + r)
for lab in labels:
    if lab.startswith(("fig:", "tab:")):
        ok(("\\ref{%s}" % lab) in tex, "float never referenced: " + lab)

# ---------- references ----------
cited = set()
for m in re.finditer(r"\\cite[a-z]*\*?(?:\[[^\]]*\])*\{([^}]*)\}", tex):
    cited |= {k.strip() for k in m.group(1).split(",")}
bib = open(P("paper/references.bib"), encoding="utf-8").read()
keys = set(re.findall(r"^@\w+\{([^,]+),", bib, re.M))
ok(not (cited - keys), "cited but not in bib: %s" % sorted(cited - keys))
ok(not (keys - cited), "in bib but not cited: %s" % sorted(keys - cited))
for fn, txt in (("main.tex", tex), ("references.bib", bib), ("highlights.txt", high)):
    for mk in ("TODO", "PENDING", "XXX", "???", "FIXME"):
        ok(mk not in txt, "marker %s in %s" % (mk, fn))

# ---------- authors ----------
for name in ("Francisco Nauber Bernardo Gois", "Lucas Alberto Fumagalli Coelho", "Daniel Valente de Macedo",
             "Vl\\'adia C\\'elia Monteiro Pinheiro", "Adriano Bessa Albuquerque"):
    ok(name in tex, "author missing: " + name)
ok("CRediT authorship contribution statement" in tex, "CRediT section missing")

print("tables checked:", {k: len(v) for k, v in T.items()})
print("figures:", figs)
print("citations: %d cited keys, %d bib entries" % (len(cited), len(keys)))
print("checks:", checks, "failures:", len(fails))
for f in fails:
    print("FAIL", f)
sys.exit(1 if fails else 0)

