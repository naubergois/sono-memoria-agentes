# Relatório da T1 — nova tese (análise pré-registrada, DESENHO-NOVA-TESE.md §6–§7)

Rodada T1: 15/12/2026, 13:38:51 → 20:09:12 (UTC-3), 26 execuções, todas com rc = 0 (≈ 6,5 h). Análise feita em 15/12 à noite, só lendo predições e métricas salvas (sem inferência), com `analise_nt_t1.py` → `analise_nt_t1.json`. Critérios e famílias de testes são os do desenho (commit bf1d19a); nada foi mudado depois de ver os números. Código: ramo `nova-tese`, commit 70a2bfe.

## Veredito pré-registrado
**A tese (HT) é APOIADA** pelo critério do §7: (i) `FULL` é melhor que a H3 v2 em 2 dos 3 benchmarks do primário (EMemBench e Mem-Gallery, Holm < 0,05); (ii) nenhum primário é significativamente pior; (iii) EMemBench full não é pior que a H3 v2 (equivalente); (iv) `budget_ok`, contexto ≤ B_q e redução ≥ 40 % valem. Ressalvas importantes na seção "Anomalias": na EMemBench o M3 (releitura) **não atuou** (0 releituras em 650 perguntas), e o IC de dois níveis (por episódio/tarefa) dos dois primários vencedores inclui 0.

## Primários: FULL − H3 v2, rag (família de 3, Holm)
| Benchmark | Modo | FULL | H3 v2 | C0 | C1 | FULL − H3 | IC 95 % (bootstrap pareado) | p (perm.) | p Holm | Decisão |
|---|---|---|---|---|---|---|---|---|---|---|
| EMemBench (acurácia, n = 650) | rag | 0,2525 | 0,2130 | 0,2172 | 0,2152 | **+0,0394** | [+0,0126; +0,0678] | 0,0063 | **0,0189** | melhor |
| MemEye (EM sem viés, n = 371) | rag | 0,4117 | 0,4070 | 0,4137 | 0,3956 | +0,0047 | [−0,0317; +0,0425] | 0,8338 | 0,8338 | equivalente (IC ⊂ ±0,05) |
| Mem-Gallery (F1, n = 298) | rag | 0,5723 | 0,5178 | 0,5190 | 0,5469 | **+0,0545** | [+0,0115; +0,0979] | 0,0138 | **0,0276** | melhor |

Sensibilidade — IC 95 % em dois níveis (grupo = episódio/tarefa): EMemBench [−0,0019; +0,0799]; MemEye [−0,0469; +0,0609]; Mem-Gallery [−0,0057; +0,1223]. Os dois ganhos não se sustentam com essa sensibilidade (declarada como sensibilidade, não entra no critério). DMD (2,802·DP/√n): 0,040 / 0,053 / 0,062. Vitórias/derrotas: EMemBench 58/32, MemEye 96/91, Mem-Gallery 87/52.
Agregado dos 3 benchmarks (rag, secundário): permutação padronizada z = +0,090 [+0,036; +0,145], p = 0,0007; DerSimonian–Laird +0,0325 [+0,0060; +0,0590], p = 0,016.

## Secundário de segurança: EMemBench full (família de 1)
| | FULL | H3 v2 | C1 | FULL − H3 | IC 95 % | p | Decisão |
|---|---|---|---|---|---|---|---|
| EMemBench full (n = 650) | 0,2142 | 0,2125 | 0,2226 | +0,0016 | [−0,0200; +0,0232] | 0,89 | equivalente (TOST p ≈ 0) |
No modo full não há releitura (M3) e as notas são as N_idx; FULL fica praticamente igual à H3 v2.

## Secundário de abstenção (EMemBench; "not answerable" pelo gabarito, só na análise)
O pré-registro fala em Holm sobre 4 testes para `FULL`, M2 e M4 contra C0/C1; M2 e M4 isolados não fazem parte da T1. Aqui só `FULL` contra os controles disponíveis (3 testes: FULL − C0 rag, FULL − C1 rag, FULL − C1 full; Holm sobre esses 3). **Resultado parcial; a família completa depende de T2.**

