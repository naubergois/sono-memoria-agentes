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
vlm3 = L("experiments/2026-12-19_replicacao_vlm3/analise_vlm3.json")
# H2 v5 results: in-repo copy (experiments/2026-12-15_h2v5) or the sibling worktree used during development
_v5_local = "experiments/2026-12-15_h2v5/analise_v5.json"
v5 = L(_v5_local if os.path.exists(P(_v5_local)) else "../sono-memoria-agentes-v5/experiments/2026-12-15_h2v5/analise_v5.json")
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

# ---------- Table vlm3 ----------
vf3 = vlm3["familias"]
ok("tab:vlm3" in T and len(T["tab:vlm3"]) == 16, "tab:vlm3 row count")
for r in T.get("tab:vlm3", []):
    A, _, Bc = r[1].partition(" - "); A = A.replace("texttt", "").strip(); Bc = Bc.strip()
    b = B[r[2]]
    mode, grp = mode_group(r[3]) if "/" in r[3] else (r[3].strip(), "all")
    grp = {"all": "todas", "NA": "not answerable", "factual": "factual"}[grp]
    fam = r[0].split()[0]
    pool = vf3["factuais"] if fam == "Factual" else vf3[fam]
    rec = find(pool, A=A, B=Bc, bench=b, mode=mode, grupo=grp)
    ok(rec is not None, "tab:vlm3 row not found %s" % r)
    if rec is None: continue
    check_contrast(r[4], rec, "tab:vlm3 " + r[0] + " " + r[1] + " " + r[2] + " " + r[3])
    if fam != "Factual":
        eq(r[5], rec["p_holm"], "tab:vlm3 holm " + r[1])
    if fam == "Factual":
        ok(rec["lo90"] > -0.05 and r[6] == "non-inferior", "tab:vlm3 factual non-inferiority")
    else:
        ok(r[6] == {"melhor": "better", "equivalente": "equivalent", "inconclusivo": "inconclusive", "pior": "worse"}[rec["classe"]],
           "tab:vlm3 class " + r[0] + " " + r[1] + " " + r[2])

# ---------- Table families ----------
ok("tab:families" in T and len(T["tab:families"]) == 8, "tab:families row count")
fam_rows = {r[0]: r for r in T.get("tab:families", [])}
def first_num(cell):
    m = re.search(r"[+-]?\d+\.\d+", cell)
    return m.group(0) if m else ""
def all_nums(cell):
    return re.findall(r"[+-]?\d+\.\d+", cell)
# Qwen seeds 1-4 and 5-8, Gemma, Ministral
q_g1_em = find(t1["primarios"], bench="emembench")["diff"]
q_g1_em_s58 = find(conf["seeds_5_8"]["F1"], A="FULL", B="H3 v2")["diff"]
q_g1_me = find(t1["primarios"], bench="memeye")["diff"]
q_g1_mg = find(t1["primarios"], bench="memgallery")["diff"]
g2_raw = t1["seguranca_emembench_full"]
q_g2_em = (g2_raw[0] if isinstance(g2_raw, list) else g2_raw)["diff"]
q_g4_em = find(t1["full_vs_controles"], contra="C1", bench="emembench", mode="rag")["diff"]
q_g4_em_s58 = find(conf["seeds_5_8"]["F4"], A="FULL", B="C1", mode="rag")["diff"]
q_g5_em = find(t1["abstencao_full_vs_controles"], contra="C1", mode="rag", grupo="not answerable")["diff"]
q_g5_em_s58 = find(conf["seeds_5_8"]["F5"], A="FULL", B="C1", mode="rag", grupo="not answerable")["diff"]

r_em = fam_rows["G1 EMemBench rag (FULL - H3 v2)"]
nums_q = all_nums(r_em[1])
eq(nums_q[0], q_g1_em, "tab:families qwen G1 em"); eq(nums_q[1], q_g1_em_s58, "tab:families qwen G1 em s58")
eq(first_num(r_em[2]), find(vf["G1"], bench="emembench")["diff"], "tab:families gemma G1 em")
eq(first_num(r_em[3]), find(vf3["G1"], bench="emembench")["diff"], "tab:families ministral G1 em")

