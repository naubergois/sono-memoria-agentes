# Relatório — replicação pré-registrada com o 3º VLM local (Ministral-3-3B-Instruct-2512-4bit)

Análise pré-registrada em `DESENHO_VLM3.md` (commit `8fe1b71`), executada em 19/12/2026 com `analise_vlm3.py` (saída estruturada em `analise_vlm3.json`). Modelo: `mlx-community/Ministral-3-3B-Instruct-2512-4bit` (família Mistral AI: `ministral3` + `pixtral`, revisão `a962dcb09eee4169c890e544c9eb938f1113fdee`). Os resultados de Qwen3-VL-4B e Gemma 3 4B não entram em nenhum teste estatístico; aparecem apenas no placar comparativo das três famílias.

## 1. Veredito pré-registrado literal (§7.1 e §7.2)

- **Tese (VLM 3): `replicada`.**
  - Critério (1) G1 `FULL − H3 v2` em `rag` no EMemBench > 0 com `p_Holm < 0,05`: **PASSOU** (`diff = +0,0862`, IC 95 % `[+0,0552; +0,1171]`, IC dois níveis `[+0,0529; +0,1196]`, `p = 1,00e-04`, `p_Holm = 0,0003`).
  - Critério (2) Nenhum dos 3 benchmarks de G1 significativamente pior: **PASSOU** (MemEye equivalente; Mem-Gallery inconclusivo positivo).
  - Critério (3) G2 `FULL − H3 v2` no EMemBench `full` não significativamente pior: **PASSOU** (`diff = +0,0144`, equivalente).
  - Critério (4) Orçamento (`budget_ok = True`), redução ≥ 40 % em todas as tarefas/dificuldades de `FULL` e `C1`, `ctx ≤ B_q` em 100 % das perguntas `rag` e `ctx ≤ H3` em 100 % das perguntas `full`: **PASSOU**.
  - Replicação forte (≥ 2 de 3 benchmarks em G1 com Holm < 0,05): `False` (`n_G1_melhor = 1`).
- **Regra de desempate Qwen3-VL-4B vs. Gemma 3 4B (§7.2): `pro_tese_2_de_3_familias` (desempate pró-tese — 2 de 3 famílias independentes replicam: Qwen3-VL-4B e Ministral-3-3B).**
- **Busca híbrida (G3): `inconclusiva`.** No EMemBench `rag`, `M1_h3 − H3 v2 = +0,0294` (IC 95 % `[+0,0038; +0,0557]`, `p = 0,0303`, `p_Holm = 0,0606`, inconclusivo pelo critério Holm no EMemBench). No MemEye `rag`, `M1_h3` foi significativamente **melhor** (`+0,0404`, `p_Holm = 0,0105`).
- **Abstenção (G5): `replicada`.** Em EMemBench `rag` (`not answerable`, `n=146`), `FULL − C1 = +0,0959` (IC 95 % `[+0,0137; +0,1781]`, `p_Holm = 0,0356`, melhor), com os três contrastes de G5 significativamente melhores após Holm. Nas factuais (`n=504`), `FULL − C1 rag = +0,0313` (IC 90 % inferior `+0,0063 > −0,05`, não inferior e significativamente melhor).
- **Atribuição aos mecanismos (G4, secundário):** em EMemBench `rag`, `FULL − C1 = +0,0458` (IC 95 % `[+0,0162; +0,0746]`, IC dois níveis `[+0,0081; +0,0853]`, `p_Holm = 0,0072`, **melhor**).

## 2. Execução, integridade, caches e orçamento

- **Log:** termina com `VLM3_ALL_DONE 2026-12-19 21:48:45` (`starts = 32`, `done = 32`, `rc != 0`: `0`, `aborts`: `0`).
- **Inventário:** `32/32` `metrics.json` e `predictions.jsonl` completos; tempo total de execução = **10.0 h** (36009.1 s); arquivos AppleDouble `._*` na pasta da replicação = `0`.
- **Cache de referência:** `68` unidades NT verificadas, `n_ref_cache_miss_total = 0`.
- **Pareamento:** 100 % de coincidência de chaves e gabaritos entre todos os sistemas (EMemBench `rag` e `full`: `n=650`; MemEye: `n=371`; Mem-Gallery: `n=298`).
- **Orçamento e contexto:** `budget_ok = True` em todas as unidades NT; redução de tokens armazenados entre **40,4 % e 42,9 %** em `FULL`, **40,0 % e 44,0 %** em `M1_h3` e **55,7 % e 58,3 %** em `C1` (todas ≥ 40 %); `0` violações de `ctx ≤ B_q` em todas as perguntas `rag` e `0` perguntas com contexto acima de `H3 v2 full` nas 4 seeds do EMemBench `full`.

