# Tabelas da análise pré-registrada — amostra maior (13/12/2026)

Geradas por `analise_significancia.py` e `gerar_relatorio.py` a partir de `analise_significancia.json`.

## 1. Verificação dos dados e do orçamento

Contagens (todas as execuções T1 e T2 têm `metrics.json` e `predictions.jsonl` completos, rc=0 no driver): EMemBench 650 (seed 1: 161 reaproveitadas das rodadas anteriores; seeds 2–4: 162 + 165 + 162), MemEye 371, Mem-Gallery 298. `full_context` roda em subconjunto, como pré-registrado: MemEye 96 (12 por tarefa), Mem-Gallery 60 (15 por cenário); EMemBench todas as 650.

| Sistema | Benchmark | Modo | N | Esperado | OK |
|---|---|---|---|---|---|
| H2 v4 | emembench | rag | 650 | 650 | sim |
| H2 v4 | emembench | full | 650 | 650 | sim |
| H2 v4 | memeye | rag | 371 | 371 | sim |
| H2 v4 | memeye | full | 371 | 371 | sim |
| H2 v4 | memgallery | rag | 298 | 298 | sim |
| H2 v4 | memgallery | full | 298 | 298 | sim |
| H3 v2 | emembench | rag | 650 | 650 | sim |
| H3 v2 | emembench | full | 650 | 650 | sim |
| H3 v2 | memeye | rag | 371 | 371 | sim |
| H3 v2 | memeye | full | 371 | 371 | sim |
| H3 v2 | memgallery | rag | 298 | 298 | sim |
| H3 v2 | memgallery | full | 298 | 298 | sim |
| dense_rag | emembench | - | 650 | 650 | sim |
| dense_rag | memeye | - | 371 | 371 | sim |
| dense_rag | memgallery | - | 298 | 298 | sim |
| full_context | emembench | - | 650 | 650 | sim |
| full_context | memeye | - | 96 | 96 | sim |
| full_context | memgallery | - | 60 | 60 | sim |

Orçamento e redução de memória (soma das memórias de todos os cenários/episódios; as variantes rag e full compartilham a mesma memória). T_full = tokens da memória do contexto completo; teto = ⌊0,6·T_full⌋ por cenário/episódio, cabeçalhos incluídos.

| Benchmark | Sistema | Tokens guardados | T_full | Redução | Teto respeitado em todas as memórias | `budget_ok` | Chamadas de legenda | Chamadas de consolidação (H2 / teto H3) | Tokens gerados incl. linhas-chave (H2 / teto H3) |
|---|---|---|---|---|---|---|---|---|---|
| emembench | H2 v4 | 16191 | 27137 | 40.3 % | sim | sim | 738 | 62 / 62 | 14931 / 15393 |
| emembench | H3 v2 | 16255 | 27137 | 40.1 % | sim | — | 738 | 62 | 15393 |
| memeye | H2 v4 | 63351 | 108924 | 41.8 % | sim | sim | 438 | 227 / 236 | 54208 / 57606 |
| memeye | H3 v2 | 61687 | 108924 | 43.4 % | sim | — | 438 | 236 | 54100 |
| memgallery | H2 v4 | 51354 | 92050 | 44.2 % | sim | sim | 189 | 88 / 88 | 48420 / 52837 |
| memgallery | H3 v2 | 48786 | 92050 | 47.0 % | sim | — | 189 | 88 | 46485 |

Fase 1 guarda tudo (0 % de redução): `full_context` e `dense_rag` mantêm todas as imagens e tokens: emembench dense_rag 23250 tokens; emembench full_context 27137 tokens; memeye dense_rag 108924 tokens; memeye full_context 108924 tokens; memgallery dense_rag 92050 tokens; memgallery full_context 92050 tokens.

Reprodutibilidade (perguntas antigas reexecutadas dentro do conjunto maior, mesma métrica principal):

| Benchmark | Sistema | Modo | Perguntas antigas | Idênticas | Média antiga | Média nova |
|---|---|---|---|---|---|---|
| memeye | H2 v4 | rag | 32 | 32 | 0,391 | 0,391 |
| memeye | H2 v4 | full | 32 | 32 | 0,430 | 0,430 |
| memeye | H3 v2 | rag | 32 | 32 | 0,391 | 0,391 |
| memeye | H3 v2 | full | 32 | 32 | 0,367 | 0,367 |
| memgallery | H2 v4 | rag | 40 | 40 | 0,390 | 0,390 |
| memgallery | H2 v4 | full | 40 | 40 | 0,357 | 0,357 |
| memgallery | H3 v2 | rag | 40 | 17 | 0,443 | 0,412 |
| memgallery | H3 v2 | full | 40 | 18 | 0,449 | 0,428 |

