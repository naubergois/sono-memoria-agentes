# Resultados — H2 v4 (linhas-chave v2 encurtadas antes de cortar + reforço de id + BM25 condicional) vs H2 v3 vs H2 v2 vs H2 v1 vs H3 v2 vs Fase 1 (2026-12-12)

VLM: Qwen3-VL-4B-Instruct-4bit (MLX), decodificação gulosa, local (US$ 0). Gerado por `make_results.py`. Orçamento: `../2026-12-11_h3_sumarizacao/ORCAMENTO.md` v2 / PROTOCOLO 4b. T_full = tokens da memória de contexto completo da Fase 1.

## Placar

| Benchmark | Execução | Fase | N | Score primário | Strict (MemEye) | EMem factual | EMem not-answerable | s/pergunta | Tokens guardados | Redução vs T_full |
|---|---|---|---|---|---|---|---|---|---|---|
| emembench | full_context | Fase 1 | 161 | 0.320 | — | 0.257 | 0.526 | 9.65 | 7244 | 0.0 % |
| emembench | dense_rag | Fase 1 | 161 | 0.277 | — | 0.183 | 0.579 | 4.44 | 6209 | 14.3 % |
| emembench | caption_only | Fase 1 | 80 | 0.319 | — | 0.206 | 0.684 | 26.97 | 20099 | -177.5 % |
| emembench | summ_rag | H3 v2 | 161 | 0.202 | — | 0.110 | 0.500 | 3.80 | 4341 | 40.1 % |
| emembench | sleep_rag | H2 v1 | 161 | 0.267 | — | 0.081 | 0.868 | 6.97 | 4213 | 41.8 % |
| emembench | sleep_rag | H2 v2 | 161 | 0.248 | — | 0.163 | 0.526 | 3.76 | 4337 | 40.1 % |
| emembench | sleep_rag | H2 v3 | 161 | 0.258 | — | 0.200 | 0.447 | 3.82 | 4290 | 40.8 % |
| emembench | sleep_rag | H2 v4 | 161 | 0.264 | — | 0.192 | 0.500 | 3.84 | 4337 | 40.1 % |
| emembench | sleep_rag_uniform | H2 v1 | 161 | 0.258 | — | 0.086 | 0.816 | 3.61 | 3942 | 45.6 % |
| emembench | summ_full | H3 v2 | 161 | 0.217 | — | 0.098 | 0.605 | 6.31 | 4341 | 40.1 % |
| emembench | sleep_full | H2 v1 | 161 | 0.211 | — | 0.057 | 0.711 | 6.24 | 4213 | 41.8 % |
| emembench | sleep_full | H2 v2 | 161 | 0.202 | — | 0.118 | 0.474 | 6.40 | 4337 | 40.1 % |
| emembench | sleep_full | H2 v3 | 161 | 0.159 | — | 0.078 | 0.421 | 6.42 | 4290 | 40.8 % |
| emembench | sleep_full | H2 v4 | 161 | 0.199 | — | 0.123 | 0.447 | 6.80 | 4337 | 40.1 % |
| memeye | full_context | Fase 1 | 32 | 0.484 | 0.344 | — | — | 64.10 | 108924 | 0.0 % |
| memeye | dense_rag | Fase 1 | 32 | 0.523 | 0.375 | — | — | 8.04 | 108924 | 0.0 % |
| memeye | caption_only | Fase 1 | 32 | 0.398 | 0.188 | — | — | 59.13 | 103602 | 4.9 % |
| memeye | summ_rag | H3 v2 | 32 | 0.391 | 0.281 | — | — | 3.63 | 61687 | 43.4 % |
| memeye | sleep_rag | H2 v1 | 32 | 0.375 | 0.188 | — | — | 3.62 | 60475 | 44.5 % |
| memeye | sleep_rag | H2 v2 | 32 | 0.320 | 0.156 | — | — | 3.21 | 63250 | 41.9 % |
| memeye | sleep_rag | H2 v3 | 32 | 0.375 | 0.188 | — | — | 3.49 | 59972 | 44.9 % |
| memeye | sleep_rag | H2 v4 | 32 | 0.391 | 0.250 | — | — | 3.72 | 63351 | 41.8 % |
| memeye | summ_full | H3 v2 | 32 | 0.367 | 0.188 | — | — | 20.66 | 61687 | 43.4 % |
| memeye | sleep_full | H2 v1 | 32 | 0.414 | 0.219 | — | — | 19.44 | 60475 | 44.5 % |
| memeye | sleep_full | H2 v2 | 32 | 0.430 | 0.281 | — | — | 20.53 | 63250 | 41.9 % |
| memeye | sleep_full | H2 v3 | 32 | 0.398 | 0.250 | — | — | 19.43 | 59972 | 44.9 % |
| memeye | sleep_full | H2 v4 | 32 | 0.430 | 0.250 | — | — | 23.14 | 63351 | 41.8 % |
| memgallery | full_context | Fase 1 | 40 | 0.506 | — | — | — | 40.85 | 92050 | 0.0 % |
| memgallery | dense_rag | Fase 1 | 40 | 0.599 | — | — | — | 1.81 | 92050 | 0.0 % |
| memgallery | summ_rag | H3 v2 (= v1) | 40 | 0.443 | — | — | — | 1.83 | 48989 | 46.8 % |
| memgallery | sleep_rag | H2 v1 | 40 | 0.393 | — | — | — | 1.68 | 49468 | 46.3 % |
| memgallery | sleep_rag | H2 v2 | 40 | 0.410 | — | — | — | 1.35 | 51366 | 44.2 % |
| memgallery | sleep_rag | H2 v3 | 40 | 0.358 | — | — | — | 1.79 | 47449 | 48.5 % |
| memgallery | sleep_rag | H2 v4 | 40 | 0.390 | — | — | — | 1.98 | 51354 | 44.2 % |
| memgallery | summ_full | H3 v2 (= v1) | 40 | 0.449 | — | — | — | 10.11 | 48989 | 46.8 % |
| memgallery | sleep_full | H2 v1 | 40 | 0.337 | — | — | — | 10.25 | 49468 | 46.3 % |
| memgallery | sleep_full | H2 v2 | 40 | 0.368 | — | — | — | 10.18 | 51366 | 44.2 % |
| memgallery | sleep_full | H2 v3 | 40 | 0.395 | — | — | — | 9.39 | 47449 | 48.5 % |
| memgallery | sleep_full | H2 v4 | 40 | 0.357 | — | — | — | 11.13 | 51354 | 44.2 % |

