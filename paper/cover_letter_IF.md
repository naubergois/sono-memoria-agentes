# Cover Letter -- Information Fusion (Elsevier)

Dear Editor-in-Chief and Editorial Board of *Information Fusion*,

We are pleased to submit our manuscript entitled **"Multi-Source Evidence Fusion for Compressed Visual Episodic Memory in VLM Agents under a Strict Storage Budget"** for consideration for publication in *Information Fusion*.

## Scope and Contribution to *Information Fusion*

Long-horizon vision--language model (VLM) agents accumulate multimodal episodic histories (interleaved images, captions, dialogues, and embodied trajectories) that rapidly exceed storage and context budgets. Standard textual summarization compresses these histories at the cost of severe fidelity loss.

While *Information Fusion* has recently framed retrieval-augmented generation as an information-fusion problem (Kang et al., *Information Fusion* 138, 2027), compressed episodic memory for multimodal VLM agents remains an open gap in the journal. In this work, we address that gap by formulating compressed visual episodic memory fidelity as a **multi-source evidence fusion** problem under a strict, auditable offline stored-content-token constraint (at least 40% reduction in stored content tokens relative to full context) and matched query-time context budget:

1. **Pre-registered falsification of computational sleep (Study 1):** We first report a pre-registered negative finding showing that sleep-inspired offline consolidation (surprise-prioritized replay, prototypes, episodic graph, homeostatic pruning, and pattern separation; H2 v4 and H2 v5) fails to outperform equal-cost summarization (H3 v2), with lexical--dense retrieval fusion emerging as the only component with a demonstrated positive effect.
2. **Formal budget-preserving evidence-fusion framework (Study 2, FULL = M1--M4):** Guided by this finding, we formalize and evaluate a four-channel evidence-fusion system combining two-stage lexical--dense rank fusion (M1, note- and passage-level RRF with identifier boosting), a deterministic coverage register probed at query time (M2), a hippocampal-style index with selective re-reading of retained original multimodal records (M3), and per-fact modality-provenance tags (M4).
3. **Rigorous pre-registered verification and three-family cross-VLM replication:** Evaluated across three multimodal episodic memory benchmarks (EMemBench, MemEye, Mem-Gallery), confirmed on previously unseen EMemBench seeds 5--8 with Qwen3-VL-4B (+0.0338, p=0.0109), and replicated across two additional independent 4-bit VLM families (Gemma 3 4B and Ministral-3-3B-Instruct-2512). Across all three VLM families, **2/3 replicate the EMemBench retrieval gain** (Qwen3-VL-4B +0.0394, Holm p=0.0189; Ministral-3-3B +0.0862, Holm p=0.0003, clustered CI [+0.0529; +0.1196]), **2/3 replicate the Mem-Gallery retrieval gain** (Qwen3-VL-4B +0.0545, Holm p=0.0276; Gemma 3 4B +0.0901, Holm p=0.0009, clustered CI [+0.0136; +0.1831]), and **3/3 satisfy the >=40% stored-content-token reduction with no statistically detected regressions on the pre-specified contrasts** (noting an inconclusive -0.0236 point difference on MemEye full mode). All accuracy claims are scoped to the complete FULL system, as leave-one-out ablations do not isolate individual module gains. We transparently report all limitations, including Gemma 3 4B's statistical equivalence on EMemBench retrieval (+0.0181, Holm p=0.3408), incomplete single-mechanism attribution in ablations, and clustered confidence intervals.

## Statements

- This manuscript is original, has not been published previously, and is not under consideration for publication elsewhere.
- All numeric values, tables, figures, and citations in the LaTeX manuscript are verified by an automated audit script (audit_manuscript.py) directly against primary experimental outputs.
- Pre-registration protocols, experimental outputs, analysis code, and reproducibility documentation are publicly available at https://github.com/naubergois/sono-memoria-agentes and will be archived with a persistent DOI (respecting upstream benchmark licenses, including EMemBench's CC BY-NC 4.0).

Sincerely,

**Francisco Nauber Bernardo Gois** (Corresponding Author)
Controladoria e Ouvidoria Geral do Estado do Ceará (CGE Ceará) & Universidade de Fortaleza (UNIFOR, PPGIA), Fortaleza, Brazil
E-mail: francisco.gois@cge.ce.gov.br; naubergois@gmail.com
On behalf of all co-authors: Lucas Alberto Fumagalli Coelho, Daniel Valente de Macedo, Vládia Célia Monteiro Pinheiro, Adriano Bessa Albuquerque, and Alexandre Lobo.
