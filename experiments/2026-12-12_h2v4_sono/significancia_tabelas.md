# Testes de significância — H2 v4 contra H3 v2 e demais sistemas (2026-12-12)

Tudo calculado a partir das `predictions.jsonl` salvas, com as perguntas pareadas por id (`(id, dificuldade)` no EMemBench, `(tarefa, qa_index)` no MemEye e no Mem-Gallery). Nenhuma execução nova. Script: `significancia.py`. Bootstrap pareado e permutação por troca de sinal com 10000 repetições, semente 20261212. McNemar exato (binomial) só para métricas binárias (EMemBench acc — 1 valor parcial de 0,556 em 161 — e MemEye strict). O EM do MemEye é a média de 4 rotações (0, 0,25, 0,5, 1), então não é binário e não recebe McNemar. Vitórias/derrotas/empates: perguntas em que a métrica da H2 v4 é maior / menor / igual à do outro sistema. Holm: 'p Holm (3 benchmarks)' corrige os 3 testes H2 v4 vs H3 v2 de cada modo e métrica; 'p Holm (todas as comparações)' corrige os mesmos 3 benchmarks dentro de cada comparação. Diferença mínima detectável (DMD) = (1,960 + 0,842)·DP das diferenças pareadas / √n (teste bilateral α = 0,05, poder 80 %).

Fase 1: `full_context` e `dense_rag` (RAG denso); cada um é comparado com a H2 v4 nos dois modos.

## Modo rag

### emembench — acc

| Comparação (H2 v4 − X) | N | H2 v4 | X | Diferença | IC 95 % bootstrap | p permutação | p Holm (3 benchmarks) | p Holm (todas as comparações) | p McNemar | Vitórias / derrotas / empates | DMD |
|---|---|---|---|---|---|---|---|---|---|---|---|
| emembench vs H3 v2 | 161 | 0.264 | 0.202 | +0.062 | [+0.000; +0.124] | 0,077 | 0,077 | 0,077 | 0,076 | 18 / 8 / 135 | 0.088 |
| emembench vs H2 v2 | 161 | 0.264 | 0.248 | +0.016 | [-0.040; +0.075] | 0,678 | — | 0,678 | 0,678 | 13 / 10 / 138 | 0.082 |
| emembench vs H2 v3 | 161 | 0.264 | 0.258 | +0.006 | [-0.041; +0.053] | 0,901 | — | 0,901 | 1,000 | 9 / 8 / 144 | 0.069 |
| emembench vs H2 v1 | 161 | 0.264 | 0.267 | -0.003 | [-0.075; +0.068] | 1,000 | — | 1,000 | 1,000 | 18 / 18 / 125 | 0.104 |
| emembench vs Fase 1 full | 161 | 0.264 | 0.320 | -0.056 | [-0.118; +0.006] | 0,125 | — | 0,125 | 0,122 | 9 / 18 / 134 | 0.090 |
| emembench vs Fase 1 RAG | 161 | 0.264 | 0.277 | -0.012 | [-0.084; +0.056] | 0,795 | — | 0,795 | 0,864 | 16 / 18 / 127 | 0.100 |

### memeye — EM sem viés

| Comparação (H2 v4 − X) | N | H2 v4 | X | Diferença | IC 95 % bootstrap | p permutação | p Holm (3 benchmarks) | p Holm (todas as comparações) | p McNemar | Vitórias / derrotas / empates | DMD |
|---|---|---|---|---|---|---|---|---|---|---|---|
| memeye vs H3 v2 | 32 | 0.391 | 0.391 | +0.000 | [-0.086; +0.086] | 1,000 | 1,000 | 1,000 | — | 8 / 7 / 17 | 0.130 |
| memeye vs H2 v2 | 32 | 0.391 | 0.320 | +0.070 | [-0.023; +0.180] | 0,272 | — | 0,272 | — | 6 / 4 / 22 | 0.152 |
| memeye vs H2 v3 | 32 | 0.391 | 0.375 | +0.016 | [-0.094; +0.125] | 0,894 | — | 0,894 | — | 7 / 7 / 18 | 0.157 |
| memeye vs H2 v1 | 32 | 0.391 | 0.375 | +0.016 | [-0.117; +0.148] | 0,916 | — | 0,916 | — | 11 / 8 / 13 | 0.196 |
| memeye vs Fase 1 full | 32 | 0.391 | 0.484 | -0.094 | [-0.242; +0.062] | 0,290 | — | 0,290 | — | 5 / 11 / 16 | 0.217 |
| memeye vs Fase 1 RAG | 32 | 0.391 | 0.523 | -0.133 | [-0.289; +0.023] | 0,131 | — | 0,131 | — | 5 / 10 / 17 | 0.222 |