| Comparação | Grupo | n | FULL | Controle | Diferença | IC 95 % | p | p Holm |
|---|---|---|---|---|---|---|---|---|
| FULL − C0, rag | not answerable | 146 | 0,6233 | 0,5000 | +0,1233 | [+0,0411; +0,2123] | 0,0086 | 0,0258 |
| FULL − C1, rag | not answerable | 146 | 0,6233 | 0,5479 | +0,0753 | [−0,0068; +0,1575] | 0,0937 | 0,1874 |
| FULL − C1, full | not answerable | 146 | 0,6164 | 0,6164 | 0,0000 | [−0,0685; +0,0685] | 1,00 | 1,00 |
| FULL − C0, rag | factual (não inferioridade, margem −0,05) | 504 | 0,1450 | 0,1353 | +0,0097 | [−0,0182; +0,0365]; IC 90 % inf. −0,0133 | 0,48 | não inferior |
| FULL − C1, rag | factual | 504 | 0,1450 | 0,1188 | +0,0263 | [−0,0006; +0,0528]; IC 90 % inf. +0,0037 | 0,054 | não inferior |
| FULL − C1, full | factual | 504 | 0,0976 | 0,1086 | −0,0109 | [−0,0271; +0,0052]; IC 90 % inf. −0,0249 | 0,23 | não inferior |

Leitura: em rag, FULL melhora a abstenção contra C0 (Holm 0,026), mas não contra C1 (Holm 0,19); em full não há diferença contra C1. Factuais: não inferior em todas as comparações. Contra a H3 v2 (descritivo): NA rag FULL 0,6233 × 0,5616 (+0,0616, p = 0,17); factuais rag +0,0330 (p = 0,019). Níveis de NA: H3 v2 0,5616, C0 0,5000, C1 0,5479, FULL 0,6233, H2 v5 0,6575 (rag). A H-M2/H-M4 não pode ser decidida só com a T1 (faltam M2 e M4 isolados).

## Controles, imposto de reserva e comparadores (descritivo)
- **Imposto da reserva (C − H3 v2, rag):** C0: EMemBench +0,0042, MemEye +0,0067, Mem-Gallery +0,0013 (todos p ≥ 0,69). C1: EMemBench +0,0022, MemEye −0,0115, Mem-Gallery +0,0292 (p = 0,075). Encolher as notas para as reservas não custou acurácia de forma detectável; C1 até sobe no Mem-Gallery.
- **FULL − controles (rag):** contra C0: EMemBench +0,0352 (p = 0,018), MemEye −0,0020 (p = 0,94), Mem-Gallery +0,0532 (p = 0,019). Contra C1: EMemBench +0,0373 (p = 0,0085), MemEye +0,0162 (p = 0,36), Mem-Gallery +0,0254 (p = 0,18). Ou seja, no Mem-Gallery o ganho de FULL sobre C1 (mesma família de notas) é menor e não significativo; parte do ganho sobre a H3 v2 pode vir da família N_idx, não dos mecanismos. A atribuição por mecanismo depende de T2/T3.
- **Comparadores (rag):** v4 0,2211 / 0,4097 / 0,5416; v5 0,2523 / 0,3854 / 0,4589; `dense_rag` 0,2585 / 0,5276 / 0,6183 (EMemBench / MemEye / Mem-Gallery). FULL ≈ v5 na EMemBench (0,2525 × 0,2523) e acima da v4/v5 no Mem-Gallery.
- **Fração do hiato H3 → `dense_rag` fechada (rag):** EMemBench 87 %, MemEye 4 %, Mem-Gallery 54 %. A H-recuperação (≥ 50 % no agregado) não é avaliada aqui como critério.

