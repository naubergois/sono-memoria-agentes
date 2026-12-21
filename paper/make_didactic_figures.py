#!/usr/bin/env python3
"""Didactic vector figures for Sections 3 and 4 (response to the readability review).

Outputs (vector PDF + 150-DPI PNG preview) in paper/figures/:
  fig_method_full_architecture.pdf   Section 3 - architecture of FULL (M1-M4)
  fig_experimental_protocol.pdf      Section 4 - pre-registered experimental design

The canvas width equals the elsarticle preprint text width (390 pt), so each figure is
included at width=\textwidth with scale 1 and every label keeps its nominal size (>= 8 pt).
Only design and protocol facts stated in paper/main.tex are drawn; no experimental results.
Usage: python3 paper/make_didactic_figures.py
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "figures")
TW = 390.0  # pt

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Liberation Sans", "Arial", "Helvetica", "DejaVu Sans"],
    "mathtext.fontset": "dejavusans",
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
})

# Okabe-Ito colour-blind-safe palette. Roles are also separated by labels and border styles.
INK = "#1A1A1A"
GREY = "#555555"
DASH = (0, (3, 2))
C_IN = dict(fc="#F1F1F1", ec="#4D4D4D", ls="-")        # inputs, history, model
C_NOTE = dict(fc="#E3EEF7", ec="#0072B2", ls="-")      # compressed notes
C_M1 = dict(fc="#DCEAF6", ec="#0072B2", ls="-")        # M1 retrieval
C_M2 = dict(fc="#FDF0D5", ec="#D69A00", ls="-")        # M2 coverage
C_M3 = dict(fc="#DDF1EA", ec="#009E73", ls="-")        # M3 originals / index
C_M4 = dict(fc="#FBE3D8", ec="#D55E00", ls="-")        # M4 provenance
C_STORE = dict(fc="#FFFFFF", ec="#1A1A1A", ls="-")
C_BANNER = dict(fc="#F7F7F7", ec="#8A8A8A", ls="-")
C_SLEEP = dict(fc="#EEEEEE", ec="#555555", ls="--")
C_FULL = dict(fc="#EAE3F4", ec="#6A3D9A", ls="-")
C_STAGE = dict(fc="#FFFFFF", ec="#333333", ls="-")
C_PLAIN = dict(fc="#FFFFFF", ec="#333333", ls="-")
C_CTRL = dict(fc="#FFFFFF", ec="#555555", ls="-")


class Fig:
    def __init__(self, h):
        self.h = h
        self.fig = plt.figure(figsize=(TW / 72.0, h / 72.0))
        self.ax = self.fig.add_axes([0, 0, 1, 1])
        self.ax.set_xlim(0, TW)
        self.ax.set_ylim(0, h)
        self.ax.axis("off")

    def box(self, x, y, w, h, style, lw=1.0, r=3.0, z=2):
        self.ax.add_patch(FancyBboxPatch((x, y), w, h,
                          boxstyle="round,pad=0,rounding_size=%g" % r,
                          fc=style["fc"], ec=style["ec"], lw=lw, ls=style["ls"], zorder=z))

    def text(self, x, y, s, size=8.0, weight="normal", color=INK, ha="center", va="center",
             style="normal", z=5, lsp=1.2):
        return self.ax.text(x, y, s, fontsize=size, fontweight=weight, color=color, ha=ha,
                            va=va, fontstyle=style, zorder=z, linespacing=lsp)

    def arrow(self, p, q, color=INK, lw=1.0, ls="-", z=4, ms=8):
        self.ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=ms,
                          color=color, lw=lw, linestyle=ls, shrinkA=0, shrinkB=0, zorder=z))

    def line(self, pts, color=INK, lw=1.0, ls="-", z=3):
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        self.ax.plot(xs, ys, color=color, lw=lw, ls=ls, zorder=z, solid_capstyle="butt")

    def save(self, name):
        pdf = os.path.join(OUT, name + ".pdf")
        self.fig.savefig(pdf, metadata={"Creator": "paper/make_didactic_figures.py"})
        self.fig.savefig(os.path.join(OUT, name + ".png"), dpi=150)
        plt.close(self.fig)
        return pdf


# ---------------------------------------------------------------------------
# Section 3: architecture of FULL
# ---------------------------------------------------------------------------
def method_figure():
    H = 372.0
    f = Fig(H)

    # ---- banner: Study 1 -> Study 2 ----
    f.box(3, 338, 384, 31, C_BANNER, lw=0.8)
    f.text(9, 362, "From Study 1 to Study 2", size=8.5, weight="bold", ha="left")
    f.text(381, 362, "→  motivated the design of FULL", size=8.0, weight="bold", ha="right",
           color="#6A3D9A")
    f.text(9, 352, "Study 1 (pre-registered): computational sleep consolidation (H2 v4, H2 v5)",
           size=8.0, ha="left")
    f.text(9, 343, "did not beat equal-cost summarization (H3 v2); lexical–dense fusion was the sole positive signal.",
           size=8.0, ha="left")

    # ---- Panel A ----
    f.text(5, 328, "A    Writing time: build the compressed store under the budget", size=9.0,
           weight="bold", ha="left")
    f.text(385, 317.5, r"$|\mathcal{M}| \leq S = \lfloor 0.6\,T_{\mathrm{full}}\rfloor$"
           "   (≥ 40 % fewer stored content tokens)", size=8.0, ha="right")

    # row 1
    f.box(5, 262, 76, 46, C_IN)
    f.text(43, 298, "Raw multimodal", size=8.2, weight="bold")
    f.text(43, 289, "episodic history", size=8.2, weight="bold")
    f.text(43, 277, "turns or steps\nwith images", size=8.0, color=GREY)

    f.box(101, 270, 78, 30, C_NOTE)
    f.text(140, 290, "Compression by", size=8.0)
    f.text(140, 280.5, "the same VLM", size=8.0)
    f.arrow((81, 285), (101, 285))

    f.box(199, 270, 92, 30, C_NOTE, lw=1.2)
    f.text(245, 290, "Compressed notes", size=8.2, weight="bold")
    f.text(245, 280.5, r"$\mathcal{N}$  (N_idx family)", size=8.0)
    f.arrow((179, 285), (199, 285))

    f.box(311, 262, 74, 46, C_STORE, lw=1.4)
    f.text(348, 299, "FULL store", size=8.4, weight="bold")
    f.text(348, 288.5, r"$\mathcal{M}=(\mathcal{N},\mathcal{R}_{\mathrm{cov}},$", size=8.0)
    f.text(348, 279, r"$\mathcal{A}_{\mathrm{orig}},\mathcal{T}_{\mathrm{src}})$", size=8.0)
    f.text(348, 269, r"$|\mathcal{M}| \leq S$", size=8.0, weight="bold")
    f.arrow((291, 285), (311, 285))

    # row 2: deterministic metadata, fed by the originals
    f.line([(43, 262), (43, 252)], color=GREY, lw=0.9, ls=DASH)
    f.line([(43, 252), (324, 252)], color=GREY, lw=0.9, ls=DASH)
    f.text(52, 256.5, "original texts, captions and images → deterministic code (no questions used)",
           size=8.0, ha="left", color=GREY)

    metas = [
        (5, 122, C_M2, "M2   Coverage register", "content-word stems in\noriginals but in no note"),
        (134, 122, C_M3, "M3   Archive of originals", "largest fidelity gap; pointers\nto session:turn and image id"),
        (263, 112, C_M4, "M4   Provenance tags", "per note item:\nV seen · T said · VT · I inferred"),
    ]
    for x, w, st, t1, t2 in metas:
        f.box(x, 204, w, 36, st, lw=1.1)
        f.text(x + 6, 232, t1, size=8.1, weight="bold", ha="left")
        f.text(x + 6, 216, t2, size=8.0, ha="left", color="#333333", lsp=1.15)
        cx = x + w / 2
        f.arrow((cx, 252), (cx, 240), color=GREY, lw=0.9, ls=DASH)

    # metadata -> store (right bus into bottom of store)
    f.line([(66, 204), (66, 198)], color=INK, lw=0.9)
    f.line([(195, 204), (195, 198)], color=INK, lw=0.9)
    f.line([(319, 204), (319, 198)], color=INK, lw=0.9)
    f.line([(66, 198), (381, 198)], color=INK, lw=0.9)
    f.line([(381, 198), (381, 285)], color=INK, lw=0.9)
    f.arrow((381, 285), (375, 285))

    f.text(5, 189, "Derived query indices (BM25, MiniLM passage embeddings, coverage probes) are stored outside S",
           size=8.0, ha="left", color=GREY)
    f.text(5, 180, "and reported in bytes; retained originals do count toward S.", size=8.0, ha="left", color=GREY)

    # ---- Panel B ----
    f.line([(3, 174), (387, 174)], color="#BBBBBB", lw=0.7)
    f.text(5, 165, "B    Query time: fuse evidence from several sources within the query-context budget",
           size=9.0, weight="bold", ha="left")
    f.text(385, 154.5, r"$|\mathcal{C}(q)| \leq B_q(q)$   (context built by equal-cost summarization H3 v2)",
           size=8.0, ha="right")

    # question
    f.box(5, 96, 56, 32, C_IN)
    f.text(33, 116, "Question", size=8.2, weight="bold")
    f.text(33, 105.5, r"$q$", size=8.5)

    # M1
    f.box(77, 90, 110, 44, C_M1, lw=1.2)
    f.text(132, 126, "M1   Two-stage rank fusion", size=8.1, weight="bold")
    f.text(132, 116.5, "dense note + best passage", size=8.0)
    f.text(132, 107.5, "+ BM25 ranks; RRF,", size=8.0)
    f.text(132, 98.5, "identifier boost → top notes", size=8.0)
    f.arrow((61, 112), (77, 112))

    # channels
    chans = [
        (120, C_M2, "M2   Coverage check", "lost or unrecorded terms"),
        (92, C_M4, "M4   Provenance check", "matches only inferred?"),
        (64, C_M3, "M3   Re-read originals", "pointed originals, ranked"),
    ]
    for y, st, t1, t2 in chans:
        f.box(207, y, 96, 24, st, lw=1.1)
        f.text(212, y + 16, t1, size=8.0, weight="bold", ha="left")
        f.text(212, y + 7, t2, size=8.0, ha="left", color="#333333")

    # M1 -> channels (conditional)
    f.line([(187, 112), (197, 112)], color=INK, lw=0.9, ls=DASH)
    f.line([(197, 76), (197, 132)], color=INK, lw=0.9, ls=DASH)
    for y in (132, 104, 76):
        f.arrow((197, y), (207, y), lw=0.9, ls=DASH)
    f.text(192, 146, " retrieved notes ", size=8.0, color=GREY)
    f.ax.texts[-1].set_bbox(dict(fc="white", ec="none", pad=0.4))

    # fused context
    f.box(317, 62, 69, 80, C_STORE, lw=1.4)
    f.text(351.5, 133, "Fused memory", size=8.1, weight="bold")
    f.text(351.5, 124, "context", size=8.1, weight="bold")
    f.text(351.5, 112, "top notes, in", size=8.0)
    f.text(351.5, 103, "chronol. order", size=8.0)
    f.text(351.5, 92, "+ evidence block", size=8.0)
    f.text(351.5, 83, "(M2, M4; ≤40 tok.)", size=8.0)
    f.text(351.5, 72, "+ originals (M3)", size=8.0)

    f.line([(303, 132), (313, 132)], color=INK, lw=0.9)
    f.line([(303, 104), (313, 104)], color=INK, lw=0.9)
    f.line([(303, 76), (313, 76)], color=INK, lw=0.9)
    f.line([(313, 76), (313, 132)], color=INK, lw=0.9)
    f.arrow((313, 104), (317, 104))

    # top notes straight from M1 to fused context
    f.line([(160, 134), (160, 146)], color=INK, lw=0.9)
    f.line([(160, 146), (351.5, 146)], color=INK, lw=0.9)
    f.arrow((351.5, 146), (351.5, 142))
    f.text(262, 146, "  top notes  ", size=8.0, color=GREY)
    # cover the line behind the label
    f.ax.texts[-1].set_bbox(dict(fc="white", ec="none", pad=0.6))

    # VLM
    f.box(317, 28, 69, 26, C_IN, lw=1.1)
    f.text(351.5, 46, "Local 4-bit VLM", size=8.0, weight="bold")
    f.text(351.5, 36, "answer or abstain", size=8.0)
    f.arrow((351.5, 62), (351.5, 54))

    # legend
    f.box(5, 4, 290, 40, dict(fc="#FFFFFF", ec="#BBBBBB", ls="-"), lw=0.7)
    f.arrow((11, 35), (27, 35), lw=0.9, ls=DASH)
    f.text(31, 35, "dashed: deterministic metadata from originals (A);", size=8.0, ha="left")
    f.text(31, 26, "conditional step at query time (B)", size=8.0, ha="left")
    f.text(11, 16, "All query-time channels read the FULL store built in A.", size=8.0, ha="left")
    f.text(11, 7.5, "M2/M4 write an evidence line only when triggered.", size=8.0, ha="left")
    return f.save("fig_method_full_architecture")


# ---------------------------------------------------------------------------
# Section 4: pre-registered experimental design and cross-VLM replication
# ---------------------------------------------------------------------------
def protocol_figure():
    H = 330.0
    f = Fig(H)
    cols = [(4, 116), (132, 130), (274, 112)]  # (x, w)

    heads = ["1   Benchmarks and modes", "2   Systems, same caps",
             "3   Pre-registered validation"]
    for (x, w), htxt in zip(cols, heads):
        f.box(x, 308, w, 18, dict(fc="#E6E6E6", ec="#4D4D4D", ls="-"), lw=0.9)
        f.text(x + w / 2, 317, htxt, size=8.2, weight="bold")
    f.arrow((120, 317), (132, 317), lw=0.9)
    f.arrow((262, 317), (274, 317), lw=0.9)

    # ---- column 1: benchmarks ----
    x, w = cols[0]
    bench = [
        (256, 46, "EMemBench", "(visual Crafter part)", "seeds 1–4: 650 questions\nseeds 5–8: 643 questions\nmetric: accuracy"),
        (204, 46, "MemEye", "(all tasks)", "371 questions\nmetric: debiased\nmultiple-choice EM"),
        (152, 46, "Mem-Gallery", "(4 seeded tasks)", "298 questions\nmetric: official\ntoken F1"),
    ]
    for y, h, t1, t1b, t2 in bench:
        f.box(x, y, w, h, C_IN, lw=1.0)
        f.text(x + 6, y + h - 8, t1, size=8.0, weight="bold", ha="left")
        f.text(x + 6, y + h - 17, t1b, size=8.0, ha="left", color="#333333")
        f.text(x + 6, y + 13.5, t2, size=8.0, ha="left", color="#333333", lsp=1.15)
    f.box(x, 62, w, 82, C_PLAIN, lw=0.9)
    f.text(x + 6, 136, "Evaluation modes", size=8.0, weight="bold", ha="left")
    f.text(x + 6, 99, "rag: retrieval; the memory\ncontext is built by the\nsystem\nfull: all stored notes\nare given\nabstention: EMemBench\n“not answerable” questions",
           size=8.0, ha="left", color="#333333", lsp=1.18)

    # ---- column 2: systems ----
    x, w = cols[1]
    f.box(x, 284, w, 18, C_BANNER, lw=0.8)
    f.text(x + w / 2, 293, "stored content ≤ S (≥ 40 % reduction)", size=8.0)
    systems = [
        (244, 34, C_NOTE, "H3 v2   Equal-cost summarization", "primary reference"),
        (202, 36, C_SLEEP, "H2 v4, H2 v5   Computational sleep", "replay, prototypes, pattern\nseparation (Study 1)"),
        (160, 36, C_CTRL, "C0, C1   Reserve controls", "same note families, dense\nretrieval, no mechanism"),
        (110, 44, C_FULL, "FULL   Complete system (M1–M4)", "M1 rank fusion · M2 coverage\nM3 originals · M4 provenance\n(Study 2)"),
        (62, 42, C_PLAIN, "Ablations of FULL", "isolated mechanisms\n(M1 on H3 notes or N_leve,\nM2, M3, M4); leave-one-out"),
    ]
    for y, h, st, t1, t2 in systems:
        f.box(x, y, w, h, st, lw=1.4 if st is C_FULL else 1.0)
        f.text(x + 6, y + h - 9, t1, size=8.0, weight="bold", ha="left")
        n = t2.count("\n") + 1
        f.text(x + 6, y + (h - 13) / 2 - 1, t2, size=8.0, ha="left", color="#333333", lsp=1.15)

    # ---- column 3: validation ----
    x, w = cols[2]
    stages = [
        (250, 52, "Discovery", "Qwen3-VL-4B, seeds 1–4\nT1 primary family:\nFULL − H3 v2 (rag)"),
        (188, 50, "Confirmation", "unseen EMemBench\nseeds 5–8\n(Qwen3-VL-4B)"),
        (122, 54, "Cross-family replication", "Gemma 3 4B and\nMinistral-3-3B\n(seeds 1–4)"),
    ]
    for y, h, t1, t2 in stages:
        f.box(x, y, w, h, C_STAGE, lw=1.0)
        f.text(x + 6, y + h - 9, t1, size=8.0, weight="bold", ha="left")
        f.text(x + 6, y + (h - 16) / 2 - 1, t2, size=8.0, ha="left", color="#333333", lsp=1.15)
    cx = x + w / 2
    f.arrow((cx, 250), (cx, 238))
    f.arrow((cx, 188), (cx, 176))
    f.box(x, 62, w, 48, C_BANNER, lw=0.8)
    f.text(x + 6, 102, "Statistics", size=8.0, weight="bold", ha="left")
    f.text(x + 6, 81, "paired tests, Holm-\nadjusted; TOST (±0.05);\ntwo-level clustered\n95 % CIs",
           size=8.0, ha="left", color="#333333", lsp=1.15)

    # footer
    f.box(4, 6, 382, 46, dict(fc="#FFFFFF", ec="#BBBBBB", ls="-"), lw=0.7)
    f.text(10, 43, "Matched budgets: every system stores at most S stored content tokens; at query time the",
           size=8.0, ha="left")
    f.text(10, 34, "context of each question cannot exceed the context that H3 v2 builds for the same question.",
           size=8.0, ha="left")
    f.text(10, 25, "Pre-registered success: FULL better than H3 v2 in at least one primary benchmark, no primary",
           size=8.0, ha="left")
    f.text(10, 16, "benchmark significantly worse, EMemBench full mode not significantly worse, budgets respected.",
           size=8.0, ha="left")
    return f.save("fig_experimental_protocol")


if __name__ == "__main__":
    print(method_figure())
    print(protocol_figure())
