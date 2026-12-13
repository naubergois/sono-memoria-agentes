# Significância — H2 v4 contra H3 v2, H2 v2, H2 v3, H2 v1 e Fase 1

Gerado por `significancia.py` a partir das `predictions.jsonl` salvas (perguntas pareadas por id; nenhuma execução nova).
Tabelas completas, com todas as comparações: `significancia_tabelas.md`. Números brutos: `significancia.json`.

**Métodos.** Diferença média H2 v4 − X com IC 95 % por bootstrap pareado (10 000 reamostragens); teste de permutação
pareado por troca de sinal (10 000); McNemar exato só para métricas binárias (EMemBench acc, MemEye strict; o EM do
MemEye é média de 4 rotações); diferença mínima detectável (DMD) com α = 0,05 bilateral e poder 80 %. Semente 20261212.
Correção de Holm: sobre os 3 benchmarks em cada modo (coluna "Holm"), e também sobre os 8 testes H2 v4 vs H3 v2
(3 benchmarks × 2 modos, EM e strict do MemEye) — estes últimos ficam todos ≥ 0,616.
Agregado: permutação estratificada sobre diferenças por pergunta padronizadas por benchmark, e meta-análise de efeitos
aleatórios (DerSimonian–Laird) das diferenças médias por benchmark.

## H2 v4 contra H3 v2 (comparação principal)

| Modo | Benchmark / métrica | N | H2 v4 | H3 v2 | Diferença | IC 95 % | p permutação | p Holm | p McNemar | V / D / E | DMD |
|---|---|---|---|---|---|---|---|---|---|---|---|
| rag | emembench acc | 161 | 0.264 | 0.202 | +0.062 | [+0.000; +0.124] | 0,077 | 0,077 | 0,076 | 18 / 8 / 135 | 0.088 |
| rag | memeye EM sem viés | 32 | 0.391 | 0.391 | +0.000 | [-0.086; +0.086] | 1,000 | 1,000 | — | 8 / 7 / 17 | 0.130 |
| rag | memeye strict | 32 | 0.250 | 0.281 | -0.031 | [-0.125; +0.062] | 1,000 | 1,000 | 1,000 | 1 / 2 / 29 | 0.153 |
| rag | memgallery F1 | 40 | 0.390 | 0.443 | -0.053 | [-0.201; +0.097] | 0,504 | 0,504 | — | 13 / 16 / 11 | 0.217 |
| full | emembench acc | 161 | 0.199 | 0.217 | -0.018 | [-0.065; +0.028] | 0,507 | 0,507 | 0,804 | 7 / 9 / 145 | 0.067 |
| full | memeye EM sem viés | 32 | 0.430 | 0.367 | +0.062 | [-0.039; +0.180] | 0,343 | 0,343 | — | 8 / 7 / 17 | 0.157 |
| full | memeye strict | 32 | 0.250 | 0.188 | +0.062 | [-0.062; +0.188] | 0,620 | 0,620 | 0,625 | 3 / 1 / 28 | 0.175 |
| full | memgallery F1 | 40 | 0.357 | 0.449 | -0.093 | [-0.204; +0.010] | 0,104 | 0,104 | — | 11 / 17 / 12 | 0.157 |

Leitura: **nenhuma diferença entre H2 v4 e H3 v2 é significativa**, em nenhum benchmark, modo ou métrica, antes ou
depois de Holm. O mais próximo é o EMemBench rag (+0,062 a favor da v4, p = 0,077; McNemar 0,076) e o Mem-Gallery full
(−0,093 contra a v4, p = 0,104). As DMD mostram o limite: com N = 32–40 (MemEye, Mem-Gallery) só diferenças de
0,13–0,22 seriam detectáveis; no EMemBench (N = 161), de 0,07–0,09.

## Todas as comparações (diferença H2 v4 − X, p da permutação)

### Modo rag

