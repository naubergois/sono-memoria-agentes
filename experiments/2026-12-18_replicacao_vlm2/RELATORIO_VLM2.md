# Relatório — replicação pré-registrada com o segundo VLM (Gemma 3 4B)

Análise pré-registrada em `PREREGISTRO_VLM2.md` (commit da98d03), executada em 19/12/2026 com `analise_vlm2.py`, que grava `analise_vlm2.json`. Modelo: `mlx-community/gemma-3-4b-it-4bit`. Os resultados do Qwen3-VL-4B não entram em nenhum teste; aparecem só como comparação descritiva.

## Veredito geral

- **Tese: não replicada.** G1 FULL − H3 v2 em rag no EMemBench = +0,0181, IC 95 % [−0,0068; +0,0436], contido em ±0,05, portanto equivalente (Holm p = 0,3408). Pelo §7, equivalência nesse contraste torna a tese não replicada. A replicação forte também não ocorre.
- **Busca híbrida: não replicada.** G3 M1_h3 − H3 v2 em rag no EMemBench = +0,0130, IC 95 % [−0,0088; +0,0348], equivalente (Holm p = 0,4808).
- **Abstenção: inconclusiva.** G5 FULL − C1 nas "not answerable" em rag = +0,0342, IC 95 % [0,0000; +0,0685], Holm p = 0,2550, inconclusivo (não é equivalente, porque o limite superior passa de 0,05, nem significativamente maior). FULL é não inferior a C1 nas factuais em rag (limite inferior do IC 90 % = −0,0429 > −0,05).

## Execução e integridade

- Log termina com `VLM2_ALL_DONE 2026-12-19 05:06:40`. Inícios: 33; términos: 33. Inventário: 32/32 execuções com `metrics.json` e predições; modelo em todas: `/Users/naubergois/Projetos/sono-memoria-agentes-vlm2/models/gemma-3-4b-it-4bit`.
- Cache de referência: 68 unidades NT, `n_ref_cache_miss` total = 0.
- Pareamento: em todos os contrastes as chaves e os gabaritos coincidem entre sistemas (EMemBench rag e full: 650; MemEye: 371; Mem-Gallery: 298).
- Legendadas: no Mem-Gallery, a H3 v2 (`summ_rag`) gerou as 189 legendas (0 em cache) e os sistemas NT as reutilizaram (189/189). No EMemBench, cada `summ_rag` gerou as legendas da primeira dificuldade e reutilizou as demais. No MemEye todas as 438 legendas já estavam em cache na execução concluída. Isso é coerente com o cache isolado do Gemma; não é falha.

## Níveis por sistema (métrica principal)

| Benchmark | Modo | Sistema | n | Média | n NA | Acurácia NA | n factuais | Acurácia factual |
|---|---|---|---:|---:|---:|---:|---:|---:|
| emembench | rag | H3 v2 | 650 | 0,0977 | 146 | 0,0479 | 504 | 0,1121 |
| emembench | rag | M1_h3 | 650 | 0,1107 | 146 | 0,0616 | 504 | 0,1250 |
| emembench | rag | C1 | 650 | 0,1228 | 146 | 0,0205 | 504 | 0,1525 |
| emembench | rag | FULL | 650 | 0,1158 | 146 | 0,0548 | 504 | 0,1335 |
| emembench | full | H3 v2 | 650 | 0,1160 | 146 | 0,3973 | 504 | 0,0345 |
| emembench | full | FULL | 650 | 0,1633 | 146 | 0,6438 | 504 | 0,0240 |
| memeye | rag | H3 v2 | 371 | 0,3652 | — | — | — | — |
| memeye | rag | M1_h3 | 371 | 0,3578 | — | — | — | — |
| memeye | rag | C1 | 371 | 0,3706 | — | — | — | — |
| memeye | rag | FULL | 371 | 0,3612 | — | — | — | — |
| memgallery | rag | H3 v2 | 298 | 0,3779 | — | — | — | — |
| memgallery | rag | M1_h3 | 298 | 0,4175 | — | — | — | — |
| memgallery | rag | C1 | 298 | 0,3856 | — | — | — | — |
| memgallery | rag | FULL | 298 | 0,4680 | — | — | — | — |