## 3. Níveis por sistema (Ministral-3-3B-Instruct-2512-4bit)

| Benchmark | Modo | Sistema | n | Média | n NA | Acurácia NA | n factuais | Acurácia factual |
|---|---|---|---:|---:|---:|---:|---:|---:|
| emembench | rag | H3 v2 | 650 | 0,1510 | 146 | 0,2945 | 504 | 0,1094 |
| emembench | rag | M1_h3 | 650 | 0,1804 | 146 | 0,3425 | 504 | 0,1334 |
| emembench | rag | C1 | 650 | 0,1914 | 146 | 0,3767 | 504 | 0,1377 |
| emembench | rag | FULL | 650 | 0,2372 | 146 | 0,4726 | 504 | 0,1690 |
| emembench | full | H3 v2 | 650 | 0,1475 | 146 | 0,2397 | 504 | 0,1208 |
| emembench | full | FULL | 650 | 0,1619 | 146 | 0,3493 | 504 | 0,1076 |
| memeye | rag | H3 v2 | 371 | 0,3686 | — | — | — | — |
| memeye | rag | M1_h3 | 371 | 0,4090 | — | — | — | — |
| memeye | rag | C1 | 371 | 0,3774 | — | — | — | — |
| memeye | rag | FULL | 371 | 0,3720 | — | — | — | — |
| memgallery | rag | H3 v2 | 298 | 0,4046 | — | — | — | — |
| memgallery | rag | M1_h3 | 298 | 0,4129 | — | — | — | — |
| memgallery | rag | C1 | 298 | 0,3754 | — | — | — | — |
| memgallery | rag | FULL | 298 | 0,4165 | — | — | — | — |

## 4. Famílias pré-registradas (G1–G5, factuais e descritivos)

### G1 — Tese (`FULL − H3 v2`, `rag`, Holm sobre 3)
| A − B | Benchmark | Modo | Grupo | n | Média A | Média B | Diferença | IC 95 % | IC 95 % dois níveis | p perm | p Holm | Classe | IC 90 % | V/D/E |
|---|---|---|---|---:|---:|---:|---:|---|---|---:|---:|---|---|---|
| FULL − H3 v2 | emembench | rag | todas | 650 | 0,2372 | 0,1510 | **+0,0862** | [+0,0552; +0,1171] | [+0,0529; +0,1196] | 1,00e-04 | 0,0003 | melhor | [+0,0602; +0,1124] | 87/30/533 |
| FULL − H3 v2 | memeye | rag | todas | 371 | 0,3720 | 0,3686 | **+0,0034** | [-0,0303; +0,0357] | [-0,0397; +0,0514] | 0,8734 | 1,0000 | equivalente | [-0,0249; +0,0310] | 103/101/167 |
| FULL − H3 v2 | memgallery | rag | todas | 298 | 0,4165 | 0,4046 | **+0,0119** | [-0,0319; +0,0566] | [-0,0558; +0,0875] | 0,5935 | 1,0000 | inconclusivo | [-0,0253; +0,0492] | 100/88/110 |

### G2 — Segurança (`FULL − H3 v2`, EMemBench `full`)
| A − B | Benchmark | Modo | Grupo | n | Média A | Média B | Diferença | IC 95 % | IC 95 % dois níveis | p perm | p Holm | Classe | IC 90 % | V/D/E |
|---|---|---|---|---:|---:|---:|---:|---|---|---:|---:|---|---|---|
| FULL − H3 v2 | emembench | full | todas | 650 | 0,1619 | 0,1475 | **+0,0144** | [-0,0123; +0,0415] | [-0,0346; +0,0637] | 0,3067 | 0,3067 | equivalente | [-0,0082; +0,0370] | 46/40/564 |

