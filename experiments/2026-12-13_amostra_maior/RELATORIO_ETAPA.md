# Relatório da etapa — amostra maior: H2 v4 contra H3 v2 (13/12/2026)

Análise pré-registrada na seção 6 do `DESENHO.md` (commit `894e845`, 12/12 22:28 Fortaleza), executada só com predições e métricas salvas (sem modelo, sem inferência, sem custo). Rodada T1 terminou em 13/12 09:37 e T2 em 15:43 (Fortaleza), todas as execuções com rc=0; o Mac mini reiniciou às 13:22 e o driver foi retomado às 13:48 sem perder execuções concluídas (a `memeye/full_context` foi refeita do zero). **O T3 opcional ainda está rodando e não entra aqui.**
Scripts: `analise_significancia.py` (cálculos) e `gerar_relatorio.py` (tabelas). Números brutos: `analise_significancia.json`. Todas as tabelas completas: `TABELAS.md`.

## Resposta curta
1. **H2 v4 não é melhor que H3 v2 em nenhum dos 6 testes primários** (Holm sobre os 6; todos os p ajustados ≥ 0,249). Classificação pelo critério do desenho: **3 equivalentes** (EMemBench rag, MemEye rag, MemEye full: IC 95 % dentro de ±0,05) e **3 inconclusivos** (EMemBench full, Mem-Gallery rag, Mem-Gallery full). Nenhum "melhor" e nenhum "pior" na família primária.
2. **No agregado pré-registrado dos 3 benchmarks, no modo full, H2 v4 é pior que H3 v2**: média padronizada −0,082 [−0,136; −0,029], p = 0,002, Holm (2 modos) 0,005; meta-análise de efeitos aleatórios −0,026 [−0,044; −0,009], p = 0,003; os três benchmarks têm sinal negativo (−0,028 / −0,018 / −0,036). No modo rag não há diferença (+0,009 [−0,013; +0,030], p = 0,42). O IC em dois níveis (agrupando por episódio/tarefa/cenário) continua excluindo zero no full ([−0,149; −0,014], padronizado), mas é bem mais largo.
3. **H3 não foi refutada.** A sumarização de custo igual alcança a mesma acurácia da H2 v4 no modo rag e é igual ou melhor no modo full. A tese de que o replay priorizado por surpresa supera a sumarização simples **não tem apoio** nestes dados.
4. **H2 (menos memória e mais acurácia) não se sustenta.** A redução de memória ≥ 40 % é cumprida (40,3 % / 41,8 % / 44,2 %), mas a H3 v2 faz o mesmo (40,1 % / 43,4 % / 47,0 %), e a H2 v4 fica abaixo da Fase 1 (sem compressão) em todos os 12 contrastes, significativamente em 8 deles (Holm sobre 12).

## 1. Verificações
- **Contagens:** EMemBench 650 em todos os sistemas (seed 1: 161 das rodadas anteriores, nas mesmas pastas de H2 v4 `2026-12-12_h2v4_sono`, H3 v2 `2026-12-11_h3_sumarizacao` e Fase 1 `2026-12-11_baselines_zero`; seeds 2–4: 162 + 165 + 162 aqui); MemEye 371; Mem-Gallery 298. `full_context`: EMemBench 650, MemEye 96 e Mem-Gallery 60 (subconjuntos pré-registrados). Chaves de pareamento: (seed, id, dificuldade) no EMemBench e (tarefa, qa_index) nos outros; os conjuntos de perguntas são idênticos entre sistemas (verificado).
- **Orçamento** (`budget_ok` verdadeiro em todos os cenários/episódios da H2 v4): memória guardada ≤ ⌊0,6·T_full⌋ em todas as memórias, de ambos os sistemas; mesmas chamadas de legenda que a H3 (738 / 438 / 189); chamadas de consolidação da H2 v4 ≤ teto da H3 (62/62, 227/236, 88/88); tokens gerados com as linhas-chave ≤ teto da H3 (14 931 ≤ 15 393; 54 208 ≤ 57 606; 48 420 ≤ 52 837).
- **Redução de memória** (tokens guardados / T_full): H2 v4 16 191/27 137 = 40,3 % (EMemBench), 63 351/108 924 = 41,8 % (MemEye), 51 354/92 050 = 44,2 % (Mem-Gallery); H3 v2 40,1 %, 43,4 %, 47,0 %; Fase 1 0 %.
- **Reprodutibilidade:** as perguntas antigas reexecutadas dão predições idênticas para H2 v4 (MemEye 32/32, Mem-Gallery 40/40) e H3 v2 no MemEye (32/32). **Exceção:** H3 v2 no Mem-Gallery coincide em só 17–18 de 40; as notas foram regeradas (a H3 do Mem-Gallery antes vinha da pasta `v1`; causa da diferença não confirmada) e o F1 nas 40 perguntas antigas caiu de 0,443 para 0,412 (rag) e de 0,449 para 0,428 (full). Isso favorece a H2 v4 nos testes do Mem-Gallery, e mesmo assim eles ficam inconclusivos.