r_me = fam_rows["G1 MemEye rag (FULL - H3 v2)"]
eq(first_num(r_me[1]), q_g1_me, "tab:families qwen G1 me")
eq(first_num(r_me[2]), find(vf["G1"], bench="memeye")["diff"], "tab:families gemma G1 me")
eq(first_num(r_me[3]), find(vf3["G1"], bench="memeye")["diff"], "tab:families ministral G1 me")

r_mg = fam_rows["G1 Mem-Gallery rag (FULL - H3 v2)"]
eq(first_num(r_mg[1]), q_g1_mg, "tab:families qwen G1 mg")
eq(first_num(r_mg[2]), find(vf["G1"], bench="memgallery")["diff"], "tab:families gemma G1 mg")
eq(first_num(r_mg[3]), find(vf3["G1"], bench="memgallery")["diff"], "tab:families ministral G1 mg")

r_g2 = fam_rows["G2 EMemBench full (FULL - H3 v2)"]
eq(first_num(r_g2[1]), q_g2_em, "tab:families qwen G2 em")
eq(first_num(r_g2[2]), find(vf["G2"], bench="emembench")["diff"], "tab:families gemma G2 em")
eq(first_num(r_g2[3]), find(vf3["G2"], bench="emembench")["diff"], "tab:families ministral G2 em")

r_g4 = fam_rows["G4 EMemBench rag (FULL - C1)"]
nums_g4 = all_nums(r_g4[1])
eq(nums_g4[0], q_g4_em, "tab:families qwen G4 em"); eq(nums_g4[1], q_g4_em_s58, "tab:families qwen G4 em s58")
eq(first_num(r_g4[2]), find(vf["G4"], bench="emembench")["diff"], "tab:families gemma G4 em")
eq(first_num(r_g4[3]), find(vf3["G4"], bench="emembench")["diff"], "tab:families ministral G4 em")

r_g5 = fam_rows["G5 EMemBench rag NA (FULL - C1)"]
nums_g5 = all_nums(r_g5[1])
eq(nums_g5[0], q_g5_em, "tab:families qwen G5 em"); eq(nums_g5[1], q_g5_em_s58, "tab:families qwen G5 em s58")
eq(first_num(r_g5[2]), find(vf["G5"], A="FULL", B="C1", mode="rag")["diff"], "tab:families gemma G5 em")
eq(first_num(r_g5[3]), find(vf3["G5"], A="FULL", B="C1", mode="rag")["diff"], "tab:families ministral G5 em")

# ---------- Table posthoc (exploratory, not pre-registered) ----------
ph = L("experiments/2026-12-31_contrastes_posthoc/analise_posthoc.json")
ph_rows = ph["full_vs_m1h3"] + ph["full_vs_h2v5"]
ok(len(T.get("tab:posthoc", [])) == len(ph_rows) == 13, "tab:posthoc row count")
for r in T.get("tab:posthoc", []):
    Bc = r[0].partition(" - ")[2].strip()
    seeds = "5-8" if "s5--8" in r[1] else "1-4"
    rec = find(ph_rows, vlm=r[1].replace("(s5--8)", "").strip(), B=Bc, bench=B[r[2]], seeds=seeds)
    ok(rec is not None, "tab:posthoc row not found %s" % r)
    if rec is None: continue
    lab = "tab:posthoc " + " ".join(r[:3])
    check_contrast(r[3], rec, lab, "p_holm", r[5])
    lo, hi = ci(r[4])[:2]
    eq(lo, rec["c_lo"], lab + " c_lo"); eq(hi, rec["c_hi"], lab + " c_hi")
    ok(r[6] == {"melhor": "better", "equivalente": "equivalent", "inconclusivo": "inconclusive", "pior": "worse"}[rec["classe"]], lab + " class")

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
mins3 = {sys_k: min(x["reducao_min"] for x in vlm3["orcamento_contexto"] if x["system"] == sys_k) for sys_k in ("FULL", "C1", "M1_h3")}
maxs3 = {sys_k: max(x["reducao_max"] for x in vlm3["orcamento_contexto"] if x["system"] == sys_k) for sys_k in ("FULL", "C1", "M1_h3")}
prose("vlm3 min reductions", "40.4--42.9\\,\\% for FULL (minimum $0.4037$)",
      rnd(mins3["FULL"], 4) == 0.4037 and rnd(mins3["FULL"]*100, 1) == 40.4 and rnd(maxs3["FULL"]*100, 1) == 42.9)