### G3 — Busca híbrida (`M1_h3 − H3 v2`, `rag`, Holm sobre 3)
| A − B | Benchmark | Modo | Grupo | n | Média A | Média B | Diferença | IC 95 % | IC 95 % dois níveis | p perm | p Holm | Classe | IC 90 % | V/D/E |
|---|---|---|---|---:|---:|---:|---:|---|---|---:|---:|---|---|---|
| M1_h3 − H3 v2 | emembench | rag | todas | 650 | 0,1804 | 0,1510 | **+0,0294** | [+0,0038; +0,0557] | [-0,0082; +0,0673] | 0,0303 | 0,0606 | inconclusivo | [+0,0066; +0,0516] | 50/31/569 |
| M1_h3 − H3 v2 | memeye | rag | todas | 371 | 0,4090 | 0,3686 | **+0,0404** | [+0,0135; +0,0674] | [+0,0067; +0,0759] | 0,0035 | 0,0105 | melhor | [+0,0182; +0,0633] | 97/64/210 |
| M1_h3 − H3 v2 | memgallery | rag | todas | 298 | 0,4129 | 0,4046 | **+0,0083** | [-0,0253; +0,0428] | [-0,0350; +0,0569] | 0,6270 | 0,6270 | equivalente | [-0,0199; +0,0375] | 79/91/128 |

### G4 — Atribuição (`FULL − C1`, `rag`, Holm sobre 3)
| A − B | Benchmark | Modo | Grupo | n | Média A | Média B | Diferença | IC 95 % | IC 95 % dois níveis | p perm | p Holm | Classe | IC 90 % | V/D/E |
|---|---|---|---|---:|---:|---:|---:|---|---|---:|---:|---|---|---|
| FULL − C1 | emembench | rag | todas | 650 | 0,2372 | 0,1914 | **+0,0458** | [+0,0162; +0,0746] | [+0,0081; +0,0853] | 0,0024 | 0,0072 | melhor | [+0,0213; +0,0704] | 67/34/549 |
| FULL − C1 | memeye | rag | todas | 371 | 0,3720 | 0,3774 | **-0,0054** | [-0,0371; +0,0263] | [-0,0466; +0,0413] | 0,7747 | 0,7747 | equivalente | [-0,0317; +0,0209] | 95/97/179 |
| FULL − C1 | memgallery | rag | todas | 298 | 0,4165 | 0,3754 | **+0,0411** | [+0,0015; +0,0821] | [-0,0207; +0,1138] | 0,0467 | 0,0934 | inconclusivo | [+0,0073; +0,0752] | 99/87/112 |

### G5 — Abstenção (EMemBench `not answerable`, Holm sobre 3)
| A − B | Benchmark | Modo | Grupo | n | Média A | Média B | Diferença | IC 95 % | IC 95 % dois níveis | p perm | p Holm | Classe | IC 90 % | V/D/E |
|---|---|---|---|---:|---:|---:|---:|---|---|---:|---:|---|---|---|
| FULL − C1 | emembench | rag | not answerable | 146 | 0,4726 | 0,3767 | **+0,0959** | [+0,0137; +0,1781] | [-0,0139; +0,2069] | 0,0355 | 0,0356 | melhor | [+0,0274; +0,1644] | 26/12/108 |
| FULL − H3 v2 | emembench | rag | not answerable | 146 | 0,4726 | 0,2945 | **+0,1781** | [+0,0959; +0,2603] | [+0,0608; +0,2887] | 1,00e-04 | 0,0003 | melhor | [+0,1096; +0,2466] | 35/9/102 |
| FULL − H3 v2 | emembench | full | not answerable | 146 | 0,3493 | 0,2397 | **+0,1096** | [+0,0274; +0,1918] | [-0,0340; +0,2657] | 0,0178 | 0,0356 | melhor | [+0,0411; +0,1781] | 28/12/106 |

