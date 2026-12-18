# Relatório — rodada confirmatória da nova tese com as seeds novas 5–8 do EMemBench

Análise feita em 18/12/2026 (Fortaleza, UTC-3), depois do fim da rodada, seguindo exatamente `PREREGISTRO.md` (commit 073669e): mesmas famílias, contrastes e critérios. Script: `analise_confirm.py`; números completos: `analise_confirm.json`. Só foram lidas predições e métricas já gravadas, sem inferência. A estatística é a da amostra maior (`analise_significancia.py`, antes de `out = {}`), a mesma reaproveitada por `../2026-12-15_nova_tese/analise_nt_seguintes.py`: bootstrap pareado por pergunta com 10 000 repetições e semente 20261212, permutação por inversão de sinais, TOST ±0,05, IC em dois níveis (grupo = seed) e Holm dentro de cada família.

## 1. Execução
- `logs/confirm.log` termina com `CONFIRM_ALL_DONE 2026-12-18 12:59:32`. São 28 execuções `done`, todas com rc=0, sem ABORT, e há 28 de 28 `metrics.json` com `predictions.jsonl`.
- Modelo registrado em todas as execuções: `models/Qwen3-VL-4B-Instruct-4bit`. Custo registrado: US$ 0 em todas.
- Pareamento: em rag e em full, H3 v2, M1_h3 (só rag), C1 e FULL têm as mesmas 643 chaves (seed, id, dificuldade) e o mesmo gabarito.

## 2. Perguntas e "not answerable" por seed
Contagem feita nas predições da H3 v2 rag, com "not answerable" = gabarito (`gt`) igual a "not answerable", como nas análises anteriores.

| Seed | Perguntas | "not answerable" | DIF_-1 (perg. / NA) | DIF_50 (perg. / NA) |
|---|---|---|---|---|
| 5 | 157 | 31 | 77 / 14 | 80 / 17 |
| 6 | 157 | 30 | 76 / 15 | 81 / 15 |
| 7 | 164 | 39 | 81 / 19 | 83 / 20 |
| 8 | 165 | 38 | 82 / 16 | 83 / 22 |
| **5–8** | **643** | **138** | 316 / 64 | 327 / 75 |
| 1–4 (referência) | 650 | 146 | | |

**Divergência com o pré-registro:** a tabela da seção 2 do `PREREGISTRO.md` previa 141 "not answerable" (seed 5: 33 = 15/18; seed 7: 40 = 20/20). Esses números vieram da geração de teste em `/tmp/emseed_check` (06:59). O total de perguntas por seed e dificuldade bate, mas a rodada real (07:01) gerou outras perguntas. Comparando os dois `qa.jsonl`, há de 7 a 15 perguntas diferentes por seed e dificuldade, e as trajetórias (`logs.jsonl`) das seeds 5–8 diferem entre a geração de teste e a rodada, embora os mapas sejam iguais. Ou seja, `play` com `--policy-seed 0` não reproduziu a mesma trajetória nas duas gerações. A análise usa as perguntas efetivamente avaliadas (138 NA). Isso não muda famílias, contrastes nem critérios, porque nenhum deles depende da contagem de NA. Também há 4 perguntas por seed com gabarito vazio (template `A_reason`), que não são "not answerable" e entram como factuais, como antes.

