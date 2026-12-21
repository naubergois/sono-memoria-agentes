#!/usr/bin/env python3
"""Reproduce the figures of the manuscript (paper/main.tex).

Usage (from paper/):  python3 make_figures.py
Outputs: figures/fig1_main_results.{pdf,png}, figures/fig2_ablations.{pdf,png},
         figures/fig3_abstention_sleep.{pdf,png}  (PNG at 300 dpi, PDF vector).

All plotted values are stored below exactly as recorded in the analysis files
(no rounding beyond what the JSON stores) and are asserted against the rounded
values printed in the tables of main.tex:
  * T1:            experiments/2026-12-15_nova_tese/analise_nt_t1.json
  * T2-T4, FULLB:  experiments/2026-12-15_nova_tese/analise_nt_seguintes.json
  * confirmation:  experiments/2026-12-18_confirmacao_seeds/analise_confirm.json
  * H2 v4:         experiments/2026-12-13_amostra_maior/analise_significancia.json
  * H2 v5:         experiments/2026-12-15_h2v5/analise_v5.json (in-repo copy; development worktree: ../sono-memoria-agentes-v5/...)
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.transforms
from matplotlib.lines import Line2D

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "figures")
os.makedirs(OUT, exist_ok=True)

# Okabe-Ito colour-blind-safe palette
BLUE = "#0072B2"
ORANGE = "#E69F00"
VERM = "#D55E00"
GREEN = "#009E73"
PURPLE = "#CC79A7"
GREY = "#4D4D4D"
LIGHT = "#E6E6E6"

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Liberation Sans", "Arial", "Helvetica", "DejaVu Sans"],
    "font.size": 8.5,
    "axes.labelsize": 9,
    "axes.titlesize": 9.5,
    "xtick.labelsize": 8,
    "ytick.labelsize": 8,
    "legend.fontsize": 8,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.linewidth": 0.7,
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
})


def fmt(x, nd=4):
    s = ("%+." + str(nd) + "f") % x
    return s.replace("-", "\u2212")


# ---------------------------------------------------------------------------
# Data (bench, mode, label pieces, n, diff, lo, hi, p_holm or p, class)
# ---------------------------------------------------------------------------
# T1: FULL - H3 v2 (analise_nt_t1.json: primarios, seguranca_emembench_full)
T1_H3 = [
    ("EMemBench, seeds 1\u20134 (rag)", 650, 0.03943966084019135, 0.01259298102428076, 0.06776876147724954, 0.018898110188981104, "better"),
    ("MemEye (rag)",                  371, 0.0047169811320754715, -0.0317, 0.0425, 0.8338, "equivalent"),
    ("Mem-Gallery (rag)",             298, 0.05452408969347553, 0.0115, 0.0979, 0.0276, "better"),
    ("EMemBench, seeds 1\u20134 (full, safety)", 650, 0.0016068376068376074, -0.02, 0.023217948717948654, 0.89001099890011, "equivalent"),
]
# T1: FULL - C1 (analise_nt_t1.json: full_vs_controles); unadjusted p
T1_C1 = [
    ("EMemBench, seeds 1\u20134 (rag)", 650, 0.0373, 0.0102, 0.0644, 0.0085),
    ("MemEye (rag)",                  371, 0.0162, -0.0175, 0.0492, 0.3622),
    ("Mem-Gallery (rag)",             298, 0.0254, -0.0108, 0.0629, 0.1816),
]
# Confirmation seeds 5-8 (analise_confirm.json: seeds_5_8)
CONF_H3 = [
    ("EMemBench, seeds 5\u20138 (rag)", 643, 0.0338, 0.0076, 0.0603, 0.0109, "better"),
    ("EMemBench, seeds 5\u20138 (full, safety)", 643, 0.0078, -0.0168, 0.0323, 0.5487, "equivalent"),
]
CONF_C1 = [
    ("EMemBench, seeds 5\u20138 (rag)", 643, 0.0337, 0.0079, 0.0601, 0.0210),
]
# Memory reduction of FULL, seeds 1-4 (analise_nt_t1.json: orcamento)
REDUCTION = {"EMemBench": 0.4111360872609352, "MemEye": 0.410423781719364, "Mem-Gallery": 0.4315806626833243}
# FULL reduction per seed, seeds 5-8 (analise_confirm.json: orcamento_contexto)
REDUCTION_58 = [0.4128161888701518, 0.45920000000000005, 0.40986510423763456, 0.411363946041695]

# Ablations (analise_nt_seguintes.json)
T2 = {  # (A - B)
    "M1_h3": [("EMemBench", 0.0325, 0.0041, 0.061, 0.0831), ("MemEye", 0.029, -0.0007, 0.0586, 0.0831), ("Mem-Gallery", 0.0472, 0.0052, 0.0909, 0.0831)],
    "M1_leve": [("EMemBench", 0.0361, 0.0076, 0.0643, 0.042), ("MemEye", 0.0202, -0.0108, 0.0519, 0.3422), ("Mem-Gallery", 0.0308, -0.0134, 0.0743, 0.3422)],
    "M3": [("EMemBench", 0.022, -0.0025, 0.0469, 0.237), ("MemEye", -0.0195, -0.0485, 0.0088, 0.4054), ("Mem-Gallery", -0.0178, -0.0471, 0.0097, 0.4054)],
    "M2": [("EMemBench", 0.0055, -0.0053, 0.0162, 0.4257)],
    "M4": [("EMemBench", 0.0003, -0.0233, 0.0231, 0.9785)],
}
T3 = {  # FULL - (FULL without mechanism)
    "M1": [("EMemBench", 0.0011, -0.0233, 0.0259, 0.9328), ("MemEye", 0.031, -0.0007, 0.064, 0.1304), ("Mem-Gallery", 0.0462, 0.0089, 0.0848, 0.0597)],
    "M2": [("EMemBench", -0.0086, -0.0228, 0.0046, 0.2834)],
    "M3": [("EMemBench", 0.0002, -0.0237, 0.0232, 1.0), ("MemEye", 0.004, -0.0236, 0.0317, 1.0), ("Mem-Gallery", -0.0186, -0.0419, 0.0038, 0.3543)],
    "M4": [("EMemBench", -0.0129, -0.0335, 0.0077, 0.2332)],
}
M3_UNLIM = [("EMemBench", 0.008, -0.0193, 0.035, 1.0), ("MemEye", 0.0586, 0.0296, 0.0896, 0.0009), ("Mem-Gallery", 0.0206, -0.0024, 0.0446, 0.5549)]
FULLB = [  # full mode, unadjusted p
    ("FULL \u2212 H3 v2, MemEye (full)", -0.0236, -0.0505, 0.0034, 0.1014),
    ("FULL \u2212 H3 v2, Mem-Gallery (full)", 0.0202, -0.0083, 0.0487, 0.1682),
    ("FULL \u2212 C1, MemEye (full)", -0.0027, -0.0162, 0.0101, 0.7625),
    ("FULL \u2212 C1, Mem-Gallery (full)", -0.0021, -0.0201, 0.0159, 0.8184),
]
F3_CONF = ("M1_h3 \u2212 H3 v2, EMemBench seeds 5\u20138 (rag)", 0.0226, 0.0005, 0.0449, 0.0537)

# Sleep (H2 v4 / H2 v5 - H3 v2)
SLEEP = {
    "H2 v4 \u2212 H3 v2": [
        ("EMemBench (rag)", 0.0081, -0.0226, 0.0394, 1.0),
        ("EMemBench (full)", -0.028, -0.0556, -0.0013, 0.249),
        ("MemEye (rag)", 0.0027, -0.033, 0.0398, 1.0),
        ("MemEye (full)", -0.0182, -0.0465, 0.0108, 0.9331),
        ("Mem-Gallery (rag)", 0.0239, -0.0278, 0.0768, 1.0),
        ("Mem-Gallery (full)", -0.0356, -0.0726, 0.001, 0.3115),
    ],
    "H2 v5 \u2212 H3 v2": [
        ("EMemBench (rag)", 0.0393, 0.0093, 0.0685, 0.0505),
        ("EMemBench (full)", 0.0037, -0.0265, 0.0329, 0.8332),
        ("MemEye (rag)", -0.0216, -0.06, 0.0175, 0.7946),
        ("MemEye (full)", -0.0195, -0.0526, 0.0142, 0.7946),
        ("Mem-Gallery (rag)", -0.0588, -0.1116, -0.0073, 0.1136),
        ("Mem-Gallery (full)", -0.0777, -0.1193, -0.0363, 0.0012),
    ],
}
# Abstention, seeds 5-8 (analise_confirm.json: seeds_5_8 F5, factuais)
ABST_58 = [
    ("FULL \u2212 H3 v2, rag, not answerable", 138, 0.1087, 0.029, 0.1884, "Holm p = 0.0440", "na"),
    ("FULL \u2212 C1, rag, not answerable", 138, 0.0942, 0.0145, 0.1739, "Holm p = 0.0855", "na"),
    ("FULL \u2212 H3 v2, full, not answerable", 138, 0.0797, 0.0, 0.1594, "Holm p = 0.1504", "na"),
    ("FULL \u2212 C1, full, not answerable", 138, 0.0, -0.0652, 0.0652, "Holm p = 1.0000", "na"),
    ("FULL \u2212 H3 v2, rag, factual", 505, 0.0133, -0.0122, 0.0395, "non-inferior", "fact"),
    ("FULL \u2212 C1, rag, factual", 505, 0.0172, -0.0072, 0.0423, "non-inferior", "fact"),
    ("FULL \u2212 H3 v2, full, factual", 505, -0.0118, -0.0351, 0.0111, "non-inferior", "fact"),
    ("FULL \u2212 C1, full, factual", 505, 0.0144, 0.0004, 0.0294, "non-inferior", "fact"),
]

# Sanity checks against the rounded numbers printed in main.tex
def _chk(v, s, nd=4):
    assert round(v, nd) == s or abs(round(v, nd) - s) < 1e-9, (v, s)
_chk(T1_H3[0][2], 0.0394); _chk(T1_H3[1][2], 0.0047); _chk(T1_H3[2][2], 0.0545); _chk(T1_H3[3][2], 0.0016)
_chk(T1_H3[0][5], 0.0189); _chk(T1_H3[2][5], 0.0276); _chk(T1_H3[1][5], 0.8338)
_chk(CONF_H3[0][2], 0.0338); _chk(CONF_H3[0][5], 0.0109)
_chk(SLEEP["H2 v4 \u2212 H3 v2"][0][1], 0.008, 3); _chk(SLEEP["H2 v5 \u2212 H3 v2"][5][1], -0.078, 3)
_chk(ABST_58[0][2], 0.1087)


def save(fig, name):
    fig.savefig(os.path.join(OUT, name + ".pdf"))
    fig.savefig(os.path.join(OUT, name + ".png"), dpi=300)
    plt.close(fig)


def forest_row(ax, y, d, lo, hi, color, marker="o", filled=True, ms=5.0):
    ax.plot([lo, hi], [y, y], color=color, lw=1.3, solid_capstyle="butt", zorder=3)
    for x in (lo, hi):
        ax.plot([x, x], [y - 0.13, y + 0.13], color=color, lw=1.0, zorder=3)
    ax.plot([d], [y], marker=marker, ms=ms, color=color,
            mfc=color if filled else "white", mec=color, mew=1.2, zorder=4, ls="none")



TW = 390.0      # pt; elsarticle preprint text width: figures are included at scale 1
FS = 7.2        # pt; smallest text size used in the final page
ROW = 10.6      # pt; row pitch of the forest plots


def canvas(height):
    return plt.figure(figsize=(TW / 72.0, height / 72.0))


def panel(fig, height, left, width, bottom, nrows):
    """Axes placed in points, with a fixed row pitch."""
    return fig.add_axes([left / TW, bottom / height, width / TW, nrows * ROW / height])


def draw_forest(fig, ax, rows, xlim, xticks, xlabel, left=3.0):
    """rows: list of dicts, kind 'head' or 'pt'. Labels are left-aligned at the page margin."""
    n = len(rows)
    ax.set_ylim(-0.6, n - 0.4)
    ax.set_xlim(*xlim)
    ax.axvline(0, color="black", lw=0.8, zorder=2)
    trans = matplotlib.transforms.blended_transform_factory(fig.dpi_scale_trans, ax.transData)
    for i, row in enumerate(rows):
        y = n - 1 - i
        if row["kind"] == "head":
            ax.text(left / 72.0, y, row["label"], transform=trans, ha="left", va="center", fontsize=FS + 0.3,
                    fontweight="bold", zorder=6, bbox=dict(fc="white", ec="none", pad=0.8))
            continue
        ax.text((left + 7) / 72.0, y, row["label"].strip(), transform=trans, ha="left", va="center", fontsize=FS)
        forest_row(ax, y, row["d"], row["lo"], row["hi"], row["color"], row["marker"], ms=row.get("ms", 4.0))
        if row.get("text"):
            ax.annotate(row["text"], xy=(1.0, y), xycoords=ax.get_yaxis_transform(), xytext=(6, 0),
                        textcoords="offset points", ha="left", va="center", fontsize=FS, annotation_clip=False)
    ax.set_yticks([])
    ax.set_xticks(xticks)
    ax.tick_params(axis="x", labelsize=FS, length=2.5, pad=2)
    ax.set_xlabel(xlabel, fontsize=FS + 0.3, labelpad=2)
    ax.spines["left"].set_visible(False)
    return n


def ci_text(d, lo, hi, ptxt):
    return "%s [%s; %s], %s" % (fmt(d), fmt(lo), fmt(hi), ptxt)


# ---------------------------------------------------------------------------
# Figure 1: main results
# ---------------------------------------------------------------------------
def fig1():
    rows = []
    def head(t): rows.append({"kind": "head", "label": t})
    def pt(label, r, series, ptxt, cls=""):
        color, marker = (BLUE, "o") if series == "h3" else (VERM, "s")
        rows.append({"kind": "pt", "label": label, "d": r[2], "lo": r[3], "hi": r[4], "color": color, "marker": marker,
                     "text": ci_text(r[2], r[3], r[4], ptxt) + cls})
    head("T1: FULL \u2212 H3 v2 (seeds 1\u20134)")
    for r in T1_H3[:3]:
        pt("    " + r[0], r, "h3", "Holm p = %.4f" % r[5])
    head("T1 safety: FULL \u2212 H3 v2 (seeds 1\u20134)")
    pt("    " + T1_H3[3][0], T1_H3[3], "h3", "p = %.2f" % T1_H3[3][5])
    head("T1 attribution: FULL \u2212 C1 (seeds 1\u20134, rag)")
    for r in T1_C1:
        pt("    " + r[0], r, "c1", "p = %.4f" % r[5])
    head("Confirmation: EMemBench seeds 5\u20138")
    pt("    FULL \u2212 H3 v2 (rag)", CONF_H3[0], "h3", "Holm p = %.4f" % CONF_H3[0][5])
    pt("    FULL \u2212 H3 v2 (full, safety)", CONF_H3[1], "h3", "Holm p = %.4f" % CONF_H3[1][5])
    pt("    FULL \u2212 C1 (rag)", CONF_C1[0], "c1", "Holm p = %.4f" % CONF_C1[0][5])

    n = len(rows)
    H = n * ROW + 46
    fig = canvas(H)
    ax = panel(fig, H, 142, 88, 40, n)
    draw_forest(fig, ax, rows, (-0.06, 0.115), [-0.05, 0.0, 0.05, 0.10], "Paired difference in score (95 % CI)")
    # Stored-memory reductions (REDUCTION, REDUCTION_58) are given in the figure caption.
    handles = [
        Line2D([], [], marker="o", ls="none", color=BLUE, ms=4, label="FULL \u2212 H3 v2 (pre-registered reference)"),
        Line2D([], [], marker="s", ls="none", color=VERM, ms=4, label="FULL \u2212 C1 (same note family control)"),
    ]
    fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 1 / H), frameon=False, ncol=2,
               fontsize=FS, borderaxespad=0, borderpad=0)
    save(fig, "fig1_main_results")


# ---------------------------------------------------------------------------
# Figure 2: ablations
# ---------------------------------------------------------------------------
def fig2():
    rows = []
    def add(title, items, key):
        rows.append({"kind": "head", "label": title})
        col, mk = {"m1": (BLUE, "o"), "other": (GREY, "D"), "ceil": (PURPLE, "^"), "fullb": (ORANGE, "s")}[key]
        for lab, d, lo, hi, p, ptag in items:
            ptxt = ("Holm p = %.4f" % p) if ptag == "Holm" else ("p = %.4f" % p)
            rows.append({"kind": "pt", "label": "    " + lab, "d": d, "lo": lo, "hi": hi, "color": col, "marker": mk,
                         "ms": 3.8, "text": ci_text(d, lo, hi, ptxt)})
    H = lambda lst: [(b, d, lo, hi, p, "Holm") for b, d, lo, hi, p in lst]
    add("T2 isolated: M1_h3 \u2212 H3 v2", H(T2["M1_h3"]), "m1")
    add("T2 isolated: M1_leve \u2212 C0", H(T2["M1_leve"]), "m1")
    add("T2 isolated: M3 \u2212 C1, M2 \u2212 C0, M4 \u2212 C0",
        H([("M3 \u2212 C1, " + b,) + tuple(t) for b, *t in T2["M3"]] + [("M2 \u2212 C0, " + b,) + tuple(t) for b, *t in T2["M2"]]
          + [("M4 \u2212 C0, " + b,) + tuple(t) for b, *t in T2["M4"]]), "other")
    add("T3 leave-one-out: FULL \u2212 (FULL without M1)", H(T3["M1"]), "m1")
    add("T3 leave-one-out: FULL \u2212 (FULL without M2, M3 or M4)",
        H([("without M2, " + b,) + tuple(t) for b, *t in T3["M2"]] + [("without M3, " + b,) + tuple(t) for b, *t in T3["M3"]]
          + [("without M4, " + b,) + tuple(t) for b, *t in T3["M4"]]), "other")
    add("F3 confirmation: M1_h3 \u2212 H3 v2 (seeds 5\u20138)", [("EMemBench seeds 5\u20138 (rag)",) + F3_CONF[1:4] + tuple([F3_CONF[4], "Holm"])], "m1")
    add("T4 ceiling outside budget: M3_unlim \u2212 M3 (archive outside S)", H(M3_UNLIM), "ceil")
    add("FULLB: full mode on MemEye and Mem-Gallery", [(lab, d, lo, hi, p, "p") for lab, d, lo, hi, p in FULLB], "fullb")

    n = len(rows)
    H = n * ROW + 58
    fig = canvas(H)
    ax = panel(fig, H, 142, 88, 52, n)
    draw_forest(fig, ax, rows, (-0.065, 0.105), [-0.05, 0.0, 0.05, 0.10], "Paired difference in score (95 % CI)")
    handles = [
        Line2D([], [], marker="o", ls="none", color=BLUE, ms=4, label="Hybrid retrieval (M1)"),
        Line2D([], [], marker="D", ls="none", color=GREY, ms=3.6, label="Coverage register, index, source tags (M2\u2013M4)"),
        Line2D([], [], marker="^", ls="none", color=PURPLE, ms=4.4, label="M3 with unlimited archive (outside budget)"),
        Line2D([], [], marker="s", ls="none", color=ORANGE, ms=4, label="FULL in full mode (FULLB)"),
    ]
    fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 1 / H), frameon=False, ncol=2,
               fontsize=FS, borderaxespad=0, borderpad=0)
    save(fig, "fig2_ablations")


# ---------------------------------------------------------------------------
# Figure 3: sleep (a) and abstention on seeds 5-8 (b)
# ---------------------------------------------------------------------------
def fig3():
    rows = []
    for k, items in SLEEP.items():
        rows.append({"kind": "head", "label": k})
        c, mk = {"H2 v4 \u2212 H3 v2": (GREEN, "o"), "H2 v5 \u2212 H3 v2": (VERM, "s")}[k]
        for lab, d, lo, hi, p in items:
            rows.append({"kind": "pt", "label": "  " + lab, "d": d, "lo": lo, "hi": hi, "color": c, "marker": mk, "ms": 3.8,
                         "text": ci_text(d, lo, hi, "Holm p = %.4f" % p)})
    rowsb = [{"kind": "head", "label": "Not answerable questions (n = 138)"}]
    for r in ABST_58:
        if r[6] == "na":
            rowsb.append({"kind": "pt", "label": "  " + r[0], "d": r[2], "lo": r[3], "hi": r[4], "color": BLUE, "marker": "o", "ms": 3.8, "text": ci_text(r[2], r[3], r[4], r[5])})
    rowsb.append({"kind": "head", "label": "Factual questions (n = 505)"})
    for r in ABST_58:
        if r[6] == "fact":
            rowsb.append({"kind": "pt", "label": "  " + r[0], "d": r[2], "lo": r[3], "hi": r[4], "color": GREY, "marker": "D", "ms": 3.6, "text": ci_text(r[2], r[3], r[4], r[5])})
    na, nb = len(rows), len(rowsb)
    bb = 26                              # bottom of panel (b)
    ba = bb + nb * ROW + 42              # bottom of panel (a)
    H = ba + na * ROW + 14
    fig = canvas(H)
    axa = panel(fig, H, 142, 88, ba, na)
    axb = panel(fig, H, 142, 88, bb, nb)
    draw_forest(fig, axa, rows, (-0.135, 0.10), [-0.10, 0.0, 0.10], "Difference vs. H3 v2 (95 % CI)")
    draw_forest(fig, axb, rowsb, (-0.10, 0.215), [-0.10, 0.0, 0.10, 0.20],
                "Difference in accuracy (95 % CI); dashed line: non-inferiority margin \u22120.05")
    axb.axvline(-0.05, color=GREY, lw=0.8, ls=(0, (3, 2)), zorder=2)
    fig.text(3 / TW, (ba + na * ROW + 7) / H, "(a) Computational sleep vs. summarization", fontsize=8.2,
             fontweight="bold", va="center")
    fig.text(3 / TW, (bb + nb * ROW + 8) / H, "(b) Abstention, EMemBench seeds 5\u20138", fontsize=8.2,
             fontweight="bold", va="center")
    save(fig, "fig3_abstention_sleep")


if __name__ == "__main__":
    fig1()
    fig2()
    fig3()
    print("figures written to", OUT)