## G1 — tese (FULL − H3 v2, rag)

| A − B | Benchmark | Modo | Grupo | n | Média A | Média B | Diferença | IC 95 % | IC 95 % dois níveis | p permutação | p Holm | Classe | IC 90 % | Vitórias/derrotas/empates |
|---|---|---|---|---:|---:|---:|---:|---|---|---:|---:|---|---|---|
| FULL − H3 v2 | emembench | rag | todas | 650 | 0,1158 | 0,0977 | +0,0181 | [-0,0068; +0,0436] | [-0,0145; +0,0511] (k=4) | 0,1704 | 0,3408 | equivalente | [-0,0032; +0,0391] | 51/40/559 |
| FULL − H3 v2 | memeye | rag | todas | 371 | 0,3612 | 0,3652 | -0,0040 | [-0,0317; +0,0243] | [-0,0409; +0,0309] (k=8) | 0,8149 | 0,8149 | equivalente | [-0,0283; +0,0195] | 101/94/176 |
| FULL − H3 v2 | memgallery | rag | todas | 298 | 0,4680 | 0,3779 | +0,0901 | [+0,0418; +0,1393] | [+0,0136; +0,1831] (k=4) | 0,0003 | 0,0009 | melhor | [+0,0494; +0,1305] | 117/75/106 |

## G2 — segurança (FULL − H3 v2, EMemBench full)

| A − B | Benchmark | Modo | Grupo | n | Média A | Média B | Diferença | IC 95 % | IC 95 % dois níveis | p permutação | p Holm | Classe | IC 90 % | Vitórias/derrotas/empates |
|---|---|---|---|---:|---:|---:|---:|---|---|---:|---:|---|---|---|
| FULL − H3 v2 | emembench | full | todas | 650 | 0,1633 | 0,1160 | +0,0473 | [+0,0206; +0,0741] | [-0,0336; +0,1283] (k=4) | 0,0006 | 0,0006 | melhor | [+0,0248; +0,0695] | 58/26/566 |

## G3 — busca híbrida (M1_h3 − H3 v2, rag)

| A − B | Benchmark | Modo | Grupo | n | Média A | Média B | Diferença | IC 95 % | IC 95 % dois níveis | p permutação | p Holm | Classe | IC 90 % | Vitórias/derrotas/empates |
|---|---|---|---|---:|---:|---:|---:|---|---|---:|---:|---|---|---|
| M1_h3 − H3 v2 | emembench | rag | todas | 650 | 0,1107 | 0,0977 | +0,0130 | [-0,0088; +0,0348] | [-0,0107; +0,0367] (k=4) | 0,2404 | 0,4808 | equivalente | [-0,0057; +0,0314] | 40/31/579 |
| M1_h3 − H3 v2 | memeye | rag | todas | 371 | 0,3578 | 0,3652 | -0,0074 | [-0,0330; +0,0175] | [-0,0378; +0,0281] (k=8) | 0,5874 | 0,5874 | equivalente | [-0,0283; +0,0142] | 83/82/206 |
| M1_h3 − H3 v2 | memgallery | rag | todas | 298 | 0,4175 | 0,3779 | +0,0396 | [-0,0055; +0,0869] | [-0,0827; +0,1634] (k=4) | 0,0923 | 0,2769 | inconclusivo | [+0,0016; +0,0773] | 93/77/128 |

## G4 — atribuição (FULL − C1, rag)