## 2. Tabela consolidada (média da métrica principal)

| Benchmark | Modo | H2 v4 (sono) | H3 v2 (sumarização) | dense_rag | full_context | Memória H2 v4 / H3 v2 / Fase 1 (tokens) |
|---|---|---|---|---|---|---|
| EMemBench (acurácia, n=650) | rag | 0,221 | 0,213 | 0,259 | 0,295 | 16 191 (−40,3 %) / 16 255 (−40,1 %) / 27 137 |
| EMemBench | full | 0,185 | 0,213 | 0,259 | 0,295 | idem |
| MemEye (EM sem viés, n=371; full_context n=96) | rag | 0,410 | 0,407 | 0,528 | 0,518 | 63 351 (−41,8 %) / 61 687 (−43,4 %) / 108 924 |
| MemEye | full | 0,422 | 0,440 | 0,528 | 0,518 | idem |
| Mem-Gallery (F1, n=298; full_context n=60) | rag | 0,542 | 0,518 | 0,618 | 0,575 | 51 354 (−44,2 %) / 48 786 (−47,0 %) / 92 050 |
| Mem-Gallery | full | 0,541 | 0,576 | 0,618 | 0,575 | idem |

As diferenças pareadas contra a Fase 1 respeitam os subconjuntos (seção 6 de `TABELAS.md`). Resumo (H2 v4 − baseline, Holm sobre 12): EMemBench −0,037 a −0,111; MemEye −0,060 a −0,118; Mem-Gallery −0,077 a −0,159; significativas (Holm < 0,05) 8 de 12; as 4 não significativas (EMemBench rag vs dense_rag p Holm 0,093; MemEye rag vs full_context 0,165; MemEye full vs full_context 0,093) têm diferença negativa também, com amostra menor no `full_context`. H3 v2 contra a Fase 1: 10 de 12 significativas, todas negativas.

## 3. Os 6 testes primários, H2 v4 − H3 v2 (Holm sobre os 6)

| Benchmark | Modo | N | Diferença [IC 95 %] | p perm. | p Holm (6) | TOST ±0,05: p (Holm 6) | IC 95 % em 2 níveis | DMD obs. | Classe |
|---|---|---|---|---|---|---|---|---|---|
| EMemBench | rag | 650 | +0,008 [−0,023; +0,039] | 0,600 | 1,000 | 0,004 (0,024) | [−0,046; +0,062] | 0,044 | equivalente |
| EMemBench | full | 650 | −0,028 [−0,056; −0,001] | 0,041 | 0,249 | 0,056 (0,167) | [−0,056; −0,000] | 0,039 | inconclusivo |
| MemEye | rag | 371 | +0,003 [−0,033; +0,040] | 0,914 | 1,000 | 0,005 (0,027) | [−0,043; +0,049] | 0,052 | equivalente |
| MemEye | full | 371 | −0,018 [−0,046; +0,011] | 0,233 | 0,933 | 0,016 (0,065) | [−0,058; +0,034] | 0,042 | equivalente |
| Mem-Gallery | rag | 298 | +0,024 [−0,028; +0,077] | 0,373 | 1,000 | 0,163 (0,326) | [−0,061; +0,109] | 0,075 | inconclusivo |
| Mem-Gallery | full | 298 | −0,036 [−0,073; +0,001] | 0,062 | 0,311 | 0,221 (0,326) | [−0,083; +0,020] | 0,053 | inconclusivo |