### Factuais (EMemBench, não inferioridade margem −0,05, sem Holm)
| A − B | Benchmark | Modo | Grupo | n | Média A | Média B | Diferença | IC 95 % | IC 95 % dois níveis | p perm | p Holm | Classe | IC 90 % | V/D/E | Não inf. (>−0,05) |
|---|---|---|---|---:|---:|---:|---:|---|---|---:|---:|---|---|---|---|
| FULL − C1 | emembench | rag | factual | 504 | 0,1690 | 0,1377 | **+0,0313** | [+0,0022; +0,0613] | [-0,0052; +0,0664] | 0,0353 | — | melhor | [+0,0063; +0,0558] | 41/22/441 | Sim |
| FULL − H3 v2 | emembench | rag | factual | 504 | 0,1690 | 0,1094 | **+0,0595** | [+0,0273; +0,0913] | [+0,0266; +0,0946] | 0,0004 | — | melhor | [+0,0327; +0,0855] | 52/21/431 | Sim |
| FULL − H3 v2 | emembench | full | factual | 504 | 0,1076 | 0,1208 | **-0,0132** | [-0,0380; +0,0115] | [-0,0529; +0,0317] | 0,2792 | — | equivalente | [-0,0342; +0,0074] | 18/28/458 | Sim |

### Descritivos (sem Holm)
| A − B | Benchmark | Modo | Grupo | n | Média A | Média B | Diferença | IC 95 % | IC 95 % dois níveis | p perm | p Holm | Classe | IC 90 % | V/D/E |
|---|---|---|---|---:|---:|---:|---:|---|---|---:|---:|---|---|---|
| C1 − H3 v2 | emembench | rag | todas | 650 | 0,1914 | 0,1510 | **+0,0404** | [+0,0100; +0,0710] | [-0,0061; +0,0828] | 0,0099 | — | melhor | [+0,0157; +0,0664] | 65/39/546 |
| C1 − H3 v2 | memeye | rag | todas | 371 | 0,3774 | 0,3686 | **+0,0088** | [-0,0216; +0,0391] | [-0,0306; +0,0494] | 0,6198 | — | equivalente | [-0,0168; +0,0344] | 93/81/197 |
| C1 − H3 v2 | memgallery | rag | todas | 298 | 0,3754 | 0,4046 | **-0,0292** | [-0,0663; +0,0079] | [-0,0744; +0,0189] | 0,1318 | — | inconclusivo | [-0,0611; +0,0022] | 73/100/125 |
| M1_h3 − C1 | emembench | rag | todas | 650 | 0,1804 | 0,1914 | **-0,0110** | [-0,0425; +0,0201] | [-0,0459; +0,0248] | 0,5042 | — | equivalente | [-0,0377; +0,0148] | 53/60/537 |
| M1_h3 − C1 | memeye | rag | todas | 371 | 0,4090 | 0,3774 | **+0,0317** | [+0,0007; +0,0633] | [-0,0092; +0,0746] | 0,0558 | — | inconclusivo | [+0,0054; +0,0580] | 100/86/185 |
| M1_h3 − C1 | memgallery | rag | todas | 298 | 0,4129 | 0,3754 | **+0,0374** | [-0,0001; +0,0754] | [-0,0131; +0,0959] | 0,0481 | — | melhor | [+0,0057; +0,0696] | 102/84/112 |
| M1_h3 − FULL | emembench | rag | todas | 650 | 0,1804 | 0,2372 | **-0,0568** | [-0,0868; -0,0265] | [-0,0923; -0,0211] | 0,0003 | — | pior | [-0,0829; -0,0312] | 36/74/540 |
| M1_h3 − FULL | memeye | rag | todas | 371 | 0,4090 | 0,3720 | **+0,0371** | [+0,0040; +0,0714] | [-0,0059; +0,0768] | 0,0364 | — | melhor | [+0,0088; +0,0660] | 128/98/145 |
| M1_h3 − FULL | memgallery | rag | todas | 298 | 0,4129 | 0,4165 | **-0,0037** | [-0,0402; +0,0319] | [-0,0506; +0,0400] | 0,8395 | — | equivalente | [-0,0332; +0,0267] | 81/97/120 |

## 5. Placar consolidado das 3 famílias (Qwen3-VL-4B, Gemma 3 4B e Ministral-3-3B)

