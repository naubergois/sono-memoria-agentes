# Information Fusion (Elsevier) – Submission package and Editorial Manager upload guide

Manuscript: **Multi-Source Evidence Fusion for Compressed Visual Episodic Memory in VLM Agents under a Strict Storage Budget**
Source version: branch `main` (and `revisao-lobo-2`) at commit `50f4b04` in `~/Projetos/sono-memoria-agentes` (Revision 4 addressing Alexandre Lobo's reviews 2–4 and the 23/12/2026 comments: continuous prose without `\paragraph` / bold run-in lead-ins, Table 2 intact, Figure 1 uses “indexed notes”, Gemma sleep run reported as future work; 35 pages, 49 references, automated audit 699/699). Earlier labels `nova-tese` / `rev2` (`f0c1bf9`) and `/workspace/sono-nt` are superseded. Cover Letter and checklist updates of 28/12/2026 are committed on local branch `kimi/submission-if-50f4b04` on top of `50f4b04` (no changes to `main.tex` or to the manuscript PDF; nothing pushed). Article type: **Research article**.

**Revision 5, 31/12/2026 (PR #4, merged into `main` as `2c8b4cc`; supersedes the Revision 4 details above):** pre-registration described as version-controlled documents without independent registry; new post-hoc Table 13 (FULL − M1_h3, FULL − H2 v5) with script and JSON in `experiments/2026-12-31_contrastes_posthoc`; Holm family sizes explained; replication reported as one of two independent replications. 35 pages, 49 references, audit 813/813.

## 1. Files in this folder and where each one goes

| File | Editorial Manager item type | Status |
| --- | --- | --- |
| `Manuscript_Information_Fusion.pdf` | Manuscript (PDF for review; 35 pp., 6 figures) | Ready – byte-identical to `paper/main.pdf` |
| `Manuscript_LaTeX_Source.zip` | LaTeX Source Files (editable source: `main.tex`, `references.bib`, `figures/fig_method_full_architecture.pdf`, `figures/fig_experimental_protocol.pdf`, `figures/fig3_abstention_sleep.pdf`, `figures/fig1_main_results.pdf`, `figures/fig2_ablations.pdf`, `figures/fig4_cross_vlm_replication.pdf`) | Ready – test-compiled from the zip with tectonic; output 35 pp. |
| `Highlights.docx` (editable) / `Highlights.txt` | Highlights | Ready – 5 bullets, all ≤ 85 characters |
| `Cover_Letter.docx` / `Cover_Letter.pdf` | Cover Letter | Ready – answers explicitly the 7 cover-letter questions (Q1–Q7) of the Information Fusion Guide for Authors, using only facts, numbers and references from `paper/main.tex` and `paper/references.bib`. Regenerated on 28/12/2026 for commit `50f4b04` via `regenerar_cover_letter.py`: Q1 keeps the 5 key references and adds 4 further *Information Fusion* references cited in the manuscript (12 IF references in total) |
| `Declaration_of_Interest.docx` / `.txt` | Declaration of Interest Statement / Declaration of Competing Interests | Ready – standard Elsevier "no known competing interests" wording, all 6 authors listed. If the portal offers the Elsevier declarations tool, generate the statement there instead (the guide says not to convert that tool's .docx to another format) |
| `Title_Page_and_CRediT.docx` / `.md` | Title Page (optional – the review is single-anonymized and the title page is already in the manuscript) | Ready – title, 6 authors in order, affiliations, e-mails, ORCID (only the one recorded in the manuscript), corresponding author, abstract, keywords, CRediT, Funding, competing interest, generative AI, data and code availability |
| `figures/Figure_1..6_*.pdf` | Figure (only if the portal asks for separate artwork; figures are embedded in the manuscript and in the LaTeX zip) | Ready – vector PDFs with embedded fonts, identical to `paper/figures/` |
| `figures/Figure_1..6_*_300dpi.png` | Figure (optional raster copies) | Ready – 300 DPI PNGs |
| `figures/Figure_Captions.txt` | Reference copy of the 6 captions (captions are already in the manuscript) | Ready |

Figure numbering follows the order of appearance in the manuscript: Figure 1 = `fig_method_full_architecture` (Section 3, didactic), Figure 2 = `fig_experimental_protocol` (Section 4, didactic), Figure 3 = `fig3_abstention_sleep`, Figure 4 = `fig1_main_results`, Figure 5 = `fig2_ablations`, Figure 6 = `fig4_cross_vlm_replication`. (`paper/figures/fig4_vlm2_replication.*` is not used by `main.tex` and is not included.)

## 2. Limits checked

| Requirement (Information Fusion Guide for Authors) | Manuscript | Result |
| --- | --- | --- |
| Research article: 10–35 pages, including figures, tables, references, appendices and biosketches | 35 pages (`pdfinfo` page count; elsarticle preprint, 12 pt, letter; margins set to 1.25 in with `geometry`) | OK (at the limit) |
| Research article: maximum 50 references | 49 references, 49 cited keys (`audit_manuscript.py`); 12 of them from *Information Fusion* | OK |
| Abstract ≤ 250 words | 250 words (whitespace count, at the limit); plain language (no H3 v2 / H2 v4 / H2 v5 codes); impersonal voice (`This work proposes FULL, ...`) | OK |
| Highlights: 3–5 bullets, ≤ 85 characters including spaces, separate editable file | 5 bullets: 79, 77, 76, 73, 84 characters; identical in `highlights.txt`, `main.tex` and `Highlights.docx` | OK |
| Keywords: maximum 6 | 6 | OK |
| Highlights mandatory; CRediT contributions required | Highlights present; CRediT section present for all 6 authors | OK |
| Funding statement | "This research was supported by the Universidade de Fortaleza (UNIFOR) / Fundação Edson Queiroz…" (no grant number) | OK |
| Competing interest statement | "no known competing financial interests…" | OK |
| Declaration of generative AI in the writing process | Present before the references | OK |
| Data availability | Present (GitHub repository; Zenodo DOI planned) | OK |
| LaTeX: elsarticle class, editable sources at submission | `elsarticle` preprint; source zip provided | OK |
| Numbered references in order of appearance | `elsarticle-num` | OK |
| Automated audit | `checks: 813 failures: 0` | OK |

Sources: the current Guide for Authors on ScienceDirect could not be fetched directly (HTTP 403 from the fetch tools). The requirements above come from the search-engine index of the current guide (article types 10–35 pages / 50 references, abstract ≤ 250 words, highlights required, cover-letter questions, LaTeX source requirement) and from the Wayback Machine copy of 26/02/2024 (highlights 3–5 × 85 characters, ≤ 6 keywords, CRediT, title-page information, competing-interest statement, artwork formats).

## 3. Manual items for Editorial Manager (nothing was invented)

- **M1 – Cover letter questions: DONE (updated 28/12/2026, commit `50f4b04`).** `paper/cover_letter_IF.md`, `Cover_Letter.docx` and `Cover_Letter.pdf` (regenerated from the `.md` with `regenerar_cover_letter.py` and verified by re-opening both files) answer explicitly, as numbered sections Q1–Q7, the seven questions required by the current guide: (Q1) comparison with the state of the art, listing the 5 key references from `references.bib` (Kang et al. 2027, *Information Fusion*; Kang et al. 2026, Retain or Consolidate?; LightMem; A-MEM; CapMem) plus a paragraph situating the work in 4 additional *Information Fusion* papers already cited in `main.tex` (Losada et al. 2018 on rank fusion; Zhang, Cao and Wu 2019 on VQA fusion; Wu et al. 2026 on adaptive retrieval-augmented evidence fusion; Zhan et al. 2026 on sequential multi-source evidence fusion — bringing the journal total to 12 cited IF references without adding any new BibTeX entry); (Q2) public benchmarks used (EMemBench, MemEye, Mem-Gallery, with upstream licenses); (Q3) validation measures applied; (Q4) main claim and significance for *Information Fusion*; (Q5) supporting evidence and limitations; (Q6) most closely related work by others; (Q7) no prior publication. Nauber should review the wording before upload.
- **M2 – Coauthor confirmation.** Final approval of authorship order, CRediT roles and declarations by the 5 coauthors (requested in the FUNCEME/UNIFOR WhatsApp groups). Editorial Manager also e-mails coauthors to confirm coauthorship.
- **M3 – ORCIDs.** Only Alexandre Lobo's ORCID (0000-0002-6472-8784) is recorded in the manuscript. The other authors can link their own ORCIDs in the submission system if they wish.
- **M4 – Full postal addresses.** The guide asks for the full postal address of each affiliation and of the corresponding author; the manuscript gives organisation, city and country only. Street/postal code details must be supplied by the authors if the system requires them.
- **M5 – Biosketches / author biographies and photos.** The page-limit line of the current guide mentions biosketches, but no requirement text for them was found. None were written, because biographies cannot be invented. If the portal or the editor asks for them, each author must provide his or her own.
- **M6 – Suggested reviewers.** The checklist of the guide says "based on journal requirements". No reviewer names were proposed; if the portal requires them, Nauber must choose them.
- **M7 – Graphical abstract.** Optional (encouraged); not prepared.
- **M8 – Declarations in the portal.** Competing interests, funding, originality/exclusivity and generative-AI questions are usually answered again as form fields or with the Elsevier declarations tool; answers must match the manuscript statements.
- **M9 – Optional SSRN preprint posting** offered during submission: the corresponding author should get coauthor approval before opting in.
- **M10 – Final approval.** Nothing has been submitted; the submission itself and the "Approve Submission" step remain with Nauber.