| A − B | Benchmark | Modo | Grupo | n | Média A | Média B | Diferença | IC 95 % | IC 95 % dois níveis | p permutação | p Holm | Classe | IC 90 % | Vitórias/derrotas/empates |
|---|---|---|---|---:|---:|---:|---:|---|---|---:|---:|---|---|---|
| FULL − C1 | emembench | rag | todas | 650 | 0,1158 | 0,1228 | -0,0070 | [-0,0310; +0,0174] | [-0,0464; +0,0315] (k=4) | 0,5770 | 1,0000 | equivalente | [-0,0274; +0,0130] | 37/42/571 |
| FULL − C1 | memeye | rag | todas | 371 | 0,3612 | 0,3706 | -0,0094 | [-0,0357; +0,0175] | [-0,0517; +0,0359] (k=8) | 0,5077 | 1,0000 | equivalente | [-0,0323; +0,0128] | 88/98/185 |
| FULL − C1 | memgallery | rag | todas | 298 | 0,4680 | 0,3856 | +0,0824 | [+0,0334; +0,1311] | [+0,0120; +0,1771] (k=4) | 0,0011 | 0,0033 | melhor | [+0,0416; +0,1239] | 113/69/116 |

## G5 — abstenção ("not answerable")

| A − B | Benchmark | Modo | Grupo | n | Média A | Média B | Diferença | IC 95 % | IC 95 % dois níveis | p permutação | p Holm | Classe | IC 90 % | Vitórias/derrotas/empates |
|---|---|---|---|---:|---:|---:|---:|---|---|---:|---:|---|---|---|
| FULL − C1 | emembench | rag | not answerable | 146 | 0,0548 | 0,0205 | +0,0342 | [+0,0000; +0,0685] | [-0,0071; +0,0867] (k=4) | 0,1275 | 0,2550 | inconclusivo | [+0,0068; +0,0616] | 6/1/139 |
| FULL − H3 v2 | emembench | rag | not answerable | 146 | 0,0548 | 0,0479 | +0,0068 | [-0,0342; +0,0479] | [-0,0833; +0,0816] (k=4) | 1,0000 | 1,0000 | equivalente | [-0,0274; +0,0411] | 6/5/135 |
| FULL − H3 v2 | emembench | full | not answerable | 146 | 0,6438 | 0,3973 | +0,2466 | [+0,1438; +0,3425] | [-0,1528; +0,6267] (k=4) | 0,0001 | 0,0003 | melhor | [+0,1644; +0,3288] | 50/14/82 |

## Perguntas factuais do EMemBench (não inferioridade: limite inferior do IC 90 % > −0,05)

| A − B | Benchmark | Modo | Grupo | n | Média A | Média B | Diferença | IC 95 % | IC 95 % dois níveis | p permutação | p Holm | Classe | IC 90 % | Vitórias/derrotas/empates |
|---|---|---|---|---:|---:|---:|---:|---|---|---:|---:|---|---|---|
| FULL − C1 | emembench | rag | factual | 504 | 0,1335 | 0,1525 | -0,0190 | [-0,0481; +0,0101] | [-0,0631; +0,0229] (k=4) | 0,2136 | — | equivalente | [-0,0429; +0,0060] | 31/41/432 |
| FULL − H3 v2 | emembench | rag | factual | 504 | 0,1335 | 0,1121 | +0,0213 | [-0,0085; +0,0510] | [-0,0110; +0,0547] (k=4) | 0,1669 | — | inconclusivo | [-0,0037; +0,0467] | 45/35/424 |
| FULL − H3 v2 | emembench | full | factual | 504 | 0,0240 | 0,0345 | -0,0105 | [-0,0259; +0,0043] | [-0,0368; +0,0147] (k=4) | 0,1789 | — | equivalente | [-0,0230; +0,0016] | 8/12/484 |

- FULL − C1 (rag, factual): limite inferior do IC 90 % = -0,0429; não inferior = sim.
- FULL − H3 v2 (rag, factual): limite inferior do IC 90 % = -0,0037; não inferior = sim.
- FULL − H3 v2 (full, factual): limite inferior do IC 90 % = -0,0230; não inferior = sim.

## Contrastes descritivos (sem Holm)