| Família | Contraste | Benchmark | Modo | Grupo | Qwen3-VL-4B (s1–4) | Qwen3-VL-4B (s5–8) | Gemma 3 4B (s1–4) | Ministral-3-3B (s1–4) |
|---|---|---|---|---|---|---|---|---|
| G1 | FULL − H3 v2 | emembench | rag | todas | +0,0394 [+0,0126; +0,0678], p_H=0,0189 (melhor) | +0,0338 [+0,0076; +0,0603], p_H=0,0109 (melhor) | +0,0181 [-0,0068; +0,0436], p_H=0,3408 (equivalente) | +0,0862 [+0,0552; +0,1171], p_H=0,0003 (melhor) |
| G1 | FULL − H3 v2 | memeye | rag | todas | +0,0047 [-0,0317; +0,0425], p_H=0,8338 (equivalente) | — | -0,0040 [-0,0317; +0,0243], p_H=0,8149 (equivalente) | +0,0034 [-0,0303; +0,0357], p_H=1,0000 (equivalente) |
| G1 | FULL − H3 v2 | memgallery | rag | todas | +0,0545 [+0,0115; +0,0979], p_H=0,0276 (melhor) | — | +0,0901 [+0,0418; +0,1393], p_H=0,0009 (melhor) | +0,0119 [-0,0319; +0,0566], p_H=1,0000 (inconclusivo) |
| G2 | FULL − H3 v2 | emembench | full | todas | +0,0016 [-0,0200; +0,0232], p=0,8900 (equivalente) | +0,0078 [-0,0168; +0,0323], p_H=0,5487 (equivalente) | +0,0473 [+0,0206; +0,0741], p_H=0,0006 (melhor) | +0,0144 [-0,0123; +0,0415], p_H=0,3067 (equivalente) |
| G3 | M1_h3 − H3 v2 | emembench | rag | todas | +0,0325 [+0,0041; +0,0610], p_H=0,0831 (inconclusivo) | +0,0226 [+0,0005; +0,0449], p_H=0,0537 (equivalente) | +0,0130 [-0,0088; +0,0348], p_H=0,4808 (equivalente) | +0,0294 [+0,0038; +0,0557], p_H=0,0606 (inconclusivo) |
| G3 | M1_h3 − H3 v2 | memeye | rag | todas | +0,0290 [-0,0007; +0,0586], p_H=0,0831 (inconclusivo) | — | -0,0074 [-0,0330; +0,0175], p_H=0,5874 (equivalente) | +0,0404 [+0,0135; +0,0674], p_H=0,0105 (melhor) |
| G3 | M1_h3 − H3 v2 | memgallery | rag | todas | +0,0472 [+0,0052; +0,0909], p_H=0,0831 (inconclusivo) | — | +0,0396 [-0,0055; +0,0869], p_H=0,2769 (inconclusivo) | +0,0083 [-0,0253; +0,0428], p_H=0,6270 (equivalente) |
| G4 | FULL − C1 | emembench | rag | todas | +0,0373 [+0,0102; +0,0644], p=0,0085 | +0,0337 [+0,0079; +0,0601], p_H=0,0210 (melhor) | -0,0070 [-0,0310; +0,0174], p_H=1,0000 (equivalente) | +0,0458 [+0,0162; +0,0746], p_H=0,0072 (melhor) |
| G4 | FULL − C1 | memeye | rag | todas | +0,0162 [-0,0175; +0,0492], p=0,3622 | — | -0,0094 [-0,0357; +0,0175], p_H=1,0000 (equivalente) | -0,0054 [-0,0371; +0,0263], p_H=0,7747 (equivalente) |
| G4 | FULL − C1 | memgallery | rag | todas | +0,0254 [-0,0108; +0,0629], p=0,1816 | — | +0,0824 [+0,0334; +0,1311], p_H=0,0033 (melhor) | +0,0411 [+0,0015; +0,0821], p_H=0,0934 (inconclusivo) |
| G5 | FULL − C1 | emembench | rag | not answerable | +0,0753 [-0,0068; +0,1575], p=0,0937 | +0,0942 [+0,0145; +0,1739], p_H=0,0855 (inconclusivo) | +0,0342 [+0,0000; +0,0685], p_H=0,2550 (inconclusivo) | +0,0959 [+0,0137; +0,1781], p_H=0,0356 (melhor) |
| G5 | FULL − H3 v2 | emembench | rag | not answerable | +0,0616 [-0,0137; +0,1370], p=0,1739 | +0,1087 [+0,0290; +0,1884], p_H=0,0440 (melhor) | +0,0068 [-0,0342; +0,0479], p_H=1,0000 (equivalente) | +0,1781 [+0,0959; +0,2603], p_H=0,0003 (melhor) |
| G5 | FULL − H3 v2 | emembench | full | not answerable | +0,0342 [-0,0411; +0,1096], p=0,4683 | +0,0797 [+0,0000; +0,1594], p_H=0,1504 (inconclusivo) | +0,2466 [+0,1438; +0,3425], p_H=0,0003 (melhor) | +0,1096 [+0,0274; +0,1918], p_H=0,0356 (melhor) |
| factuais | FULL − C1 | emembench | rag | factual | +0,0263 [-0,0006; +0,0528], p=0,0537 | +0,0172 [-0,0072; +0,0423], p=0,1811 (equivalente) | -0,0190 [-0,0481; +0,0101], p=0,2136 (equivalente) | +0,0313 [+0,0022; +0,0613], p=0,0353 (melhor) |
| factuais | FULL − H3 v2 | emembench | rag | factual | +0,0330 [+0,0054; +0,0609], p=0,0188 | +0,0133 [-0,0122; +0,0395], p=0,3165 (equivalente) | +0,0213 [-0,0085; +0,0510], p=0,1669 (inconclusivo) | +0,0595 [+0,0273; +0,0913], p=0,0004 (melhor) |
| factuais | FULL − H3 v2 | emembench | full | factual | -0,0078 [-0,0254; +0,0099], p=0,4379 | -0,0118 [-0,0351; +0,0111], p=0,3282 (equivalente) | -0,0105 [-0,0259; +0,0043], p=0,1789 (equivalente) | -0,0132 [-0,0380; +0,0115], p=0,2792 (equivalente) |

