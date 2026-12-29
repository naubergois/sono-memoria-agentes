# Cover Letter -- Information Fusion (Elsevier)

Dear Editor-in-Chief and Editorial Board of *Information Fusion*,

We are pleased to submit our manuscript entitled **"Multi-Source Evidence Fusion for Compressed Visual Episodic Memory in VLM Agents under a Strict Storage Budget"** for consideration as a Research Article in *Information Fusion*.

Long-horizon vision--language model (VLM) agents accumulate multimodal episodic histories (interleaved images, captions, dialogues and embodied trajectories) that rapidly exceed storage and context budgets. Compressing these histories into textual notes loses fidelity: exact identifiers, modality provenance and unrecorded details. We formulate the fidelity of compressed visual episodic memory under a strict storage budget (stored content tokens, including auxiliary metadata and retained originals, at most 60% of the full-context memory, i.e., a reduction of at least 40%) as a **multi-source evidence fusion** problem, and we evaluate a four-channel system (FULL = M1--M4) designed after a pre-registered falsification of computational sleep. Following the journal's Guide for Authors, we answer below the questions requested for the cover letter.

## Q1. Has your study been compared to the state of the art? Please list 5 key references or justify why not.

Yes. Our study positions itself against, and compares with, the following five key references:

1. Kang, X., Ding, W., Matsumoto, K., Wang, L., Yu, H.-T. and Shi, X. Neuro-symbolic information fusion for explainable retrieval-augmented generation in mental health applications: A survey and challenges. *Information Fusion* 138, 104702, 2027. This survey frames retrieval-augmented generation as an information-fusion problem; we extend this perspective to compressed multimodal episodic memory for VLM agents.
2. Kang, Q., Liu, M., Kai, S., Liang, K., Tang, Z., Cui, Y., Zhong, T. and Yuan, M. Retain or Consolidate? Budget-Dependent Operator Selection for Language Agent Memory. arXiv:2607.17545, 2026. It analyzes the choice between retaining raw items and consolidating them under memory budgets; we study the same trade-off for multimodal histories under a strict stored-content-token cap.
3. Fang, J. et al. LightMem: Lightweight and Efficient Memory-Augmented Generation. arXiv:2510.18866, 2026. It targets lightweight memory-augmented generation; in contrast, we enforce a hard limit on stored content tokens and a matched query-context budget.
4. Xu, W., Liang, Z., Mei, K., Gao, H., Tan, J. and Zhang, Y. A-MEM: Agentic Memory for LLM Agents. *Advances in Neural Information Processing Systems* 38, 20004--20031, 2025. It organizes memories as an evolving network of linked notes; our system instead fuses complementary evidence channels over compressed notes.
5. Liang, D. et al. CapMem: A Benchmark for Caption-Based Episodic Memory in Egocentric Video. arXiv:2609.17688, 2026. A concurrent benchmark of caption-based episodic memory; unlike benchmark papers, we fix an equal-cost summarization memory as the reference and ask which changes to storage or retrieval improve it under a strict budget.

Beyond those five key references, our positioning and fusion design draw on four additional papers published in *Information Fusion* that are cited in the manuscript: (i) Losada, Parapar and Barreiro (2018), *A rank fusion approach based on score distributions for prioritizing relevance assessments in information retrieval evaluation*, *Information Fusion* 39, 56--71, which motivates our use of Reciprocal Rank Fusion (RRF) to combine lexical (BM25) and dense rankings without assuming comparable score scales across channels; (ii) Zhang, Cao and Wu (2019), *Information fusion in visual question answering: A Survey*, *Information Fusion* 52, 268--280, which situates evidence combination in multimodal question answering; (iii) Wu et al. (2026), *Adaptive retrieval-augmented evidence-fusion for highly heterogeneous temporal entity alignment*, *Information Fusion* 136, 104516, on combining heterogeneous evidence under temporal constraints; and (iv) Zhan et al. (2026), *Benchmarking Active Sequential Multi-Source Evidence Fusion in Large Language Models for Clinical Decision Support*, *Information Fusion*, article 105090, which benchmarks sequential multi-source evidence fusion in LLMs. Overall, 12 of the 49 references in the manuscript are from *Information Fusion*.