Mem-Gallery: F1 (fórmula oficial). MemEye: EM de múltipla escolha com viés removido (4 rotações); strict = todas certas. EMemBench: acc oficial; factual = ouro com resposta (n=123), not-answerable = ouro "not answerable" (n=38).

## Conformidade de orçamento (H2 v2/v3/v4 contra a referência H3 do mesmo benchmark/variante)

| Benchmark | Execução | Fase | Tokens guardados ≤ ⌊0,6·T_full⌋ | Chamadas de legenda (= H3) | Chamadas de consolidação ≤ H3 | Tokens gerados (teto) ≤ teto H3 | budget_ok (assert) | Tokens de linhas-chave | Protótipos + replay |
|---|---|---|---|---|---|---|---|---|---|
| emembench | sleep_rag | H2 v1 | 4213 ≤ 4346 sim | 197 / 197 sim | 16 ≤ 16 sim | 3997 ≤ 4117 sim | True | — | 16 + 0 |
| emembench | sleep_rag | H2 v2 | 4337 ≤ 4346 sim | 197 / 197 sim | 16 ≤ 16 sim | 2431 ≤ 4117 sim | True | 1566 | 16 + 0 |
| emembench | sleep_rag | H2 v3 | 4290 ≤ 4346 sim | 197 / 197 sim | 16 ≤ 16 sim | 2090 ≤ 4117 sim | True | 1907 | 16 + 0 |
| emembench | sleep_rag | H2 v4 | 4337 ≤ 4346 sim | 197 / 197 sim | 16 ≤ 16 sim | 2426 ≤ 4117 sim | True | 1571 | 16 + 0 |
| emembench | sleep_rag_uniform | H2 v1 | 3942 ≤ 4346 sim | 197 / 197 sim | 16 ≤ 16 sim | 3997 ≤ 4117 sim | True | — | 16 + 0 |
| emembench | sleep_full | H2 v1 | 4213 ≤ 4346 sim | 197 / 197 sim | 16 ≤ 16 sim | 3997 ≤ 4117 sim | True | — | 16 + 0 |
| emembench | sleep_full | H2 v2 | 4337 ≤ 4346 sim | 197 / 197 sim | 16 ≤ 16 sim | 2431 ≤ 4117 sim | True | 1566 | 16 + 0 |
| emembench | sleep_full | H2 v3 | 4290 ≤ 4346 sim | 197 / 197 sim | 16 ≤ 16 sim | 2090 ≤ 4117 sim | True | 1907 | 16 + 0 |
| emembench | sleep_full | H2 v4 | 4337 ≤ 4346 sim | 197 / 197 sim | 16 ≤ 16 sim | 2426 ≤ 4117 sim | True | 1571 | 16 + 0 |
| memeye | sleep_rag | H2 v1 | 60475 ≤ 65354 sim | 438 / 438 sim | 205 ≤ 236 sim | 55302 ≤ 57606 sim | True | — | 157 + 48 |
| memeye | sleep_rag | H2 v2 | 63250 ≤ 65354 sim | 438 / 438 sim | 227 ≤ 236 sim | 37732 ≤ 57606 sim | True | 18078 | 227 + 0 |
| memeye | sleep_rag | H2 v3 | 59972 ≤ 65354 sim | 438 / 438 sim | 226 ≤ 236 sim | 45794 ≤ 57606 sim | True | 10092 | 226 + 0 |
| memeye | sleep_rag | H2 v4 | 63351 ≤ 65354 sim | 438 / 438 sim | 227 ≤ 236 sim | 37530 ≤ 57606 sim | True | 18280 | 227 + 0 |
| memeye | sleep_full | H2 v1 | 60475 ≤ 65354 sim | 438 / 438 sim | 205 ≤ 236 sim | 55302 ≤ 57606 sim | True | — | 157 + 48 |
| memeye | sleep_full | H2 v2 | 63250 ≤ 65354 sim | 438 / 438 sim | 227 ≤ 236 sim | 37732 ≤ 57606 sim | True | 18078 | 227 + 0 |
| memeye | sleep_full | H2 v3 | 59972 ≤ 65354 sim | 438 / 438 sim | 226 ≤ 236 sim | 45794 ≤ 57606 sim | True | 10092 | 226 + 0 |
| memeye | sleep_full | H2 v4 | 63351 ≤ 65354 sim | 438 / 438 sim | 227 ≤ 236 sim | 37530 ≤ 57606 sim | True | 18280 | 227 + 0 |
| memgallery | sleep_rag | H2 v1 | 49468 ≤ 55230 sim | 189 / 189 sim | 88 ≤ 88 sim | 51442 ≤ 55196 sim | True | — | 66 + 22 |
| memgallery | sleep_rag | H2 v2 | 51366 ≤ 55230 sim | 189 / 189 sim | 88 ≤ 88 sim | 34847 ≤ 55196 sim | True | 17356 | 88 + 0 |
| memgallery | sleep_rag | H2 v3 | 47449 ≤ 55230 sim | 189 / 189 sim | 88 ≤ 88 sim | 42224 ≤ 55196 sim | True | 9979 | 88 + 0 |
| memgallery | sleep_rag | H2 v4 | 51354 ≤ 55230 sim | 189 / 189 sim | 88 ≤ 88 sim | 34822 ≤ 55196 sim | True | 17381 | 88 + 0 |
| memgallery | sleep_full | H2 v1 | 49468 ≤ 55230 sim | 189 / 189 sim | 88 ≤ 88 sim | 51442 ≤ 55196 sim | True | — | 66 + 22 |
| memgallery | sleep_full | H2 v2 | 51366 ≤ 55230 sim | 189 / 189 sim | 88 ≤ 88 sim | 34847 ≤ 55196 sim | True | 17356 | 88 + 0 |
| memgallery | sleep_full | H2 v3 | 47449 ≤ 55230 sim | 189 / 189 sim | 88 ≤ 88 sim | 42224 ≤ 55196 sim | True | 9979 | 88 + 0 |
| memgallery | sleep_full | H2 v4 | 51354 ≤ 55230 sim | 189 / 189 sim | 88 ≤ 88 sim | 34822 ≤ 55196 sim | True | 17381 | 88 + 0 |

