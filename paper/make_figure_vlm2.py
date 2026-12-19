# Figura da replicacao Gemma 3 4B. Valores copiados de analise_vlm2.json e dos JSONs do Qwen.
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
rows = [
 # label, gemma (d, lo, hi), qwen s1-4, qwen s5-8
 ("G1  FULL - H3 v2   EMemBench rag", (0.018092,-0.006837,0.043559), (0.0394,0.0126,0.0678), (0.0338,0.0076,0.0603)),
 ("G1  FULL - H3 v2   MemEye rag", (-0.004043,-0.031671,0.024259), (0.0047,-0.0317,0.0425), None),
 ("G1  FULL - H3 v2   Mem-Gallery rag", (0.090149,0.041809,0.139308), (0.0545,0.0115,0.0979), None),
 ("G2  FULL - H3 v2   EMemBench full", (0.047260,0.020553,0.074118), (0.0016,-0.0200,0.0232), (0.0078,-0.0168,0.0323)),
 ("G3  M1_h3 - H3 v2   EMemBench rag", (0.013023,-0.008779,0.034784), (0.0325,0.0041,0.0610), (0.0226,0.0005,0.0449)),
 ("G3  M1_h3 - H3 v2   MemEye rag", (-0.007412,-0.033019,0.017520), (0.0290,-0.0007,0.0586), None),
 ("G3  M1_h3 - H3 v2   Mem-Gallery rag", (0.039620,-0.005480,0.086861), (0.0472,0.0052,0.0909), None),
 ("G4  FULL - C1   EMemBench rag", (-0.007034,-0.031015,0.017379), (0.0373,0.0102,0.0644), (0.0337,0.0079,0.0601)),
 ("G4  FULL - C1   MemEye rag", (-0.009434,-0.035714,0.017520), (0.0162,-0.0175,0.0492), None),
 ("G4  FULL - C1   Mem-Gallery rag", (0.082394,0.033424,0.131124), (0.0254,-0.0108,0.0629), None),
 ("G5  FULL - C1   EMemBench rag, NA", (0.034247,0.000000,0.068493), None, (0.0942,0.0145,0.1739)),
 ("G5  FULL - H3 v2   EMemBench rag, NA", (0.006849,-0.034247,0.047945), None, (0.1087,0.0290,0.1884)),
 ("G5  FULL - H3 v2   EMemBench full, NA", (0.246575,0.143836,0.342466), None, (0.0797,0.0000,0.1594)),
]
fig, ax = plt.subplots(figsize=(8.2, 7.2))
n=len(rows)
for i,(lab,g,q14,q58) in enumerate(rows):
    y=n-1-i
    for val,dy,col,mk,lab2 in ((g,0.22,"#D55E00","o","Gemma 3 4B (seeds 1-4)"),(q14,0.0,"#0072B2","s","Qwen3-VL-4B (seeds 1-4)"),(q58,-0.22,"#009E73","D","Qwen3-VL-4B (seeds 5-8)")):
        if val is None: continue
        d,lo,hi=val
        if lo is None:
            ax.plot([d],[y+dy],marker=mk,color=col,ms=5,mfc="white",label=lab2)
        else:
            ax.errorbar([d],[y+dy],xerr=[[d-lo],[hi-d]],fmt=mk,color=col,ms=5,capsize=2,lw=1.2,label=lab2)
ax.axvspan(-0.05,0.05,color="0.92",zorder=0)
ax.axvline(0,color="k",lw=0.8)
for yb in [n-3.5, n-4.5, n-7.5, n-10.5]:
    ax.axhline(yb,color="0.8",lw=0.6)
ax.set_yticks(range(n)); ax.set_yticklabels([r[0] for r in rows][::-1], fontsize=8, family="monospace")
ax.set_xlabel("Difference of the primary metric (95% paired-bootstrap CI)")
ax.set_title("Second-VLM replication (Gemma 3 4B) vs. Qwen3-VL-4B\nshaded band: pre-registered equivalence margin +/-0.05", fontsize=10)
h,l=ax.get_legend_handles_labels()
seen={}; 
for a,b in zip(h,l): seen.setdefault(b,a)
ax.legend(seen.values(), seen.keys(), fontsize=8, loc="upper center", bbox_to_anchor=(0.5,-0.09), ncol=3, frameon=False)
ax.text(0.0,-0.19,"Qwen values are descriptive and do not enter the replication tests. NA = not answerable.", transform=ax.transAxes, fontsize=7)
fig.tight_layout()
# bbox_inches="tight": the 3-column legend below the axes is wider than the canvas and was clipped
# at the right edge (closing parenthesis of "Qwen3-VL-4B (seeds 5-8)") when saved without it.
fig.savefig("figures/fig4_vlm2_replication.pdf", bbox_inches="tight", pad_inches=0.1)
fig.savefig("figures/fig4_vlm2_replication.png", dpi=300, bbox_inches="tight", pad_inches=0.1)