| Benchmark / métrica | H3 v2 | H2 v2 | H2 v3 | H2 v1 | Fase 1 full | Fase 1 RAG |
|---|---|---|---|---|---|---|
| emembench acc | +0.062 (p 0,077) | +0.016 (p 0,678) | +0.006 (p 0,901) | -0.003 (p 1,000) | -0.056 (p 0,125) | -0.012 (p 0,795) |
| memeye EM sem viés | +0.000 (p 1,000) | +0.070 (p 0,272) | +0.016 (p 0,894) | +0.016 (p 0,916) | -0.094 (p 0,290) | -0.133 (p 0,131) |
| memeye strict | -0.031 (p 1,000) | +0.094 (p 0,255) | +0.062 (p 0,633) | +0.062 (p 0,693) | -0.094 (p 0,461) | -0.125 (p 0,289) |
| memgallery F1 | -0.053 (p 0,504) | -0.020 (p 0,774) | +0.032 (p 0,685) | -0.002 (p 0,976) | -0.115 (p 0,088) | -0.209 (p <0,001) ** |

### Modo full

| Benchmark / métrica | H3 v2 | H2 v2 | H2 v3 | H2 v1 | Fase 1 full | Fase 1 RAG |
|---|---|---|---|---|---|---|
| emembench acc | -0.018 (p 0,507) | -0.003 (p 1,000) | +0.041 (p 0,097) | -0.012 (p 0,761) | -0.121 (p <0,001) ** | -0.077 (p 0,031) ** |
| memeye EM sem viés | +0.062 (p 0,343) | +0.000 (p 1,000) | +0.031 (p 0,576) | +0.016 (p 0,853) | -0.055 (p 0,525) | -0.094 (p 0,335) |
| memeye strict | +0.062 (p 0,620) | -0.031 (p 1,000) | +0.000 (p 1,000) | +0.031 (p 1,000) | -0.094 (p 0,462) | -0.125 (p 0,282) |
| memgallery F1 | -0.093 (p 0,104) | -0.011 (p 0,849) | -0.039 (p 0,420) | +0.020 (p 0,667) | -0.149 (p 0,008) ** | -0.243 (p <0,001) ** |

`**` marca p < 0,05 sem correção.

## Agregado dos três benchmarks

Ver a última tabela de `significancia_tabelas.md`. Resumo:
- **H2 v4 vs H3 v2:** rag, média padronizada +0,089, p = 0,179 (Holm entre os 2 modos 0,358); full −0,059, p = 0,376.
  Meta-análise: rag +0,027 [−0,032; +0,086], p = 0,376; full −0,017 [−0,085; +0,052], p = 0,634. **Sem diferença significativa.**
- **H2 v4 vs H2 v1, v2, v3:** nenhum agregado significativo (p ≥ 0,137).
- **H2 v4 vs Fase 1:** significativamente pior no agregado. Contra o contexto completo da Fase 1: rag p = 0,011, full p < 0,001.
  Contra o RAG denso da Fase 1: rag p = 0,018, full p < 0,001. Por benchmark, a Fase 1 RAG é significativamente melhor que a
  v4 no Mem-Gallery rag (p < 0,001) e full (p < 0,001), e a Fase 1 full no EMemBench full (p < 0,001) e no Mem-Gallery full (p = 0,008);
  a Fase 1 RAG no EMemBench full (p = 0,031, sem correção).

## Veredito

1. **H2 v4 vs H3 v2: não há diferença estatisticamente significativa** em nenhum dos 6 casos, nem no agregado. Isso não
   prova equivalência: os testes têm pouco poder (DMD 0,07–0,22), então diferenças moderadas não seriam detectadas.
   Para a hipótese H3, o resultado é compatível com "mesmo desempenho com o mesmo custo", ou seja, **não refuta H3**.
2. **H2 v4 vs versões anteriores do H2:** nenhuma diferença significativa.
3. **H2 v4 vs Fase 1:** a H2 v4 é significativamente pior que os baselines da Fase 1 no agregado, nos dois modos.