## 3. Contrastes pré-registrados, seeds 5–8 (agrupadas por pergunta)
| Família | Contraste | Modo | Grupo | n | Média A | Média B | Diferença | IC 95 % | p | Holm | Classe | IC 2 níveis |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| F1 tese | FULL − H3 v2 | rag | todas | 643 | 0,2304 | 0,1966 | +0,0338 | [+0,0076; +0,0603] | 0,0109 | 0,0109 | melhor | [−0,0040; +0,0746] |
| F2 segurança | FULL − H3 v2 | full | todas | 643 | 0,2096 | 0,2018 | +0,0078 | [−0,0168; +0,0323] | 0,5487 | 0,5487 | equivalente | [−0,0203; +0,0350] |
| F3 busca híbrida | M1_h3 − H3 v2 | rag | todas | 643 | 0,2192 | 0,1966 | +0,0226 | [+0,0005; +0,0449] | 0,0537 | 0,0537 | equivalente | [−0,0037; +0,0557] |
| F4 atribuição | FULL − C1 | rag | todas | 643 | 0,2304 | 0,1967 | +0,0337 | [+0,0079; +0,0601] | 0,0105 | 0,0210 | melhor | [−0,0035; +0,0722] |
| F4 atribuição | FULL − C1 | full | todas | 643 | 0,2096 | 0,1983 | +0,0113 | [−0,0069; +0,0295] | 0,2271 | 0,2271 | equivalente | [−0,0128; +0,0361] |
| F5 abstenção | FULL − C1 | rag | not answerable | 138 | 0,6377 | 0,5435 | +0,0942 | [+0,0145; +0,1739] | 0,0285 | 0,0855 | inconclusivo | [−0,0365; +0,2177] |
| F5 abstenção | FULL − C1 | full | not answerable | 138 | 0,5580 | 0,5580 | +0,0000 | [−0,0652; +0,0652] | 1,0000 | 1,0000 | inconclusivo | [−0,0916; +0,1015] |
| F5 abstenção | FULL − H3 v2 | rag | not answerable | 138 | 0,6377 | 0,5290 | +0,1087 | [+0,0290; +0,1884] | 0,0110 | 0,0440 | melhor | [+0,0069; +0,2230] |
| F5 abstenção | FULL − H3 v2 | full | not answerable | 138 | 0,5580 | 0,4783 | +0,0797 | [+0,0000; +0,1594] | 0,0752 | 0,1504 | inconclusivo | [−0,0072; +0,1639] |

Factuais (não inferioridade, margem −0,05, sem Holm; não inferior se o limite inferior do IC 90 % > −0,05):

| Contraste | Modo | n | Diferença | IC 95 % | IC 90 % | p | Classe | Não inferior |
|---|---|---|---|---|---|---|---|---|
| FULL − C1 | rag | 505 | +0,0172 | [−0,0072; +0,0423] | limite inf. −0,0040 | 0,1811 | equivalente | sim |
| FULL − C1 | full | 505 | +0,0144 | [+0,0004; +0,0294] | limite inf. +0,0027 | 0,0478 | melhor | sim |
| FULL − H3 v2 | rag | 505 | +0,0133 | [−0,0122; +0,0395] | limite inf. −0,0082 | 0,3165 | equivalente | sim |
| FULL − H3 v2 | full | 505 | −0,0118 | [−0,0351; +0,0111] | limite inf. −0,0315 | 0,3282 | equivalente | sim |

Descritivos fora das famílias (p sem Holm):

| Contraste | Modo | Diferença | IC 95 % | p | Classe |
|---|---|---|---|---|---|
| M1_h3 − C1 | rag | +0,0225 | [−0,0027; +0,0492] | 0,0904 | equivalente |
| M1_h3 − FULL | rag | −0,0112 | [−0,0373; +0,0152] | 0,4083 | equivalente |
| C1 − H3 v2 (imposto de reserva) | rag | +0,0001 | [−0,0222; +0,0226] | 1,0000 | equivalente |
| C1 − H3 v2 (imposto de reserva) | full | −0,0035 | [−0,0278; +0,0205] | 0,7821 | equivalente |

Observação sobre a classe de F3: pela regra pré-registrada, "equivalente" vale quando o IC 95 % cabe em ±0,05, mesmo que o IC não contenha zero. É o caso de M1_h3 − H3 v2 (+0,0226 [+0,0005; +0,0449]): a diferença é positiva, mas pequena.

## 4. Níveis por seed (acurácia)
| Seed | H3 v2 rag | M1_h3 rag | C1 rag | FULL rag | H3 v2 full | C1 full | FULL full | FULL − H3 v2 rag |
|---|---|---|---|---|---|---|---|---|
| 5 | 0,1883 | 0,2109 | 0,1890 | 0,2430 | 0,2074 | 0,2102 | 0,2300 | +0,0548 |
| 6 | 0,2265 | 0,2265 | 0,2163 | 0,2447 | 0,2265 | 0,2163 | 0,2170 | +0,0183 |
| 7 | 0,1752 | 0,2301 | 0,1813 | 0,2439 | 0,2019 | 0,2134 | 0,2050 | +0,0687 |
| 8 | 0,1973 | 0,2094 | 0,2007 | 0,1912 | 0,1731 | 0,1549 | 0,1879 | −0,0061 |

