# Orçamento de custo igual — controle H3 e ciclo de sono H2

> **Revisão v2 (11/12/2026, 20:30 UTC-3).** O teto de memória guardada agora **inclui os cabeçalhos das notas**: memória guardada (cabeçalhos incluídos) ≤ `⌊0,6·T_full⌋`, o que garante redução ≥ 40 %. Na v1 os cabeçalhos eram somados por cima do teto, e o EMemBench (39,1 %) e o MemEye (37,9 %) ficaram abaixo de 40 %. A v2 foi decidida pelo Nauber. Os resultados v1 estão em `v1/`. Onde o texto abaixo divergir desta revisão, vale a v2.
>
> Implementação v2 (`src/sono/summary.py`):
> - Para cada pedaço, `cap_nota = ⌊0,6·T_full(pedaço)⌋`.
> - `max_new_tokens = max(1, min(max(32, cap_nota), cap_nota − tokens(cabeçalho)))`.
> - Depois da geração, se `tokens(cabeçalho + nota)` passar de `cap_nota`, a nota é cortada pelo fim. Isso garante a regra mesmo que o modelo passe do limite de tokens ou que a tokenização mude na junção.
> - Como `Σ⌊0,6·xᵢ⌋ ≤ ⌊0,6·Σxᵢ⌋`, o total também fica dentro do teto.
> - `metrics.json` registra `header_tokens`, `n_notes_trimmed` e `budget_version`.
> - Cache de resumos v2: `data/cache/summaries_v2`, com a versão na chave. Os resumos v1 não são reaproveitados.
>
> **T_full no EMemBench.** Na v1, a soma das parcelas por passo dava 6 998 tokens, contra 7 244 do contexto completo da Fase 1 (linha do tempo tokenizada inteira + mosaicos), porque as quebras de linha entre passos não eram contadas. Na v2, a soma das parcelas é ajustada para ser exatamente igual ao T_full da Fase 1. A redução passa a ser medida sempre contra o T_full da Fase 1.
>
> **Mem-Gallery.** O v1 já cumpre a regra v2, tanto no total (48 989 ≤ ⌊0,6·92 050⌋ = 55 230) quanto em cada uma das 4 tarefas. Por isso não foi reexecutado.

Definição normativa (vale para H3 e deve ser reutilizada **sem mudança** pelo ciclo de sono da H2 e pelas ablações).
Implementação de referência: `src/sono/summary.py` (`SummaryBudget`, `SummaryMemory`).

## 1. Fase offline

A fase offline começa depois que todo o fluxo de episódios de uma tarefa foi ingerido e termina antes da primeira pergunta. Tudo o que roda nela é custo de consolidação. O tempo de resposta às perguntas é medido à parte.

Seja `T_full` o número de tokens que a memória inteira ocupa no baseline de contexto completo: texto das unidades mais tokens visuais estimados de cada imagem (+12 de template), a mesma contagem de `FullContextMemory.store`. No EMemBench, é a linha do tempo mais os mosaicos, rateados por passo.

| Grandeza | Símbolo | Valor nesta rodada |
|---|---|---|
| Razão de armazenamento | `ρ` | 0,6 (redução ≥ 40 %, a meta da H2) |
| Teto de memória guardada | `B_store` | `⌊ρ·T_full⌋`, **cabeçalhos das notas incluídos** (v2) |
| Chamadas de legenda | `N_cap` | 1 por imagem armazenada (96 tokens máx.; 64 no Crafter), cache compartilhado com o baseline caption-only |
| Pedaços (chunks) | `N_chunk` | agrupamento guloso cronológico, sem cruzar sessão, ≤ 1 500 tokens de texto+legendas por pedaço |
| Chamadas de consolidação | `N_cons` | `N_chunk` (1 chamada de geração por pedaço) |
| Tokens de geração de consolidação | `G_cons` | ≤ Σ_chunks `max(32, ⌊ρ·T_full(chunk)⌋)` |
| Tokens de prompt de consolidação | `P_cons` | registrado (≈ tokens de entrada dos pedaços + template) |

**Orçamento offline** = (`N_cap`, `N_cons`, `G_cons` máx., `B_store`). Cada `metrics.json` registra os valores realizados em `offline_cost_total` (diálogo) ou em `by_difficulty.*.footprint.offline` (EMemBench), junto com o tempo de parede de cada parte (`caption_s`, `consolidation_s`).

## 2. Regras para a H2 (ciclo de sono)

1. Mesmo VLM, mesma decodificação gulosa, mesmas legendas em cache.
2. A H2 pode gastar no máximo `N_cap + N_cons` chamadas e no máximo `G_cons` tokens de geração na fase offline. Pode distribuí-los de outro modo, por exemplo mais replay nos episódios surpreendentes e menos nos triviais, mas o total não pode passar desses tetos. Chamadas de embedding (MiniLM/SigLIP) não entram na conta, mas devem ser registradas.
3. Memória guardada ≤ `B_store` tokens, medida como na H3: tokens da memória inteira em contexto, com os tokens visuais de qualquer imagem mantida incluídos.
4. Na consulta, o mesmo orçamento: `top_k = 3` notas na variante com recuperação, ou todas as notas até 16 000 tokens na variante sem recuperação. Quando o contexto passa do limite, descartam-se primeiro as notas mais antigas.
5. Se a H2 não superar a H3 neste mesmo orçamento, a tese do replay cai (H3 = hipótese nula).

## 3. Variantes da H3 nesta rodada

- `summ_rag`: recuperação densa (MiniLM all-MiniLM-L6-v2, o canal de texto do baseline RAG denso) sobre as notas, com top-3 em ordem cronológica. Não há canal de imagem, porque as imagens foram descartadas.
- `summ_full`: todas as notas no contexto, até 16 000 tokens, descartando as mais antigas primeiro. O orçamento é menor que os 32 000 da Fase 1, porque o caption-only do Mem-Gallery estourou a memória com cerca de 29 mil tokens. No Mem-Gallery usa-se `SONO_PREFILL_STEP_SIZE=512`, um prefill em blocos que só reduz o pico de memória.