| A − B | Benchmark | Modo | Grupo | n | Média A | Média B | Diferença | IC 95 % | IC 95 % dois níveis | p permutação | p Holm | Classe | IC 90 % | Vitórias/derrotas/empates |
|---|---|---|---|---:|---:|---:|---:|---|---|---:|---:|---|---|---|
| C1 − H3 v2 | emembench | rag | todas | 650 | 0,1228 | 0,0977 | +0,0251 | [-0,0004; +0,0515] | [-0,0068; +0,0596] (k=4) | 0,0579 | — | inconclusivo | [+0,0035; +0,0469] | 55/40/555 |
| C1 − H3 v2 | memeye | rag | todas | 371 | 0,3706 | 0,3652 | +0,0054 | [-0,0195; +0,0303] | [-0,0332; +0,0386] (k=8) | 0,7061 | — | equivalente | [-0,0155; +0,0263] | 93/84/194 |
| C1 − H3 v2 | memgallery | rag | todas | 298 | 0,3856 | 0,3779 | +0,0078 | [-0,0307; +0,0466] | [-0,0382; +0,0546] (k=4) | 0,6923 | — | equivalente | [-0,0244; +0,0391] | 84/85/129 |
| M1_h3 − C1 | emembench | rag | todas | 650 | 0,1107 | 0,1228 | -0,0121 | [-0,0401; +0,0156] | [-0,0512; +0,0239] (k=4) | 0,3957 | — | equivalente | [-0,0357; +0,0115] | 49/57/544 |
| M1_h3 − C1 | memeye | rag | todas | 371 | 0,3578 | 0,3706 | -0,0128 | [-0,0398; +0,0148] | [-0,0514; +0,0353] (k=8) | 0,3756 | — | equivalente | [-0,0357; +0,0101] | 80/103/188 |
| M1_h3 − C1 | memgallery | rag | todas | 298 | 0,4175 | 0,3856 | +0,0319 | [-0,0145; +0,0779] | [-0,0717; +0,1495] (k=4) | 0,1780 | — | inconclusivo | [-0,0067; +0,0716] | 103/91/104 |
| M1_h3 − FULL | emembench | rag | todas | 650 | 0,1107 | 0,1158 | -0,0051 | [-0,0311; +0,0207] | [-0,0347; +0,0271] (k=4) | 0,7039 | — | equivalente | [-0,0269; +0,0166] | 44/47/559 |
| M1_h3 − FULL | memeye | rag | todas | 371 | 0,3578 | 0,3612 | -0,0034 | [-0,0330; +0,0256] | [-0,0418; +0,0442] (k=8) | 0,8578 | — | equivalente | [-0,0276; +0,0209] | 99/98/174 |
| M1_h3 − FULL | memgallery | rag | todas | 298 | 0,4175 | 0,4680 | -0,0505 | [-0,0900; -0,0119] | [-0,1207; +0,0185] (k=4) | 0,0139 | — | pior | [-0,0844; -0,0170] | 68/97/133 |

## Orçamento e contexto (item 4 do critério)

