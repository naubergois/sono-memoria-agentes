# Notas e desvios — H2 (ciclo de sono), 11/12/2026

As 7 execuções terminaram com código 0: 6 da H2 completa e a ablação `sleep_rag_uniform`. Não houve falhas nem novas tentativas. O driver terminou às 23:31:06 (UTC-3).

1. **Orçamento cumprido.** Em todas as tarefas, `budget_ok` = True. A H2 ficou dentro dos limites da H3 v2:
   - chamadas de legenda iguais às da H3;
   - chamadas de consolidação ≤ N_cons(H3);
   - teto de tokens gerados ≤ G_cons(H3);
   - memória guardada, com cabeçalhos, ≤ ⌊0,6·T_full⌋.
   Exemplos: EMemBench 4 213 ≤ 4 346; MemEye 60 475 ≤ 65 354; Mem-Gallery 49 468 ≤ 55 230.
2. **Resultado misto.**
   - A H2 supera a H3 v2 em EMemBench `sleep_rag` (0,267 contra 0,202) e em MemEye `sleep_full` (0,414 contra 0,367; strict 0,219 contra 0,188).
   - Fica abaixo da H3 v2 em EMemBench `sleep_full` (0,211 contra 0,217), MemEye `sleep_rag` (0,375 contra 0,391; strict 0,188 contra 0,281), Mem-Gallery `sleep_rag` (F1 0,393 contra 0,443) e Mem-Gallery `sleep_full` (0,337 contra 0,449).
   - Continua abaixo dos baselines da Fase 1 em todos os casos.
   - Com estes dados, a H2 não rejeita a hipótese nula H3 de forma consistente.
3. **Sem notas de replay no EMemBench.** O agrupamento de protótipos precisou das 16 chamadas disponíveis (τ = −1,0), então não houve chamada de replay. A prioridade só mudou a divisão de tokens e as marcas `[PRIORITY]`.
4. **Ablação sem priorização (EMemBench).** 0,258 contra 0,267 com priorização. A diferença é pequena. A memória guardada ficou menor (3 942 contra 4 213), porque com pesos uniformes o modelo gerou menos texto (3 634 contra 3 907 tokens). Como não houve replay no EMemBench, a ablação testa só os pesos uniformes.
5. **Incerteza por proxy.** Medida pela taxa de palavras de hesitação, porque o `mlx-vlm generate` não expõe log-probs de forma barata.
6. **Truncamento em `sleep_full`.** No MemEye, a tarefa Cartoon_Entertainment_Companion passou de 16 000 tokens, e as 13 notas de menor prioridade foram descartadas. Nas outras tarefas e benchmarks, nada foi descartado.
7. **Carga da máquina.** Durante parte da rodada rodaram treinos de outro projeto do usuário (`run_modelos_unidades_ouro.py`), sem interferência nossa. Isso inflou alguns tempos por pergunta, por exemplo EMemBench `sleep_rag` com 6,97 s contra 3,61 s na ablação.
8. **H1.** A preservação de detalhes distintivos dentro dos protótipos é só um primeiro passo. A separação de padrões completa fica para depois.