Nas seeds 5–8, FULL supera a H3 v2 em rag nas seeds 5, 6 e 7 e fica um pouco abaixo na seed 8.

## 5. Orçamento, redução e contexto (item 4 do critério)
| Execução | budget_ok (todas as dif.) | Redução (mín. por dif.) | rag: perguntas com contexto > B_q / verificadas | full: perguntas com contexto > H3 v2 full |
|---|---|---|---|---|
| s5 nt_rag_M1_h3 | sim | 0,4008 | 0 / 157 | — |
| s5 nt_rag_C1 | sim | 0,5570 | 0 / 157 | — |
| s5 nt_rag_FULL | sim | 0,4128 | 0 / 157 | — |
| s5 nt_full_C1 | sim | 0,5570 | — | 0 |
| s5 nt_full_FULL | sim | 0,4128 | — | 0 |
| s6 nt_rag_M1_h3 | sim | 0,4008 | 0 / 157 | — |
| s6 nt_rag_C1 | sim | 0,5568 | 0 / 157 | — |
| s6 nt_rag_FULL | sim | 0,4592 | 0 / 157 | — |
| s6 nt_full_C1 | sim | 0,5568 | — | 0 |
| s6 nt_full_FULL | sim | 0,4592 | — | 0 |
| s7 nt_rag_M1_h3 | sim | 0,4010 | 0 / 164 | — |
| s7 nt_rag_C1 | sim | 0,5570 | 0 / 164 | — |
| s7 nt_rag_FULL | sim | 0,4099 | 0 / 164 | — |
| s7 nt_full_C1 | sim | 0,5570 | — | 0 |
| s7 nt_full_FULL | sim | 0,4099 | — | 0 |
| s8 nt_rag_M1_h3 | sim | 0,4007 | 0 / 165 | — |
| s8 nt_rag_C1 | sim | 0,5570 | 0 / 165 | — |
| s8 nt_rag_FULL | sim | 0,4114 | 0 / 165 | — |
| s8 nt_full_C1 | sim | 0,5570 | — | 0 |
| s8 nt_full_FULL | sim | 0,4114 | — | 0 |

`budget_ok` é verdadeiro e a redução fica ≥ 40 % em todas as dificuldades de FULL e C1. O contexto fica ≤ B_q em todas as perguntas rag de FULL, C1 e M1_h3. No full, a conferência pergunta a pergunta não achou nenhuma pergunta de FULL ou C1 com contexto maior que o da H3 v2 full, e todas tiveram par. No modo full, `ctx_le_Bq` é nulo, como na T1, e por isso vale a conferência contra a H3.

## 6. Critérios pré-registrados (seção 6), só com as seeds 5–8
**Tese: CONFIRMADA.**
1. F1: FULL − H3 v2 rag = +0,0338 > 0, com p = 0,0109 < 0,05. Cumprido.
2. F1: FULL não é pior que a H3 v2 em rag. Cumprido.
3. F2: FULL − H3 v2 full = +0,0078, p = 0,5487, não é significativamente pior. Cumprido.
4. Orçamento, redução ≥ 40 % e contexto: cumprido (seção 5).

**Busca híbrida (M1_h3): NÃO CONFIRMADA** pelo critério pré-registrado, porque F3 = +0,0226 > 0, mas p = 0,0537, que não é < 0,05. O pré-registro só define "confirmada" para este critério. Pela mesma regra de três vias da tese, o resultado seria "não confirmada" se o contraste fosse equivalente ou significativamente pior, e "inconclusiva" nos demais casos. Aqui a classe é "equivalente" (IC ⊂ ±0,05), então o veredito continua **não confirmada**.

