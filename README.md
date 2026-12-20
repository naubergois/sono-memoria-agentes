# Multi-Source Evidence Fusion for Compressed Visual Episodic Memory in VLM Agents

Code, pre-registrations, experimental outputs and manuscript for the study prepared for submission to **Information Fusion** (Elsevier):

> *Multi-Source Evidence Fusion for Compressed Visual Episodic Memory in VLM Agents under a Strict Storage Budget.*
> Francisco Nauber Bernardo Gois, Lucas Alberto Fumagalli Coelho, Daniel Valente de Macedo, Vládia Célia Monteiro Pinheiro, Adriano Bessa Albuquerque, Alexandre Lobo.

Repository: https://github.com/naubergois/sono-memoria-agentes

## Summary

Vision-language model (VLM) agents with long multimodal histories must compress episodic memory, but compression discards lexical identifiers, modality provenance and unrecorded details. We cast compressed-memory fidelity as a multi-source evidence fusion problem under a strict storage budget (at most 60 % of the full-context memory, i.e. at least 40 % reduction) and a query-time context budget matched to equal-cost summarization (H3 v2).

1. **Study 1 (pre-registered falsification).** Computational "sleep" consolidation (replay, prototypes, pattern separation; H2 v4 and H2 v5) did not outperform H3 v2 with Qwen3-VL-4B. Lexical-dense retrieval fusion was the only positive signal.
2. **Study 2 (FULL).** A budget-preserving evidence-fusion system combining two-stage lexical-dense rank fusion (M1), a coverage register (M2), a hippocampal-style index with selective re-reading of retained originals (M3) and per-fact provenance tags (M4).
3. **Confirmation and replication.** FULL was confirmed on unseen EMemBench seeds 5-8 and replicated with two further VLM families (Gemma 3 4B, Ministral-3-3B). Across the three families, 2/3 replicate the EMemBench retrieval gain, 2/3 the Mem-Gallery gain, and 3/3 meet the storage reduction with zero regressions. Limitations (Gemma 3 4B on EMemBench retrieval, inconclusive single-mechanism ablations, clustered confidence intervals that include zero) are reported in the paper.

All models are local 4-bit VLMs run with MLX on Apple Silicon; no paid API and no LLM judge were used.

## Repository layout

```
paper/          Manuscript (main.tex, main.pdf, highlights.txt, cover_letter_IF.md), figures/,
                figure scripts, references.bib, and audit_manuscript.py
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

The audit compares every table cell and a set of statements in `paper/main.tex` with the analysis JSON files and checks citations, references and authors. Expected output: `checks: 672 failures: 0`.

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
