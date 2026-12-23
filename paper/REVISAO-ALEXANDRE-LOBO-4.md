# Revisão 4 — comentários do Alexandre Lobo (áudio de 23/12/2026)

O Alexandre reviu o `main` mesclado (`3b9fa7d`) e apontou um padrão de escrita típico de IA: parágrafos que começam com mini-títulos em negrito (`\paragraph{...}` ou `\textbf{...}.`), sobretudo a partir da Metodologia. Esta revisão remove esse padrão e faz dois ajustes visuais pendentes (Kanban #37). As revisões 2 e 3 estão em `REVISAO-ALEXANDRE-LOBO-2.md` e `REVISAO-ALEXANDRE-LOBO-3.md`.

O resumo impessoal ("This work proposes FULL, ..."), as 49 citações, as equações, os números e a seção de Limitações com o parágrafo final de enquadramento foram mantidos.

## Mini-títulos removidos

Foram removidos **21** comandos `\paragraph{...}` e **8** aberturas `\textbf{...}.` no início de parágrafo. Nenhum virou `\subsubsection`; o texto passou a prosa contínua, com frase de abertura no próprio parágrafo. `\paragraph{` não resta em `paper/main.tex`.

### `\paragraph{...}` (21)

| Local | Mini-título removido | Como o parágrafo passa a abrir |
|---|---|---|
| Introdução | Contributions | "The paper makes three contributions; ..." |
| Metodologia | What FULL is | "FULL is a label, not an acronym: ..." |
| Metodologia | Origin of the FULL design | "FULL (M1--M4) was designed after Study 1, ..." |
| Metodologia / Budget | Reserve and two families of notes | "To fit the register, tags and archive inside $S$, ..." |
| Metodologia / fusão | M1: two-stage hybrid retrieval | "M1 implements two-stage hybrid retrieval. ..." |
| Metodologia / fusão | M2: coverage register with a query-time probe | "M2 maintains a coverage register and a query-time probe. ..." |
| Metodologia / fusão | M3: hippocampal-style index and re-reading | "M3 is a hippocampal-style index that can re-read retained originals. ..." |
| Metodologia / fusão | M4: source monitoring | "M4 implements source monitoring. ..." |
| Metodologia / fusão | Combined system | "In the combined system, M1 ranks the notes, ..." |
| Metodologia / protocolo | Leakage control | "Leakage is controlled at both writing and query time. ..." |
| Setup experimental | Model | "Primary experiments use Qwen3-VL-4B-Instruct ..." |
| Setup experimental | Data and metrics | "The data and metrics follow the three public benchmarks. ..." |
| Setup experimental | Systems | "The compared systems are H3~v2 ..." |
| Resultados / atribuição | Isolated mechanisms (T2) | "The isolated-mechanism tests (T2) are reported in Table~\ref{tab:t2}. ..." |
| Resultados / atribuição | Leave-one-out (T3) | "The leave-one-out tests (T3) are reported in Table~\ref{tab:t3}. ..." |
| Resultados / atribuição | Within-mechanism variants (T4, exploratory) | "The within-mechanism variants (T4) were exploratory. ..." |
| Resultados / atribuição | Abstention (EMemBench) | "On the 146 EMemBench \NA{} questions, ..." |
| Resultados / atribuição | Reserve tax | "Shrinking the notes did not detectably cost accuracy: ..." |
| Resultados / atribuição | Full mode on MemEye and Mem-Gallery (FULLB) | "Full mode on MemEye and Mem-Gallery (FULLB) is reported in Table~\ref{tab:fullb}. ..." |
| Resultados / exploratório | Channel complementarity (Qwen3-VL-4B, retrieval mode) | "Channel complementarity was examined on Qwen3-VL-4B in retrieval mode. ..." |
| Resultados / exploratório | Exploratory random-effects meta-analysis across the three VLMs | "An exploratory random-effects meta-analysis pools the three VLMs. ..." |

### Aberturas `\textbf{...}.` (8)

| Local | Abertura em negrito | Texto resultante |
|---|---|---|
| Gemma 3 4B | Thesis: not replicated. | Mantida a frase, sem negrito de mini-título |
| Gemma 3 4B | Hybrid retrieval: not replicated. | "Hybrid retrieval was not replicated. ..." |
| Gemma 3 4B | Attribution. | "For attribution, FULL $-$ C1 ..." |
| Gemma 3 4B | Abstention: inconclusive. | "Abstention was inconclusive. ..." |
| Ministral-3-3B | Thesis: replicated (tie-break 2/3 in favour of the thesis). | Mantida a frase, sem negrito de mini-título |
| Ministral-3-3B | Attribution (G4) and hybrid retrieval (G3). | "Attribution (G4) and hybrid retrieval (G3) are reported next. ..." |
| Ministral-3-3B | Abstention (G5): replicated. | Mantida a frase, sem negrito de mini-título |
| Resumo das três famílias | Three-family summary. | O parágrafo abre direto com a Tabela e a Figura |

Os itens numerados das contribuições e a lista de limitações continuam com rótulo em negrito, porque são listas estruturadas e não mini-títulos de parágrafo.

## Ajustes visuais

1. **Tabela 2.** O parágrafo "Origin of the FULL design" era cortado entre as páginas 8 e 9 (`...formulated after` / Tabela 2 / `seeing results...`). A Tabela 2 passou a `\begin{table}[t]` depois da Figura 1, com `\FloatBarrier` antes e depois, e o parágrafo de origem do FULL só começa depois da tabela. No PDF compilado, a Figura 1 fica na página 8, a Tabela 2 na página 9 e o parágrafo de origem, inteiro, na página 10.
2. **Figura 1.** O rótulo interno `"N_idx family"` em `paper/make_didactic_figures.py` foi trocado por `"indexed notes"`. A figura regenerada mostra `Compressed notes / N (indexed notes)`.

## Compilação e pacote

- PDF: 35 páginas, 49 referências, zero `\paragraph{`.
- `python3 paper/audit_manuscript.py`: `checks: 699 failures: 0`.
- `paper/submission_IF/Manuscript_Information_Fusion.pdf` atualizado (idêntico a `paper/main.pdf`), zip dos fontes refeito, checklist com 35 páginas.