H2 v4 e H3 v2 no MemEye reproduzem as predições antigas bit a bit. A H2 v4 no Mem-Gallery também. A H3 v2 no Mem-Gallery **não**: só 17–18 das 40 perguntas antigas coincidem. Causa não confirmada: nas rodadas anteriores a H3 do Mem-Gallery vinha da pasta `v1`; agora as notas foram regeradas (`n_summary_cached` = 0, 88 chamadas de consolidação, orçamento v2) e saíram um pouco diferentes (48 786 tokens guardados contra 48 989 antes). Nas 40 perguntas antigas, F1 caiu de 0,443 para 0,412 (rag) e de 0,449 para 0,428 (full). Isso favorece a H2 v4 no teste do Mem-Gallery e deve ser lido com esse cuidado.

## 2. Tabela consolidada: sono (H2 v4) × sumarização (H3 v2) × baselines da Fase 1

Médias da métrica principal. `full_context` do MemEye (96) e do Mem-Gallery (60) é subconjunto; nas diferenças pareadas abaixo (seção 6) o subconjunto é respeitado. Memória: tokens guardados / redução em relação a T_full.

| Benchmark | Modo | H2 v4 | H3 v2 | Dif. H2 v4 − H3 v2 [IC 95 %] | dense_rag | full_context | Memória H2 v4 | Memória H3 v2 | Memória Fase 1 |
|---|---|---|---|---|---|---|---|---|---|
| EMemBench (acurácia) | rag | 0,221 (n=650) | 0,213 | +0,008 [-0,023; +0,039] | 0,259 (n=650) | 0,295 (n=650) | 16191 (40.3 %) | 16255 (40.1 %) | 27137 (0 %) |
| EMemBench (acurácia) | full | 0,185 (n=650) | 0,213 | -0,028 [-0,056; -0,001] | 0,259 (n=650) | 0,295 (n=650) | 16191 (40.3 %) | 16255 (40.1 %) | 27137 (0 %) |
| MemEye (EM sem viés) | rag | 0,410 (n=371) | 0,407 | +0,003 [-0,033; +0,040] | 0,528 (n=371) | 0,518 (n=96) | 63351 (41.8 %) | 61687 (43.4 %) | 108924 (0 %) |
| MemEye (EM sem viés) | full | 0,422 (n=371) | 0,440 | -0,018 [-0,046; +0,011] | 0,528 (n=371) | 0,518 (n=96) | 63351 (41.8 %) | 61687 (43.4 %) | 108924 (0 %) |
| Mem-Gallery (F1) | rag | 0,542 (n=298) | 0,518 | +0,024 [-0,028; +0,077] | 0,618 (n=298) | 0,575 (n=60) | 51354 (44.2 %) | 48786 (47.0 %) | 92050 (0 %) |
| Mem-Gallery (F1) | full | 0,541 (n=298) | 0,576 | -0,036 [-0,073; +0,001] | 0,618 (n=298) | 0,575 (n=60) | 51354 (44.2 %) | 48786 (47.0 %) | 92050 (0 %) |

## 3. Os 6 testes primários (H2 v4 − H3 v2), Holm sobre os 6

Bootstrap pareado 10 000 (semente 20261212); permutação por troca de sinal 10 000; McNemar exato = binomial sobre vitórias/derrotas por pergunta (no EMemBench a acurácia tem 3 valores parciais; no MemEye o EM é média de 4 rotações, então o McNemar é só indicativo); TOST com margem ±0,05 (aproximação normal; equivalente se p ≤ 0,05, o que equivale a IC 90 % dentro da margem); IC em dois níveis = bootstrap por grupo (episódio/tarefa/cenário) e depois por pergunta. DMD observada = (1,960+0,842)·DP/√n.

