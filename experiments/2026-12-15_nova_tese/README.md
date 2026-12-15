# Nova tese — implementação do DESENHO-NOVA-TESE.md (ramo `nova-tese`, base bf1d19a)

Status: **código pronto e testado; rodada NÃO lançada.** Nada do pré-registro foi alterado; nenhum parâmetro veio de resultado da v5 ou de dado de teste.

## O que há
| Peça | Arquivo |
|---|---|
| M1 busca híbrida em 2 etapas | `src/sono/hybrid.py` (reusa `_BM25`, `_lex_tokens`, `_query_ids` da v3/v4 por importação) |
| M2 registro de cobertura + sonda | `src/sono/coverage.py` |
| M4 marcas de origem V/T/VT/I + verificação | `src/sono/source_tags.py` |
| M3 índice hipocampal + `IndexedMemory(SummaryMemory)` (junta M1–M4, famílias de notas, orçamento) | `src/sono/indexed.py` |
| Drivers | `eval/run_dialog_bench.py`, `eval/run_emembench.py`: baselines `nt_rag`/`nt_full`, flags `--nt-mechs m1,m2,m3,m4 --nt-notes {h3,leve,idx} --nt-flags k=v,...` |
| Testes | `tests/test_nt.py` (24 testes: orçamento, B_q, M1–M4, ponteiros, vazamento, determinismo; 50 anteriores intactos) |
| Rodada | `run_nt.sh <ETAPA>` (T1, M1H3, T2, T3, T4, FULLB), `DRYRUN=1` só lista comandos |
| Diagnósticos offline (§8.4) | `diagnostics.py` → `diagnostics.json` (sem VLM; stub só com tokenizador) |

Controles: C0 = `--nt-mechs= --nt-notes leve`; C1 = `--nt-mechs= --nt-notes idx`. Ablações T4 = `--nt-flags` (m1_rerank, m1_passages, m1_gate, m1_idboost, m1_order, m1_bm25, m2_mode={probe,static_v5,placebo}, m3_text, m3_images, m3_unlimited, m4_visible, m4_shuffle).
Nenhum módulo da v1–v5 foi alterado; os dois drivers só ganharam as flags/ramos `nt_*` e `DROOT`.