| Diretório | Sistema | Modo | Unidades | budget_ok em todas | Redução mín. | Redução máx. | Redução agregada | Perguntas rag conferidas | Contexto > B_q | FULL full: perguntas com contexto > H3 full |
|---|---|---|---:|---|---:|---:|---:|---:|---:|---:|
| memeye/summ_rag | H3 v2 | rag | 8 | — | 0,4037 | 0,5247 | 0,4828 | 0 | 0 | — |
| memeye/nt_rag_M1_h3 | M1_h3 | rag | 8 | sim | 0,4037 | 0,5247 | 0,4828 | 371 | 0 | — |
| memeye/nt_rag_C1 | C1 | rag | 8 | sim | 0,5572 | 0,6162 | 0,5829 | 371 | 0 | — |
| memeye/nt_rag_FULL | FULL | rag | 8 | sim | 0,4055 | 0,4637 | 0,4315 | 371 | 0 | — |
| memgallery/summ_rag | H3 v2 | rag | 4 | — | 0,5452 | 0,5926 | 0,5720 | 0 | 0 | — |
| memgallery/nt_rag_M1_h3 | M1_h3 | rag | 4 | sim | 0,5452 | 0,5926 | 0,5720 | 298 | 0 | — |
| memgallery/nt_rag_C1 | C1 | rag | 4 | sim | 0,6208 | 0,6503 | 0,6337 | 298 | 0 | — |
| memgallery/nt_rag_FULL | FULL | rag | 4 | sim | 0,4664 | 0,4960 | 0,4796 | 298 | 0 | — |
| emembench_s1/summ_rag | H3 v2 | rag | 2 | — | 0,4069 | 0,4069 | 0,4069 | 0 | 0 | — |
| emembench_s1/summ_full | H3 v2 | full | 2 | — | 0,4069 | 0,4069 | 0,4069 | 0 | 0 | — |
| emembench_s1/nt_rag_M1_h3 | M1_h3 | rag | 2 | sim | 0,4069 | 0,4069 | 0,4069 | 161 | 0 | — |
| emembench_s1/nt_rag_C1 | C1 | rag | 2 | sim | 0,5590 | 0,5590 | 0,5590 | 161 | 0 | — |
| emembench_s1/nt_rag_FULL | FULL | rag | 2 | sim | 0,4108 | 0,4108 | 0,4108 | 161 | 0 | — |
| emembench_s1/nt_full_FULL | FULL | full | 2 | sim | 0,4108 | 0,4108 | 0,4108 | 0 | 0 | 0 |
| emembench_s2/summ_rag | H3 v2 | rag | 2 | — | 0,4082 | 0,4082 | 0,4082 | 0 | 0 | — |
| emembench_s2/summ_full | H3 v2 | full | 2 | — | 0,4082 | 0,4082 | 0,4082 | 0 | 0 | — |
| emembench_s2/nt_rag_M1_h3 | M1_h3 | rag | 2 | sim | 0,4082 | 0,4082 | 0,4082 | 162 | 0 | — |
| emembench_s2/nt_rag_C1 | C1 | rag | 2 | sim | 0,5571 | 0,5571 | 0,5571 | 162 | 0 | — |
| emembench_s2/nt_rag_FULL | FULL | rag | 2 | sim | 0,4134 | 0,4134 | 0,4134 | 162 | 0 | — |
| emembench_s2/nt_full_FULL | FULL | full | 2 | sim | 0,4134 | 0,4134 | 0,4134 | 0 | 0 | 0 |
| emembench_s3/summ_rag | H3 v2 | rag | 2 | — | 0,4031 | 0,4031 | 0,4031 | 0 | 0 | — |
| emembench_s3/summ_full | H3 v2 | full | 2 | — | 0,4031 | 0,4031 | 0,4031 | 0 | 0 | — |
| emembench_s3/nt_rag_M1_h3 | M1_h3 | rag | 2 | sim | 0,4031 | 0,4031 | 0,4031 | 165 | 0 | — |
| emembench_s3/nt_rag_C1 | C1 | rag | 2 | sim | 0,5571 | 0,5571 | 0,5571 | 165 | 0 | — |
| emembench_s3/nt_rag_FULL | FULL | rag | 2 | sim | 0,4094 | 0,4094 | 0,4094 | 165 | 0 | — |
| emembench_s3/nt_full_FULL | FULL | full | 2 | sim | 0,4094 | 0,4094 | 0,4094 | 0 | 0 | 0 |
| emembench_s4/summ_rag | H3 v2 | rag | 2 | — | 0,4033 | 0,4033 | 0,4033 | 0 | 0 | — |
| emembench_s4/summ_full | H3 v2 | full | 2 | — | 0,4033 | 0,4033 | 0,4033 | 0 | 0 | — |
| emembench_s4/nt_rag_M1_h3 | M1_h3 | rag | 2 | sim | 0,4033 | 0,4033 | 0,4033 | 162 | 0 | — |
| emembench_s4/nt_rag_C1 | C1 | rag | 2 | sim | 0,5574 | 0,5574 | 0,5574 | 162 | 0 | — |
| emembench_s4/nt_rag_FULL | FULL | rag | 2 | sim | 0,4188 | 0,4188 | 0,4188 | 162 | 0 | — |
| emembench_s4/nt_full_FULL | FULL | full | 2 | sim | 0,4188 | 0,4188 | 0,4188 | 0 | 0 | 0 |