- Nenhuma diferença sobrevive à correção de Holm. O EMemBench full é o único com p nominal < 0,05 (0,041) e fica em 0,249 depois de Holm.
- O McNemar (EMemBench rag 0,634 / full 0,105) concorda. No MemEye o EM é média de 4 rotações, então o McNemar é só indicativo (rag 1,000; full 0,046 nominal). MemEye estrita: rag −0,005 (p 0,89), full −0,027 (p 0,19).
- "Equivalente" segue o critério literal do desenho (IC 95 % bootstrap pareado dentro de ±0,05). Pelo TOST com Holm sobre os 6, só EMemBench rag (0,024) e MemEye rag (0,027) ficam equivalentes; MemEye full tem p TOST 0,016 sem correção e 0,065 com. Pelo IC em dois níveis (só 4 a 8 grupos), só o MemEye rag continua dentro da margem. Leia "equivalente" como evidência a favor de efeito pequeno, não como prova com independência entre perguntas.
- A DMD observada (0,039–0,075) ficou dentro da meta de 0,05–0,08; o Mem-Gallery rag (0,075) é o único perto do limite.

## 4. Agregado e sensibilidade
- **Agregado:** ver item 2 do resumo. A família agregada tem 2 testes (rag e full) com Holm; só o full passa. O agregado não é um dos 6 primários e mistura escalas diferentes; a meta-análise (τ² = 0) dá a mesma conclusão (−0,026 no full).
- **EMemBench por episódio** (full): −0,018 / −0,036 / −0,029 / −0,028 (seeds 1–4), todos negativos; (rag): +0,062 / −0,027 / −0,042 / +0,041, sem padrão. O resultado "rag melhor" do seed 1 que motivou a ampliação não se repetiu nos outros 3 episódios.
- **Factual × "not answerable" (EMemBench):** em rag, factual +0,034 [+0,004; +0,065] a favor da H2 v4 e "not answerable" −0,082 [−0,171; +0,007]; em full, factual 0,000 [−0,027; +0,026] e "not answerable" −0,123 [−0,199; −0,048]. Ou seja, a perda da H2 v4 no full vem das perguntas sem resposta (146 de 650), não das factuais. Descritivo, sem correção, não pré-registrado.
- **Por tarefa/cenário:** efeitos heterogêneos de sinal misto (por ex. MemEye rag Outdoor_Navigation +0,116, Mem-Gallery rag Fashion +0,119 e Home_Repair −0,091), nenhum robusto a correção; τ² = 0 no agregado.
- **Cluster:** perguntas do mesmo episódio/cenário não são independentes; os ICs em dois níveis são mais largos (por exemplo MemEye full [−0,058; +0,034]) e, com 4 a 8 grupos, têm cobertura incerta. Os resultados do desenho (IC pareado por pergunta) são os pré-registrados; os agrupados são sensibilidade.

## 5. Veredito pelos critérios do desenho
- Nenhum teste primário atinge "H2 v4 melhor": **a hipótese de que H2 v4 supera H3 v2 não se confirma**.
- 3 de 6 comparações são "equivalentes" e 3 são "inconclusivas"; o agregado full indica que a H2 v4 é **ligeiramente pior** (cerca de −2,6 pontos de metapontuação, de −1,8 a −3,6 por benchmark).
- **H3 (controle de falsificação) não foi refutada; a tese central do replay por surpresa não ganha apoio.** O que o sono faz bem: corta ≥ 40 % da memória dentro do orçamento exato e a H2 v4 é reprodutível. O que não faz: nenhuma vantagem de acurácia sobre uma sumarização de mesmo custo, e perda significativa em relação à Fase 1 sem compressão.
- Limitações: um só VLM (Qwen3-VL-4B 4 bits), uma configuração por sistema, EMemBench com política aleatória semeada, `full_context` em subconjunto no MemEye e no Mem-Gallery, H3 do Mem-Gallery regerada, dependência entre perguntas do mesmo grupo, e o T3 (H2 v2 e 4 cenários extras do Mem-Gallery) ainda em curso e fora desta análise.

## 6. Arquivos
`RELATORIO_ETAPA.md` (este), `TABELAS.md`, `analise_significancia.json`, `analise_significancia.py`, `gerar_relatorio.py`.