The direct experimental comparison is against equal-cost summarization (H3 v2), the primary reference and the pre-registered falsification control, together with the reserve controls C0 and C1, the computational-sleep systems H2 v4 and H2 v5, and dense retrieval (dense RAG). As stated in the manuscript's limitations, these are the evaluated baselines; a standalone hybrid BM25+dense/RRF baseline designed and tuned under the same stored-content-token cap is left for future work.

## Q2. Which public datasets are commonly used for your research problem? Which did you use? If none, please explain.

Public evaluation of multimodal episodic memory in agents commonly relies on recent benchmarks such as EMemBench, MemEye and Mem-Gallery, with concurrent 2026 benchmarks such as Beyond Recall and CapMem. We used three of them:

- **EMemBench** (Li et al., Findings of EMNLP 2026), visual Crafter part: an interactive benchmark that generates verifiable question--answer pairs from the agent's own trajectory, including questions whose gold answer is "not answerable". Upstream license: code Apache-2.0, data CC BY-NC 4.0. We used a seeded random policy instead of the GPT agent and the identity instead of GPT-4o paraphrasing; seeds 1--4 for the primary evaluation and previously unseen seeds 5--8 for confirmation.
- **MemEye** (Guo et al., arXiv:2605.15128, 2026): a visual-centric evaluation framework for multimodal agent memory with multiple-choice questions. Upstream license: Apache-2.0.
- **Mem-Gallery** (Bei et al., ACL 2026): a benchmark of multimodal long-term conversational memory over multi-session dialogues with images. Upstream license: MIT.

Together they cover embodied trajectories and conversational histories with images.

## Q3. What validation measures are standard in your field? Which did you apply? If none, please explain.

Standard measures for agent memory are downstream question-answering scores with the benchmarks' official metrics. We applied the official EMemBench accuracy, debiased multiple-choice exact match on MemEye (mean over 4 rotations) and the official token F1 on Mem-Gallery, in retrieval mode (rag) and in full mode, plus accuracy on the "not answerable" EMemBench questions to measure abstention. No LLM judge was used. In addition, we enforced and verified the strict stored-content-token budget (at least 40% reduction; flag budget_ok) and the query-context limit of H3 v2. Statistical validation used paired differences per question, paired-bootstrap 95% confidence intervals (10,000 resamples), sign-flip permutation p-values, Holm correction within each declared family, TOST equivalence at the pre-registered margin of +/-0.05, and two-level (clustered) 95% confidence intervals as a sensitivity analysis. Validation also included pre-registration of designs, contrasts and decision criteria, a pre-registered confirmatory evaluation on unseen EMemBench seeds 5--8, pre-registered cross-family replications with two additional independent local 4-bit VLMs (Gemma 3 4B and Ministral-3-3B-Instruct-2512), isolated and leave-one-out ablations, and leakage controls.

## Q4. What is the main claim of your paper and its significance to the Information Fusion community?

After a pre-registered falsification showed, with Qwen3-VL-4B, that computational sleep (H2 v4 and H2 v5) did not outperform equal-cost summarization, we claim that the fidelity of compressed visual episodic memory under a strict storage budget is a multi-source evidence fusion problem, and that FULL, a four-channel evidence-fusion system, improves retrieval-mode accuracy over equal-cost summarization at the system level in two of three VLM families on EMemBench and in two of three on Mem-Gallery, while all three meet the budget with no statistically detected regressions on the pre-specified contrasts. FULL fuses two-stage lexical--dense rank fusion over compressed notes (M1), a deterministic coverage register probed at query time (M2), a hippocampal-style index with selective re-reading of retained original multimodal records (M3), and per-fact modality-provenance tags (M4), all within the storage and query-context budgets of summarization. For the *Information Fusion* community, this brings the fusion perspective recently applied to retrieval-augmented generation in this journal (Kang et al., *Information Fusion* 138, 2027) to multimodal agent memory, with a formal budget-preserving fusion formulation, pre-registered tests including a negative result, and transparent reporting of where fusion helps and where it does not.

## Q5. What evidence supports your claim? Summarize main results and implications.

