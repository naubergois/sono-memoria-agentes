# Resultados — H2 v2 (sono com separação por sessão + linhas-chave) vs H2 v1 vs H3 v2 vs Fase 1 (2026-12-12)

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
| emembench | sleep_rag_uniform | H2 v1 | 161 | 0.258 | — | 0.086 | 0.816 | 3.61 | 3942 | 45.6 % |
| emembench | summ_full | H3 v2 | 161 | 0.217 | — | 0.098 | 0.605 | 6.31 | 4341 | 40.1 % |
| emembench | sleep_full | H2 v1 | 161 | 0.211 | — | 0.057 | 0.711 | 6.24 | 4213 | 41.8 % |
| emembench | sleep_full | H2 v2 | 161 | 0.202 | — | 0.118 | 0.474 | 6.40 | 4337 | 40.1 % |
| memeye | full_context | Fase 1 | 32 | 0.484 | 0.344 | — | — | 64.10 | 108924 | 0.0 % |
| memeye | dense_rag | Fase 1 | 32 | 0.523 | 0.375 | — | — | 8.04 | 108924 | 0.0 % |
| memeye | caption_only | Fase 1 | 32 | 0.398 | 0.188 | — | — | 59.13 | 103602 | 4.9 % |
| memeye | summ_rag | H3 v2 | 32 | 0.391 | 0.281 | — | — | 3.63 | 61687 | 43.4 % |
| memeye | sleep_rag | H2 v1 | 32 | 0.375 | 0.188 | — | — | 3.62 | 60475 | 44.5 % |
| memeye | sleep_rag | H2 v2 | 32 | 0.320 | 0.156 | — | — | 3.21 | 63250 | 41.9 % |
| memeye | sleep_rag_label | H2 v2 | 32 | 0.297 | 0.156 | — | — | 3.81 | 64172 | 41.1 % |
| memeye | summ_full | H3 v2 | 32 | 0.367 | 0.188 | — | — | 20.66 | 61687 | 43.4 % |
| memeye | sleep_full | H2 v1 | 32 | 0.414 | 0.219 | — | — | 19.44 | 60475 | 44.5 % |
| memeye | sleep_full | H2 v2 | 32 | 0.430 | 0.281 | — | — | 20.53 | 63250 | 41.9 % |
| memgallery | full_context | Fase 1 | 40 | 0.506 | — | — | — | 40.85 | 92050 | 0.0 % |
| memgallery | dense_rag | Fase 1 | 40 | 0.599 | — | — | — | 1.81 | 92050 | 0.0 % |
| memgallery | summ_rag | H3 v2 (= v1) | 40 | 0.443 | — | — | — | 1.83 | 48989 | 46.8 % |
| memgallery | sleep_rag | H2 v1 | 40 | 0.393 | — | — | — | 1.68 | 49468 | 46.3 % |
| memgallery | sleep_rag | H2 v2 | 40 | 0.410 | — | — | — | 1.35 | 51366 | 44.2 % |
| memgallery | sleep_rag_label | H2 v2 | 40 | 0.200 | — | — | — | 1.42 | 54162 | 41.2 % |
| memgallery | sleep_rag_defaultprompt | H2 v2 | 40 | 0.402 | — | — | — | 1.67 | 51366 | 44.2 % |
| memgallery | summ_full | H3 v2 (= v1) | 40 | 0.449 | — | — | — | 10.11 | 48989 | 46.8 % |
| memgallery | sleep_full | H2 v1 | 40 | 0.337 | — | — | — | 10.25 | 49468 | 46.3 % |
| memgallery | sleep_full | H2 v2 | 40 | 0.368 | — | — | — | 10.18 | 51366 | 44.2 % |

Mem-Gallery: F1 (fórmula oficial). MemEye: EM de múltipla escolha com viés removido (4 rotações); strict = todas certas. EMemBench: acc oficial; factual = ouro com resposta (n=123), not-answerable = ouro "not answerable" (n=38).

## Conformidade de orçamento (H2 v2 contra a referência H3 do mesmo benchmark/variante)