| Benchmark | Modo | N | H2 v4 | H3 v2 | Diferença | IC 95 % | V / D / E | p perm. | **p Holm (6)** | p Holm (3, no modo) | p McNemar | p TOST | p TOST Holm (6) | IC 90 % | IC 95 % em 2 níveis (grupos) | DMD obs. | **Classe pré-registrada** |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| EMemBench (acurácia) | rag | 650 | 0,221 | 0,213 | +0,008 | [-0,023; +0,039] | 58 / 52 / 540 | 0,600 | **1,000** | 1,000 | 0,634 | 0,004 | 0,024 | [-0,018; +0,034] | [-0,046; +0,062] (4 grupos) | 0,044 | **equivalente** (IC 95 % dentro de ±0,05) |
| EMemBench (acurácia) | full | 650 | 0,185 | 0,213 | -0,028 | [-0,056; -0,001] | 35 / 51 / 564 | 0,041 | **0,249** | 0,124 | 0,105 | 0,056 | 0,167 | [-0,051; -0,005] | [-0,056; -0,000] (4 grupos) | 0,039 | inconclusivo |
| MemEye (EM sem viés) | rag | 371 | 0,410 | 0,407 | +0,003 | [-0,033; +0,040] | 91 / 92 / 188 | 0,914 | **1,000** | 1,000 | 1,000 | 0,005 | 0,027 | [-0,028; +0,033] | [-0,043; +0,049] (8 grupos) | 0,052 | **equivalente** (IC 95 % dentro de ±0,05) |
| MemEye (EM sem viés) | full | 371 | 0,422 | 0,440 | -0,018 | [-0,046; +0,011] | 66 / 92 / 213 | 0,233 | **0,933** | 0,233 | 0,046 | 0,016 | 0,065 | [-0,042; +0,006] | [-0,058; +0,034] (8 grupos) | 0,042 | **equivalente** (IC 95 % dentro de ±0,05) |
| Mem-Gallery (F1) | rag | 298 | 0,542 | 0,518 | +0,024 | [-0,028; +0,077] | 85 / 85 / 128 | 0,373 | **1,000** | 1,000 | 1,000 | 0,163 | 0,326 | [-0,019; +0,068] | [-0,061; +0,109] (4 grupos) | 0,075 | inconclusivo |
| Mem-Gallery (F1) | full | 298 | 0,541 | 0,576 | -0,036 | [-0,073; +0,001] | 66 / 77 / 155 | 0,062 | **0,311** | 0,125 | 0,403 | 0,221 | 0,326 | [-0,066; -0,004] | [-0,083; +0,020] (4 grupos) | 0,053 | inconclusivo |

Secundária (MemEye, métrica estrita, binária):

| Modo | N | Diferença | IC 95 % | V / D | p perm. | p McNemar |
|---|---|---|---|---|---|---|
| rag | 371 | -0,005 | [-0,043; +0,032] | 24 / 26 | 0,889 | 0,888 |
| full | 371 | -0,027 | [-0,062; +0,008] | 19 / 29 | 0,192 | 0,193 |

## 4. Análise agregada dos três benchmarks (pré-registrada), H2 v4 − H3 v2

Permutação sobre diferenças por pergunta padronizadas por benchmark; meta-análise de efeitos aleatórios (DerSimonian–Laird) sobre as diferenças médias brutas (escalas diferentes: interpretar com cautela); IC em dois níveis = bootstrap por grupo e pergunta dentro de cada benchmark, 3 000 repetições. Holm sobre os 2 modos.

| Modo | Média padronizada | IC 95 % | p perm. | p Holm (2 modos) | Meta-análise RE | IC 95 % | p | τ² | IC 95 % padronizado em 2 níveis | EMemBench / MemEye / Mem-Gallery |
|---|---|---|---|---|---|---|---|---|---|---|
| rag | +0,024 | [-0,031; +0,078] | 0,389 | 0,389 | +0,009 | [-0,013; +0,030] | 0,419 | 0,0000 | [-0,060; +0,109] | +0,008 / +0,003 / +0,024 |
| full | -0,082 | [-0,136; -0,029] | 0,002 | 0,005 | -0,026 | [-0,044; -0,009] | 0,003 | 0,0000 | [-0,149; -0,014] | -0,028 / -0,018 / -0,036 |

## 5. Sensibilidade

**EMemBench por episódio** (H2 v4 − H3 v2; sem correção, descritivo):

| Modo | Episódio | N | Diferença | IC 95 % | p perm. |
|---|---|---|---|---|---|
| rag | seed1 | 161 | +0,062 | [+0,000; +0,124] | 0,073 |
| rag | seed2 | 162 | -0,027 | [-0,092; +0,038] | 0,448 |
| rag | seed3 | 165 | -0,042 | [-0,097; +0,012] | 0,207 |
| rag | seed4 | 162 | +0,041 | [-0,023; +0,106] | 0,271 |
| full | seed1 | 161 | -0,018 | [-0,065; +0,028] | 0,517 |
| full | seed2 | 162 | -0,036 | [-0,089; +0,013] | 0,191 |
| full | seed3 | 165 | -0,029 | [-0,087; +0,029] | 0,371 |
| full | seed4 | 162 | -0,028 | [-0,090; +0,031] | 0,420 |

