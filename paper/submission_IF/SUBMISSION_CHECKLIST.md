# Information Fusion (Elsevier) – Submission package and Editorial Manager upload guide

Manuscript: **Multi-Source Evidence Fusion for Compressed Visual Episodic Memory in VLM Agents under a Strict Storage Budget**
Source version: commit `cb56a69` (branch `nova-tese`, GitHub `main`). Article type: **Research article**.

## 1. Files in this folder and where each one goes

| File | Editorial Manager item type | Status |
| --- | --- | --- |
| `Manuscript_Information_Fusion.pdf` | Manuscript (PDF for review; 33 pp.) | Ready – byte-identical to `paper/main.pdf` |
| `Manuscript_LaTeX_Source.zip` | LaTeX Source Files (editable source: `main.tex`, `references.bib`, `figures/fig1_main_results.pdf`, `figures/fig2_ablations.pdf`, `figures/fig3_abstention_sleep.pdf`, `figures/fig4_cross_vlm_replication.pdf`) | Ready – compiles cleanly; output 33 pp. |
| `Highlights.docx` (editable) / `Highlights.txt` | Highlights | Ready – 5 bullets, all ≤ 85 characters |
| `Cover_Letter.docx` / `Cover_Letter.pdf` | Cover Letter | Ready as a formatted copy of `paper/cover_letter_IF.md`, **but see item M1**: the current guide asks the cover letter to answer 7 specific questions |
| `Declaration_of_Interest.docx` / `.txt` | Declaration of Interest Statement / Declaration of Competing Interests | Ready – standard Elsevier "no known competing interests" wording, all 6 authors listed. If the portal offers the Elsevier declarations tool, generate the statement there instead (the guide says not to convert that tool's .docx to another format) |
| `Title_Page_and_CRediT.docx` / `.md` | Title Page (optional – the review is single-anonymized and the title page is already in the manuscript) | Ready – title, 6 authors in order, affiliations, e-mails, ORCID (only the one recorded in the manuscript), corresponding author, abstract, keywords, CRediT, Funding, competing interest, generative AI, data and code availability |
| `figures/Figure_1..4_*.pdf` | Figure (only if the portal asks for separate artwork; figures are embedded in the manuscript and in the LaTeX zip) | Ready – vector PDFs with embedded fonts, identical to `paper/figures/` |
| `figures/Figure_1..4_*_300dpi.png` | Figure (optional raster copies) | Ready – 300 DPI PNGs |
| `figures/Figure_Captions.txt` | Reference copy of the 4 captions (captions are already in the manuscript) | Ready |

Figure numbering follows the order of appearance in the manuscript: Figure 1 = `fig3_abstention_sleep`, Figure 2 = `fig1_main_results`, Figure 3 = `fig2_ablations`, Figure 4 = `fig4_cross_vlm_replication`. (`paper/figures/fig4_vlm2_replication.*` is not used by `main.tex` and is not included.)

## 2. Limits checked

| Requirement (Information Fusion Guide for Authors) | Manuscript | Result |
| --- | --- | --- |
| Research article: 10–35 pages, including figures, tables, references, appendices and biosketches | 33 pages (`pdfinfo`; elsarticle preprint, 12 pt, letter) | OK (2 pages of margin) |
| Research article: maximum 50 references | 38 references, 38 cited keys (`audit_manuscript.py`) | OK |
| Abstract ≤ 250 words | ≈ 247 words (tokens with letters/digits; 250 counting "(", "%") | OK, close to the limit |
| Highlights: 3–5 bullets, ≤ 85 characters including spaces, separate editable file | 5 bullets: 63, 77, 81, 77, 84 characters; identical in `highlights.txt`, `main.tex` and `Highlights.docx` | OK |
| Keywords: maximum 6 | 6 | OK |
| Highlights mandatory; CRediT contributions required | Highlights present; CRediT section present for all 6 authors | OK |
| Funding statement | "This research did not receive any specific grant…" | OK |
| Competing interest statement | "no known competing financial interests…" | OK |
| Declaration of generative AI in the writing process | Present before the references | OK |
| Data availability | Present (GitHub repository; Zenodo DOI planned) | OK |
| LaTeX: elsarticle class, editable sources at submission | `elsarticle` preprint; source zip provided | OK |
| Numbered references in order of appearance | `elsarticle-num` | OK |
| Automated audit | `checks: 672 failures: 0` | OK |

Sources: the current Guide for Authors on ScienceDirect could not be fetched directly (HTTP 403 from the fetch tools). The requirements above come from the search-engine index of the current guide (article types 10–35 pages / 50 references, abstract ≤ 250 words, highlights required, cover-letter questions, LaTeX source requirement) and from the Wayback Machine copy of 26/02/2024 (highlights 3–5 × 85 characters, ≤ 6 keywords, CRediT, title-page information, competing-interest statement, artwork formats).

## 3. Manual items that were NOT prepared (nothing was invented)

- **M1 – Cover letter questions.** The current guide says authors must answer in the cover letter: (1) Has your study been compared to the state-of-the-art? List 5 key references or justify why not. (2) Which public datasets are commonly used for your research problem? Which did you use? (3) What validation measures are standard in your field? Which did you apply? (4) What is the main claim and its significance to the Information Fusion community? (5) What evidence supports your claim? (6) What are the most closely related works by others, and how does your paper relate? (7) Have parts of this work been published previously? The current `Cover_Letter` covers scope, contributions, originality and data availability, but does not answer these seven questions explicitly. A revised letter answering them from the manuscript's Related Work and Results should be approved by Nauber before upload.
- **M2 – Coauthor confirmation.** Final approval of authorship order, CRediT roles and declarations by the 5 coauthors (requested in the FUNCEME/UNIFOR WhatsApp groups). Editorial Manager also e-mails coauthors to confirm coauthorship.
- **M3 – ORCIDs.** Only Alexandre Lobo's ORCID (0000-0002-6472-8784) is recorded in the manuscript. The other authors can link their own ORCIDs in the submission system if they wish.
- **M4 – Full postal addresses.** The guide asks for the full postal address of each affiliation and of the corresponding author; the manuscript gives organisation, city and country only. Street/postal code details must be supplied by the authors if the system requires them.
- **M5 – Biosketches / author biographies and photos.** The page-limit line of the current guide mentions biosketches, but no requirement text for them was found. None were written, because biographies cannot be invented. If the portal or the editor asks for them, each author must provide his or her own.
- **M6 – Suggested reviewers.** The checklist of the guide says "based on journal requirements". No reviewer names were proposed; if the portal requires them, Nauber must choose them.
- **M7 – Graphical abstract.** Optional (encouraged); not prepared.
- **M8 – Declarations in the portal.** Competing interests, funding, originality/exclusivity and generative-AI questions are usually answered again as form fields or with the Elsevier declarations tool; answers must match the manuscript statements.
- **M9 – Optional SSRN preprint posting** offered during submission: the corresponding author should get coauthor approval before opting in.
- **M10 – Final approval.** Nothing has been submitted; the submission itself and the "Approve Submission" step remain with Nauber.
