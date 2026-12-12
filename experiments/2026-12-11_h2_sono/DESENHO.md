# H2 — ciclo de sono (desenho), 11/12/2026

Implementação: `src/sono/sleep.py` (`SleepMemory`, `SleepConfig`). Execuções `sleep_rag` / `sleep_full` em `eval/run_dialog_bench.py` e `eval/run_emembench.py`.

## Orçamento (idêntico ao da H3 v2, `../2026-12-11_h3_sumarizacao/ORCAMENTO.md`)

- **Legendas.** As mesmas chamadas de legenda: uma por imagem, mesmo prompt, mesmo cache.
- **Teto de chamadas e de tokens.** Por tarefa, a H2 recalcula a referência exata da H3 v2 sobre as mesmas unidades: número de pedaços `N_cons(H3)` e Σ `max_new` da H3 (`G_cons(H3)`). A H2 usa ≤ `N_cons(H3)` chamadas de consolidação e Σ `max_new` ≤ `G_cons(H3)`.
- **Teto de memória.** Memória guardada, com cabeçalhos, ≤ ⌊0,6·T_full⌋. Uma asserção em `store` (`budget_ok`) interrompe a execução se qualquer teto for violado.
- **Na consulta.** A variante com recuperação usa 3 notas. A variante sem recuperação usa todas as notas até 16 000 tokens.

## Fase offline

1. **Priorização do replay.** Para cada unidade (rodada ou passo, com texto e legendas), calcula-se `p = z(surpresa) + z(incerteza) + z(detalhe)`, com embeddings MiniLM:
   - **surpresa:** média de duas novidades: 1 − cosseno máximo com as 20 unidades anteriores, e 1 − cosseno médio com as 5 vizinhas mais próximas;
   - **incerteza:** taxa de palavras de hesitação nas legendas e no texto ("appears", "possibly", ...). É um *proxy*, porque o `mlx-vlm generate` não expõe log-probs de forma barata. Isso é um desvio;
   - **detalhe:** densidade de números e nomes próprios.

   O peso é `w = 1 + 0,5·tanh(p)`, entre 0,5 e 1,5.
2. **Consolidação.**
   - **Protótipos.** Agrupamento guloso por similaridade, sem fronteira de sessão e com ≤ 1 500 tokens de entrada por grupo. O limiar τ é o mais alto que deixa sobrar ≈25 % das chamadas para replay. Cada grupo vira uma nota-protótipo escrita pelo VLM: padrão comum + detalhes distintivos por episódio. Episódios marcados `[PRIORITY]` são preservados; `[routine]` podem ser comprimidos.
   - **Replay.** As chamadas restantes releem as unidades de maior prioridade em notas episódicas detalhadas.
   - **Alocação de tokens.** O total disponível é `min(⌊0,6·T_full⌋ − cabeçalhos, G_cons(H3))`, distribuído entre as notas na proporção de Σ `full_tokens·w` de suas unidades. Nas notas de replay, o peso é multiplicado por 0,5.
   - **Grafo episódico sobre as notas.** Arestas temporais (episódios compartilhados ou adjacentes), de similaridade (top-2 com cosseno ≥ 0,5) e de entidades (≥ 3 entidades em comum).
3. **Poda homeostática com proveniência.**
   - Linhas redundantes são podadas: Jaccard ≥ 0,8 com uma linha já mantida numa nota de prioridade maior. As notas de maior prioridade são processadas primeiro.
   - Cada nota é cortada para caber no próprio teto.
   - Cada nota guarda a proveniência (ids dos episódios, sessões, datas) como metadado, contado em bytes. O cabeçalho em contexto é compacto: `[proto k: primeiro .. último; n eps; datas]`.
   - Na variante sem recuperação, se o contexto passar de 16k tokens, descartam-se primeiro as notas de **menor prioridade**. A H3 descartava as mais antigas.

## Consulta

- **`sleep_rag`.** Top-2 notas por MiniLM, mais o melhor vizinho a 1 salto no grafo (similaridade com a pergunta + 0,1·peso da aresta), em ordem cronológica. Com o grafo desligado, top-3.
- **`sleep_full`.** Todas as notas, em ordem cronológica.

## Flags de ablação

`--sleep-no-prio` (pesos uniformes e replay uniforme semeado), `--sleep-no-graph`, `--sleep-prune {priority,oldest}`, `--tag`. Nesta rodada, a única ablação é `sleep_rag_uniform`, só no EMemBench.

## Ligação com a H1

A preservação de detalhes distintivos por episódio dentro do protótipo é um primeiro passo para evitar interferência. A separação de padrões completa (H1) fica para uma etapa posterior.
