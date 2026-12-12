# Resultados — H2 (ciclo de sono) vs H3 v2 vs Fase 1 (2026-12-11)

VLM: Qwen3-VL-4B-Instruct-4bit (MLX), decodificação gulosa. Custo: US$ 0 (tudo local). Gerado por `make_results.py`. Orçamento: `../2026-12-11_h3_sumarizacao/ORCAMENTO.md` (v2). T_full = tokens da memória de contexto completo da Fase 1.

| Benchmark | Execução | Fase | N | Score primário | Strict (MemEye) | s/pergunta | Tokens guardados | Redução vs T_full | ≤ ⌊0,6·T_full⌋? | Chamadas offline (legenda + consolidação) | Protótipos + replay | Tokens gerados (teto) | s offline (legenda + consolidação) | Notas cortadas | Linhas podadas |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| emembench | full_context | Fase 1 | 161 | 0.320 | — | 9.65 | 7244 | 0.0 % | — | — | — | — | — | — | — |
| emembench | dense_rag | Fase 1 | 161 | 0.277 | — | 4.44 | 6209 | 14.3 % | — | — | — | — | — | — | — |
| emembench | caption_only | Fase 1 | 80 | 0.319 | — | 26.97 | 20099 | -177.5 % | — | — | — | — | — | — | — |
| emembench | summ_rag | H3 v2 | 161 | 0.202 | — | 3.80 | 4341 | 40.1 % | sim | 197 + 16 | — | 4117 (4117) | 258 + 96 | 0 | — |
| emembench | sleep_rag | H2 | 161 | 0.267 | — | 6.97 | 4213 | 41.8 % | sim | 197 + 16 | 16 + 0 | 3907 (3997) | 258 + 130 | 0 | 1 |
| emembench | sleep_rag_uniform | H2 | 161 | 0.258 | — | 3.61 | 3942 | 45.6 % | sim | 197 + 16 | 16 + 0 | 3634 (3997) | 258 + 84 | 0 | 1 |
| emembench | summ_full | H3 v2 | 161 | 0.217 | — | 6.31 | 4341 | 40.1 % | sim | 197 + 16 | — | 4117 (4117) | 258 + 96 | 0 | — |
| emembench | sleep_full | H2 | 161 | 0.211 | — | 6.24 | 4213 | 41.8 % | sim | 197 + 16 | 16 + 0 | 3907 (3997) | 258 + 130 | 0 | 1 |
| memeye | full_context | Fase 1 | 32 | 0.484 | 0.344 | 64.10 | 108924 | 0.0 % | — | — | — | — | — | — | — |
| memeye | dense_rag | Fase 1 | 32 | 0.523 | 0.375 | 8.04 | 108924 | 0.0 % | — | — | — | — | — | — | — |
| memeye | caption_only | Fase 1 | 32 | 0.398 | 0.188 | 59.13 | 103602 | 4.9 % | — | — | — | — | — | — | — |
| memeye | summ_rag | H3 v2 | 32 | 0.391 | 0.281 | 3.63 | 61687 | 43.4 % | sim | 438 + 236 | 0 + 0 | 54100 (57606) | 903 + 1148 | 15 | 0 |
| memeye | sleep_rag | H2 | 32 | 0.375 | 0.188 | 3.62 | 60475 | 44.5 % | sim | 438 + 205 | 157 + 48 | 51761 (55302) | 903 + 1230 | 0 | 41 |
| memeye | summ_full | H3 v2 | 32 | 0.367 | 0.188 | 20.66 | 61687 | 43.4 % | sim | 438 + 236 | 0 + 0 | 54100 (57606) | 903 + 1148 | 15 | 0 |
| memeye | sleep_full | H2 | 32 | 0.414 | 0.219 | 19.44 | 60475 | 44.5 % | sim | 438 + 205 | 157 + 48 | 51761 (55302) | 903 + 1230 | 0 | 41 |
| memgallery | full_context | Fase 1 | 40 | 0.506 | — | 40.85 | 92050 | 0.0 % | — | — | — | — | — | — | — |
| memgallery | dense_rag | Fase 1 | 40 | 0.599 | — | 1.81 | 92050 | 0.0 % | — | — | — | — | — | — | — |
| memgallery | summ_rag | H3 v2 (= v1) | 40 | 0.443 | — | 1.83 | 48989 | 46.8 % | sim | 189 + 88 | 0 + 0 | 46698 (55196) | 389 + 1016 | 0 | 0 |
| memgallery | sleep_rag | H2 | 40 | 0.393 | — | 1.68 | 49468 | 46.3 % | sim | 189 + 88 | 66 + 22 | 45802 (51442) | 389 + 1002 | 0 | 3 |
| memgallery | summ_full | H3 v2 (= v1) | 40 | 0.449 | — | 10.11 | 48989 | 46.8 % | sim | 189 + 88 | 0 + 0 | 46698 (55196) | 389 + 1016 | 0 | 0 |
| memgallery | sleep_full | H2 | 40 | 0.337 | — | 10.25 | 49468 | 46.3 % | sim | 189 + 88 | 66 + 22 | 45802 (51442) | 389 + 1002 | 0 | 3 |

Mem-Gallery: F1 (fórmula oficial). MemEye: EM de múltipla escolha com viés removido (4 rotações); strict = todas certas. EMemBench: acc oficial.
Na H2 os tempos de consolidação são reais desta rodada; os de legenda vêm do cache (tempo medido na geração original). `sleep_rag_uniform` = ablação sem priorização (pesos uniformes, replay uniforme semeado).
