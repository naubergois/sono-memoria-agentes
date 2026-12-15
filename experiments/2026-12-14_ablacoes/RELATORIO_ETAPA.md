# Relatório da etapa — ablações da H2 v4 (15/12/2026)

Análise pré-registrada nas seções 3–4 do `DESENHO.md` (commits `7782a4f`/`8271238`, escrito antes de qualquer inferência das ablações), feita só com predições e métricas salvas (sem modelo). Modo rag; amostras completas da amostra maior (EMemBench 650, MemEye 371, Mem-Gallery 298). Referências reaproveitadas: H2 v4 rag e H3 v2 rag da amostra maior. Scripts: `analise_ablacoes.py`, `gerar_tabelas.py`; números em `analise_ablacoes.json`; todas as tabelas em `TABELAS.md`.

## Execução e verificações
- 72 execuções (12 configurações × 6: MemEye, Mem-Gallery, EMemBench seeds 1–4), todas com `metrics.json`, `rc=0` e número de predições igual ao de perguntas. `ABLACOES_DONE` em 15/12 00:45 (Fortaleza).
- Interrupção: o Mac desligou em 13/12 22:25 e voltou em 14/12 07:27; o `run.sh` foi retomado em 14/12 09:19 e a execução cortada (`emembench_s2/sleep_rag_replay_rand_s0`) foi refeita do zero (log parcial guardado com sufixo `before_shutdown_2225`); a refeita tem 162 predições e `budget_ok` verdadeiro.
- **Orçamento:** `budget_ok` verdadeiro em todas as memórias de todas as ablações; redução de memória entre 40,1 % e 56,1 %. O replay forçado executou de fato (17 / 49–50 / 23 chamadas de replay em EMemBench / MemEye / Mem-Gallery), ao contrário da v4 (0).
- Métrica de interferência (definida no desenho, só texto bruto): mediana do Jaccard 0,294 (MemEye) e 0,196 (Mem-Gallery); 190 e 150 perguntas de alta interferência; nenhuma pergunta sem escore.

## F1 — tese do replay priorizado (`replay_prio` − média de `replay_rand` s0–s2; Holm sobre 3)
| Benchmark | Diferença [IC 95 %] | p Holm | Classe |
|---|---|---|---|
| EMemBench | −0,017 [−0,040; +0,006] | 0,315 | equivalente |
| MemEye | −0,001 [−0,030; +0,028] | 0,943 | equivalente |
| Mem-Gallery | −0,052 [−0,086; −0,020] | 0,007 | **negativo** (priorizado pior que aleatório) |

**Veredito F1: a tese de que a prioridade por surpresa/incerteza importa NÃO é apoiada.** Pelo critério, seria preciso `replay_prio` > `replay_rand` em ≥ 2 benchmarks; o resultado é o oposto: equivalente em dois e o priorizado é pior no Mem-Gallery. Agregado (secundário): −0,070 padronizado [−0,126; −0,015], p = 0,010. Dispersão entre sementes do aleatório: EMemBench 0,247 / 0,244 / 0,205, MemEye 0,387 / 0,384 / 0,379, Mem-Gallery 0,466 / 0,467 / 0,481.

## F2 — H1, separação de padrões (v4 − `sep_off`; Holm sobre 5)
| Benchmark / subconjunto | Diferença [IC 95 %] | p Holm | Classe |
|---|---|---|---|
| EMemBench geral | 0,000 [0,000; 0,000] | 1,000 | equivalente (memória idêntica; ver anomalias) |
| MemEye geral | +0,007 [−0,031; +0,044] | 1,000 | equivalente |
| Mem-Gallery geral | +0,143 [+0,090; +0,195] | <0,001 | **positivo** (v4 melhor) |
| MemEye alta interferência | −0,012 [−0,062; +0,040] | 1,000 | inconclusivo |
| Mem-Gallery alta interferência | +0,102 [+0,023; +0,184] | 0,054 | inconclusivo |