## 6. Caminho para publicação positiva (sem violar o pré-registro)

Com a replicação positiva no **Ministral-3-3B-Instruct-2512-4bit** — que cumpre integralmente os quatro critérios pré-registrados de `DESENHO_VLM3.md` e resolve o desempate a favor da tese (**2 de 3 famílias independentes**: Qwen3-VL-4B em seeds 1–4 e 5–8 + Ministral-3-3B; zero regressões nas 3 famílias e 3 benchmarks; segurança mantida em `full` nas 3 famílias) — **não é necessário abrir outra rodada de engenharia antes de publicar**. O conjunto empírico atual já sustenta uma contribuição positiva, honesta e metodologicamente forte para a *Information Fusion*:

1. **Consolidar o achado positivo cross-family no manuscrito (sem alterar critérios):** integrar a replicação VLM 3 (Ministral-3-3B) como desempate pré-registrado — ganho primário de `FULL` sobre `H3 v2` em EMemBench `rag` em 2 de 3 famílias (`+0,0394`/`+0,0338` no Qwen3-VL-4B e `+0,0862` no Ministral-3-3B, com IC de dois níveis excluindo zero: `[+0,0529; +0,1196]`), ganho sobre `C1` em EMemBench `rag` em 2 de 3 famílias (`+0,0337` Qwen3 s5–8 e `+0,0458` Ministral-3-3B, IC dois níveis `[+0,0081; +0,0853]`), ganho sobre `H3 v2` em Mem-Gallery `rag` em 2 de 3 famílias (`+0,0545` Qwen3 e `+0,0901` Gemma 3 4B) e replicação completa da abstenção (G5) no Ministral-3-3B (`+0,0959` vs `C1` e `+0,1781` vs `H3 v2` em NA, com melhoria simultânea nas factuais).
2. **Opcional (somente se desejado após revisão do grupo FUNCEME/UNIFOR):** rodada enxuta pré-registrada em **EMemBench seeds 5–8** no Ministral-3-3B (`H3 v2`, `C1`, `FULL` em `rag` e `H3 v2`, `FULL` em `full`; ~4 h) sob a mesma hipótese de confirmação fora da amostra (`FULL − H3 v2 rag > 0`, `p < 0,05`, e abstenção NA > 0 com não inferioridade factual sob orçamento ≥ 40 %).
