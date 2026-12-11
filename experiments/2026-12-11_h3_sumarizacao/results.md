# Resultados — controle H3: sumarização de mesmo custo (2026-12-11)

VLM: Qwen3-VL-4B-Instruct-4bit (MLX), decodificação gulosa. Custo: US$ 0 (tudo local). Tabela gerada por `make_results.py` a partir dos `metrics.json` desta pasta e de `../2026-12-11_baselines_zero`. Orçamento definido em `ORCAMENTO.md`.

| Benchmark | Baseline | Fase | N | Score primário | Strict (MemEye) | s/pergunta | Tokens guardados | Redução vs full | Chamadas offline (legenda + consolidação) | Tokens gerados na consolidação (teto) | s offline (legenda + consolidação) | Pico MLX (GB) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| emembench | full_context | Fase 1 | 161 | 0.320 | — | 9.65 | 7244 | 0.0 % | — | — | — | 4.92 |
| emembench | dense_rag | Fase 1 | 161 | 0.277 | — | 4.44 | 6209 | 14.3 % | — | — | — | 4.10 |
| emembench | caption_only | Fase 1 | 80 | 0.319 | — | 26.97 | 20099 | -177.5 % | — | — | — | 6.50 |
| emembench | summ_rag | H3 | 161 | 0.222 | — | 3.88 | 4415 | 39.1 % | 197 + 16 | 4192 (4192) | 258 + 99 | 3.97 |
| emembench | summ_full | H3 | 161 | 0.199 | — | 6.54 | 4415 | 39.1 % | 197 + 16 | 4192 (4192) | 258 + 99 | 4.45 |
| memeye | full_context | Fase 1 | 32 | 0.484 | 0.344 | 64.10 | 108924 | 0.0 % | — | — | — | 8.48 |
| memeye | dense_rag | Fase 1 | 32 | 0.523 | 0.375 | 8.04 | 108924 | 0.0 % | — | — | — | 4.01 |
| memeye | caption_only | Fase 1 | 32 | 0.398 | 0.188 | 59.13 | 103602 | 4.9 % | — | — | — | 7.91 |
| memeye | summ_rag | H3 | 32 | 0.328 | 0.156 | 3.84 | 67618 | 37.9 % | 438 + 236 | 59995 (65310) | 903 + 1268 | 3.85 |
| memeye | summ_full | H3 | 32 | 0.391 | 0.219 | 22.17 | 67618 | 37.9 % | 438 + 236 | 59995 (65310) | 903 + 1268 | 5.72 |
| memgallery | full_context | Fase 1 | 40 | 0.506 | — | 40.85 | 92050 | 0.0 % | — | — | — | 7.76 |
| memgallery | dense_rag | Fase 1 | 40 | 0.599 | — | 1.81 | 92050 | 0.0 % | — | — | — | 3.85 |
| memgallery | summ_rag | H3 | 40 | 0.443 | — | 1.83 | 48989 | 46.8 % | 189 + 88 | 46698 (55196) | 389 + 1016 | 3.88 |
| memgallery | summ_full | H3 | 40 | 0.449 | — | 10.11 | 48989 | 46.8 % | 189 + 88 | 46698 (55196) | 389 + 1016 | 5.49 |

Mem-Gallery: F1 (fórmula oficial). MemEye: EM de múltipla escolha com viés removido (média de 4 rotações); strict = todas as rotações certas. EMemBench: acc oficial (`eval_score.py`).
Nos `summ_*`, o tempo offline de legenda vem do cache: é o tempo medido quando cada legenda foi gerada, na Fase 1 ou nesta rodada. No EMemBench, as duas dificuldades usam a mesma trajetória e a mesma linha do tempo, então a fase offline é uma só (a segunda dificuldade reaproveita o cache). O custo aparece uma vez.
