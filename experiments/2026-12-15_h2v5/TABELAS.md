# Tabelas — análise pré-registrada da H2 v5

Geradas por `analise_v5.py` + `gerar_tabelas_v5.py`. Bootstrap pareado e permutação 10 000 (semente 20261212), TOST ±0,05, IC em dois níveis (grupo = episódio/tarefa/cenário). Classe: melhor/pior se p Holm < 0,05; equivalente se IC 95 % ⊂ ±0,05; senão inconclusivo.

## 1. Primários: H2 v5 − H3 v2 (Holm sobre 6)

| Benchmark / modo | v5 | v4 | H3 v2 | N | Diferença [IC 95 %] | V / D | p perm. | p Holm | p TOST | IC 95 % 2 níveis | DMD obs. | Classe |
|---|---|---|---|---|---|---|---|---|---|---|---|
| EMemBench (acurácia) rag | 0,252 | 0,221 | 0,213 | 650 | +0,039 [+0,009; +0,069] | 65 / 38 | 0,010 | 0,0505 | 0,239 | [-0,003; +0,089] (4) | 0,042 | inconclusivo |
| EMemBench (acurácia) full | 0,216 | 0,185 | 0,213 | 650 | +0,004 [-0,026; +0,033] | 49 / 47 | 0,833 | 0,833 | 0,001 | [-0,027; +0,034] (4) | 0,042 | equivalente |
| MemEye (EM sem viés) rag | 0,385 | 0,410 | 0,407 | 371 | -0,022 [-0,060; +0,018] | 88 / 106 | 0,290 | 0,795 | 0,078 | [-0,070; +0,025] (8) | 0,056 | inconclusivo |
| MemEye (EM sem viés) full | 0,420 | 0,422 | 0,440 | 371 | -0,020 [-0,053; +0,014] | 86 / 101 | 0,265 | 0,795 | 0,037 | [-0,076; +0,028] (8) | 0,048 | inconclusivo |
| Mem-Gallery (F1) rag | 0,459 | 0,542 | 0,518 | 298 | -0,059 [-0,112; -0,007] | 80 / 97 | 0,028 | 0,114 | 0,629 | [-0,122; +0,007] (4) | 0,075 | inconclusivo |
| Mem-Gallery (F1) full | 0,498 | 0,541 | 0,576 | 298 | -0,078 [-0,119; -0,036] | 66 / 108 | <0,001 | 0,001 | 0,903 | [-0,126; -0,026] (4) | 0,060 | pior |

MemEye estrito (secundário): rag -0,008 [-0,051; +0,038], p 0,812; full -0,030 [-0,073; +0,013], p 0,211.

## 2. Agregado por modo (diferenças padronizadas por benchmark; Holm sobre os 2 modos)

| Contraste | Modo | Média padronizada [IC 95 %] | p perm. | p Holm | Meta RE [IC 95 %] | p | IC 2 níveis | Por benchmark (E / M / G) |
|---|---|---|---|---|---|---|---|---|
| v5 − H3 v2 (critério) | rag | +0,006 [-0,049; +0,060] | 0,832 | 0,832 | -0,011 [-0,068; +0,047] | 0,715 | [-0,067; +0,089] | +0,039 / -0,022 / -0,059 |
| v5 − H3 v2 (critério) | full | -0,060 [-0,113; -0,007] | 0,030 | 0,061 | -0,029 [-0,073; +0,015] | 0,196 | [-0,126; +0,006] | +0,004 / -0,020 / -0,078 |
| v5 − v4 (descritivo) | rag | -0,025 [-0,079; +0,031] | 0,374 | 0,749 | -0,023 [-0,085; +0,039] | 0,467 | [-0,099; +0,049] | +0,031 / -0,024 / -0,083 |
| v5 − v4 (descritivo) | full | +0,018 [-0,036; +0,072] | 0,528 | 0,749 | -0,001 [-0,041; +0,038] | 0,951 | [-0,055; +0,085] | +0,032 / -0,001 / -0,042 |