### memeye — strict

| Comparação (H2 v4 − X) | N | H2 v4 | X | Diferença | IC 95 % bootstrap | p permutação | p Holm (3 benchmarks) | p Holm (todas as comparações) | p McNemar | Vitórias / derrotas / empates | DMD |
|---|---|---|---|---|---|---|---|---|---|---|---|
| memeye vs H3 v2 | 32 | 0.250 | 0.281 | -0.031 | [-0.125; +0.062] | 1,000 | 1,000 | 1,000 | 1,000 | 1 / 2 / 29 | 0.153 |
| memeye vs H2 v2 | 32 | 0.250 | 0.156 | +0.094 | [+0.000; +0.219] | 0,255 | — | 0,255 | 0,250 | 3 / 0 / 29 | 0.147 |
| memeye vs H2 v3 | 32 | 0.250 | 0.188 | +0.062 | [-0.062; +0.188] | 0,633 | — | 0,633 | 0,625 | 3 / 1 / 28 | 0.175 |
| memeye vs H2 v1 | 32 | 0.250 | 0.188 | +0.062 | [-0.094; +0.219] | 0,693 | — | 0,693 | 0,688 | 4 / 2 / 26 | 0.216 |
| memeye vs Fase 1 full | 32 | 0.250 | 0.344 | -0.094 | [-0.250; +0.062] | 0,461 | — | 0,461 | 0,453 | 2 / 5 / 25 | 0.231 |
| memeye vs Fase 1 RAG | 32 | 0.250 | 0.375 | -0.125 | [-0.281; +0.031] | 0,289 | — | 0,289 | 0,289 | 2 / 6 / 24 | 0.244 |

### memgallery — F1

| Comparação (H2 v4 − X) | N | H2 v4 | X | Diferença | IC 95 % bootstrap | p permutação | p Holm (3 benchmarks) | p Holm (todas as comparações) | p McNemar | Vitórias / derrotas / empates | DMD |
|---|---|---|---|---|---|---|---|---|---|---|---|
| memgallery vs H3 v2 | 40 | 0.390 | 0.443 | -0.053 | [-0.201; +0.097] | 0,504 | 0,504 | 0,504 | — | 13 / 16 / 11 | 0.217 |
| memgallery vs H2 v2 | 40 | 0.390 | 0.410 | -0.020 | [-0.149; +0.107] | 0,774 | — | 0,774 | — | 16 / 8 / 16 | 0.186 |
| memgallery vs H2 v3 | 40 | 0.390 | 0.358 | +0.032 | [-0.118; +0.183] | 0,685 | — | 0,685 | — | 17 / 11 / 12 | 0.218 |
| memgallery vs H2 v1 | 40 | 0.390 | 0.393 | -0.002 | [-0.116; +0.114] | 0,976 | — | 0,976 | — | 16 / 12 / 12 | 0.168 |
| memgallery vs Fase 1 full | 40 | 0.390 | 0.506 | -0.115 | [-0.240; +0.014] | 0,088 | — | 0,088 | — | 9 / 17 / 14 | 0.183 |
| memgallery vs Fase 1 RAG | 40 | 0.390 | 0.599 | -0.209 | [-0.321; -0.108] | <0,001 | — | <0,001 | — | 7 / 17 / 16 | 0.154 |

## Modo full

### emembench — acc

