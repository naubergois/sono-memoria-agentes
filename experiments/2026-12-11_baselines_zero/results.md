# Resultados — baselines zero (2026-12-11)

VLM: Qwen3-VL-4B-Instruct-4bit (MLX), temperatura 0. Custo: US$ 0 (local). Números gerados por `make_results.py` a partir de `*/*/metrics.json`.

| Benchmark | Baseline | N perguntas | Chamadas VLM | Métrica | Score | Itens | Imagens guardadas | Memória (MB) | Tokens da memória inteira | Tokens de prompt/chamada | Latência/pergunta (s) | Parede (s) | Pico RSS (GB) | Pico MLX (GB) | Custo (US$) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| emembench | caption_only | 80 | 80 | EMemBench acc (ANLS/numeric/list, official eval_score.py) | 0.319 | 197 | 0 | 0.07 | 20099 | 21902 | 27.0 | 2170 | 1.27 | 6.50 | 0.00 |
| emembench | dense_rag | 161 | 161 | EMemBench acc (ANLS/numeric/list, official eval_score.py) | 0.277 | 197 | 197 | 1.39 | 6209 | 3553 | 4.4 | 844 | 1.59 | 4.10 | 0.00 |
| emembench | full_context | 161 | 161 | EMemBench acc (ANLS/numeric/list, official eval_score.py) | 0.320 | 197 | 197 | 0.48 | 7244 | 9727 | 9.7 | 1561 | 3.06 | 4.92 | 0.00 |
| memeye | caption_only | 32 | 128 | debiased MCQ EM over rotations | 0.398 | 848 | 0 | 0.41 | 103602 | 13190 | 59.1 | 2813 | 3.59 | 7.91 | 0.00 |
| memeye | dense_rag | 32 | 128 | debiased MCQ EM over rotations | 0.523 | 848 | 438 | 254.49 | 108924 | 2008 | 8.0 | 407 | 2.59 | 4.01 | 0.00 |
| memeye | full_context | 32 | 128 | debiased MCQ EM over rotations | 0.484 | 848 | 438 | 251.84 | 108924 | 14198 | 64.1 | 2067 | 1.16 | 8.48 | 0.00 |
| memgallery | dense_rag | 40 | 40 | F1 (Mem-Gallery formula) | 0.599 | 788 | 189 | 90.70 | 92050 | 1977 | 1.8 | 111 | 3.62 | 3.85 | 0.00 |
| memgallery | full_context | 40 | 40 | F1 (Mem-Gallery formula) | 0.506 | 788 | 189 | 88.91 | 92050 | 23920 | 40.9 | 1659 | 2.26 | 7.76 | 0.00 |

## Linha sem resultado

| Benchmark | Baseline | N planejado | Situação |
|---|---|---|---|
| memgallery | caption_only | 40 (4 tarefas × 10, seed 0) | **FALHOU 3 vezes** por falta de memória da GPU (Metal `Insufficient Memory`), sempre por volta da 19ª–22ª pergunta (tarefa Fashion → Home_Repair, contexto ~29k tokens). Tentativas guardadas em `memgallery/caption_only_FAILED_OOM/` (20 perguntas), `caption_only_FAILED_OOM_retry1/` (21) e `caption_only_FAILED_OOM_retry2/` (18, com prefill em blocos de 512 tokens + `mx.clear_cache`). Sem `metrics.json`; nenhum score é reportado. |

## Configuração

- VLM: `mlx-community/Qwen3-VL-4B-Instruct-4bit`, decodificação gulosa. Imagens redimensionadas para lado máximo 384 px (Mem-Gallery/MemEye); frames do Crafter 64×64 ampliados para 192 px; mosaicos oficiais do EMemBench para full_context.
- Orçamento de contexto: 32.000 tokens estimados (Mem-Gallery/MemEye). RAG denso: top-k = 10, 0,5·z(MiniLM texto) + 0,5·z(SigLIP2 imagem).
- Hardware: **Apple M6**, 16 GB de RAM unificada, macOS 27.0 (o pedido falava em M4; `sysctl machdep.cpu.brand_string` retorna "Apple M6").
- Pontuação: funções oficiais dos repositórios (`third_party/`): F1 do Mem-Gallery (via port exato em `MemEye/benchmark/evaluator.py`), EM de múltipla escolha com `extract_choice` do MemEye sobre as 4 rotações, `eval_score.py` do EMemBench.
- Custo: US$ 0 — tudo local.

## Desvios e observações

1. **Sem LLM-juiz.** O juiz recomendado pelo Mem-Gallery e pela variante aberta do MemEye depende de API paga; não foi usado. Mem-Gallery é avaliado por F1/EM/BLEU-1; MemEye pela variante MCQ.
2. **EMemBench com política aleatória.** A trajetória do Crafter (seed 1, 197 passos) foi gerada por política aleatória semeada, não pelo agente GPT oficial (sem API paga). É o modo de exposição controlada: todas as baselines respondem sobre a mesma trajetória. A paráfrase GPT-4o foi substituída pelo texto original da pergunta. Respostas com lote 1 (o 4B não segue o esquema JSON em lote). full_context e dense_rag: 161 perguntas; **caption_only: subconjunto semeado de 40 por dificuldade (N = 80)**, portanto o N difere e a comparação direta de acurácia com as outras duas baselines do EMemBench é aproximada.
3. **EMemBench caption_only — número correto.** O valor final é o de `emembench/caption_only/metrics.json`: acc **0,3194**, F1 **0,2242**, 26,97 s/pergunta, parede 2.169,5 s (DIF_-1: 0,300; DIF_50: 0,3389; 40 perguntas cada). Um relatório intermediário citou 0,1875 / F1 0,1414 / 30,75 s / 2.481 s como "linha de resumo do log"; nenhum arquivo de log ou métrica do EMemBench contém esses valores (a tentativa abortada das 9h44 não chegou a imprimir resumo). O 0,1875 coincide com `strict_all_rotations` = 0,1875 do **MemEye caption_only**, então foi provavelmente uma confusão entre execuções. Vale só o `metrics.json`. As legendas do EMemBench caption_only vieram do cache da tentativa abortada (197 em cache, 0 novas), então o tempo de parede não inclui a legendagem inicial.
4. **Histórico de OOM.** Mem-Gallery caption_only falhou às ~13h (1ª tentativa), na repetição das 13h38 e na nova tentativa das 14h00 com prefill em blocos e limpeza de cache. O Mac estava com uso intenso de swap e outros processos pesados.
5. **Carga concorrente.** Outros processos do usuário rodaram ao mesmo tempo (ex.: `scripts/run_baselines_fase3.py` e `scripts/run_fase4_eficiencia.py` de `benchmark-caatinga-cerrado-gfm`, navegadores). Latência e tempo de parede dependem dessa carga e não são comparáveis entre execuções com rigor. O Mac também reiniciou durante a manhã, interrompendo uma execução do MemEye full_context, que foi refeita do zero.
6. **Subconjuntos.** MemEye: 4 perguntas por tarefa × 8 tarefas (seed 0), N = 32, cada uma com 4 rotações. Mem-Gallery: 4 tarefas sorteadas com seed 0 × 10 perguntas, N = 40. Execuções completas não foram feitas por tempo.
7. **Tempo de escrita.** O tempo de parede inclui legendagem/embeddings; legendas são cacheadas por imagem em `data/cache/captions`.