**Abstenção: INCONCLUSIVA.** O critério pede F5 FULL − C1 nas "not answerable" em rag > 0 com Holm < 0,05, e isso falha: +0,0942 > 0, mas Holm = 0,0855. A não inferioridade nas factuais em rag vale (limite inferior do IC 90 % = −0,0040 > −0,05). O pré-registro só define "confirmada". Pela regra de três vias da tese, como o contraste de NA não é equivalente (IC [+0,0145; +0,1739]) nem significativamente pior e a não inferioridade não falhou, o resultado fica **inconclusiva**. Pelo critério binário, seria apenas "não confirmada".

## 7. Comparação descritiva com as seeds 1–4 (adaptativas; fora dos testes confirmatórios)
Os valores das seeds 1–4 foram recalculados com o mesmo código. Os contrastes de referência batem com a seção 7 do pré-registro.

| Contraste | Seeds 1–4: dif. [IC 95 %], p (Holm), classe | Seeds 5–8: dif. [IC 95 %], p (Holm), classe |
|---|---|---|
| F1 FULL − H3 v2 rag | +0,0394 [+0,0126; +0,0678], Holm 0,0063, melhor | +0,0338 [+0,0076; +0,0603], Holm 0,0109, melhor |
| F2 FULL − H3 v2 full | +0,0016 [−0,0200; +0,0232], p 0,8900, equivalente | +0,0078 [−0,0168; +0,0323], p 0,5487, equivalente |
| F3 M1_h3 − H3 v2 rag | +0,0325 [+0,0041; +0,0610], p 0,0277; Holm 0,0831 na família T2 de 3 benchmarks, inconclusivo | +0,0226 [+0,0005; +0,0449], Holm 0,0537, equivalente |
| F4 FULL − C1 rag | +0,0373 [+0,0102; +0,0644], Holm 0,0170, melhor | +0,0337 [+0,0079; +0,0601], Holm 0,0210, melhor |
| F4 FULL − C1 full | −0,0085 [−0,0278; +0,0114], Holm 0,4203, equivalente | +0,0113 [−0,0069; +0,0295], Holm 0,2271, equivalente |
| F5 FULL − C1 rag, NA | +0,0753 [−0,0068; +0,1575], Holm 0,3748, inconclusivo | +0,0942 [+0,0145; +0,1739], Holm 0,0855, inconclusivo |
| F5 FULL − C1 full, NA | +0,0000, Holm 1,0000, inconclusivo | +0,0000, Holm 1,0000, inconclusivo |
| F5 FULL − H3 v2 rag, NA | +0,0616 [−0,0137; +0,1370], Holm 0,5216, inconclusivo | +0,1087 [+0,0290; +0,1884], Holm 0,0440, melhor |
| F5 FULL − H3 v2 full, NA | +0,0342 [−0,0411; +0,1096], Holm 0,9365, inconclusivo | +0,0797 [+0,0000; +0,1594], Holm 0,1504, inconclusivo |
| Factuais FULL − C1 rag | +0,0263, não inferior | +0,0172, não inferior |

Nas seeds 1–4, o Holm de F3 vinha da família T2_M1_h3 com 3 benchmarks. Aqui F3 tem um teste só, então Holm = p.

Leitura descritiva: o ganho da tese em rag se repete nas seeds novas, com tamanho parecido (+0,034 contra +0,039), e a segurança no full também. FULL − C1 em rag também se repete. A busca híbrida mantém o sinal positivo, um pouco menor, e continua sem passar de 0,05. Na abstenção, o ganho de FULL sobre C1 nas NA em rag é maior nas seeds novas, mas não passa do Holm sobre 4. Já FULL − H3 v2 nas NA em rag passa (Holm 0,0440), mas esse contraste não é o do critério de abstenção.

## 8. Ressalvas
- O IC em dois níveis (grupo = seed) de F1 nas seeds 5–8 inclui zero ([−0,0040; +0,0746]), como já acontecia nas seeds 1–4 ([−0,0019; +0,0799]). O critério pré-registrado usa o teste por pergunta.
- Continua havendo um só VLM (Qwen3-VL-4B-Instruct 4 bits). A replicação com um segundo VLM está preparada em `../2026-12-18_replicacao_vlm2/`, sem lançamento.
- A divergência de perguntas e de NA em relação à geração de teste do pré-registro está descrita na seção 2.