| Benchmark | Execução | Fase | Tokens guardados ≤ ⌊0,6·T_full⌋ | Chamadas de legenda (= H3) | Chamadas de consolidação ≤ H3 | Tokens gerados (teto) ≤ teto H3 | budget_ok (assert) | Tokens de linhas-chave | Protótipos + replay |
|---|---|---|---|---|---|---|---|---|---|
| emembench | sleep_rag | H2 v1 | 4213 ≤ 4346 sim | 197 / 197 sim | 16 ≤ 16 sim | 3997 ≤ 4117 sim | True | — | 16 + 0 |
| emembench | sleep_rag | H2 v2 | 4337 ≤ 4346 sim | 197 / 197 sim | 16 ≤ 16 sim | 2431 ≤ 4117 sim | True | 1566 | 16 + 0 |
| emembench | sleep_rag_uniform | H2 v1 | 3942 ≤ 4346 sim | 197 / 197 sim | 16 ≤ 16 sim | 3997 ≤ 4117 sim | True | — | 16 + 0 |
| emembench | sleep_full | H2 v1 | 4213 ≤ 4346 sim | 197 / 197 sim | 16 ≤ 16 sim | 3997 ≤ 4117 sim | True | — | 16 + 0 |
| emembench | sleep_full | H2 v2 | 4337 ≤ 4346 sim | 197 / 197 sim | 16 ≤ 16 sim | 2431 ≤ 4117 sim | True | 1566 | 16 + 0 |
| memeye | sleep_rag | H2 v1 | 60475 ≤ 65354 sim | 438 / 438 sim | 205 ≤ 236 sim | 55302 ≤ 57606 sim | True | — | 157 + 48 |
| memeye | sleep_rag | H2 v2 | 63250 ≤ 65354 sim | 438 / 438 sim | 227 ≤ 236 sim | 37732 ≤ 57606 sim | True | 18078 | 227 + 0 |
| memeye | sleep_rag_label | H2 v2 | 64172 ≤ 65354 sim | 438 / 438 sim | 198 ≤ 236 sim | 36101 ≤ 57606 sim | True | 19124 | 150 + 48 |
| memeye | sleep_full | H2 v1 | 60475 ≤ 65354 sim | 438 / 438 sim | 205 ≤ 236 sim | 55302 ≤ 57606 sim | True | — | 157 + 48 |
| memeye | sleep_full | H2 v2 | 63250 ≤ 65354 sim | 438 / 438 sim | 227 ≤ 236 sim | 37732 ≤ 57606 sim | True | 18078 | 227 + 0 |
| memgallery | sleep_rag | H2 v1 | 49468 ≤ 55230 sim | 189 / 189 sim | 88 ≤ 88 sim | 51442 ≤ 55196 sim | True | — | 66 + 22 |
| memgallery | sleep_rag | H2 v2 | 51366 ≤ 55230 sim | 189 / 189 sim | 88 ≤ 88 sim | 34847 ≤ 55196 sim | True | 17356 | 88 + 0 |
| memgallery | sleep_rag_label | H2 v2 | 54162 ≤ 55230 sim | 189 / 189 sim | 88 ≤ 88 sim | 33860 ≤ 55196 sim | True | 17582 | 66 + 22 |
| memgallery | sleep_rag_defaultprompt | H2 v2 | 51366 ≤ 55230 sim | 189 / 189 sim | 88 ≤ 88 sim | 34847 ≤ 55196 sim | True | 17356 | 88 + 0 |
| memgallery | sleep_full | H2 v1 | 49468 ≤ 55230 sim | 189 / 189 sim | 88 ≤ 88 sim | 51442 ≤ 55196 sim | True | — | 66 + 22 |
| memgallery | sleep_full | H2 v2 | 51366 ≤ 55230 sim | 189 / 189 sim | 88 ≤ 88 sim | 34847 ≤ 55196 sim | True | 17356 | 88 + 0 |

Orçamento de consulta: mesmas 3 notas recuperadas (rag) ou todas as notas (full), contexto de 16k; vizinho da mesma sessão só muda os candidatos, não o número de notas.

## Diagnósticos de memória