- **Study 1 (Qwen3-VL-4B):** neither H2 v4 nor H2 v5 won a primary test against H3 v2; H2 v4 was worse in the pre-registered aggregate over the three benchmarks in full mode (standardized mean -0.082, Holm p=0.005), and H2 v5 was worse on Mem-Gallery full (-0.078, Holm p=0.001).
- **Study 2 (Qwen3-VL-4B, seeds 1--4):** FULL beat H3 v2 in retrieval mode on EMemBench (+0.0394, Holm p=0.0189) and Mem-Gallery (+0.0545, Holm p=0.0276) and was equivalent on MemEye; FULL reduced stored memory by 41.1%, 41.0% and 43.2%.
- **Confirmation (Qwen3-VL-4B, unseen EMemBench seeds 5--8):** FULL beat H3 v2 in retrieval mode (+0.0338, p=0.0109) and was equivalent in full mode.
- **Replication:** Gemma 3 4B did not replicate the EMemBench retrieval gain (+0.0181, Holm p=0.3408, equivalent within +/-0.05) but replicated Mem-Gallery (+0.0901, Holm p=0.0009, clustered CI [+0.0136; +0.1831]). Ministral-3-3B replicated EMemBench retrieval (+0.0862, Holm p=0.0003, clustered CI [+0.0529; +0.1196]) and abstention (+0.0959 vs. C1 on "not answerable" questions, Holm p=0.0356), and was inconclusive on Mem-Gallery (+0.0119).
- **Three-family summary:** 2/3 families replicate the EMemBench retrieval gain, 2/3 the Mem-Gallery gain, and 3/3 meet the at least 40% stored-content-token reduction with no statistically detected regressions on the pre-specified contrasts (noting an inconclusive -0.0236 point difference on MemEye full mode with Qwen3-VL-4B).

Limitations are reported explicitly. Gemma 3 4B was statistically equivalent on EMemBench retrieval. Leave-one-out ablations isolated no single dominant mechanism, so all accuracy claims are scoped to the complete FULL system, and individual M2--M4 contributions are reported as null or inconclusive in isolation. On Qwen3-VL-4B, the two-level clustered confidence intervals of the main gains include zero. The new thesis was formulated after seeing Study 1 results on the same benchmarks; the unseen-seed confirmation mitigates this for EMemBench only, and the cross-VLM replications used seeds 1--4 only. The sleep falsification is reported only for Qwen3-VL-4B.

## Q6. What are the most closely related works by others, and how does your paper relate?

- **Kang et al. (2027), Information Fusion:** frames RAG as neuro-symbolic information fusion. We adopt the fusion perspective but apply it to compressed multimodal episodic memory under a strict storage budget, and evaluate it empirically.
- **Kang et al. (2026), "Retain or Consolidate?":** studies budget-dependent selection between retaining raw items and consolidating them. We likewise trade summary prose for retained evidence (FULL reallocates 26% of the storage budget to auxiliary evidence channels), but for multimodal histories and with fusion of retrieval, coverage, provenance and retained originals.
- **LightMem (Fang et al., 2026), A-MEM (Xu et al., 2025) and Mem0 (Chhikara et al., 2025):** memory systems designed mostly for text that optimize answer quality or latency without a hard multimodal token limit. Our setting is multimodal and strictly budgeted, and our question is the fidelity of what is kept.
- **Behrouz et al. (2026), "Language Models Need Sleep", and Haber and Tononi (2026), "Do agents need to sleep?":** propose sleep-inspired consolidation, at the weight level or in a selectionist account. Our negative result concerns external compressed notes and does not contradict weight-level sleep; it motivated our shift to how compressed memory is searched and what it records.
- **CapMem (Liang et al., 2026) and Beyond Recall (Wang et al., 2026):** concurrent benchmarks. We use benchmarks as evaluation instruments and compare memory systems against equal-cost summarization under a fixed budget.

## Q7. Have parts of this work been published previously (e.g., conference papers)? If yes, provide details and describe significant new contributions beyond prior work.

No. This manuscript is original, has not been published previously, and is not under consideration for publication elsewhere. The pre-registration protocols, experimental outputs, analysis code and manuscript audit scripts are publicly available at https://github.com/naubergois/sono-memoria-agentes, which will be archived with a persistent DOI.

Thank you for considering our manuscript.

Sincerely,

**Francisco Nauber Bernardo Gois** (Corresponding Author)
Controladoria e Ouvidoria Geral do Estado do Ceará (CGE Ceará) & Universidade de Fortaleza (UNIFOR, PPGIA), Fortaleza, Brazil
E-mail: francisco.gois@cge.ce.gov.br; naubergois@gmail.com
On behalf of all co-authors: Lucas Alberto Fumagalli Coelho, Daniel Valente de Macedo, Vládia Célia Monteiro Pinheiro, Adriano Bessa Albuquerque, and Alexandre Lobo.