## 3. Critério de sucesso (declarado no DESENHO-V5 §7)

- (i) v5 melhor que H3 v2 em ≥ 1 primário com Holm < 0,05: **não** (menor p Holm entre os testes a favor da v5: EMemBench rag, 0,0505).
- (ii) agregado full sem perda significativa após Holm: **não houve perda** (z = -0,060, p Holm = 0,061).
- Sucesso (i E ii): **não**.

## 4. Secundário: factuais × "not answerable" no EMemBench (descritivo, sem correção)

| Modo | Contraste | Grupo | N | A | B | Diferença [IC 95 %] | p perm. |
|---|---|---|---|---|---|---|---|
| rag | v5 − H3 v2 | factual | 504 | 0,135 | 0,112 | +0,023 [-0,006; +0,052] | 0,117 |
| rag | v5 − H3 v2 | not answerable | 146 | 0,658 | 0,562 | +0,096 [+0,007; +0,178] | 0,040 |
| rag | v5 − v4 | factual | 504 | 0,135 | 0,146 | -0,011 [-0,042; +0,018] | 0,454 |
| rag | v5 − v4 | not answerable | 146 | 0,658 | 0,479 | +0,178 [+0,089; +0,260] | <0,001 |
| rag | v4 − H3 v2 (referência) | factual | 504 | 0,146 | 0,112 | +0,034 [+0,004; +0,065] | 0,027 |
| rag | v4 − H3 v2 (referência) | not answerable | 146 | 0,479 | 0,562 | -0,082 [-0,171; +0,007] | 0,092 |
| full | v5 − H3 v2 | factual | 504 | 0,088 | 0,105 | -0,017 [-0,043; +0,009] | 0,246 |
| full | v5 − H3 v2 | not answerable | 146 | 0,658 | 0,582 | +0,075 [-0,014; +0,171] | 0,145 |
| full | v5 − v4 | factual | 504 | 0,088 | 0,105 | -0,017 [-0,041; +0,008] | 0,177 |
| full | v5 − v4 | not answerable | 146 | 0,658 | 0,459 | +0,199 [+0,116; +0,281] | <0,001 |
| full | v4 − H3 v2 (referência) | factual | 504 | 0,105 | 0,105 | -0,000 [-0,027; +0,026] | 0,993 |
| full | v4 − H3 v2 (referência) | not answerable | 146 | 0,459 | 0,582 | -0,123 [-0,199; -0,048] | 0,004 |

## 5. v5 − v4 (descritivo; Holm sobre 6)

| Benchmark / modo | N | Diferença [IC 95 %] | V / D | p perm. | p Holm | p TOST | IC 95 % 2 níveis | DMD obs. | Classe |
|---|---|---|---|---|---|---|---|---|---|
| EMemBench (acurácia) rag | 650 | +0,031 [-0,000; +0,061] | 67 / 47 | 0,045 | 0,179 | 0,116 | [-0,012; +0,071] (4) | 0,044 | inconclusivo |
| EMemBench (acurácia) full | 650 | +0,032 [+0,004; +0,059] | 52 / 33 | 0,021 | 0,104 | 0,092 | [+0,003; +0,059] (4) | 0,039 | inconclusivo |
| MemEye (EM sem viés) rag | 371 | -0,024 [-0,061; +0,011] | 86 / 106 | 0,205 | 0,410 | 0,080 | [-0,074; +0,026] (8) | 0,051 | inconclusivo |
| MemEye (EM sem viés) full | 371 | -0,001 [-0,032; +0,030] | 87 / 78 | 0,967 | 0,967 | 0,001 | [-0,060; +0,049] (8) | 0,044 | equivalente |
| Mem-Gallery (F1) rag | 298 | -0,083 [-0,132; -0,035] | 75 / 96 | <0,001 | 0,006 | 0,907 | [-0,153; -0,016] (4) | 0,069 | pior |
| Mem-Gallery (F1) full | 298 | -0,042 [-0,084; +0,001] | 71 / 94 | 0,0512 | 0,179 | 0,357 | [-0,094; +0,010] (4) | 0,060 | inconclusivo |