A H3 v2 é a referência e não está sujeita ao critério de `budget_ok` do item 4, que vale para FULL e C1. FULL e C1 têm `budget_ok` verdadeiro e redução ≥ 40 % em todas as unidades; nenhuma pergunta rag de FULL, C1 ou M1_h3 tem contexto > B_q; nenhuma pergunta de FULL full tem contexto maior que o da H3 v2 full do Gemma.

## Aplicação do critério do §7

**Tese — não replicada.** Replicação forte: não (G1 melhor em 1 de 3 benchmarks).
- (1) G1 EMemBench rag > 0 com Holm < 0,05: não.
- (2) Nenhum benchmark de G1 significativamente pior: sim.
- (3) Execução full feita: sim; G2 não significativamente pior: sim (G2 é melhor: +0,0473).
- (4) Orçamento, redução e contexto: sim (budget_ok sim; redução ≥ 40 % sim; contexto rag ≤ B_q sim; FULL full ≤ H3 full sim).
- G1 EMemBench rag equivalente: sim; significativamente pior: não. A equivalência aciona a regra de **não replicada**.

**Busca híbrida — não replicada.** G3 EMemBench > 0 com Holm < 0,05: não; equivalente: sim; significativamente pior: não.

**Abstenção — inconclusiva.** G5 FULL − C1 NA rag > 0 com Holm < 0,05: não; equivalente: não; significativamente pior: não; factuais FULL vs C1 rag não inferiores: sim.

## Comparação descritiva com o Qwen3-VL-4B (fora dos testes)

| Família | Contraste | Benchmark | Modo / grupo | Gemma 3 | Qwen seeds 1–4 | Qwen seeds 5–8 |
|---|---|---|---|---|---|---|
| G1 | FULL − H3 v2 | emembench | rag / todas | +0,0181 [-0,0068; +0,0436], equivalente | +0,0394 [+0,0126; +0,0678], melhor | +0,0338 [+0,0076; +0,0603], melhor |
| G1 | FULL − H3 v2 | memeye | rag / todas | -0,0040 [-0,0317; +0,0243], equivalente | +0,0047 [-0,0317; +0,0425], equivalente | — |
| G1 | FULL − H3 v2 | memgallery | rag / todas | +0,0901 [+0,0418; +0,1393], melhor | +0,0545 [+0,0115; +0,0979], melhor | — |
| G2 | FULL − H3 v2 | emembench | full / todas | +0,0473 [+0,0206; +0,0741], melhor | +0,0016 [-0,0200; +0,0232], equivalente | +0,0078 [-0,0168; +0,0323], equivalente |
| G3 | M1_h3 − H3 v2 | emembench | rag / todas | +0,0130 [-0,0088; +0,0348], equivalente | +0,0325 [+0,0041; +0,0610], inconclusivo | +0,0226 [+0,0005; +0,0449], equivalente |
| G3 | M1_h3 − H3 v2 | memeye | rag / todas | -0,0074 [-0,0330; +0,0175], equivalente | +0,0290 [-0,0007; +0,0586], inconclusivo | — |
| G3 | M1_h3 − H3 v2 | memgallery | rag / todas | +0,0396 [-0,0055; +0,0869], inconclusivo | +0,0472 [+0,0052; +0,0909], inconclusivo | — |
| G4 | FULL − C1 | emembench | rag / todas | -0,0070 [-0,0310; +0,0174], equivalente | — | +0,0337 [+0,0079; +0,0601], melhor |
| G4 | FULL − C1 | memeye | rag / todas | -0,0094 [-0,0357; +0,0175], equivalente | — | — |
| G4 | FULL − C1 | memgallery | rag / todas | +0,0824 [+0,0334; +0,1311], melhor | — | — |
| G5 | FULL − C1 | emembench | rag / not answerable | +0,0342 [+0,0000; +0,0685], inconclusivo | — | +0,0942 [+0,0145; +0,1739], inconclusivo |
| G5 | FULL − H3 v2 | emembench | rag / not answerable | +0,0068 [-0,0342; +0,0479], equivalente | — | +0,1087 [+0,0290; +0,1884], melhor |
| G5 | FULL − H3 v2 | emembench | full / not answerable | +0,2466 [+0,1438; +0,3425], melhor | — | +0,0797 [+0,0000; +0,1594], inconclusivo |
| factuais | FULL − C1 | emembench | rag / factual | -0,0190 [-0,0481; +0,0101], equivalente | — | +0,0172 [-0,0072; +0,0423], equivalente |
| factuais | FULL − H3 v2 | emembench | rag / factual | +0,0213 [-0,0085; +0,0510], inconclusivo | — | +0,0133 [-0,0122; +0,0395], equivalente |
| factuais | FULL − H3 v2 | emembench | full / factual | -0,0105 [-0,0259; +0,0043], equivalente | — | -0,0118 [-0,0351; +0,0111], equivalente |

