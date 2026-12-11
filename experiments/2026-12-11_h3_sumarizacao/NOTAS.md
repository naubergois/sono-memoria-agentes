# Notas e desvios — controle H3 (2026-12-11)

As 6 execuções terminaram com `metrics.json` e código de saída 0. Nenhuma falhou por falta de memória, então não houve nova tentativa.

1. **Leitura geral.** Nas três benchmarks, as duas variantes da sumarização ficaram abaixo de todos os baselines zero comparáveis. A única exceção é o MemEye, em que `summ_full` (0,391; strict 0,219) supera o caption-only (0,398; strict 0,188) no strict, mas fica um pouco abaixo dele no score primário. Portanto, com este orçamento, a sumarização simples não trouxe ganho de acurácia, só redução de memória. Isso fixa a régua para a H2, mas não decide a H3: ela só cai se a H2 empatar com a H3.
2. **Redução de memória abaixo de 40 %.** EMemBench: 39,1 %. MemEye: 37,9 %. Mem-Gallery: 46,8 %. O teto de 0,6 vale para o texto gerado, mas os cabeçalhos das notas (`[memory note a .. b] (datas)`) somam tokens por cima dele. A regra de orçamento **não foi alterada**. Fica registrado para o Nauber decidir se a H2 deve ser cobrada pela mesma régua ou se o teto deve incluir os cabeçalhos.
3. **Truncamento em `summ_full`.** No MemEye, a tarefa `Cartoon_Entertainment_Companion` tinha cerca de 87 notas e mais de 16 000 tokens. As 10 notas mais antigas foram descartadas, seguindo a política de orçamento de 16 000 tokens. Nas outras tarefas e benchmarks, nada foi descartado.
4. **Respostas do EMemBench fora do formato JSON.** `parsed_ok` = 135/161 (`summ_rag`) e 131/161 (`summ_full`), contra 147/161 no full-context, 131/161 no RAG denso e 67/80 no caption-only. A taxa é parecida com a dos baselines.
5. **Entrada da sumarização.** As notas são escritas a partir do texto e das legendas em cache, sem as imagens brutas.
6. **Recuperação.** `summ_rag` usa só o canal de texto (MiniLM) com top-3, porque as imagens foram descartadas. O RAG denso usa top-10 com texto e imagem.
7. **Tempo offline de legenda.** Vem do cache: é o tempo medido quando cada legenda foi gerada, na Fase 1 ou nesta rodada.
8. **Chamadas de consolidação no MemEye.** Foram 236, porque os pedaços não cruzam sessões e muitas sessões são curtas. Pela regra atual, a H2 no MemEye fica limitada a 438 chamadas de legenda + 236 de consolidação.
9. **Contexto de `summ_full`.** Limitado a 16 000 tokens, contra 32 000 na Fase 1, por causa do OOM anterior com cerca de 29 mil tokens. No Mem-Gallery rodou com `SONO_PREFILL_STEP_SIZE=512`.
