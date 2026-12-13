# Amostra maior — H2 v4 contra H3 v2 (desenho pré-registrado), 12–13/12/2026

Escrito em 12/12/2026 por volta de 22:28 (Fortaleza, relógio do Mac mini), **antes de rodar qualquer pergunta nova**. Nada aqui foi escolhido olhando resultados novos.

## 1. Por que
Com n = 161 (EMemBench), 32 (MemEye) e 40 (Mem-Gallery), a menor diferença detectável (MDD, α = 0,05, poder 80 %) de H2 v4 contra H3 v2 ficava em 0,07–0,22: o experimento não distinguia "H2 v4 = H3" de "H2 v4 melhor ou pior". Aqui só se aumenta a amostra. Nada no método muda.

## 2. Disponibilidade (dados já no disco, nada pago)
| Benchmark | Usado até agora | Disponível | O que se usa agora |
|---|---|---|---|
| MemEye | 8 tarefas × 4 perguntas = 32 | 8 tarefas, **371** perguntas de múltipla escolha (29+48+76+52+50+28+51+37). Há ainda as versões `_Open` (as mesmas 371 perguntas, em formato aberto, sem pontuação EM/estrita) e 8 arquivos `concat_*` (memórias concatenadas, 66–190 perguntas, reaproveitam as mesmas perguntas) | **todas as 371** (inclui as 32 antigas) |
| Mem-Gallery | 4 de 20 cenários × 10 perguntas = 40 | 20 cenários, **1 711** perguntas (4 cenários usados: 298 perguntas) | **primário:** os mesmos 4 cenários, **todas as 298** perguntas. **Opcional (T3):** 4 cenários novos sorteados com `random.Random(20261213)`: Home_Health_Lifestyle_Product, Education_Career_Research_Lifestyle, Dog_Behavior_Research_Academic_Life, Global_Travel_Sustainable_Fashion_Design |
| EMemBench (Crafter) | 1 trajetória (seed 1, política aleatória semeada 0) × dificuldades −1 e 50 = 161 | é um *gerador*: cada seed é um episódio novo. Dificuldades extras na mesma trajetória só somariam perguntas correlacionadas | **3 episódios novos**, seeds 2, 3 e 4 (`--policy-seed` = seed), 200 passos, dificuldades −1 e 50, mesmo gerador oficial e mesmos 161 passos de pipeline: 162 + 165 + 162 = **489** perguntas novas; total com o seed 1: **650** |

Seeds novos gerados em 12/12 22:26 (Fortaleza): `data/raw/emembench/log/seed{2,3,4}/randompolicy_200steps_10rounds_20261212-2226{51,53,54}` (QA em `generated_qa/seed{2,3,4}/...`; `data/raw` não é versionado, os timestamps ficam registrados aqui).

## 3. Tamanho da amostra e MDD esperada
DP observado das diferenças pareadas v4 − H3 (derivado das DMD da rodada anterior): EMemBench ≈ 0,40 (rag) / 0,30 (full); MemEye EM ≈ 0,26 / 0,32; Mem-Gallery ≈ 0,49 / 0,35. MDD = (1,960 + 0,842)·DP/√n.

| Benchmark | n final (primário) | MDD rag | MDD full |
|---|---|---|---|
| EMemBench (4 episódios) | 650 | 0,044 | 0,033 |
| MemEye | 371 | 0,038 | 0,047 |
| Mem-Gallery (4 cenários) | 298 | 0,080 | 0,057 |
| Mem-Gallery com os 4 cenários extras (se T3 acabar) | ≈ 640 | ≈ 0,055 | ≈ 0,039 |

Ressalva: as perguntas de um mesmo episódio/cenário não são independentes; as MDDs acima são otimistas. Por isso a análise de sensibilidade (seção 6) agrupa por memória (cenário ou episódio). Com poucos grupos (4 episódios de EMemBench, 8 de MemEye, 4 de Mem-Gallery) ela terá pouco poder; é só uma checagem.