## Decisões onde o desenho era omisso/ambíguo (nenhuma altera critério)
1. **Caminhos de cache (importante).** As chaves de cache (notas da H3 v2, legendas) incluem o caminho absoluto do modelo e das imagens. Na worktree o `ROOT` mudaria e daria 100 % de falha de cache (a H3 de referência seria reinferida). Os drivers agora leem dados/modelos/caches de `DROOT` = `$SONO_DATA_ROOT` (padrão = `ROOT`, comportamento antigo intacto); o `run_nt.sh` exporta `SONO_DATA_ROOT` = projeto principal. Verificado: `diagnostics.py` obtém **todas** as notas da H3 v2 de MemEye (8 tarefas) e Mem-Gallery (4) do cache, sem inferência. Atenção: EMemBench seed 1 não tem H3 v2 na amostra maior; se faltar no cache, `offline["n_ref_cache_miss"]` > 0 e a referência de B_q é inferida (custo único; sinalizado no metrics).
2. **B_q** é calculado por uma memória H3 v2 de referência interna (notas em cache, texto da pergunta só) — o contexto de qualquer sistema é cortado (cauda da nota menos relevante primeiro) até ≤ B_q; `info["nt"]["ctx_le_Bq"]` e `trimmed_for_Bq` ficam registrados.
3. **Orçamento de geração**: notas N_leve/N_idx são geradas com teto reduzido pela reserva (6 % / 26 % de S); marcas (≤ 3 %) e registro (≤ 3 % de S, limitado ao que sobra do teto G_h3) entram no teto de tokens gerados; `budget_ok` exige S, chamadas ≤ N_h3 e tokens ≤ G_h3 (assert na `store`).
4. **Lista de palavras funcionais do M2** (desenho omisso): `_STOP` da v3 ∪ stop words do scikit-learn ∪ palavras de pergunta fixas; radicais de ≥ 4 letras, ids removidos. Escolhida a priori, sem olhar gabarito.
5. **Ponteiros** (M3) = ids já presentes no texto da linha da nota (uid, sufixo, id de imagem), restritos ao pedaço da nota; recurso léxico (≥ 2 palavras de conteúdo em comum) quando a linha não cita id; custo 0 token extra.
6. **Arquivo de originais** (ρ = 0,20·S): unidades escolhidas por (lacuna de informação da nota)/(custo), onde lacuna = fração do idf das palavras da unidade que não está na nota; desempate por ordem. Só texto e imagem originais (legendas oficiais do dataset não entram). Imagens relidas aparecem no prompt (driver acrescenta as partes de imagem).
7. **Releitura** no query: 2 notas + originais apontados, em ordem de escore (RRF denso+BM25), pulando o que não cabe no resíduo de B_q.
8. **Marcas**: se não cabem no teto, removem-se na ordem T, VT, V, I (as de inferido permanecem; a marca removida vira "desconhecida"). A verificação de fonte só dispara quando **todos** os itens recuperados que casam com a pergunta têm marca I visível.
9. **Placebo do M2**: registro de **outra tarefa** = a anterior no mesmo processo (ordem fixa de tarefas; a primeira usa o próprio e é marcada `own_ledger_fallback`).
10. **M1**: cabeçalho da nota fora das passagens, mas dentro do BM25 de nota; `id_boost` também na etapa 2; passagens = linhas do corpo (janelas de 48 palavras se longas). Sem BM25 + sem passagens + `id_boost=0` + sem reordenação o M1 reproduz a seleção densa da H3 (testado).
11. `FULL−M3` mantém as notas N_idx (sem arquivo), igual ao desenho (mesma família de notas para a atribuição).
12. No modo **full** (sem recuperação) não há releitura (M3 sem efeito, só a família de notas); M2/M4 operam sobre todas as notas.

## Achados do diagnóstico offline (descritivos; não ajustaram nada)
| | MemEye | Mem-Gallery (4 tarefas) | EMemBench |
|---|---|---|---|
| notas H3 > 256 pedaços de palavra | 29,7 % (70/236) | 81,8 % (72/88) | — |
| T_full texto + imagem (tokens) | 53 244 + 55 680 (51 % imagem) | 72 034 + 20 016 (22 % imagem) | — |
| ρ = 0,20·S (tokens do arquivo) | 13 070 | 11 046 | — |
| tarefas com registro M2 completo (proxy: vs notas H3) | 1/8 | 0/4 | — |
| nota de evidência no top-3 (n com clue) densa → M1 | 66,6 % → 76,0 % (371) | 73,4 % → 84,2 % (259) | — |
| "not answerable" | — | — | 146/650 |
Leitura: o registro M2 quase nunca fica completo no teto de 3 % de S, então a afirmação "no record of" só dispara em tarefas pequenas; a sonda emite sobretudo "visto mas não mantido nas notas". É a consequência do tamanho do teto pré-registrado, mantido.

## Estimativa de tempo da rodada (nice, ≤ 2 threads, uma etapa por vez; base: tempos medidos de H3 v2 e v5 nesta máquina)
rag por sistema ≈ MemEye 24 + Mem-Gallery 25 + EMemBench 4 sementes ≈ 46 min = ~1,6 h com notas em cache; consolidação nova ≈ 0,8 h por família de notas (C0 e C1) → T1 rag ≈ 2,4 + 2,4 + 1,8 (FULL, M3 com imagens) ≈ 6,6 h; EMemBench full (C1, FULL) ≈ 2 × 1,1 h → **T1 ≈ 8,5–9 h**; `M1_h3` ≈ 1,6 h; T2 ≈ 6,5 h; T3 ≈ 5 h; FULLB (MemEye + Mem-Gallery full de FULL e C1) ≈ 2 × 3,4 h ≈ 7 h. Total se tudo rodar ≈ 29 h (limite superior; o desenho dava ≈ 23 h).