**Veredito F2: H1 NÃO é apoiada pelo critério pré-registrado** (seria preciso v4 > `sep_off` com p Holm < 0,05 no subconjunto de alta interferência de ao menos um benchmark). Há um efeito forte e significativo no Mem-Gallery geral, mas, como o desenho manda, ele **não é atribuído à redução de interferência**: no Mem-Gallery o ganho é maior nas perguntas de **baixa** interferência (+0,185 [+0,116; +0,254]) do que nas de alta (+0,102). Há ainda um fator de confusão: desligar a separação deixa os protótipos atravessarem sessões, o número de protótipos cai e sobram chamadas para replay (22 no Mem-Gallery, 48 no MemEye); ou seja, `sep_off` também liga o replay, que, por F1/F3, piora o Mem-Gallery.

## F3 — retirar um componente (v4 − ablação; Holm sobre 24)
Significativos após Holm (todos no Mem-Gallery):
- `no_bm25`: +0,100 [+0,056; +0,145], p Holm 0,005 → **BM25+RRF contribui no Mem-Gallery**.
- `replay_prio` (forçar replay): +0,123 [+0,076; +0,169], p Holm 0,002 → **forçar replay atrapalha no Mem-Gallery** (a v4 sem replay é melhor).
Todos os outros 22 contrastes: equivalentes (IC dentro de ±0,05) ou inconclusivos. Destaques nominais sem significância após Holm: `no_keylines` Mem-Gallery +0,061 (p Holm 0,50), `no_prio` Mem-Gallery +0,043 (0,62), `no_capv4` EMemBench −0,014.
Equivalentes em todos os 3 benchmarks: `no_proto`, `no_graph`, `no_prune`, `no_capv4` (IC 95 % dentro de ±0,05 em todos).

**Veredito F3: nenhum componente "contribui em geral"** (≥ 2 benchmarks). O único componente que ajuda de forma comprovada é o BM25+RRF, e só no Mem-Gallery. Protótipos por similaridade, grafo/vizinho, poda homeostática e o teto v4 das linhas-chave são **dispensáveis** (equivalentes em todos os benchmarks). A priorização é equivalente no EMemBench e inconclusiva nos outros dois.

## Leitura conjunta
1. **Por que a v4 ≈ H3:** na v4 o agrupamento termina sempre em τ = −1 (um protótipo por bloco de sessão), e `no_proto` (usar os blocos da H3) dá praticamente a mesma memória e as mesmas respostas (diferenças ≤ 0,004). Os "protótipos" da v4 já são, na prática, os pedaços da H3; o que difere da H3 são linhas-chave, priorização e BM25, e só o BM25 tem efeito comprovado (Mem-Gallery).
2. **Replay:** quando o replay é executado de verdade (forçado, mesmo orçamento), ele não ajuda em nenhum benchmark e atrapalha no Mem-Gallery; e a prioridade por surpresa é igual ou pior que a escolha aleatória. Isso enfraquece a tese central da H2 como está formulada e é consistente com a proposta da v5 (replay dirigido por erro/abstenção e rehearsal generativo, em vez de replay de itens crus).
3. Nenhuma ablação supera a H3 v2 com IC excluindo zero de forma favorável, exceto `replay_rand_s0` no EMemBench (+0,034 [+0,003; +0,065], descritivo, sem correção, não replicado na semente 2).

## Anomalias e ressalvas
- `sep_off` no EMemBench gera memória idêntica à da v4 (16 191 tokens, mesmas predições): neste benchmark a separação por sessão não restringe o agrupamento (τ = −1 nos dois), então a ablação é inócua ali.
- `no_prune` no Mem-Gallery é idêntico à v4 (a v4 não podava linhas nesse benchmark e o corte de contexto não foi acionado); `no_proto`/`no_prune` mudam poucas perguntas em geral.
- `sep_off` e `replay_*` confundem duas mudanças (estrutura de protótipos e replay ligado), como explicado em F2.
- Os ICs em dois níveis usam só 4–8 grupos (cobertura incerta) e, em vários casos, são bem mais largos (p. ex. Mem-Gallery alta interferência [−0,033; +0,421]).
- Só modo rag e um VLM (Qwen3-VL-4B 4 bits).

## Arquivos
`RELATORIO_ETAPA.md`, `TABELAS.md`, `analise_ablacoes.json`, `analise_ablacoes.py`, `gerar_tabelas.py`, predições e métricas em `memeye/`, `memgallery/`, `emembench_s1..4/`, logs em `logs/`.