| Comparação (H2 v4 − X) | N | H2 v4 | X | Diferença | IC 95 % bootstrap | p permutação | p Holm (3 benchmarks) | p Holm (todas as comparações) | p McNemar | Vitórias / derrotas / empates | DMD |
|---|---|---|---|---|---|---|---|---|---|---|---|
| emembench vs H3 v2 | 161 | 0.199 | 0.217 | -0.018 | [-0.065; +0.028] | 0,507 | 0,507 | 0,507 | 0,804 | 7 / 9 / 145 | 0.067 |
| emembench vs H2 v2 | 161 | 0.199 | 0.202 | -0.003 | [-0.040; +0.035] | 1,000 | — | 1,000 | 1,000 | 5 / 5 / 151 | 0.053 |
| emembench vs H2 v3 | 161 | 0.199 | 0.159 | +0.041 | [+0.000; +0.084] | 0,097 | — | 0,097 | 0,092 | 10 / 3 / 148 | 0.061 |
| emembench vs H2 v1 | 161 | 0.199 | 0.211 | -0.012 | [-0.071; +0.048] | 0,761 | — | 0,761 | 1,000 | 12 / 13 / 136 | 0.085 |
| emembench vs Fase 1 full | 161 | 0.199 | 0.320 | -0.121 | [-0.182; -0.062] | <0,001 | — | <0,001 | <0,001 | 4 / 23 / 134 | 0.085 |
| emembench vs Fase 1 RAG | 161 | 0.199 | 0.277 | -0.077 | [-0.146; -0.011] | 0,031 | — | 0,031 | 0,058 | 11 / 23 / 127 | 0.097 |

### memeye — EM sem viés

| Comparação (H2 v4 − X) | N | H2 v4 | X | Diferença | IC 95 % bootstrap | p permutação | p Holm (3 benchmarks) | p Holm (todas as comparações) | p McNemar | Vitórias / derrotas / empates | DMD |
|---|---|---|---|---|---|---|---|---|---|---|---|
| memeye vs H3 v2 | 32 | 0.430 | 0.367 | +0.062 | [-0.039; +0.180] | 0,343 | 0,343 | 0,343 | — | 8 / 7 / 17 | 0.157 |
| memeye vs H2 v2 | 32 | 0.430 | 0.430 | +0.000 | [-0.047; +0.039] | 1,000 | — | 1,000 | — | 3 / 2 / 27 | 0.063 |
| memeye vs H2 v3 | 32 | 0.430 | 0.398 | +0.031 | [-0.047; +0.110] | 0,576 | — | 0,576 | — | 5 / 4 / 23 | 0.112 |
| memeye vs H2 v1 | 32 | 0.430 | 0.414 | +0.016 | [-0.070; +0.102] | 0,853 | — | 0,853 | — | 7 / 5 / 20 | 0.122 |
| memeye vs Fase 1 full | 32 | 0.430 | 0.484 | -0.055 | [-0.195; +0.078] | 0,525 | — | 0,525 | — | 9 / 10 / 13 | 0.198 |
| memeye vs Fase 1 RAG | 32 | 0.430 | 0.523 | -0.094 | [-0.258; +0.070] | 0,335 | — | 0,335 | — | 6 / 11 / 15 | 0.241 |

### memeye — strict

| Comparação (H2 v4 − X) | N | H2 v4 | X | Diferença | IC 95 % bootstrap | p permutação | p Holm (3 benchmarks) | p Holm (todas as comparações) | p McNemar | Vitórias / derrotas / empates | DMD |
|---|---|---|---|---|---|---|---|---|---|---|---|
| memeye vs H3 v2 | 32 | 0.250 | 0.188 | +0.062 | [-0.062; +0.188] | 0,620 | 0,620 | 0,620 | 0,625 | 3 / 1 / 28 | 0.175 |
| memeye vs H2 v2 | 32 | 0.250 | 0.281 | -0.031 | [-0.094; +0.000] | 1,000 | — | 1,000 | 1,000 | 0 / 1 / 31 | 0.088 |
| memeye vs H2 v3 | 32 | 0.250 | 0.250 | +0.000 | [-0.125; +0.125] | 1,000 | — | 1,000 | 1,000 | 2 / 2 / 28 | 0.178 |
| memeye vs H2 v1 | 32 | 0.250 | 0.219 | +0.031 | [-0.094; +0.156] | 1,000 | — | 1,000 | 1,000 | 3 / 2 / 27 | 0.198 |
| memeye vs Fase 1 full | 32 | 0.250 | 0.344 | -0.094 | [-0.250; +0.062] | 0,462 | — | 0,462 | 0,453 | 2 / 5 / 25 | 0.231 |
| memeye vs Fase 1 RAG | 32 | 0.250 | 0.375 | -0.125 | [-0.281; +0.031] | 0,282 | — | 0,282 | 0,289 | 2 / 6 / 24 | 0.244 |

### memgallery — F1

