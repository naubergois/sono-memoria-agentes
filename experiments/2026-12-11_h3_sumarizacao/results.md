# Resultados — controle H3 v2: teto de 0,6 incluindo os cabeçalhos das notas (2026-12-11)

VLM: Qwen3-VL-4B-Instruct-4bit (MLX), decodificação gulosa. Custo: US$ 0 (tudo local). Tabela gerada por `make_results.py`. Regra v2 em `ORCAMENTO.md`: memória guardada, **incluindo os cabeçalhos**, ≤ ⌊0,6·T_full⌋, com T_full = tokens da memória do contexto completo da Fase 1. Resultados v1 arquivados em `v1/`. O Mem-Gallery não foi reexecutado: o v1 já cumpre a regra v2.

| Benchmark | Baseline | Versão | N | Score primário | Strict (MemEye) | s/pergunta | Tokens guardados | T_full (Fase 1) | Redução vs T_full | ≤ ⌊0,6·T_full⌋? | Chamadas offline (legenda + consolidação) | Tokens gerados na consolidação (teto) | s offline (legenda + consolidação) | Notas cortadas |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| emembench | full_context | Fase 1 | 161 | 0.320 | — | 9.65 | 7244 | 7244 | 0.0 % | — | — | — | — | — |
| emembench | dense_rag | Fase 1 | 161 | 0.277 | — | 4.44 | 6209 | 7244 | 14.3 % | — | — | — | — | — |
| emembench | caption_only | Fase 1 | 80 | 0.319 | — | 26.97 | 20099 | 7244 | -177.5 % | — | — | — | — | — |
| emembench | summ_rag | H3 v1 | 161 | 0.222 | — | 3.88 | 4415 | 7244 | 39.1 % | **não** | 197 + 16 | 4192 (4192) | 258 + 99 | — |
| emembench | summ_rag | H3 v2 | 161 | 0.202 | — | 3.80 | 4341 | 7244 | 40.1 % | sim | 197 + 16 | 4117 (4117) | 258 + 96 | 0 |
| emembench | summ_full | H3 v1 | 161 | 0.199 | — | 6.54 | 4415 | 7244 | 39.1 % | **não** | 197 + 16 | 4192 (4192) | 258 + 99 | — |
| emembench | summ_full | H3 v2 | 161 | 0.217 | — | 6.31 | 4341 | 7244 | 40.1 % | sim | 197 + 16 | 4117 (4117) | 258 + 96 | 0 |
| memeye | full_context | Fase 1 | 32 | 0.484 | 0.344 | 64.10 | 108924 | 108924 | 0.0 % | — | — | — | — | — |
| memeye | dense_rag | Fase 1 | 32 | 0.523 | 0.375 | 8.04 | 108924 | 108924 | 0.0 % | — | — | — | — | — |
| memeye | caption_only | Fase 1 | 32 | 0.398 | 0.188 | 59.13 | 103602 | 108924 | 4.9 % | — | — | — | — | — |
| memeye | summ_rag | H3 v1 | 32 | 0.328 | 0.156 | 3.84 | 67618 | 108924 | 37.9 % | **não** | 438 + 236 | 59995 (65310) | 903 + 1268 | 0 |
| memeye | summ_rag | H3 v2 | 32 | 0.391 | 0.281 | 3.63 | 61687 | 108924 | 43.4 % | sim | 438 + 236 | 54100 (57606) | 903 + 1148 | 15 |
| memeye | summ_full | H3 v1 | 32 | 0.391 | 0.219 | 22.17 | 67618 | 108924 | 37.9 % | **não** | 438 + 236 | 59995 (65310) | 903 + 1268 | 0 |
| memeye | summ_full | H3 v2 | 32 | 0.367 | 0.188 | 20.66 | 61687 | 108924 | 43.4 % | sim | 438 + 236 | 54100 (57606) | 903 + 1148 | 15 |
| memgallery | full_context | Fase 1 | 40 | 0.506 | — | 40.85 | 92050 | 92050 | 0.0 % | — | — | — | — | — |
| memgallery | dense_rag | Fase 1 | 40 | 0.599 | — | 1.81 | 92050 | 92050 | 0.0 % | — | — | — | — | — |
| memgallery | summ_rag | H3 v1 | 40 | 0.443 | — | 1.83 | 48989 | 92050 | 46.8 % | sim | 189 + 88 | 46698 (55196) | 389 + 1016 | 0 |
| memgallery | summ_rag | H3 v2 (= v1) | 40 | 0.443 | — | 1.83 | 48989 | 92050 | 46.8 % | sim | 189 + 88 | 46698 (55196) | 389 + 1016 | 0 |
| memgallery | summ_full | H3 v1 | 40 | 0.449 | — | 10.11 | 48989 | 92050 | 46.8 % | sim | 189 + 88 | 46698 (55196) | 389 + 1016 | 0 |
| memgallery | summ_full | H3 v2 (= v1) | 40 | 0.449 | — | 10.11 | 48989 | 92050 | 46.8 % | sim | 189 + 88 | 46698 (55196) | 389 + 1016 | 0 |

Mem-Gallery: F1 (fórmula oficial). MemEye: EM de múltipla escolha com viés removido (média de 4 rotações); strict = todas as rotações certas. EMemBench: acc oficial (`eval_score.py`).
Tempo offline de legenda: vem do cache (tempo medido quando cada legenda foi gerada). No EMemBench as duas dificuldades usam a mesma trajetória, então a fase offline é uma só.
