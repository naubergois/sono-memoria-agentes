# paper/ — manuscrito da nova tese

Manuscrito em inglês, classe `article` (compatível com o formato de revista; para submeter a TPAMI, trocar por `IEEEtran` e ajustar o cabeçalho de autor). **Não foi compilado**: o Mac mini está com o disco quase cheio e não há LaTeX instalado; compilar depois, em outra máquina ou quando houver espaço: `pdflatex main && bibtex main && pdflatex main && pdflatex main`.

## Arquivos
- `main.tex`: manuscrito completo.
- `references.bib`: só referências citadas nos documentos do projeto. Campos que não constam no repositório estão marcados com `% TODO: verify DOI/venue`.
- `README.md`: este guia.

## Estrutura do `main.tex`
1. Introduction — memória episódica visual comprimida sob orçamento ≥ 40 %, falsificação do sono computacional e virada para fidelidade e busca híbrida.
2. Related Work — benchmarks EMemBench, MemEye e Mem-Gallery; modelos e componentes de busca; sono vs. recuperação e abstenção.
3. Methodology — orçamento `budget_ok` (S = ⌊0,6·T_full⌋), famílias N_leve/N_idx e controles C0/C1, M1–M4, protocolo estatístico (bootstrap pareado 10 000, Holm, TOST ±0,05, IC em dois níveis) e controle de vazamento.
4. Experimental Setup — Qwen3-VL-4B-Instruct 4 bits, MiniLM, splits (EMemBench 650 seeds 1–4 e 643 seeds 5–8, MemEye 371, Mem-Gallery 298), sistemas.
5. Results — 5.1 sono (H2 v4 e v5 vs H3 v2); 5.2 T1; 5.3 atribuição (T2, T3, T4, abstenção, imposto de reserva, FULLB); 5.4 confirmação seeds 5–8; 5.5 replicação com o 2º VLM (**pendente**).
6. Discussion and Limitations — todas as ressalvas.
7. Conclusion.

## Fontes dos números
- `../DESENHO-NOVA-TESE.md` (na worktree principal `sono-memoria-agentes`)
- `experiments/2026-12-15_nova_tese/RELATORIO_T1.md` e `RELATORIO_ETAPAS_SEGUINTES.md`
- `experiments/2026-12-18_confirmacao_seeds/RELATORIO_CONFIRMACAO.md`
- `experiments/2026-12-18_replicacao_vlm2/PREREGISTRO_VLM2.md`
- `../sono-memoria-agentes-v5/experiments/2026-12-15_h2v5/RELATORIO_ETAPA.md`, `experiments/2026-12-13_amostra_maior/RELATORIO_ETAPA.md`, `experiments/2026-12-14_ablacoes/RELATORIO_ETAPA.md`

## O que já está preenchido
Tudo das seções 1–4, 5.1–5.4, 6 e 7, com números copiados dos relatórios acima.

## O que falta
- **Seção 5.5 e Tabela `tab:vlm2`**: preencher com a análise pré-registrada da replicação Gemma 3 4B (famílias G1–G5) e atualizar o resumo, a discussão e a conclusão, onde aparece `\textbf{[PENDING: Gemma-3-4B-it-4bit replication in progress]}`.
- Observação (18/12/2026, ~21:57 UTC-3): a primeira execução do Gemma 3 (`memeye/summ_rag`) terminou com rc=1 por falta de espaço em disco (`No space left on device` ao gravar o cache de notas). A replicação precisa ser retomada depois de liberar espaço; isso não foi feito nesta redação.
- Verificar os campos bibliográficos marcados com TODO e ampliar o Related Work com trabalhos anteriores sobre memória de agentes (não há essas referências no repositório).
- Incluir coautores, se houver (placeholder em comentário no bloco de autor).