Orçamento de consulta: mesmas 3 notas recuperadas (rag) ou todas as notas (full), contexto de 16k; vizinho da mesma sessão só muda os candidatos, não o número de notas.

## Diagnósticos de memória

| Benchmark | Execução | Fase | Rodadas com imagem cujo id ficou na nota | Cobertura média da evidência (todas as notas) | Nota de evidência no contexto (rag, só perguntas com pista) |
|---|---|---|---|---|---|
| memeye | summ_rag | H3 v2 | 430/438 (98 %) | 0.771 | 0.594 |
| memeye | sleep_rag | H2 v1 | 52/438 (12 %) | 0.700 | 0.781 |
| memeye | sleep_rag | H2 v2 | 436/438 (100 %) | 0.767 | 0.594 |
| memeye | sleep_rag | H2 v3 | 425/438 (97 %) | 0.729 | 0.500 |
| memeye | sleep_rag | H2 v4 | 425/438 (97 %) | 0.760 | 0.531 |
| memeye | summ_full | H3 v2 | 430/438 (98 %) | 0.771 | — |
| memeye | sleep_full | H2 v1 | 52/438 (12 %) | 0.700 | — |
| memeye | sleep_full | H2 v2 | 436/438 (100 %) | 0.767 | — |
| memeye | sleep_full | H2 v3 | 425/438 (97 %) | 0.729 | — |
| memeye | sleep_full | H2 v4 | 425/438 (97 %) | 0.760 | — |
| memgallery | summ_rag | H3 v2 (= v1) | 184/189 (97 %) | 0.800 | 0.800 |
| memgallery | sleep_rag | H2 v1 | 70/189 (37 %) | 0.614 | 0.857 |
| memgallery | sleep_rag | H2 v2 | 189/189 (100 %) | 0.808 | 0.629 |
| memgallery | sleep_rag | H2 v3 | 189/189 (100 %) | 0.754 | 0.600 |
| memgallery | sleep_rag | H2 v4 | 189/189 (100 %) | 0.807 | 0.743 |
| memgallery | summ_full | H3 v2 (= v1) | 184/189 (97 %) | 0.800 | — |
| memgallery | sleep_full | H2 v1 | 70/189 (37 %) | 0.614 | — |
| memgallery | sleep_full | H2 v2 | 189/189 (100 %) | 0.808 | — |
| memgallery | sleep_full | H2 v3 | 189/189 (100 %) | 0.754 | — |
| memgallery | sleep_full | H2 v4 | 189/189 (100 %) | 0.807 | — |

