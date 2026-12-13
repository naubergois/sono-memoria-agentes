# Ablações da H2 v4 — desenho pré-registrado (13/12/2026)

Escrito e versionado **antes de qualquer inferência nova** (aprovação do Nauber: "Sim faça isso", 13/12). Nada aqui foi escolhido olhando resultados das ablações. Tudo local, gratuito, sem treino.

## 0. Achado que muda a ablação do replay
Lendo as métricas da amostra maior: **a H2 v4 não faz replay nenhum.** Em todos os 16 armazenamentos (4 episódios do EMemBench, 8 tarefas do MemEye, 4 cenários do Mem-Gallery) `n_replay_calls = 0` e `cluster_tau = −1,0`. Com a separação por sessão, os protótipos não podem atravessar sessões, então o número de protótipos já esgota as N_h3 chamadas da H3 e não sobra chamada para replay (`R = N_h3 − n_protótipos = 0`). A prioridade por surpresa/incerteza só age hoje por (i) pesos de alocação de tokens entre notas e linhas-chave, (ii) as marcas `[PRIORITY]`/`[routine]` no prompt, (iii) a ordem da poda de linhas redundantes e (iv) a ordem de corte no contexto. Por isso "replay aleatório no lugar de priorizado" sobre a v4 seria idêntico à v4. A ablação do replay passa a ser feita com **replay forçado** (seção 2, F1).

## 1. Fixo em todas as execuções
- Modelo, prompts, decodificação gulosa, MiniLM, legendas em cache (compartilhadas), mesma regra de orçamento (ORCAMENTO.md §4b; `assert budget_ok` em `store()`): mesmas chamadas de legenda que a H3, chamadas de consolidação ≤ H3, tokens gerados (linhas-chave incluídas) ≤ teto da H3, memória com cabeçalhos ≤ ⌊0,6·T_full⌋, consulta com 3 notas.
- **Amostras = as da amostra maior** (todas as perguntas): EMemBench 650 (seeds 1–4, dificuldades −1 e 50), MemEye 371 (8 tarefas), Mem-Gallery 298 (4 cenários). Mesmas métricas principais: acurácia, EM sem viés (estrita como secundária), F1.
- **Só o modo rag.** Justificativa: (a) a memória guardada é a mesma nos dois modos, então as ablações de armazenamento são testadas igualmente; (b) grafo/vizinho, BM25+RRF e reforço de id só existem na consulta rag; (c) custo: o full custa ~23 s/pergunta no MemEye e ~11 s no Mem-Gallery contra 3,7 s e 2 s no rag (o full triplicaria o tempo). Sem subamostragem: com as amostras inteiras a DMD (α 0,05, poder 80 %), usando o DP das diferenças v4 − H3 em rag, é 0,044 (EMemBench), 0,052 (MemEye) e 0,075 (Mem-Gallery); para ablações, que mudam menos perguntas, o DP tende a ser menor e a DMD também.
- **Referências reaproveitadas, não reexecutadas:** H2 v4 rag e H3 v2 rag da amostra maior (`2026-12-13_amostra_maior/{memeye,memgallery,emembench_s2..4}`; EMemBench seed 1 em `2026-12-12_h2v4_sono/emembench/sleep_rag` e `2026-12-11_h3_sumarizacao/emembench/summ_rag`). A v4 reproduziu bit a bit as predições antigas (relatório da amostra maior), o que justifica reaproveitar.
- **Cache:** o cache de consolidação é chaveado por (versão, modelo, teto de tokens, prompt). Ablação que não muda nenhum prompt de consolidação reaproveita a geração da v4 (válido, decodificação gulosa); as demais geram de novo.

## 2. Ablações (flag `--sleep-ablation`, em `sono.sleep.ABLATIONS`; cada uma = v4 com uma única mudança)
| Nome | Mudança em relação à v4 | Família |
|---|---|---|
| `replay_prio` | replay forçado: protótipos vizinhos são fundidos (mesma sessão primeiro, depois menor entrada) até sobrarem ⌈0,25·N_h3⌉ chamadas para notas de replay; unidades do replay escolhidas por prioridade (surpresa+incerteza+detalhe); notas de replay sem linhas-chave (o teto vai para a geração). Mesmo orçamento | F1, F3 |
| `replay_rand` (sementes 0, 1, 2) | igual a `replay_prio`, mas a ordem do replay é uniforme aleatória (semente fixa); pesos de alocação e marcas continuam os da v4 | F1 |
| `sep_off` (H1) | separação de padrões desligada: protótipos podem atravessar sessões (agrupamento por similaridade global), sem rótulos de sessão; resto igual, inclusive o vizinho de mesma sessão na consulta | F2 |
| `no_prio` | sem priorização: pesos uniformes, sem marcas `[PRIORITY]`/`[routine]`, poda e corte sem ordem de prioridade | F3 |
| `no_proto` | sem protótipos: as notas são os próprios blocos da H3 (sem agrupamento por similaridade); resto da v4 (linhas-chave, grafo, BM25) mantido | F3 |
| `no_graph` | sem expansão pelo grafo episódico/vizinho na consulta (top-3 puro) | F3 |
| `no_prune` | sem poda homeostática de linhas redundantes; corte no contexto pela ordem cronológica em vez da prioridade (a proveniência é mantida, ela não ocupa memória) | F3 |
| `no_keylines` | sem linhas-chave determinísticas (todo o teto vai para o resumo gerado) | F3 |
| `no_capv4` | teto das linhas-chave da v2 (corta linhas) em vez do da v4 (encurta antes de cortar) | F3 |
| `no_bm25` | sem BM25+RRF e sem reforço de id citado (só busca semântica) | F3 |
Componentes de versões antigas que a v4 não usa (replay efetivo, rótulo de sessão, trechos da v3) não entram.