## 4. Sistemas e regra de orçamento
- **Primários:** H2 v4 (`sleep_rag`/`sleep_full`, `--sleep-version h2v4`) e H3 v2 (`summ_rag`/`summ_full`), parâmetros idênticos aos da rodada anterior (`--store-ratio 0.6 --chunk-input-tokens 1500 --summ-top-k 3 --summ-token-budget 16000`).
- **Fase 1:** `dense_rag` (todas as perguntas) e `full_context` (MemEye: 12 por tarefa, seed 0; Mem-Gallery: 15 por cenário, seed 0; EMemBench: todas). Motivo do subconjunto: `full_context` custa 64 s/pergunta no MemEye e 41 s no Mem-Gallery.
- **Opcional:** H2 v2 `sleep_rag` (`--answer-style short` no Mem-Gallery), só se sobrar tempo (T3).
- **Regra de orçamento inalterada** (ORCAMENTO.md §4b / PROTOCOLO 4b; `assert budget_ok` em `store()`): mesmas chamadas de legenda que H3, chamadas de consolidação ≤ H3, tokens de resumo gerados ≤ teto de H3 (linhas-chave contam), memória guardada incluindo cabeçalhos ≤ ⌊0,6·T_full⌋, consulta com 3 notas (rag) ou todas as notas em 16k (full); redução de memória ≥ 40 %. As memórias dos 8 cenários do MemEye e dos 4 do Mem-Gallery já estão em cache (não dependem das perguntas); as dos 3 episódios novos do EMemBench e dos 4 cenários extras são construídas na primeira execução e reaproveitadas pela variante `full`.
- Greedy, Qwen3-VL-4B-Instruct 4 bits, MiniLM, mesmos prompts. Nenhum parâmetro, prompt ou semente de v4 ou H3 muda; v1–v4 seguem reprodutíveis.
- Perguntas já respondidas: as 32/40/161 antigas estão dentro dos novos conjuntos; **são reexecutadas** (decodificação gulosa, caches idênticos), o que também serve de checagem de reprodutibilidade (comparar com as predições antigas). EMemBench seed 1 reutiliza as predições existentes (todas as 161 perguntas já foram rodadas em todos os sistemas) e não é rodado de novo.

## 5. Execução (fila em camadas, retomável)
`run.sh`: pula execuções com `metrics.json`; `nohup caffeinate -i`. Ordem por prioridade, para que o essencial termine primeiro:
- **T1 (primário):** MemEye rag; Mem-Gallery rag e full; EMemBench seeds 2–4 (rag e full); MemEye full.
- **T2 (linhas de base):** `dense_rag` em tudo; `full_context` (EMemBench seeds 2–4; MemEye 12/tarefa; Mem-Gallery 15/cenário).
- **T3 (opcional):** H2 v2 rag; 4 cenários extras do Mem-Gallery (v4, H3 e dense_rag).
Se o tempo estourar, o que não terminou é descartado e reportado como "não rodado"; nada é reescolhido depois.

Estimativa (latências por pergunta medidas nas execuções anteriores):
| Camada | Itens | Horas |
|---|---|---|
| T1 | MemEye 371 × (3,7+3,6 rag; 23+21 full) ≈ 3,0 h (cache hit na loja); Mem-Gallery 298 × (2+1,8 rag; 11+10 full) ≈ 1,7 h; EMemBench 3 × [lojas ≈ 0,2 h + 163 × (3,8+3,8+6,8+6,3)] ≈ 3,7 h | ≈ 8,4 |
| T2 | dense_rag: 371×8 s + 298×1,8 s + 3×163×4,4 s ≈ 1,6 h; full_context: 3×163×9,7 s + 96×64 s + 60×41 s ≈ 2,6 h | ≈ 4,2 |
| T3 | H2 v2 rag ≈ 1,0 h; cenários extras do Mem-Gallery (lojas ≈ 0,8 h + perguntas ≈ 2,5 h) ≈ 3,3 h | ≈ 4,3 |
| **Total** | | **≈ 17 h** (≤ 24 h) |

Margem de segurança para o Mac mini ser usado por outros processos do dono: ≈ 40 %. Iniciada em 12/12 22:28; término esperado ≈ 13/12 16:00–19:00 (Fortaleza).

## 6. Teste primário (pré-registrado)
- **Hipótese:** H2 v4 e H3 v2 diferem na métrica principal de cada benchmark (EMemBench: acurácia; MemEye: EM desviciado, estrita como secundária; Mem-Gallery: F1), bicaudal.
- **Variantes:** rag e full, analisadas separadamente. Família primária de testes: 3 benchmarks × 2 variantes = 6 testes agrupados por variante; **correção de Holm** sobre os 6 (α = 0,05 familiar).
- **Estatística:** diferença média pareada por pergunta (v4 − H3), IC 95 % por bootstrap pareado (10 000, seed 20261212), teste de permutação com inversão de sinais; McNemar exato para métricas binárias (EMemBench; MemEye EM por rotação agregada não é binária, usa permutação).
- **Agregado:** (a) permutação estratificada por benchmark sobre diferenças padronizadas (z por benchmark); (b) meta-análise de efeitos aleatórios DerSimonian–Laird sobre os 3 benchmarks. Por variante.
- **Sensibilidade:** bootstrap em dois níveis (grupos = cenário/episódio, depois perguntas); EMemBench por factual × "não respondível"; Mem-Gallery só 4 cenários originais versus + extras (se T3 acabar); cálculo da MDD observada com o DP real.
- **Equivalência:** além de "diferente", reportar se o IC 95 % cabe em ±0,05 (margem de equivalência pré-fixada, TOST) para dizer "equivalente".
- Reuso: `experiments/2026-12-12_h2v4_sono/significancia.py`, adaptado para ler as novas pastas e fundir o seed 1.
- Critérios de interpretação fixados agora: H2 v4 só será chamado de melhor/pior se o IC 95 % ajustado por Holm excluir 0; se o IC ficar dentro de ±0,05, é "equivalente a H3"; caso contrário, "inconclusivo".