| EMemBench | Execução | Fase | Passos cuja ação está numa nota que contém o passo | MOVE_LEFT / RIGHT / UP / DOWN nas notas | Respostas "not answerable" | Perguntas "step N": nota com o passo no top-3 |
|---|---|---|---|---|---|---|
| emembench | summ_rag | H3 v2 | 0.817 | 8 / 15 / 15 / 15 | 77 | — |
| emembench | sleep_rag | H2 v1 | 0.076 | 0 / 1 / 2 / 2 | 110 | — |
| emembench | sleep_rag | H2 v2 | 0.919 | 18 / 33 / 23 / 37 | 68 | 0.180 (n=89) |
| emembench | sleep_rag | H2 v3 | 0.990 | 19 / 33 / 32 / 36 | 57 | 1.000 (n=89) |
| emembench | sleep_rag | H2 v4 | 0.924 | 12 / 27 / 26 / 29 | 61 | 1.000 (n=89) |
| emembench | summ_full | H3 v2 | 0.817 | 8 / 15 / 15 / 15 | 96 | — |
| emembench | sleep_full | H2 v1 | 0.076 | 0 / 1 / 2 / 2 | 106 | — |
| emembench | sleep_full | H2 v2 | 0.919 | 18 / 33 / 23 / 37 | 70 | — |
| emembench | sleep_full | H2 v3 | 0.990 | 19 / 33 / 32 / 36 | 73 | — |
| emembench | sleep_full | H2 v4 | 0.924 | 12 / 27 / 26 / 29 | 73 | — |

Diagnósticos: retenção de id = rodada com `image_id` cuja nota (alguma que a contém) traz o id literal; cobertura = fração dos tokens de conteúdo das rodadas-pista (`clue`) presentes no texto de todas as notas (aproximação léxica, mesma função de `analise/features.py`); nota de evidência no contexto é calculada só sobre as perguntas com rodada-pista anotada (`clue` não vazio): 35 das 40 do Mem-Gallery e 32 do MemEye. Incluir as 5 sem pista no denominador daria 0,750 para a H2 v1 e 0,700 para a H3, os números do relatório anterior; EMemBench = dificuldade com os mesmos 197 passos da análise de erros (H2 v1/H3 reconstruídos em `analise/notes`).

## Perguntas que ligaram o BM25 (H2 v4, rag)

| Benchmark | Perguntas | BM25 ligado | por id citado | só por termo raro | Score com BM25 | Score sem BM25 | Mesmas perguntas na v2: com / sem |
|---|---|---|---|---|---|---|---|
| emembench | 161 | 93 | 89 | 4 | 0.329 | 0.176 | 0.323 / 0.147 |
| memeye | 32 | 17 | 0 | 17 | 0.412 | 0.367 | 0.294 / 0.350 |
| memgallery | 40 | 36 | 0 | 36 | 0.424 | 0.092 | 0.416 / 0.358 |