## 3. Testes pré-registrados
Diferença pareada por pergunta; bootstrap pareado 10 000 (semente 20261212); permutação por troca de sinal 10 000; McNemar exato só para métricas binárias; TOST com margem ±0,05; DMD observada; IC em dois níveis (grupo = episódio/tarefa/cenário) como sensibilidade. Holm dentro de cada família.
- **F1 — tese do replay priorizado** (3 testes, um por benchmark): `replay_prio` − `replay_rand`, em que o braço aleatório é a média por pergunta das 3 sementes. Holm sobre 3. Secundário: dispersão entre sementes.
- **F2 — H1** (5 testes): v4 − `sep_off` na métrica principal de cada benchmark (3) e no **subconjunto de alta interferência** do MemEye e do Mem-Gallery (2). Holm sobre 5.
  - *Métrica de interferência (definida agora, calculada só com o texto bruto, sem modelo):* para cada pergunta, sessões de evidência = campo `session_id` da QA; texto da sessão = texto bruto das rodadas (diálogo + legendas oficiais dos arquivos, sem nossas legendas); escore = maior Jaccard entre o conjunto de palavras de conteúdo (minúsculas, ≥ 3 letras, sem stopwords) de uma sessão de evidência e o de qualquer outra sessão da mesma tarefa. **Alta interferência = escore ≥ mediana do benchmark.** Secundário: perguntas com evidência em ≥ 2 sessões. EMemBench não tem sessões separadas e entra só no geral.
- **F3 — retirar um componente** (8 ablações × 3 benchmarks = 24 testes): v4 − ablação para `no_prio`, `no_proto`, `no_graph`, `no_prune`, `no_keylines`, `no_capv4`, `no_bm25` e `replay_prio` (este mede se forçar replay ajuda). Holm sobre 24.
- **Agregado por ablação** (secundário): permutação sobre diferenças padronizadas por benchmark e meta-análise DerSimonian–Laird, Holm sobre as ablações da família.
- Também se reportam, sem teste, a memória guardada, a redução, as chamadas e tokens de cada ablação, e cada ablação contra a H3 v2 (descritivo).

## 4. Critérios de interpretação (fixados agora)
- Componente **contribui** se v4 − ablação > 0 com p Holm < 0,05; **atrapalha** se < 0 com p Holm < 0,05; **dispensável (equivalente)** se o IC 95 % pareado cabe em ±0,05; caso contrário **inconclusivo**. Vale por benchmark; um componente "contribui em geral" se contribui em ≥ 2 dos 3 benchmarks e não atrapalha no terceiro.
- **Tese do replay priorizado apoiada** só se `replay_prio` > `replay_rand` com p Holm < 0,05 em ≥ 2 benchmarks e sem diferença significativa contrária no terceiro. Se for equivalente ou inconclusivo, a tese de que a prioridade por surpresa importa **não** é apoiada.
- **H1 apoiada** só se v4 > `sep_off` com p Holm < 0,05 no subconjunto de alta interferência de pelo menos um benchmark (MemEye ou Mem-Gallery) e sem perda significativa no geral. Se a vantagem aparecer só no geral e não na interferência, ela não é atribuída à redução de interferência.
- Nenhum resultado de ablação muda o veredito de H2 contra H3 da amostra maior; ele só explica de onde vem (ou não vem) o desempenho.

## 5. Execução e tempo
`run.sh` (retomável, pula `metrics.json`) roda as 13 configurações (10 ablações, `replay_rand` com 3 sementes) × 6 execuções (MemEye, Mem-Gallery, EMemBench seeds 1–4), na ordem F1 → F2 → F3 (dentro de F3 primeiro as que reaproveitam o cache). `launch.sh` espera o driver do T3 da amostra maior sair (sem tocar nele), confirma que não há inferência ativa, e só então chama `run.sh`. Log: `logs/driver.log` (linhas WAITING durante a espera; F1_DONE, F2_DONE, F3_DONE, ABLACOES_DONE).

Estimativa, a partir das latências medidas (rag): responder 650 + 371 + 298 perguntas ≈ 41 + 23 + 10 = 74 min por configuração; consolidação nova ≈ 5 (EMemBench, 4 episódios) + 13 (MemEye) + 12 (Mem-Gallery) = 30 min. Com consolidação nova (replay_prio, replay_rand ×3, sep_off, no_prio, no_proto, no_keylines, no_capv4): 9 × ~1,75 h ≈ 15,8 h; com cache (no_graph, no_bm25, no_prune): 3 × ~1,3 h ≈ 3,9 h. **Total ≈ 20 h.** O T3 da amostra maior deve acabar por volta das 20:00–21:00 de 13/12; término esperado das ablações ≈ 14/12 entre 16:00 e 19:00 (Fortaleza), F1 por volta de 14/12 03:30–04:30 e F2 por volta de 05:30–06:30.

## 6. Código e testes
`src/sono/sleep.py`: campos novos em `SleepConfig` (`replay_force`, `replay_order`, `cluster_mode`, `prune_lines`, `keylines`, `cap_v4`, `fusion`, `separation="none"`), todos com padrão que reproduz a v4 (e v1–v3) exatamente; `ABLATIONS` e `apply_ablation`; flags `--sleep-ablation` e `--sleep-seed` em `eval/run_emembench.py` e `eval/run_dialog_bench.py`. `tests/test_ablations.py`: orçamento respeitado em todas as ablações, padrões idênticos à v4, cada flag age como descrito. 50 testes passam (31 antigos + 19 novos).