prose("vlm3 C1 reductions", "55.7--58.3\\,\\% for C1 (minimum $0.5567$)",
      rnd(mins3["C1"], 4) == 0.5567 and rnd(mins3["C1"]*100, 1) == 55.7 and rnd(maxs3["C1"]*100, 1) == 58.3)
prose("vlm3 M1_h3 reductions", "40.0--44.0\\,\\% for \\texttt{M1\\_h3}",
      rnd(mins3["M1_h3"]*100, 1) == 40.0 and rnd(maxs3["M1_h3"]*100, 1) == 44.0)
g1_v3 = find(vf3["G1"], bench="emembench")
prose("vlm3 G1 two-level CI", "two-level CI $[+0.0529$; $+0.1196]$",
      rnd(g1_v3["c_lo"], 4) == 0.0529 and rnd(g1_v3["c_hi"], 4) == 0.1196)
g3_me_v3 = find(vf3["G3"], bench="memeye")
prose("vlm3 G3 MemEye two-level CI", "two-level CI $[+0.0067$; $+0.0759]$",
      rnd(g3_me_v3["c_lo"], 4) == 0.0067 and rnd(g3_me_v3["c_hi"], 4) == 0.0759)
g4_em_v3 = find(vf3["G4"], bench="emembench")
prose("vlm3 G4 EMemBench two-level CI", "two-level CI $[+0.0081$; $+0.0853]$",
      rnd(g4_em_v3["c_lo"], 4) == 0.0081 and rnd(g4_em_v3["c_hi"], 4) == 0.0853)
g5_h3_v3 = find(vf3["G5"], A="FULL", B="H3 v2", mode="rag")
prose("vlm3 G5 H3 two-level CI", "two-level CI $[+0.0608$; $+0.2887]$",
      rnd(g5_h3_v3["c_lo"], 4) == 0.0608 and rnd(g5_h3_v3["c_hi"], 4) == 0.2887)
g1_mg_v2 = find(vf["G1"], bench="memgallery")
prose("vlm2 G1 Mem-Gallery two-level CI", "($[+0.0136$; $+0.1831]$)",
      rnd(g1_mg_v2["c_lo"], 4) == 0.0136 and rnd(g1_mg_v2["c_hi"], 4) == 0.1831)
f_c1_v3 = find(vf3["factuais"], A="FULL", B="C1", mode="rag")
prose("vlm3 factual C1", "FULL $-$ C1 rag $+0.0313$ ($p=0.0353$, 90\\,\\% CI lower bound $+0.0063>-0.05$)",
      rnd(f_c1_v3["diff"], 4) == 0.0313 and rnd(f_c1_v3["p"], 4) == 0.0353 and rnd(f_c1_v3["lo90"], 4) == 0.0063)
f_h3_v3 = find(vf3["factuais"], A="FULL", B="H3 v2", mode="rag")
prose("vlm3 factual H3 rag", "FULL $-$ H3~v2 rag $+0.0595$ ($p=0.0004$, 90\\,\\% CI lower bound $+0.0327>-0.05$)",
      rnd(f_h3_v3["diff"], 4) == 0.0595 and rnd(f_h3_v3["p"], 4) == 0.0004 and rnd(f_h3_v3["lo90"], 4) == 0.0327)
f_h3f_v3 = find(vf3["factuais"], A="FULL", B="H3 v2", mode="full")
prose("vlm3 factual H3 full", "FULL $-$ H3~v2 full $-0.0132$ ($p=0.2792$, 90\\,\\% CI lower bound $-0.0342>-0.05$)",
      rnd(f_h3f_v3["diff"], 4) == -0.0132 and rnd(f_h3f_v3["p"], 4) == 0.2792 and rnd(f_h3f_v3["lo90"], 4) == -0.0342)