Valores do Qwen seeds 1–4 para G4 (FULL − C1, rag), tirados de `analise_nt_t1.json` (`full_vs_controles`): EMemBench +0,0373 [+0,0102; +0,0644]; MemEye +0,0162 [−0,0175; +0,0492]; Mem-Gallery +0,0254 [−0,0108; +0,0629]. Para G5 no Qwen seeds 1–4 (`abstencao_full_vs_controles`): FULL − C1 NA rag +0,0753; FULL − C1 NA full 0,0000.

## Leitura

- No Gemma, o ganho de FULL sobre a H3 v2 em rag no EMemBench é positivo (+0,0181), mas pequeno e equivalente dentro de ±0,05; no Qwen era +0,0394 (seeds 1–4) e +0,0338 (seeds 5–8). O contraste principal da replicação, portanto, não se reproduz.
- O ganho em Mem-Gallery se reproduz e é maior (+0,0901, Holm 0,0009). No MemEye, FULL e H3 v2 são equivalentes nos dois modelos.
- Em modo full no EMemBench, FULL é melhor que a H3 v2 (+0,0473, p = 0,0006), puxado pelas "not answerable" (+0,2466); nas factuais em full a diferença é −0,0105, equivalente. No Qwen esse contraste era equivalente.
- FULL − C1 é equivalente no EMemBench e no MemEye e melhor no Mem-Gallery; no Qwen, FULL − C1 no EMemBench era positivo.
- A busca híbrida isolada não supera a H3 v2 de forma significativa em nenhum benchmark do Gemma.
- Os IC em dois níveis são sensibilidade e não entram no critério. Em G1 EMemBench, o IC em dois níveis [−0,0145; +0,0511] inclui zero e passa de +0,05; em G2, o IC em dois níveis [−0,0336; +0,1283] inclui zero, com só 4 seeds; em G5 FULL − H3 v2 NA full, [−0,1528; +0,6267] também inclui zero.

## Ressalvas

- **Operacional:** a primeira tentativa de `memeye/summ_rag` começou às 20:54:42 de 18/12 e falhou (rc = 1) às 21:57:09 por falta de espaço em disco; foi reiniciada às 22:02:45 e terminou com rc = 0 às 22:27:38. O `metrics.json` atual é da execução bem-sucedida. Isso não é um resultado.
- A equivalência em G1 no EMemBench depende da margem pré-registrada de ±0,05: o limite superior do IC é +0,0436. Um ganho pequeno não é excluído.
- As perguntas do EMemBench dentro de uma seed são dependentes; por isso o IC em dois níveis é reportado como sensibilidade.
- A replicação usa as seeds 1–4 nos três benchmarks; não há seeds novas para o Gemma.
- As limitações de implementação já registradas para o Qwen (M3 sem releitura no EMemBench, M2 incompleto, cortes de M4) não foram corrigidas; o mecanismo M3 não foi alterado.
- O manuscrito não foi compilado em PDF (não há LaTeX instalado); a estrutura foi conferida por script.