| Benchmark | Execução | Fase | Rodadas com imagem cujo id ficou na nota | Cobertura média da evidência (todas as notas) | Nota de evidência no contexto (rag, só perguntas com pista) |
|---|---|---|---|---|---|
| memeye | summ_rag | H3 v2 | 430/438 (98 %) | 0.771 | 0.594 |
| memeye | sleep_rag | H2 v1 | 52/438 (12 %) | 0.700 | 0.781 |
| memeye | sleep_rag | H2 v2 | 436/438 (100 %) | 0.767 | 0.594 |
| memeye | sleep_rag_label | H2 v2 | 372/438 (85 %) | 0.710 | 0.844 |
| memeye | summ_full | H3 v2 | 430/438 (98 %) | 0.771 | — |
| memeye | sleep_full | H2 v1 | 52/438 (12 %) | 0.700 | — |
| memeye | sleep_full | H2 v2 | 436/438 (100 %) | 0.767 | — |
| memgallery | summ_rag | H3 v2 (= v1) | 184/189 (97 %) | 0.800 | 0.800 |
| memgallery | sleep_rag | H2 v1 | 70/189 (37 %) | 0.614 | 0.857 |
| memgallery | sleep_rag | H2 v2 | 189/189 (100 %) | 0.808 | 0.629 |
| memgallery | sleep_rag_label | H2 v2 | 183/189 (97 %) | 0.746 | 0.629 |
| memgallery | sleep_rag_defaultprompt | H2 v2 | 189/189 (100 %) | 0.808 | 0.629 |
| memgallery | summ_full | H3 v2 (= v1) | 184/189 (97 %) | 0.800 | — |
| memgallery | sleep_full | H2 v1 | 70/189 (37 %) | 0.614 | — |
| memgallery | sleep_full | H2 v2 | 189/189 (100 %) | 0.808 | — |

| EMemBench | Execução | Fase | Passos cuja ação está numa nota que contém o passo | MOVE_LEFT / RIGHT / UP / DOWN nas notas | Respostas "not answerable" |
|---|---|---|---|---|---|
| emembench | summ_rag | H3 v2 | 0.817 | 8 / 15 / 15 / 15 | 77 |
| emembench | sleep_rag | H2 v1 | 0.076 | 0 / 1 / 2 / 2 | 110 |
| emembench | sleep_rag | H2 v2 | 0.919 | 18 / 33 / 23 / 37 | 68 |
| emembench | summ_full | H3 v2 | 0.817 | 8 / 15 / 15 / 15 | 96 |
| emembench | sleep_full | H2 v1 | 0.076 | 0 / 1 / 2 / 2 | 106 |
| emembench | sleep_full | H2 v2 | 0.919 | 18 / 33 / 23 / 37 | 70 |

Diagnósticos: retenção de id = rodada com `image_id` cuja nota (alguma que a contém) traz o id literal; cobertura = fração dos tokens de conteúdo das rodadas-pista (`clue`) presentes no texto de todas as notas (aproximação léxica, mesma função de `analise/features.py`); nota de evidência no contexto é calculada só sobre as perguntas com rodada-pista anotada (`clue` não vazio): 35 das 40 do Mem-Gallery e 32 do MemEye. Incluir as 5 sem pista no denominador daria 0,750 para a H2 v1 e 0,700 para a H3, os números do relatório anterior; EMemBench = dificuldade com os mesmos 197 passos da análise de erros (H2 v1/H3 reconstruídos em `analise/notes`).

## Análise: recuperação, linhas-chave, ablação e controle do prompt

Saída completa em `analise_recuperacao.txt` (script `analise_recuperacao.py`, sem geração).

**Número e tamanho das notas**

| Benchmark | Sistema | Nº notas | Tokens/nota | Episódios/nota |
|---|---|---|---|---|
| MemEye | H3 | 236 | 261 | 3,6 |
| MemEye | H2 v1 | 205 | 295 | 7,1 |
| MemEye | H2 v2 (sessão) | 236 | 268 | 3,6 |
| MemEye | H2 v2 label | 205 | 313 | 7,1 |
| Mem-Gallery | H3 | 88 | 557 | 9,0 |
| Mem-Gallery | H2 v1 | 88 | 562 | 12,7 |
| Mem-Gallery | H2 v2 (sessão) | 88 | 584 | 9,0 |
| Mem-Gallery | H2 v2 label | 88 | 615 | 12,7 |