| Comparação (H2 v4 − X) | N | H2 v4 | X | Diferença | IC 95 % bootstrap | p permutação | p Holm (3 benchmarks) | p Holm (todas as comparações) | p McNemar | Vitórias / derrotas / empates | DMD |
|---|---|---|---|---|---|---|---|---|---|---|---|
| memgallery vs H3 v2 | 40 | 0.357 | 0.449 | -0.093 | [-0.204; +0.010] | 0,104 | 0,104 | 0,104 | — | 11 / 17 / 12 | 0.157 |
| memgallery vs H2 v2 | 40 | 0.357 | 0.368 | -0.011 | [-0.127; +0.097] | 0,849 | — | 0,849 | — | 16 / 12 / 12 | 0.163 |
| memgallery vs H2 v3 | 40 | 0.357 | 0.395 | -0.039 | [-0.133; +0.049] | 0,420 | — | 0,420 | — | 10 / 14 / 16 | 0.131 |
| memgallery vs H2 v1 | 40 | 0.357 | 0.337 | +0.020 | [-0.070; +0.101] | 0,667 | — | 0,667 | — | 17 / 7 / 16 | 0.127 |
| memgallery vs Fase 1 full | 40 | 0.357 | 0.506 | -0.149 | [-0.260; -0.047] | 0,008 | — | 0,008 | — | 5 / 21 / 14 | 0.154 |
| memgallery vs Fase 1 RAG | 40 | 0.357 | 0.599 | -0.243 | [-0.366; -0.128] | <0,001 | — | <0,001 | — | 8 / 24 / 8 | 0.172 |

## Análise agregada dos três benchmarks, por modo

Permutação estratificada: diferenças por pergunta padronizadas pelo DP das diferenças de cada benchmark e depois reunidas; troca de sinal por pergunta. Meta-análise de efeitos aleatórios (DerSimonian–Laird) sobre as diferenças médias brutas de cada benchmark (escalas diferentes: acc, EM, F1 — interpretar com cautela).

| Modo | Comparação | Média padronizada | IC 95 % | p permutação estratificada | p Holm (2 modos, só vs H3) | Meta-análise RE: diferença | IC 95 % | p | τ² |
|---|---|---|---|---|---|---|---|---|---|
| rag | H2 v4 − H3 v2 | +0.089 | [-0.035; +0.216] | 0,179 | 0,358 | +0.027 | [-0.032; +0.086] | 0,376 | 0.0007 |
| rag | H2 v4 − H2 v2 | +0.053 | [-0.075; +0.182] | 0,426 | — | +0.022 | [-0.025; +0.069] | 0,361 | 0.0000 |
| rag | H2 v4 − H2 v3 | +0.032 | [-0.096; +0.160] | 0,631 | — | +0.010 | [-0.033; +0.052] | 0,657 | 0.0000 |
| rag | H2 v4 − H2 v1 | +0.000 | [-0.128; +0.126] | 0,996 | — | +0.000 | [-0.056; +0.057] | 0,986 | 0.0000 |
| rag | H2 v4 − Fase 1 full | -0.172 | [-0.300; -0.045] | 0,011 | — | -0.071 | [-0.123; -0.018] | 0,009 | 0.0000 |
| rag | H2 v4 − Fase 1 RAG | -0.163 | [-0.293; -0.030] | 0,018 | — | -0.112 | [-0.247; +0.023] | 0,104 | 0.0110 |
| full | H2 v4 − H3 v2 | -0.059 | [-0.190; +0.068] | 0,376 | 0,376 | -0.017 | [-0.085; +0.052] | 0,634 | 0.0018 |
| full | H2 v4 − H2 v2 | -0.013 | [-0.143; +0.115] | 0,845 | — | -0.002 | [-0.030; +0.025] | 0,877 | 0.0000 |
| full | H2 v4 − H2 v3 | +0.099 | [-0.025; +0.235] | 0,137 | — | +0.025 | [-0.015; +0.065] | 0,224 | 0.0002 |
| full | H2 v4 − H2 v1 | -0.000 | [-0.131; +0.126] | 0,996 | — | +0.002 | [-0.040; +0.045] | 0,909 | 0.0000 |
| full | H2 v4 − Fase 1 full | -0.308 | [-0.437; -0.183] | <0,001 | — | -0.118 | [-0.167; -0.069] | <0,001 | 0.0000 |
| full | H2 v4 − Fase 1 RAG | -0.255 | [-0.386; -0.127] | <0,001 | — | -0.135 | [-0.244; -0.025] | 0,016 | 0.0059 |
