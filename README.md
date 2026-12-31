# Multi-Source Evidence Fusion for Compressed Visual Episodic Memory in VLM Agents

**English** · [Português (Brasil)](README.pt-BR.md) · [Research videos / Vídeos da pesquisa](videos/README.md)

Code, pre-registrations, experimental outputs, manuscript and research videos for the study prepared for submission to **Information Fusion** (Elsevier):

> *Multi-Source Evidence Fusion for Compressed Visual Episodic Memory in VLM Agents under a Strict Storage Budget.*
> Francisco Nauber Bernardo Gois, Lucas Alberto Fumagalli Coelho, Daniel Valente de Macedo, Vládia Célia Monteiro Pinheiro, Adriano Bessa Albuquerque, Alexandre Lobo.

Repository: https://github.com/naubergois/sono-memoria-agentes

**Start here**

| I want to... | Go to |
|---|---|
| Understand the research in plain language | [Overview and motivation](#1-overview-and-motivation) |
| Follow how the research evolved (sleep falsification -> evidence fusion) | [Research arc](#2-research-arc-honest-science) |
| See the verified numbers and the limitations | [Key results](#3-key-verified-results) and [Limitations](#4-limitations-reported-in-the-paper) |
| Watch the short explainers (Portuguese audio) | [Research videos](#5-research-videos) · [`videos/`](videos/README.md) |
| Read the manuscript | [`paper/main.pdf`](paper/main.pdf) (35 pages) |
| Get the files for the journal submission | [`paper/submission_IF/`](paper/submission_IF/) |
| Check that every number in the paper matches the data | [Reproducing](#reproducing): `python3 paper/audit_manuscript.py` (expected `checks: 699 failures: 0`) |

## Summary

Vision-language model (VLM) agents with long multimodal histories must compress episodic memory, but compression discards lexical identifiers, modality provenance and unrecorded details. We cast compressed-memory fidelity as a multi-source evidence fusion problem under a strict storage budget (at most 60 % of the full-context memory, i.e. at least 40 % reduction) and a query-time context budget matched to equal-cost summarization (H3 v2).

1. **Study 1 (pre-registered falsification).** Computational "sleep" consolidation (replay, prototypes, pattern separation; H2 v4 and H2 v5) did not outperform H3 v2 with Qwen3-VL-4B. Lexical-dense retrieval fusion was the only positive signal.
2. **Study 2 (FULL).** A budget-preserving evidence-fusion system combining two-stage lexical-dense rank fusion (M1), a coverage register (M2), a hippocampal-style index with selective re-reading of retained originals (M3) and per-fact provenance tags (M4).
3. **Confirmation and replication.** FULL was confirmed on unseen EMemBench seeds 5-8 and tested in two independent replications (Gemma 3 4B, Ministral-3-3B). Each of the two retrieval gains recurred in one of the two replications (EMemBench with Ministral-3-3B, Mem-Gallery with Gemma 3 4B), and all three families meet the storage reduction with no statistically detected regressions on the pre-specified contrasts. Limitations (Gemma 3 4B on EMemBench retrieval, inconclusive single-mechanism ablations, clustered confidence intervals that include zero) are reported in the paper.

All models are local 4-bit VLMs run with MLX on Apple Silicon; no paid API and no LLM judge were used.

## 1. Overview and motivation

**The problem.** An agent built on a vision-language model accumulates a long *episodic history*: conversations that include images, or the sequence of observations and actions of an agent moving through a simulated world. Sooner or later that history no longer fits in the model's context window or in the storage budget. The usual fix is **compression**: the same model rewrites the history into shorter textual notes (summarization), and later questions are answered from those notes.

**Why summarization loses fidelity.** Compressing is not free. Summaries tend to drop exact names, codes and other lexical identifiers; they blur whether a fact was *seen* in an image, *said* in the dialogue, or merely *inferred*; and they keep no record of what was left out. When a question depends on exactly those details, the agent answers worse than it would with the raw history. In our data, dense retrieval over the raw, uncompressed units beats equal-cost summarization (H3 v2) in retrieval mode by +0.045 (EMemBench), +0.121 (MemEye) and +0.101 (Mem-Gallery).

**The budget.** Every memory system in this study must store at most `S = floor(0.6 x T_full)` content tokens, where `T_full` is the size of the full-context memory, i.e. a reduction of **at least 40 %**. Headers, metadata written by the mechanisms and any retained originals all count toward `S`. At question time, the context given to the model may not exceed the context that H3 v2 builds for the same question. Derived indices (BM25, passage embeddings, probes) are query metadata and are reported in bytes outside `S`.

**The idea.** We treat recovering the lost fidelity as a **multi-source evidence fusion** problem: instead of trusting one compressed text stream and one dense similarity score, the agent fuses several complementary evidence channels (lexical and dense retrieval ranks, coverage signals, provenance tags and selected original records) without exceeding the storage or context budget of plain summarization.

## 2. Research arc (honest science)

### Study 1: pre-registered falsification of computational sleep (H2 v4 / H2 v5 vs H3 v2)

- **Hypothesis.** Inspired by neuroscience, the project started from the idea that an offline "sleep" cycle, with surprise-prioritized replay, consolidation into prototypes, an episodic graph, homeostatic pruning and pattern separation to reduce interference, would help a VLM agent recall better while reducing memory by at least 40 %.
- **Test.** Equal-cost summarization (H3 v2) was declared *in advance* as the falsification control. The sleep systems H2 v4 and H2 v5 were compared with it on Qwen3-VL-4B (4-bit) on three public benchmarks of multimodal episodic memory: EMemBench (visual Crafter part), MemEye and Mem-Gallery.
- **Result: the hypothesis was not supported.**
  - H2 v4 was not better in any of the six primary tests (all Holm p >= 0.249), and in the pre-registered aggregate over the three benchmarks in full mode it was *worse* (standardized mean -0.082, Holm p = 0.005).
  - H2 v5 recovered the abstention that v4 lost, but did not meet its success criterion: no primary test favoured it with Holm < 0.05 (closest: EMemBench rag, +0.039, Holm p = 0.0505), and it was worse on Mem-Gallery full (-0.078, Holm p = 0.001).
  - Ablations: the prototypes of v4 collapsed to the chunks of H3; forcing replay did not help and hurt on Mem-Gallery; surprise priority was equal to or worse than random selection; pattern separation was not supported.
  - Both sleep versions and H3 v2 reduce memory by at least 40 %, so compression alone does not distinguish sleep from summarization.
- **What survived.** The only component with a demonstrated positive effect was **lexical-dense retrieval fusion** (BM25 combined with dense retrieval by reciprocal rank fusion), and only on Mem-Gallery. This negative result motivated Study 2.

The scope of the sleep falsification is Qwen3-VL-4B; the paper notes that a pre-registered replication with Gemma 3 4B was in progress and is not reported in the manuscript.

### Study 2: multi-source evidence fusion (FULL = M1 + M2 + M3 + M4)

The new thesis: the accuracy lost by compressed memory comes from a loss of *fusion fidelity* during compression, and it can be partly recovered by fusing complementary evidence, not by offline replay. **FULL** keeps the same stored-token cap (<= 60 %) and the same query-context budget as H3 v2, and adds four channels:

| Channel | What it does |
|---|---|
| **M1: two-stage lexical-dense rank fusion with identifier boosting** | Stage 1 fuses three rankings of the notes (dense similarity of the note, dense similarity of its best passage, BM25 lexical rank) with Reciprocal Rank Fusion (k = 60), plus a boost when the question cites an identifier found in the note; the top 8 candidates are re-ranked in stage 2 by passage-level lexical-dense fusion. The top-3 notes go to the context. |
| **M2: deterministic coverage register** | When the notes are written, a deterministic procedure lists content-word stems that appear in the original texts and captions but in no note (up to 3 % of S). At question time it can signal terms that were "seen but not kept in notes" or have "no record". |
| **M3: hippocampal-style index with selective re-reading of retained originals** | Note items get pointers to their source (session:turn; image id). An archive keeps, within 20 % of S, the original units with the largest fidelity gap per token. At question time the 2 best notes are kept and the remaining context budget is filled with retained originals pointed to by those notes. |
| **M4: per-fact modality provenance tags** | Each note item is tagged V (seen), T (said), VT (both) or I (inferred). If the retrieved items matching the question are all inferred, the evidence line "[source] only inferred, no observed record" is added. |

M2 and M4 share one evidence block of at most 40 tokens. To pay for the register, tags and archive inside the same budget, the notes are regenerated with a slightly smaller cap (the "reserve"); the controls **C0** and **C1** use the same shorter notes without any mechanism, so they measure this "reserve tax".

Because the new thesis was formulated after seeing Study 1 results on the same benchmarks, its design, contrasts and decision criteria were **pre-registered before evaluation** (documents committed to this repository before the runs; no independent registry, and the repository was made public after the runs), the EMemBench gain was checked on **previously unseen seeds 5-8**, and the system was replicated, under separate pre-registrations, with **two further VLM families**.

## 3. Key verified results

Differences are FULL - H3 v2 in retrieval (rag) mode unless stated otherwise; "Holm p" is the p-value after Holm correction within the pre-registered family. Scores: accuracy (EMemBench), debiased exact match (MemEye), token F1 (Mem-Gallery).

| VLM (4-bit, local) | EMemBench | MemEye | Mem-Gallery | Pre-registered verdict |
|---|---|---|---|---|
| Qwen3-VL-4B, seeds 1-4 | **+0.0394**, Holm p = 0.0189 | +0.0047, equivalent | **+0.0545**, Holm p = 0.0276 | Supported |
| Qwen3-VL-4B, unseen seeds 5-8 | **+0.0338**, p = 0.0109 | not run | not run | Confirmed |
| Gemma 3 4B, seeds 1-4 | +0.0181, Holm p = 0.3408 (equivalent) | -0.0040, equivalent | **+0.0901**, Holm p = 0.0009 | Not replicated (EMemBench criterion) |
| Ministral-3-3B, seeds 1-4 | **+0.0862**, Holm p = 0.0003 | +0.0034, equivalent | +0.0119, inconclusive | Replicated |

**Three-family summary.** The EMemBench retrieval gain appears in 2 of 3 families (Qwen3-VL-4B and Ministral-3-3B) and the Mem-Gallery gain in 2 of 3 (Qwen3-VL-4B and Gemma 3 4B). These counts include Qwen3-VL-4B, where the effects were first observed: among the two independent replications, each gain recurs in one. All 3 families meet the >= 40 % stored-content-token cap and the context constraints, with no statistically detected regressions on the pre-specified contrasts.

Other results reported in the paper:

- **Storage.** With Qwen3-VL-4B, FULL reduced stored memory by 41.1 % (EMemBench), 41.0 % (MemEye) and 43.2 % (Mem-Gallery) on seeds 1-4, and by 41.0-45.9 % on seeds 5-8; Ministral-3-3B: 40.4-42.9 %; Gemma 3 4B: minimum reduction 40.55 %.
- **Safety check.** On EMemBench in full mode, FULL was equivalent to H3 v2 with Qwen3-VL-4B (+0.0016) and Ministral-3-3B (+0.0144) and better with Gemma 3 4B (+0.0473, p = 0.0006).
- **Attribution against the reserve control C1.** FULL - C1 on EMemBench rag: +0.0373 (Qwen3-VL-4B, seeds 1-4), +0.0337 (seeds 5-8, Holm p = 0.0210), +0.0458 (Ministral-3-3B, Holm p = 0.0072), -0.0070 (Gemma 3 4B, equivalent).
- **Abstention on "not answerable" EMemBench questions.** Ministral-3-3B replicated it (FULL - C1 rag +0.0959, Holm p = 0.0356). With Qwen3-VL-4B on seeds 5-8, FULL - H3 v2 was +0.1087 (Holm p = 0.0440) but the pre-registered abstention contrast FULL - C1 was inconclusive (+0.0942, Holm p = 0.0855). Gemma 3 4B gained +0.2466 in full mode (Holm p = 0.0003) but was inconclusive in rag.
- **Post-hoc contrasts (not pre-registered; `experiments/2026-12-31_contrastes_posthoc`).** With Qwen3-VL-4B, FULL showed no detectable gain over hybrid retrieval alone (M1_h3) on any benchmark. FULL beat M1_h3 with Ministral-3-3B on EMemBench (+0.0568, Holm p = 0.0009) and with Gemma 3 4B on Mem-Gallery (+0.0505, Holm p = 0.0417, clustered CI including zero). FULL - H2 v5: +0.0001 on EMemBench, +0.0263 on MemEye (inconclusive), +0.1134 on Mem-Gallery (Holm p = 0.0003).
- **Secondary aggregate (Qwen3-VL-4B).** Positive over the three benchmarks (standardized permutation z = +0.090, p = 0.0007).

## 4. Limitations reported in the paper

- **No single mechanism explains the gain.** Leave-one-out ablations did not show that any channel is indispensable; on EMemBench, removing M2 or M4 gave slightly higher means than FULL. Individual M2-M4 contributions are null or inconclusive in isolation. The gain is a system-level effect.
- **Clustered confidence intervals.** On Qwen3-VL-4B, the two-level 95 % CIs of the main gains include zero (seeds 1-4 and 5-8). On Ministral-3-3B the clustered CIs exclude zero for the EMemBench retrieval gains; on Gemma 3 4B, for Mem-Gallery.
- **Cross-model heterogeneity.** Gemma 3 4B did not replicate the EMemBench retrieval gain, and Ministral-3-3B was inconclusive on Mem-Gallery. Unseen-seed confirmation was run only on Qwen3-VL-4B, and only on EMemBench.
- **Implementation facts.** M3 did not re-read anything on EMemBench (0 of 650 questions); images were rarely retained; the M2 register was never complete, so "no record of" was never emitted; many M4 tags were removed for budget.
- **Adaptive hypothesis.** The new thesis was formulated after seeing results on the same benchmarks; the seeds 5-8 confirmation mitigates this for EMemBench only.
- **Baselines.** Comparisons are restricted to equal-cost summarization H3 v2, the reserve controls C0/C1 and the sleep systems H2 v4/v5.

## 5. Research videos

Two short videos in Portuguese were produced for the FUNCEME/UNIFOR research group. Both files are stored directly in [`videos/`](videos/README.md), with Portuguese transcripts.

| # | Video | Date | Duration | Size | What it explains | Relation to the paper |
|---|---|---|---|---|---|---|
| 1 | [Computational sleep: the idea, the honest result and the next step](videos/01-sono-computacional-explicacao-pt-br.mp4) | 19 Dec 2026 | 1:02 | 17.0 MB | Nauber presents, on camera with illustrations, the computational-sleep idea (replay, separating similar episodes, prototypes, forgetting less important content while keeping provenance), the pre-registered comparison with simple summarization under the same budget, the honest result (sleep did not beat summarization; what helped was retrieving the stored information well) and the next step (fidelity with pointers to the original material). | Study 1 (Section "Falsification of computational sleep") and the motivation for Study 2 |
| 2 | [Positive pre-registered gains across 3 VLM families](videos/02-ganhos-positivos-tres-vlms-pt-br.mp4) | 20 Dec 2026 | 1:16 | 2.8 MB | Narrated slides: protocol on Qwen3-VL-4B, Gemma 3 4B and Ministral-3-3B with 40-43 % less memory; EMemBench and Mem-Gallery results per family; abstention gains; summary and next step (group review, Information Fusion). | Study 2 results, confirmation and cross-family replication |

Notes for readers:

- Video 1 was recorded while the research was still in progress; the "next step" it announces (the fidelity thesis, then called H-FID) became Study 2 (FULL).
- Video 2 and its WhatsApp caption use the phrase "zero regressões" / "0 Regressões". The manuscript's precise wording is **"no statistically detected regressions on the pre-specified contrasts"**; please cite the paper's wording.
- Both videos are in Portuguese (audio); there are no burned-in subtitles in other languages. Portuguese transcripts are in [`videos/`](videos/README.md).

## Repository layout

```
paper/          Manuscript (main.tex, main.pdf, highlights.txt, cover_letter_IF.md), figures/,
                figure scripts, references.bib, and audit_manuscript.py
paper/submission_IF/  Submission package for the Information Fusion Editorial Manager (manuscript PDF,
                LaTeX source zip, highlights, cover letter, declaration of interest, title page + CRediT,
                figures, SUBMISSION_CHECKLIST.md)
videos/         Two short Portuguese research videos with transcripts (see videos/README.md)
README.pt-BR.md Portuguese version of this guide
src/sono/       Library: local VLM backend (MLX), data loaders, memory systems (summarization,
                sleep variants, hybrid retrieval, coverage register, indexed re-reading, source tags), scoring
eval/           Benchmark runners: run_dialog_bench.py (Mem-Gallery, MemEye), run_emembench.py (EMemBench/Crafter)
tests/          Unit tests (pytest)
experiments/    One dated folder per experimental round (see table below)
data/README.md  Benchmark sources, pinned revisions, licenses and sampling (raw data not included)
models/README.md Model checkpoints and revisions (weights not included)
PROTOCOLO.md, DESENHO-*.md, PROPOSTA-H2V5.md   Protocol and pre-registered designs (Portuguese)
requirements.txt, requirements.lock.txt         Python dependencies (exact versions in the lock file)
```

## Experimental rounds

| Folder | Content |
|---|---|
| `experiments/2026-12-11_baselines_zero` | Phase 1 zero baselines (caption only, dense RAG, full context) |
| `experiments/2026-12-11_h2_sono`, `2026-12-12_h2v2_sono` ... `h2v4_sono` | Computational-sleep variants H2 v1-v4 |
| `experiments/2026-12-11_h3_sumarizacao` | Equal-cost summarization baseline H3 (v2 budget rule in `ORCAMENTO.md`) |
| `experiments/2026-12-13_amostra_maior` | Larger-sample significance analysis |
| `experiments/2026-12-14_ablacoes` | Ablations |
| `experiments/2026-12-15_h2v5` | Study 1: pre-registered H2 v5 vs H3 v2 (copied from the H2 v5 development branch) |
| `experiments/2026-12-15_nova_tese` | Study 2: FULL and its ablations, Qwen3-VL-4B, seeds 1-4 (`RELATORIO_T1.md`, `RELATORIO_ETAPAS_SEGUINTES.md`) |
| `experiments/2026-12-18_confirmacao_seeds` | Pre-registered confirmation on unseen EMemBench seeds 5-8 |
| `experiments/2026-12-18_replicacao_vlm2` | Pre-registered replication with Gemma 3 4B |
| `experiments/2026-12-19_replicacao_vlm3` | Pre-registered replication with Ministral-3-3B-Instruct-2512 |

Each run folder contains the configuration, raw per-question predictions (`predictions.jsonl`), generated memory notes, `metrics.json`, and logs; each round contains its pre-registration/design document, runner script, analysis script and analysis JSON, and report. Most design documents and reports are written in Portuguese; the manuscript is in English.

## Included and excluded data

**Included:** all experimental outputs produced by this study (predictions, memory notes, metrics, analysis JSONs, tables, logs, figures), all code, pre-registrations, and the manuscript.

**Not included (see `.gitignore`):**

| Excluded | Reason |
|---|---|
| `data/raw/` (Mem-Gallery, MemEye, EMemBench/Crafter trajectories) | Third-party benchmark data (about 6.6 GB); download from the original sources listed in `data/README.md` |
| `data/cache/` (captions, summaries, notes, image caches) | Regenerable caches derived from benchmark content (about 30 GB) |
| `models/` weights | Third-party checkpoints; download from Hugging Face at the revisions in `models/README.md` |
| `third_party/` | Clones of the official benchmark repositories at the commits listed in `data/README.md` |

The derived outputs contain short excerpts of benchmark questions, answers and model-generated notes about benchmark content; they remain subject to the upstream licenses below.

## Benchmarks and licenses

| Benchmark | Source | Pinned revision | Upstream license |
|---|---|---|---|
| Mem-Gallery (Bei et al., ACL 2026, arXiv:2601.03515) | code https://github.com/YuanchenBei/Mem-Gallery ; data https://huggingface.co/datasets/Ethan-Bei/Mem-Gallery | code `a93959e`, data `af912da` | MIT |
| MemEye (Guo et al., 2026, arXiv:2605.15128) | code https://github.com/MinghoKwok/MemEye ; data https://huggingface.co/datasets/MemEyeBench/MemEye | code `0358e70`, data `f139f89` | Apache-2.0 |
| EMemBench, visual part / Crafter (Li et al., Findings of EMNLP 2026, arXiv:2601.16690) | code https://github.com/InternLM/EMemBench | code `68fc5c2` | code Apache-2.0; data CC BY-NC 4.0 |

Models: `mlx-community/Qwen3-VL-4B-Instruct-4bit`, `sentence-transformers/all-MiniLM-L6-v2`, `google/siglip2-base-patch16-384` (Apache-2.0); replication models Gemma 3 4B (Gemma Terms of Use) and `mlx-community/Ministral-3-3B-Instruct-2512-4bit`.

License of this repository: to be confirmed by the authors. Planned: Apache-2.0 or MIT for code; CC-BY-4.0 for MemEye/Mem-Gallery derivatives; EMemBench-derived artifacts under CC BY-NC 4.0.

## Reproducing

### 1. Verify the numbers in the manuscript (no model needed)

```bash
git clone https://github.com/naubergois/sono-memoria-agentes
cd sono-memoria-agentes
python3 paper/audit_manuscript.py
```

The audit compares every table cell and a set of statements in `paper/main.tex` with the analysis JSON files and checks citations, references and authors. Expected output: `checks: 699 failures: 0`.

The per-round analyses can be recomputed from the stored predictions, e.g.:

```bash
python3 experiments/2026-12-18_confirmacao_seeds/analise_confirm.py
python3 experiments/2026-12-18_replicacao_vlm2/analise_vlm2.py
python3 experiments/2026-12-19_replicacao_vlm3/analise_vlm3.py
```

Note: `experiments/2026-12-15_nova_tese/analise_nt_t1.py` and `analise_nt_seguintes.py` read the H2 v5 predictions for some comparisons; if needed, point their `V5` path to `experiments/2026-12-15_h2v5`.

### 2. Re-run systems (local VLM, Apple Silicon)

```bash
uv venv --python 3.11 .venv && source .venv/bin/activate
uv pip install -r requirements.lock.txt
python -m pytest -q tests

# download benchmarks into data/raw/ and official repos into third_party/ (data/README.md)
# download model weights into models/ (models/README.md)

bash experiments/2026-12-15_nova_tese/run_nt.sh
bash experiments/2026-12-18_confirmacao_seeds/run_confirm.sh
```

Decoding is greedy, so re-running a question with an unchanged configuration reproduces the stored prediction. Runners are resumable and skip runs that already have `metrics.json`.

### 3. Build the manuscript

```bash
cd paper && tectonic main.tex     # or: pdflatex main && bibtex main && pdflatex main && pdflatex main
```

## Contact

Francisco Nauber Bernardo Gois (corresponding author): francisco.gois@cge.ce.gov.br