Lista completa das perguntas com BM25 ligado e os termos que dispararam: `bm25_perguntas.json`.

## Linhas-chave cortadas (`diag_linhas_chave.py`, saída em `diag_linhas_chave.txt`)

| Versão | Benchmark | Episódios | Sem linha-chave | % | Notas com algum episódio sem linha | Sem linha em notas de ≤ 4 episódios |
|---|---|---|---|---|---|---|
| H2 v2 | emembench | 394 | 106 | 26.9 % | 30/32 | 0/0 |
| H2 v2 | memeye | 848 | 143 | 16.9 % | 118/236 | 85/274 |
| H2 v2 | memgallery | 788 | 3 | 0.4 % | 3/88 | 0/42 |
| H2 v3 | emembench | 394 | 36 | 9.1 % | 26/32 | 0/0 |
| H2 v3 | memeye | 848 | 359 | 42.3 % | 202/236 | 151/274 |
| H2 v3 | memgallery | 788 | 45 | 5.7 % | 31/88 | 8/42 |
| H2 v4 | emembench | 394 | 94 | 23.9 % | 30/32 | 0/0 |
| H2 v4 | memeye | 848 | 86 | 10.1 % | 75/236 | 70/274 |
| H2 v4 | memgallery | 788 | 0 | 0.0 % | 0/88 | 0/42 |

Encurtar antes de cortar reduziu os cortes no MemEye (10,1 %, contra 16,9 % na v2 e 42,3 % na v3) e zerou no Mem-Gallery. No EMemBench quase não ajudou (23,9 %, v2 26,9 %): com ~12 passos por nota, nem os prefixos `- [t=N] AÇÃO` cabem no teto do bloco.

## Comparação com a v2 e variabilidade

A v4 usa as linhas-chave e os prompts da v2, mas as notas não são idênticas: 162 das 236 notas do MemEye e 77 das 88 do Mem-Gallery têm o mesmo texto da v2; as demais mudam onde o novo teto encurtou linhas em vez de removê-las (e isso também muda o texto gerado, porque o espaço das linhas-chave sai do `max_new`). As rodadas full não usam recuperação, então as diferenças full vêm só do conteúdo: MemEye full v4 = v2 (0,430); Mem-Gallery full 0,357 contra 0,368 (por pergunta: v4 melhor em 16, pior em 12, igual em 12); EMemBench full 0,199 contra 0,202 (5 melhor, 5 pior). Essas oscilações de ~0,01–0,04 com N = 32–40 estão dentro do que uma mudança de conteúdo desse tamanho produz; não há teste de significância.

## BM25 condicional

- EMemBench: ligado em 93/161, quase sempre por id de passo citado (89); a nota do passo entra no top-3 em 1,000 das 89 perguntas "step N".
- MemEye: ligado em 17/32, sempre por termo raro; nessas perguntas a v4 faz 0,412 (v2 nas mesmas: 0,294), nas outras 0,367 (v2: 0,350).
- Mem-Gallery: ligado em 36/40; nessas a v4 faz 0,424 (v2: 0,416); nas 4 sem BM25, 0,092 (v2: 0,358) — amostra pequena demais para conclusão.

## Veredito

A H2 v4 não supera a H3 v2 de forma geral; a hipótese H3 continua não refutada, e tudo segue abaixo da Fase 1.
- Ganha da H3: EMemBench rag (0,264 contra 0,202) e MemEye full (0,430 contra 0,367).
- Empata: MemEye rag (0,391 = 0,391; strict 0,250 contra 0,281).
- Perde: EMemBench full (0,199 contra 0,217), Mem-Gallery rag (0,390 contra 0,443) e Mem-Gallery full (0,357 contra 0,449).
- Contra a H2 v2: melhora no EMemBench rag (0,248 → 0,264) e no MemEye rag (0,320 → 0,391); empata no MemEye full; fica igual ou um pouco abaixo no EMemBench full e no Mem-Gallery (rag 0,410, ou 0,402 no controle sem dica curta; full 0,368).
- A recuperação melhorou no Mem-Gallery (nota de evidência no top-3: 0,743 contra 0,629) e no EMemBench (step N 1,000), mas caiu um pouco no MemEye (0,531 contra 0,594) mesmo com menos linhas-chave cortadas.
- Redução de memória ≥ 40 % em todos: EMemBench 40,1 %, MemEye 41,8 %, Mem-Gallery 44,2 %. Todas as rodadas cumprem o orçamento (`budget_ok` = True).
