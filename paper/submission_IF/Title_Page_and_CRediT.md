# Title Page, Author Metadata and CRediT – Information Fusion

**Article type:** Research article

**Journal:** Information Fusion (Elsevier)

## Title

Multi-Source Evidence Fusion for Compressed Visual Episodic Memory in VLM Agents under a Strict Storage Budget

## Authors (in submission order)

1. **Francisco Nauber Bernardo Gois** (corresponding author)
   - Affiliation: Controladoria e Ouvidoria Geral do Estado do Ceará (CGE Ceará), Fortaleza, Brazil; Universidade de Fortaleza (UNIFOR), Programa de Pós-Graduação em Informática Aplicada (PPGIA), Fortaleza, Brazil
   - E-mail: francisco.gois@cge.ce.gov.br; naubergois@gmail.com
   - ORCID: not recorded in the manuscript
2. **Lucas Alberto Fumagalli Coelho**
   - Affiliation: Fundação Cearense de Meteorologia e Recursos Hídricos (FUNCEME), Fortaleza, Brazil
   - E-mail: lucasfumagalli@gmail.com
   - ORCID: not recorded in the manuscript
3. **Daniel Valente de Macedo**
   - Affiliation: Saxion University of Applied Sciences, Deventer, The Netherlands
   - E-mail: Danielvalentemacedo@gmail.com
   - ORCID: not recorded in the manuscript
4. **Vládia Célia Monteiro Pinheiro**
   - Affiliation: Universidade de Fortaleza (UNIFOR), Programa de Pós-Graduação em Informática Aplicada (PPGIA), Fortaleza, Brazil
   - E-mail: vladiacelia@gmail.com
   - ORCID: not recorded in the manuscript
5. **Adriano Bessa Albuquerque**
   - Affiliation: Universidade de Fortaleza (UNIFOR), Programa de Pós-Graduação em Informática Aplicada (PPGIA), Fortaleza, Brazil
   - E-mail: adrianoba@unifor.br
   - ORCID: not recorded in the manuscript
6. **Alexandre Lobo**
   - Affiliation: University of Saint Joseph, Macau, China
   - E-mail: alexandre.lobo@usj.edu.mo
   - ORCID: 0000-0002-6472-8784

## Corresponding author

Francisco Nauber Bernardo Gois – Controladoria e Ouvidoria Geral do Estado do Ceará (CGE Ceará); Universidade de Fortaleza (UNIFOR), Programa de Pós-Graduação em Informática Aplicada (PPGIA), Fortaleza, Brazil. E-mail: francisco.gois@cge.ce.gov.br; naubergois@gmail.com.

## Abstract

Vision–language model (VLM) agents with long multimodal histories must compress episodic memory, but compression discards lexical identifiers, modality provenance, and unrecorded details. We formulate compressed-memory fidelity as a multi-source evidence fusion problem under a strict stored-token budget: stored content tokens, including auxiliary metadata and retained originals, may use at most S=⌊ 0.6 T_full⌋ tokens (≥ 40 % reduction), and query context cannot exceed equal-cost textual summarization. First, a pre-registered falsification with Qwen3-VL-4B found that computational “sleep” consolidation (replay, prototypes, pattern separation) did not outperform equal-cost summarization: neither sleep variant won a primary test; lexical–dense retrieval fusion was the sole positive signal. We therefore design FULL, a label (not an acronym) for the complete budget-preserving system fusing four evidence channels: two-stage lexical–dense rank fusion, a coverage register, a hippocampal-style index with selective re-reading of retained originals, and per-fact provenance tags. With Qwen3-VL-4B, FULL beat equal-cost summarization in retrieval mode on EMemBench (+0.0394, Holm p=0.0189) and Mem-Gallery (+0.0545, Holm p=0.0276) and was equivalent on MemEye; the EMemBench gain was confirmed on unseen seeds 5–8 (+0.0338, p=0.0109). Ablations isolated no single dominant mechanism, and two-level clustered confidence intervals on Qwen3-VL-4B include zero. In pre-registered replications, Gemma 3 4B did not replicate the EMemBench retrieval gain (+0.0181, Holm p=0.3408) but replicated Mem-Gallery (+0.0901, Holm p=0.0009), whereas Ministral-3-3B replicated EMemBench retrieval (+0.0862, Holm p=0.0003) and abstention. Across three VLM families, 2/3 replicate the EMemBench gain, 2/3 the Mem-Gallery gain, and 3/3 meet the ≥ 40 % stored-token cap with no statistically detected regressions on pre-specified contrasts.

## Keywords

Evidence fusion; Visual episodic memory; Memory compression; Hybrid retrieval; Vision–language models; Pre-registration

## CRediT authorship contribution statement

- **Francisco Nauber Bernardo Gois:** Conceptualization, Methodology, Software, Investigation, Data curation, Formal analysis, Visualization, Writing – original draft
- **Lucas Alberto Fumagalli Coelho:** Methodology, Validation, Formal analysis, Writing – review & editing
- **Daniel Valente de Macedo:** Methodology, Validation, Resources, Writing – review & editing
- **Vládia Célia Monteiro Pinheiro:** Validation, Investigation, Supervision, Writing – review & editing
- **Adriano Bessa Albuquerque:** Validation, Project administration, Supervision, Writing – review & editing
- **Alexandre Lobo:** Conceptualization, Supervision, Validation, Writing – review & editing

## Funding

This research was supported by the Universidade de Fortaleza (UNIFOR) / Fundação Edson Queiroz. The funding institution had no involvement in the study design, in the collection, analysis and interpretation of data, in the writing of the report, or in the decision to submit the article for publication.

## Declaration of competing interest

The authors declare that they have no known competing financial interests or personal relationships that could have appeared to influence the work reported in this paper.

## Declaration of generative AI and AI-assisted technologies in the writing process

During the preparation of this work, the authors used AI-assisted tools, including Claude (Anthropic) via Claude Code, to assist with experimental and analysis code, statistical verification scripts, LaTeX formatting, and English language editing. The vision–language models evaluated in this paper are the object of study, not writing aids, and no language model was used as a judge. After using these tools, the authors reviewed and edited the content as needed and take full responsibility for the content of the publication.

## Data and code availability

All pre-registration documents, experimental configurations, per-run predictions, memory notes and metrics, statistical analysis scripts, and manuscript audit scripts (audit_manuscript.py, automated numeric and citation checks against primary JSON outputs, all passing) are publicly available in the GitHub repository https://github.com/naubergois/sono-memoria-agentes, which will be archived on Zenodo with a persistent DOI. The raw benchmark datasets, model weights and generation caches are not redistributed there; their sources, pinned revisions and licenses are documented in the repository. The code is planned for release under an open-source license (Apache-2.0 or MIT). Benchmark datasets follow their upstream licenses: MemEye and Mem-Gallery derivatives are planned for release under CC-BY-4.0, whereas EMemBench is distributed under CC BY-NC 4.0 and its derived artifacts will respect the non-commercial license restriction.