## 6. v5 contra Fase 1 (descritivo; Holm sobre 12; full_context em subconjunto: MemEye 96, Mem-Gallery 60)

| Benchmark / modo | Baseline | N | Diferença [IC 95 %] | p Holm (12) |
|---|---|---|---|---|
| EMemBench (acurácia) rag | dense_rag | 650 | -0,006 [-0,041; +0,026] | 0,724 |
| EMemBench (acurácia) rag | full_context | 650 | -0,043 [-0,077; -0,010] | 0,058 |
| EMemBench (acurácia) full | dense_rag | 650 | -0,042 [-0,079; -0,007] | 0,080 |
| EMemBench (acurácia) full | full_context | 650 | -0,079 [-0,115; -0,045] | 0,001 |
| MemEye (EM sem viés) rag | dense_rag | 371 | -0,142 [-0,191; -0,094] | 0,001 |
| MemEye (EM sem viés) rag | full_context | 96 | -0,125 [-0,211; -0,039] | 0,042 |
| MemEye (EM sem viés) full | dense_rag | 371 | -0,107 [-0,152; -0,062] | 0,001 |
| MemEye (EM sem viés) full | full_context | 96 | -0,141 [-0,227; -0,057] | 0,020 |
| Mem-Gallery (F1) rag | dense_rag | 298 | -0,159 [-0,212; -0,107] | 0,001 |
| Mem-Gallery (F1) rag | full_context | 60 | -0,122 [-0,224; -0,019] | 0,080 |
| Mem-Gallery (F1) full | dense_rag | 298 | -0,120 [-0,169; -0,072] | 0,001 |
| Mem-Gallery (F1) full | full_context | 60 | -0,087 [-0,190; +0,019] | 0,234 |

## 7. Médias por sistema

| Benchmark / modo | v5 | v4 | H3 v2 | dense_rag | full_context |
|---|---|---|---|---|---|
| EMemBench (acurácia) rag | 0,252 (n=650) | 0,221 (n=650) | 0,213 (n=650) | 0,259 (n=650) | 0,295 (n=650) |
| EMemBench (acurácia) full | 0,216 (n=650) | 0,185 (n=650) | 0,213 (n=650) | 0,259 (n=650) | 0,295 (n=650) |
| MemEye (EM sem viés) rag | 0,385 (n=371) | 0,410 (n=371) | 0,407 (n=371) | 0,528 (n=371) | 0,518 (n=96) |
| MemEye (EM sem viés) full | 0,420 (n=371) | 0,422 (n=371) | 0,440 (n=371) | 0,528 (n=371) | 0,518 (n=96) |
| Mem-Gallery (F1) rag | 0,459 (n=298) | 0,542 (n=298) | 0,518 (n=298) | 0,618 (n=298) | 0,575 (n=60) |
| Mem-Gallery (F1) full | 0,498 (n=298) | 0,541 (n=298) | 0,576 (n=298) | 0,618 (n=298) | 0,575 (n=60) |

## 8. Orçamento e memória (soma das memórias; rag e full compartilham a memória)