**Hipótese (notas menores → top-3 cobre menos evidência).** No MemEye ela se sustenta em parte: o agrupamento por sessão gera 236 notas em vez de 205, e a nota de evidência aparece no top-3 em 0,594 dos casos (v1: 0,781; H3, também com 236 notas: 0,594). Quando a evidência está no contexto, a v2 acerta 0,395 (19 perguntas) contra 0,34 da v1; quando não está, a v2 cai para 0,212 (13 perguntas) contra 0,50 da v1. No full, sem recuperação, a v2 passa a v1 e a H3 (0,430 contra 0,414 e 0,367): a perda do rag é de recuperação. No Mem-Gallery o número de notas é o mesmo (88), mas a nota de evidência cai de 0,857 para 0,629 no top-3, porque cada nota cobre menos episódios (9,0 contra 12,7) e o texto das linhas-chave muda a similaridade. No full a v2 melhora sobre a v1 (0,368 contra 0,337) mas segue abaixo da H3 (0,449): ali não é só recuperação.

**Discrepância 0,750 vs 0,857 (Mem-Gallery, nota de evidência no contexto, H2 v1).** As duas contas usam a mesma definição; muda o denominador. 0,750 = 30/40 inclui as 5 perguntas sem rodada-pista anotada (`clue` vazio), contadas como falha. 0,857 = 30/35 considera só as perguntas com pista. O `results.md` agora usa só as perguntas com pista (35 no Mem-Gallery, 32 no MemEye).

**Linhas-chave e escolhas do MemEye.** As linhas-chave são 15% das palavras das notas no MemEye e 31% no Mem-Gallery. Os tokens presentes só nas linhas-chave cobrem 1–3% dos tokens da opção certa ou da errada escolhida. Nas chamadas erradas do rag, a opção errada escolhida tem mais sobreposição com o contexto na v2 (0,585) que na v1 (0,501), o que indica confusão entre alternativas parecidas, mas não aponta para as linhas-chave em si. Sem evidência de que as linhas-chave prejudiquem as escolhas; elas, porém, gastam espaço com palavras soltas.

**Ablação label (protótipos entre sessões, linhas rotuladas por sessão e data).** MemEye rag 0,297 (strict 0,156) contra 0,320 da variante por sessão; Mem-Gallery rag 0,200 contra 0,410. A label recupera mais a nota de evidência no MemEye (0,844 contra 0,594), mas mesmo assim pontua menos, e no Mem-Gallery responde "Not mentioned" em 19 das 35 perguntas respondíveis (v2 sessão: 12). Rotular por sessão não supera o agrupamento dentro da sessão.

**Controle do prompt (Mem-Gallery rag, memória v2 com o prompt padrão).** 0,402 contra 0,410 com a dica de resposta curta: o ganho sobre a v1 (0,393) vem da memória, não do prompt. A dica encurta as respostas (4,4 palavras em média contra 18,9) e aumenta "Not mentioned": 12 falsas abstenções nas 35 respondíveis (prompt padrão: 2), com F1 0,800 nas 5 perguntas "Not mentioned" (padrão: 0,600). Por pergunta, a dica é melhor em 6 e o prompt padrão em 14.

## Veredito

A H2 v2 não supera a H3 v2 de forma geral: ganha no EMemBench rag (0,248 contra 0,202) e no MemEye full (0,430 contra 0,367), empata no EMemBench full (0,202 contra 0,217) e perde no MemEye rag (0,320 contra 0,391), no Mem-Gallery rag (0,410 contra 0,443) e no Mem-Gallery full (0,368 contra 0,449). A hipótese H3 continua não refutada. Contra a H2 v1, a v2 melhora no MemEye full e no Mem-Gallery (rag e full) e piora no EMemBench e no MemEye rag. Todas as variantes continuam abaixo da Fase 1.

## Correções neutras em orçamento (sugestões, não implementadas)

1. Recuperação que usa as linhas-chave: somar à similaridade semântica uma pontuação léxica sobre ids, ações e tokens raros das linhas-chave (e sobre os ids citados na pergunta). Mantém top-3 e 16k. Ataca a perda de recuperação do MemEye rag e do Mem-Gallery rag.
2. Linhas-chave compactas e em trechos legíveis (reduzir `key_frac` de 0,35 e copiar trechos curtos da legenda em vez de palavras soltas), devolvendo espaço ao texto gerado; manter o agrupamento por sessão.
3. Não usar a dica de resposta curta como está, ou tirar dela o convite a "Not mentioned.", porque ela aumenta as falsas abstenções.