## Orçamento, contexto e custo
| Sistema | Benchmark | Modo | Tokens guardados / T_full | Redução | budget_ok | Consolidações (H3) | Tokens gerados+marcas+registro (teto G_h3) | Perguntas com contexto > B_q |
|---|---|---|---|---|---|---|---|---|
| C0 | EMemBench | rag | 30 554 / 54 274 | 43,7 % | sim | 124 (124) | 28 828 (30 786) | 0/650 |
| C0 | MemEye | rag | 58 841 / 108 924 | 46,0 % | sim | 236 (236) | 53 696 (57 606) | 0/371 |
| C0 | Mem-Gallery | rag | 46 308 / 92 050 | 49,7 % | sim | 88 (88) | 49 514 (52 837) | 0/298 |
| C1 | EMemBench | rag | 24 036 / 54 274 | 55,7 % | sim | 124 (124) | 22 314 (30 786) | 0/650 |
| C1 | MemEye | rag | 47 760 / 108 924 | 56,2 % | sim | 236 (236) | 40 819 (57 606) | 0/371 |
| C1 | Mem-Gallery | rag | 38 142 / 92 050 | 58,6 % | sim | 88 (88) | 38 468 (52 837) | 0/298 |
| FULL | EMemBench | rag | 31 960 / 54 274 | **41,1 %** | sim | 124 (124) | 24 020 (30 786) | 0/650 |
| FULL | MemEye | rag | 64 219 / 108 924 | **41,0 %** | sim | 236 (236) | 44 388 (57 606) | 0/371 |
| FULL | Mem-Gallery | rag | 52 323 / 92 050 | **43,2 %** | sim | 88 (88) | 41 676 (52 837) | 0/298 |

- FULL guardado = notas + marcas + registro + arquivo de originais. Composição do FULL: EMemBench notas 24 776 + registro 966 + marcas 740 + arquivo 6 218; MemEye 49 400 + 1 931 + 1 638 + 12 888; Mem-Gallery 39 696 + 1 654 + 1 554 + 10 973.
- Falhas de cache da referência H3 (B_q): **0** em todas as execuções.
- **Modo full (EMemBench):** B_q não é calculado pelo código no modo full (`ctx_le_Bq = null`); conferi depois, pergunta a pergunta, contra o contexto da H3 v2 full: 0 de 650 perguntas com contexto maior que o da H3, em FULL e em C1 (contexto médio FULL 3 101 × H3 4 065). Nenhuma nota descartada por limite.
- Contexto médio (rag), FULL × B_q: EMemBench 406 × 744; MemEye 965 × 1 454; Mem-Gallery 1 245 × 1 702. Controles C0/C1 têm 3 notas e são cortados para ≤ B_q em parte das perguntas (C0: 31/97/88 perguntas aparadas).
- **Custo:** US$ 0 (tudo local). Tempo de parede T1 ≈ 6,5 h. Latência média por pergunta (rag): FULL 3,37 / 2,73 / 1,34 s × H3 v2 3,67 / 3,81 / 1,64 s (EMemBench / MemEye / Mem-Gallery); full EMemBench FULL 5,46 s × H3 6,07 s.

## Uso dos mecanismos (descritivo, FULL)
| | EMemBench rag | EMemBench full | MemEye rag | Mem-Gallery rag |
|---|---|---|---|---|
| Perguntas com linha de evidência (M2/M4) | 183/650 | 183/650 | 34/371 | 47/298 |
| … "visto mas não mantido nas notas" (M2) | 183 | 183 | 25 | 42 |
| … "no record of" (M2) | 0 | 0 | 0 | 0 |
| … verificação de fonte (M4) | 0 | 0 | 9 | 5 |
| Perguntas com releitura de originais (M3) | **0** | — | 228/371 | 222/298 |
| Originais relidos (total) / com imagem | 0 / 0 | — | 422 / 110 imagens | 629 / 0 imagens |
| Tarefas com registro M2 completo | 0/8 | | 0/8 | 0/4 |
| Marcas removidas por falta de espaço / linhas | 272/572 | | 765/1 467 | 909/1 578 |