**EMemBench: perguntas factuais × "not answerable"** (resposta correta = "not answerable"):

| Modo | Grupo | N | Diferença | IC 95 % | p perm. |
|---|---|---|---|---|---|
| rag | factual | 504 | +0,034 | [+0,004; +0,065] | 0,027 |
| rag | não respondível | 146 | -0,082 | [-0,171; +0,007] | 0,092 |
| full | factual | 504 | -0,000 | [-0,027; +0,026] | 0,993 |
| full | não respondível | 146 | -0,123 | [-0,199; -0,048] | 0,004 |

**Por tarefa/cenário** (MemEye e Mem-Gallery; descritivo, sem correção):

| Benchmark | Modo | Tarefa | N | Diferença | IC 95 % | p perm. |
|---|---|---|---|---|---|---|
| memeye | rag | Brand_Memory_Test | 29 | -0,026 | [-0,172; +0,112] | 0,818 |
| memeye | rag | Card_Playlog_Test | 48 | +0,042 | [-0,016; +0,099] | 0,228 |
| memeye | rag | Cartoon_Entertainment_Companion | 76 | +0,007 | [-0,079; +0,092] | 0,936 |
| memeye | rag | Home_Renovation_Interior_Design | 52 | -0,024 | [-0,139; +0,091] | 0,748 |
| memeye | rag | Multi-Scene_Visual_Case_Archive_Assistant | 50 | -0,015 | [-0,130; +0,100] | 0,863 |
| memeye | rag | Outdoor_Navigation_Route_Memory_Assistant | 28 | +0,116 | [+0,018; +0,223] | 0,058 |
| memeye | rag | Personal_Health_Dashboard_Assistant | 51 | -0,059 | [-0,147; +0,029] | 0,244 |
| memeye | rag | Social_Chat_Memory_Test | 37 | +0,027 | [-0,074; +0,128] | 0,698 |
| memgallery | rag | Academic_Animal_Pet_Research_Life | 77 | +0,013 | [-0,084; +0,114] | 0,801 |
| memgallery | rag | Fashion_Personal_Care_Lifestyle_Shopping | 61 | +0,119 | [+0,018; +0,224] | 0,030 |
| memgallery | rag | Home_Repair_Maintenance_Cleaning | 68 | -0,091 | [-0,165; -0,017] | 0,017 |
| memgallery | rag | Landscape_Travel_Architecture_Nature | 92 | +0,055 | [-0,058; +0,170] | 0,358 |
| memeye | full | Brand_Memory_Test | 29 | -0,026 | [-0,147; +0,086] | 0,781 |
| memeye | full | Card_Playlog_Test | 48 | -0,057 | [-0,104; -0,010] | 0,039 |
| memeye | full | Cartoon_Entertainment_Companion | 76 | -0,013 | [-0,089; +0,062] | 0,803 |
| memeye | full | Home_Renovation_Interior_Design | 52 | -0,067 | [-0,125; -0,014] | 0,029 |
| memeye | full | Multi-Scene_Visual_Case_Archive_Assistant | 50 | -0,035 | [-0,110; +0,045] | 0,456 |
| memeye | full | Outdoor_Navigation_Route_Memory_Assistant | 28 | +0,071 | [-0,018; +0,161] | 0,207 |
| memeye | full | Personal_Health_Dashboard_Assistant | 51 | -0,059 | [-0,142; +0,025] | 0,223 |
| memeye | full | Social_Chat_Memory_Test | 37 | +0,108 | [+0,007; +0,209] | 0,063 |
| memgallery | full | Academic_Animal_Pet_Research_Life | 77 | -0,077 | [-0,153; -0,006] | 0,048 |
| memgallery | full | Fashion_Personal_Care_Lifestyle_Shopping | 61 | +0,032 | [-0,055; +0,116] | 0,468 |
| memgallery | full | Home_Repair_Maintenance_Cleaning | 68 | -0,031 | [-0,088; +0,024] | 0,295 |
| memgallery | full | Landscape_Travel_Architecture_Nature | 92 | -0,049 | [-0,121; +0,022] | 0,187 |

## 6. H2 v4 e H3 v2 contra a Fase 1 (pareado nas perguntas em comum)

Holm sobre os 12 testes de cada sistema (3 benchmarks × 2 modos × 2 baselines). "Modo" é o modo do sistema (rag ou full); as baselines são as mesmas nos dois.