prose("vlm3 verdict replicated", "tie-break 2/3 in favour of the thesis",
      vlm3["criterios"]["tese"]["veredito"] == "replicada" and vlm3["criterios"]["tese"]["desempate_qwen_vs_gemma"] == "pro_tese_2_de_3_familias")
prose("vlm3 abstention replicated", "Abstention (G5): replicated.",
      vlm3["criterios"]["abstencao"]["veredito"] == "replicada")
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

phf = lambda k, **kw: find(ph[k], **kw)
_a, _b, _c = phf("full_vs_m1h3", vlm="Ministral-3-3B", bench="emembench"), phf("full_vs_m1h3", vlm="Ministral-3-3B", bench="memeye"), phf("full_vs_m1h3", vlm="Gemma 3 4B", bench="memgallery")
prose("posthoc Ministral EMemBench", "Ministral-3-3B on EMemBench ($+0.0568$, two-level CI excluding zero)", rnd(_a["diff"], 4) == 0.0568 and _a["c_lo"] > 0)
prose("posthoc Ministral MemEye", "negative, inconclusive difference on MemEye ($-0.0371$)", rnd(_b["diff"], 4) == -0.0371 and _b["classe"] == "inconclusivo")
prose("posthoc Gemma Mem-Gallery", "Gemma~3 4B on Mem-Gallery ($+0.0505$, two-level CI including zero)", rnd(_c["diff"], 4) == 0.0505 and _c["c_lo"] < 0 < _c["c_hi"])
_h = phf("h2v5_vs_h3_holm3_rag", bench="emembench")
prose("posthoc v5 Holm over 3", "the adjusted $p$ of H2~v5 would be $0.0303$", rnd(_h["p_holm3"], 4) == 0.0303)
_d, _e = phf("full_vs_h2v5", bench="emembench"), phf("full_vs_h2v5", bench="memgallery")
prose("posthoc FULL vs v5 EMemBench", "the same accuracy ($+0.0001$)", rnd(_d["diff"], 4) == 0.0001)
prose("posthoc FULL vs v5 Mem-Gallery", "lies on Mem-Gallery ($+0.1134$, Holm $p=0.0003$)", rnd(_e["diff"], 4) == 0.1134 and rnd(_e["p_holm"], 4) == 0.0003)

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
# Expected figures, in order of appearance: 2 didactic figures (Sections 3 and 4) + 4 result figures.
EXPECTED_FIGS = ["fig_method_full_architecture.pdf", "fig_experimental_protocol.pdf",
                 "fig3_abstention_sleep.pdf", "fig1_main_results.pdf",
                 "fig2_ablations.pdf", "fig4_cross_vlm_replication.pdf"]
ok(len(figs) == 6, "expected 6 figures, found %d" % len(figs))
ok(figs == EXPECTED_FIGS, "figure list/order differs from expected: %s" % figs)
ok(len(set(figs)) == len(figs), "duplicate figure inclusion: %s" % figs)
fig_envs = re.findall(r"\\begin\{figure\*?\}(?:\[[^\]]*\])?(.*?)\\end\{figure\*?\}", tex, re.S)
ok(len(fig_envs) == 6, "expected 6 figure environments, found %d" % len(fig_envs))
for env in fig_envs:
    inc = re.findall(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]*)\}", env)
    labs = re.findall(r"\\label\{(fig:[^}]*)\}", env)
    ok(len(inc) == 1 and len(labs) == 1 and "\\caption{" in env,
       "figure environment without exactly one graphic, one label and a caption: %s" % inc)
for lab in ("fig:method", "fig:protocol"):
    ok(("\\label{%s}" % lab) in tex, "didactic figure label missing: " + lab)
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
             "Vl\\'adia C\\'elia Monteiro Pinheiro", "Adriano Bessa Albuquerque", "Alexandre Lobo"):
    ok(name in tex, "author missing: " + name)
ok("CRediT authorship contribution statement" in tex, "CRediT section missing")

print("tables checked:", {k: len(v) for k, v in T.items()})
print("figures:", figs)
print("citations: %d cited keys, %d bib entries" % (len(cited), len(keys)))
print("checks:", checks, "failures:", len(fails))
for f in fails:
    print("FAIL", f)
sys.exit(1 if fails else 0)