| Benchmark | Sistema | Tokens guardados | T_full | Redução | Teto ⌊0,6·T_full⌋ por memória | budget_ok | Consolidação (v5 / teto H3) | Tokens gerados + âncoras + registro (v5 / teto H3) | Replay / protótipos | Âncoras (tokens) | Registro (tokens) | Fração de âncoras mín–máx |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| emembench | H2 v5 | 15826 | 27137 | 41.7 % | sim | sim | 62 / 62 | 14922 / 15393 | 20 / 42 | 4378 | 98 | 0,307–0,310 |
| memeye | H2 v5 | 62879 | 108924 | 42.3 % | sim | sim | 214 / 236 | 55525 / 57606 | 53 / 161 | 14940 | 1713 | 0,304–0,346 |
| memgallery | H2 v5 | 52717 | 92050 | 42.7 % | sim | sim | 88 / 88 | 51852 / 52837 | 27 / 61 | 14764 | 800 | 0,311–0,324 |
| emembench | H2 v4 | 16191 | 27137 | 40.3 % | — | — | 62 | 14931 | — | — | — | — |
| emembench | H3 v2 | 16255 | 27137 | 40.1 % | — | — | 62 | 15393 | — | — | — | — |
| memeye | H2 v4 | 63351 | 108924 | 41.8 % | — | — | 227 | 54208 | — | — | — | — |
| memeye | H3 v2 | 61687 | 108924 | 43.4 % | — | — | 236 | 54100 | — | — | — | — |
| memgallery | H2 v4 | 51354 | 92050 | 44.2 % | — | — | 88 | 48420 | — | — | — | — |
| memgallery | H3 v2 | 48786 | 92050 | 47.0 % | — | — | 88 | 46485 | — | — | — | — |

## 9. Sensibilidade: EMemBench por episódio, v5 − H3 v2

| Modo | Episódio | N | Diferença |
|---|---|---|---|
| rag | seed1 | 161 | +0,103 |
| rag | seed2 | 162 | +0,019 |
| rag | seed3 | 165 | +0,012 |
| rag | seed4 | 162 | +0,023 |
| full | seed1 | 161 | +0,012 |
| full | seed2 | 162 | +0,006 |
| full | seed3 | 165 | +0,006 |
| full | seed4 | 162 | -0,010 |

## 10. Sensibilidade: por tarefa/cenário, v5 − H3 v2 (sem correção)

| Benchmark | Modo | Tarefa | N | Diferença |
|---|---|---|---|---|
| memeye | rag | Brand_Memory_Test | 29 | -0,026 |
| memeye | rag | Card_Playlog_Test | 48 | -0,005 |
| memeye | rag | Cartoon_Entertainment_Companion | 76 | -0,003 |
| memeye | rag | Home_Renovation_Interior_Design | 52 | -0,058 |
| memeye | rag | Multi-Scene_Visual_Case_Archive_Assistant | 50 | -0,060 |
| memeye | rag | Outdoor_Navigation_Route_Memory_Assistant | 28 | +0,071 |
| memeye | rag | Personal_Health_Dashboard_Assistant | 51 | +0,015 |
| memeye | rag | Social_Chat_Memory_Test | 37 | -0,095 |
| memgallery | rag | Academic_Animal_Pet_Research_Life | 77 | -0,027 |
| memgallery | rag | Fashion_Personal_Care_Lifestyle_Shopping | 61 | -0,008 |
| memgallery | rag | Home_Repair_Maintenance_Cleaning | 68 | -0,116 |
| memgallery | rag | Landscape_Travel_Architecture_Nature | 92 | -0,077 |
| memeye | full | Brand_Memory_Test | 29 | +0,017 |
| memeye | full | Card_Playlog_Test | 48 | +0,005 |
| memeye | full | Cartoon_Entertainment_Companion | 76 | +0,033 |
| memeye | full | Home_Renovation_Interior_Design | 52 | -0,144 |
| memeye | full | Multi-Scene_Visual_Case_Archive_Assistant | 50 | -0,045 |
| memeye | full | Outdoor_Navigation_Route_Memory_Assistant | 28 | -0,027 |
| memeye | full | Personal_Health_Dashboard_Assistant | 51 | +0,005 |
| memeye | full | Social_Chat_Memory_Test | 37 | -0,007 |
| memgallery | full | Academic_Animal_Pet_Research_Life | 77 | -0,068 |
| memgallery | full | Fashion_Personal_Care_Lifestyle_Shopping | 61 | -0,029 |
| memgallery | full | Home_Repair_Maintenance_Cleaning | 68 | -0,099 |
| memgallery | full | Landscape_Travel_Architecture_Nature | 92 | -0,103 |
