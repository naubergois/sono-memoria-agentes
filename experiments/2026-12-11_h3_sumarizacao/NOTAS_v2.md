# Notas — H3 v2 (teto de 0,6 com cabeçalhos incluídos), 11/12/2026

As 4 reexecuções (EMemBench e MemEye, `summ_rag` e `summ_full`) terminaram com código 0, sem falhas e sem novas tentativas. O driver terminou às 21:31:30 (UTC-3).

1. **Regra cumprida.** Todas as memórias v2 ficam dentro de ⌊0,6·T_full⌋, com T_full = memória do contexto completo da Fase 1: EMemBench 4 341 ≤ 4 346 (redução de 40,1 %), MemEye 61 687 ≤ 65 354 (43,4 %), Mem-Gallery 48 989 ≤ 55 230 (46,8 %, v1 mantido).
2. **Notas cortadas.** No MemEye, 15 notas foram cortadas pelo fim para caber no teto do próprio pedaço: 10 em Social_Chat_Memory_Test e 5 em Cartoon_Entertainment_Companion. No EMemBench, nenhuma.
3. **Efeito na acurácia, misto.**
   - MemEye `summ_rag`: subiu de 0,328 para 0,391 (strict de 0,156 para 0,281).
   - MemEye `summ_full`: caiu de 0,391 para 0,367 (strict de 0,219 para 0,188).
   - EMemBench `summ_rag`: caiu de 0,222 para 0,202.
   - EMemBench `summ_full`: subiu de 0,199 para 0,217.
   - Todas as variantes continuam abaixo dos baselines da Fase 1.
4. **Truncamento em `summ_full`.** No MemEye, Cartoon_Entertainment_Companion passou de 16 000 tokens e as 5 notas mais antigas foram descartadas (na v1 eram 10).
5. **Respostas do EMemBench fora do formato JSON.** `parsed_ok` = 129/161 (`summ_rag`) e 144/161 (`summ_full`), contra 135 e 131 na v1.
6. **T_full do EMemBench.** Corrigido na v2: a soma das parcelas por passo agora é igual aos 7 244 tokens da Fase 1. Na v1 dava 6 998.