| Sistema | Benchmark | Modo | Baseline | N | Sistema | Baseline | Diferença | IC 95 % | p perm. | p Holm (12) |
|---|---|---|---|---|---|---|---|---|---|---|
| H2 v4 | EMemBench (acurácia) | rag | dense_rag | 650 | 0,221 | 0,259 | -0,037 | [-0,071; -0,004] | 0,033 | 0,093 |
| H2 v4 | EMemBench (acurácia) | rag | full_context | 650 | 0,221 | 0,295 | -0,074 | [-0,106; -0,042] | <0,001 | 0,001 |
| H2 v4 | EMemBench (acurácia) | full | dense_rag | 650 | 0,185 | 0,259 | -0,074 | [-0,107; -0,041] | <0,001 | 0,001 |
| H2 v4 | EMemBench (acurácia) | full | full_context | 650 | 0,185 | 0,295 | -0,111 | [-0,140; -0,082] | <0,001 | 0,001 |
| H2 v4 | MemEye (EM sem viés) | rag | dense_rag | 371 | 0,410 | 0,528 | -0,118 | [-0,164; -0,071] | <0,001 | 0,001 |
| H2 v4 | MemEye (EM sem viés) | rag | full_context | 96 | 0,458 | 0,518 | -0,060 | [-0,141; +0,018] | 0,165 | 0,165 |
| H2 v4 | MemEye (EM sem viés) | full | dense_rag | 371 | 0,422 | 0,528 | -0,106 | [-0,149; -0,063] | <0,001 | 0,001 |
| H2 v4 | MemEye (EM sem viés) | full | full_context | 96 | 0,435 | 0,518 | -0,083 | [-0,156; -0,013] | 0,031 | 0,093 |
| H2 v4 | Mem-Gallery (F1) | rag | dense_rag | 298 | 0,542 | 0,618 | -0,077 | [-0,121; -0,033] | <0,001 | 0,007 |
| H2 v4 | Mem-Gallery (F1) | rag | full_context | 60 | 0,440 | 0,575 | -0,135 | [-0,234; -0,037] | 0,012 | 0,047 |
| H2 v4 | Mem-Gallery (F1) | full | dense_rag | 298 | 0,541 | 0,618 | -0,078 | [-0,124; -0,032] | 0,001 | 0,007 |
| H2 v4 | Mem-Gallery (F1) | full | full_context | 60 | 0,416 | 0,575 | -0,159 | [-0,261; -0,064] | 0,002 | 0,010 |
| H3 v2 | EMemBench (acurácia) | rag | dense_rag | 650 | 0,213 | 0,259 | -0,045 | [-0,078; -0,014] | 0,004 | 0,030 |
| H3 v2 | EMemBench (acurácia) | rag | full_context | 650 | 0,213 | 0,295 | -0,082 | [-0,115; -0,050] | <0,001 | 0,001 |
| H3 v2 | EMemBench (acurácia) | full | dense_rag | 650 | 0,213 | 0,259 | -0,046 | [-0,077; -0,014] | 0,004 | 0,030 |
| H3 v2 | EMemBench (acurácia) | full | full_context | 650 | 0,213 | 0,295 | -0,083 | [-0,114; -0,053] | <0,001 | 0,001 |
| H3 v2 | MemEye (EM sem viés) | rag | dense_rag | 371 | 0,407 | 0,528 | -0,121 | [-0,168; -0,075] | <0,001 | 0,001 |
| H3 v2 | MemEye (EM sem viés) | rag | full_context | 96 | 0,398 | 0,518 | -0,120 | [-0,206; -0,039] | 0,007 | 0,033 |
| H3 v2 | MemEye (EM sem viés) | full | dense_rag | 371 | 0,440 | 0,528 | -0,088 | [-0,133; -0,043] | <0,001 | 0,001 |
| H3 v2 | MemEye (EM sem viés) | full | full_context | 96 | 0,427 | 0,518 | -0,091 | [-0,164; -0,023] | 0,013 | 0,040 |
| H3 v2 | Mem-Gallery (F1) | rag | dense_rag | 298 | 0,518 | 0,618 | -0,101 | [-0,149; -0,052] | <0,001 | 0,001 |
| H3 v2 | Mem-Gallery (F1) | rag | full_context | 60 | 0,431 | 0,575 | -0,144 | [-0,251; -0,042] | 0,009 | 0,038 |
| H3 v2 | Mem-Gallery (F1) | full | dense_rag | 298 | 0,576 | 0,618 | -0,042 | [-0,088; +0,003] | 0,073 | 0,074 |
| H3 v2 | Mem-Gallery (F1) | full | full_context | 60 | 0,483 | 0,575 | -0,092 | [-0,178; -0,007] | 0,037 | 0,074 |
