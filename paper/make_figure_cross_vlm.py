# Cross-VLM replication figure across 3 independent VLM families:
# Gemma 3 4B (analise_vlm2.json), Ministral-3-3B (analise_vlm3.json), and descriptive Qwen3-VL-4B.
import json, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Liberation Sans", "Arial", "Helvetica", "DejaVu Sans"],
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
})
FS = 7.2  # pt; the canvas has the text width (390 pt), so sizes are final page sizes

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
v2 = json.load(open(os.path.join(ROOT, "experiments/2026-12-18_replicacao_vlm2/analise_vlm2.json"), encoding="utf-8"))
v3 = json.load(open(os.path.join(ROOT, "experiments/2026-12-19_replicacao_vlm3/analise_vlm3.json"), encoding="utf-8"))
t1 = json.load(open(os.path.join(ROOT, "experiments/2026-12-15_nova_tese/analise_nt_t1.json"), encoding="utf-8"))
seg = json.load(open(os.path.join(ROOT, "experiments/2026-12-15_nova_tese/analise_nt_seguintes.json"), encoding="utf-8"))
cf = json.load(open(os.path.join(ROOT, "experiments/2026-12-18_confirmacao_seeds/analise_confirm.json"), encoding="utf-8"))

def grab(v, fam, A, B, bench, mode, grp="todas"):
    pool = v["familias"][fam]
    if isinstance(pool, dict): pool = [pool]
    for x in pool:
        if x.get("A") == A and x.get("B") == B and x.get("bench") == bench and x.get("mode") == mode and x.get("grupo") == grp:
            return (x["diff"], x["lo"], x["hi"])
    raise KeyError((fam, A, B, bench, mode, grp))

def q14(kind, bench, mode="rag"):
    if kind == "G1":
        for x in t1["primarios"]:
            if x["bench"] == bench: return (x["diff"], x["lo"], x["hi"])
    elif kind == "G2":
        x = t1["seguranca_emembench_full"]
        return (x["diff"], x["lo"], x["hi"])
    elif kind == "G3":
        for x in seg["t2_isolados"]:
            if x["A"] == "M1_h3" and x["B"] == "H3 v2" and x["bench"] == bench: return (x["diff"], x["lo"], x["hi"])
    elif kind == "G4":
        for x in t1["full_vs_controles"]:
            if x["contra"] == "C1" and x["bench"] == bench and x["mode"] == mode: return (x["diff"], x["lo"], x["hi"])
    return None

def q58(fam, A, B, mode, grp="todas"):
    pool = cf["seeds_5_8"][fam]
    if isinstance(pool, dict): pool = [pool]
    for x in pool:
        if x.get("A") == A and x.get("B") == B and x.get("mode") == mode and x.get("grupo") == grp:
            return (x["diff"], x["lo"], x["hi"])
    return None

specs = [
    ("G1  FULL - H3 v2   EMemBench rag",   ("G1","FULL","H3 v2","emembench","rag","todas"),   q14("G1","emembench"),  q58("F1","FULL","H3 v2","rag")),
    ("G1  FULL - H3 v2   MemEye rag",      ("G1","FULL","H3 v2","memeye","rag","todas"),      q14("G1","memeye"),     None),
    ("G1  FULL - H3 v2   Mem-Gallery rag", ("G1","FULL","H3 v2","memgallery","rag","todas"),  q14("G1","memgallery"), None),
    ("G2  FULL - H3 v2   EMemBench full",  ("G2","FULL","H3 v2","emembench","full","todas"),  q14("G2","emembench"),  q58("F2","FULL","H3 v2","full")),
    ("G3  M1_h3 - H3 v2  EMemBench rag",   ("G3","M1_h3","H3 v2","emembench","rag","todas"),  q14("G3","emembench"),  q58("F3","M1_h3","H3 v2","rag")),
    ("G3  M1_h3 - H3 v2  MemEye rag",      ("G3","M1_h3","H3 v2","memeye","rag","todas"),     q14("G3","memeye"),     None),
    ("G3  M1_h3 - H3 v2  Mem-Gallery rag", ("G3","M1_h3","H3 v2","memgallery","rag","todas"), q14("G3","memgallery"), None),
    ("G4  FULL - C1      EMemBench rag",   ("G4","FULL","C1","emembench","rag","todas"),      q14("G4","emembench"),  q58("F4","FULL","C1","rag")),
    ("G4  FULL - C1      MemEye rag",      ("G4","FULL","C1","memeye","rag","todas"),         q14("G4","memeye"),     None),
    ("G4  FULL - C1      Mem-Gallery rag", ("G4","FULL","C1","memgallery","rag","todas"),     q14("G4","memgallery"), None),
    ("G5  FULL - C1      EMemBench rag, NA",   ("G5","FULL","C1","emembench","rag","not answerable"),    None, q58("F5","FULL","C1","rag","not answerable")),
    ("G5  FULL - H3 v2   EMemBench rag, NA",   ("G5","FULL","H3 v2","emembench","rag","not answerable"), None, q58("F5","FULL","H3 v2","rag","not answerable")),
    ("G5  FULL - H3 v2   EMemBench full, NA",  ("G5","FULL","H3 v2","emembench","full","not answerable"),None, q58("F5","FULL","H3 v2","full","not answerable")),
]