## Anomalias
1. **M3 inativo na EMemBench.** Nenhuma das 650 perguntas releu um original. Reconstruí a memória FULL da EMemBench sem inferência (VLM só com tokenizador; todas as consolidações vieram do cache): em todos os 4 seeds e 2 dificuldades, **nenhum** dos originais guardados no arquivo é apontado pelas notas (ex.: seed 1: 10 arquivados, 71 apontados, interseção 0), embora sobre espaço no contexto (resíduo mediano ≈ 400 tokens; um original custa ≈ 83). Causa: os ponteiros são os ids **citados** nas linhas da nota, e o arquivo guarda justamente as unidades **mal cobertas** pela nota (maior lacuna de fidelidade por token), que tendem a ser as não citadas; a releitura só usa originais apontados pelas 2 notas escolhidas. É consequência da decisão de implementação "ponteiros = ids presentes no texto da nota" (README, decisão 5), não do desenho em si, que fala em ponteiros para os episódios. Efeito: o ganho da EMemBench em rag (+0,039) vem de M1, M2 e M4 (e da família N_idx), sem contribuição do M3. Não alterei nada; qualquer correção mudaria o sistema pré-registrado e precisa de decisão do dono.
2. **M3 quase sem imagens nos benchmarks de diálogo.** O arquivo guardou imagens em só 17 das 193 unidades arquivadas na MemEye e em 0 das 154 na Mem-Gallery (a seleção por lacuna/custo prefere texto, mais barato); na EMemBench foram 74 de 74, mas lá nada foi relido. A releitura de imagens (hipótese H-M3 sobre imagem) quase não ocorreu.
3. **Ponteiros por recurso léxico.** Grande parte das linhas não cita ids e recebeu ponteiro por sobreposição de palavras: 711/1 467 linhas na MemEye, 896/1 578 na Mem-Gallery, 26/572 na EMemBench (decisão de implementação).
4. **Marcas M4 removidas por orçamento.** 48 % (EMemBench), 52 % (MemEye) e 58 % (Mem-Gallery) das marcas foram retiradas para caber na reserva de 3 %; a verificação de fonte quase não disparou (0, 9 e 5 perguntas).
5. **Registro M2 nunca completo** (0 de 20 tarefas), então "no record of" nunca foi emitido; a sonda só emitiu "visto mas não mantido nas notas". Já previsto no diagnóstico offline.
6. Controles C0/C1 em rag também respeitam contexto ≤ B_q (foram aparados quando 3 notas passavam de B_q), então são comparáveis em contexto.

## Condicionais do §6 e etapas seguintes (nada foi lançado)
- `M1_h3`: **permitido** (roda sempre; ≈ 1,6 h).
- T3 e T4: **não bloqueados** — o bloqueio exige FULL pior ou equivalente à H3 v2 nos 3 benchmarks **e** C1 também; FULL foi melhor em 2 benchmarks.
- T2: permitido; T2/T3 de M2 e M4 só na EMemBench (com checagem de não piora em MemEye/Mem-Gallery só para FULL).
- FULLB (MemEye e Mem-Gallery em full, FULL e C1) "se o primário for promissor": o primário foi melhor em 2 benchmarks, então a condição é atendida pelo critério de promessa (interpretação: promissor = HT apoiada ou ganho significativo em algum benchmark).
- Antes de gastar T2–T4/FULLB, decidir se a anomalia 1 (M3 inativo na EMemBench) deve ser corrigida; corrigir depois de ver a T1 seria mudar o sistema após os resultados e exigiria nova declaração.

## Arquivos
`analise_nt_t1.py`, `analise_nt_t1.json`, `RELATORIO_T1.md`, `logs/driver.log`.