H = 392.0
fig = plt.figure(figsize=(390 / 72.0, H / 72.0))
ax = fig.add_axes([142 / 390, 62 / H, 242 / 390, (H - 66) / H])
n = len(specs)
series = [
    ("v3",  0.27, "#CC79A7", "^", "Ministral-3-3B (VLM 3, seeds 1-4)"),
    ("v2",  0.09, "#D55E00", "o", "Gemma 3 4B (VLM 2, seeds 1-4)"),
    ("q14", -0.09, "#0072B2", "s", "Qwen3-VL-4B (VLM 1, seeds 1-4)"),
    ("q58", -0.27, "#009E73", "D", "Qwen3-VL-4B (VLM 1, seeds 5-8)"),
]

for i, (lab, key, q14_val, q58_val) in enumerate(specs):
    y = n - 1 - i
    vals = {"v3": grab(v3, *key), "v2": grab(v2, *key), "q14": q14_val, "q58": q58_val}
    for k, dy, col, mk, leg in series:
        val = vals[k]
        if val is None:
            continue
        d, lo, hi = val
        ax.errorbar([d], [y + dy], xerr=[[d - lo], [hi - d]], fmt=mk, color=col, ms=3.6, capsize=1.6, lw=1.0, label=leg)

ax.axvspan(-0.05, 0.05, color="0.92", zorder=0)
ax.axvline(0, color="k", lw=0.8)
for yb in [n - 3.5, n - 4.5, n - 7.5, n - 10.5]:
    ax.axhline(yb, color="0.8", lw=0.6)

ax.set_yticks(range(n))
labels = [" ".join(r[0].replace(" - ", " \u2212 ").split()) for r in specs]
ax.set_yticklabels(labels[::-1], fontsize=FS)
ax.set_ylim(-0.6, n - 0.4)
ax.tick_params(axis="y", length=0, pad=3)
ax.tick_params(axis="x", labelsize=FS, length=2.5, pad=2)
for side in ("top", "right", "left"):
    ax.spines[side].set_visible(False)
ax.set_xlabel("Difference of the primary metric (95 % paired-bootstrap CI)", fontsize=FS + 0.3, labelpad=2)

h, l = ax.get_legend_handles_labels()
seen = {}
for a, b in zip(h, l):
    seen.setdefault(b, a)
fig.legend(seen.values(), seen.keys(), fontsize=FS, loc="lower center", bbox_to_anchor=(0.5, 12 / H), ncol=2,
           frameon=False, borderaxespad=0, borderpad=0)
fig.text(0.5, 5 / H, "Shaded band: pre-registered equivalence margin \u00b10.05. NA: not answerable.",
         fontsize=FS, ha="center", va="center", color="#4D4D4D")

out_pdf = os.path.join(HERE, "figures/fig4_cross_vlm_replication.pdf")
out_png = os.path.join(HERE, "figures/fig4_cross_vlm_replication.png")
fig.savefig(out_pdf)
fig.savefig(out_png, dpi=300)
print("wrote", out_pdf, out_png)

