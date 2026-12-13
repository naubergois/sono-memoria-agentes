# DESENHO H2 v5 — sono com replay dirigido por erro, rehearsal generativo e memória de fidelidade mista

Escrito em 13/12/2026 (Fortaleza, UTC-3) a partir de `PROPOSTA-H2V5.md`, **antes de qualquer código que produza resultado e antes de qualquer inferência da v5**. Base empírica: `experiments/2026-12-13_amostra_maior/RELATORIO_ETAPA.md` (v4 não supera H3 v2; perda no full vem das perguntas "not answerable") e o achado registrado em `experiments/2026-12-14_ablacoes/DESENHO.md` (a v4 nunca executou replay). Tudo local, gratuito, sem treino; mesmo VLM (Qwen3-VL-4B-Instruct 4 bits, gulosa), mesmo MiniLM, mesmas legendas em cache.

## 1. O que muda e por quê (uma mudança por falha diagnosticada)

### 1.0 Correção estrutural: replay com orçamento reservado
Na v4, `n_replay_calls = 0` em todos os 16 armazenamentos: com separação por sessão, os protótipos esgotavam as N_h3 chamadas da H3 e `R = N_h3 − n_protótipos` ficava 0. A v5 **reserva explicitamente** `R5 = ⌈0,30·N_h3⌉` chamadas (mínimo 1 quando N_h3 ≥ 2) para notas de replay/rehearsal dirigidas por erro e abstenção. Os protótipos ficam com `N_h3 − R5` chamadas: o agrupamento dentro da sessão é tentado primeiro; se o número de grupos ainda passar do limite, grupos vizinhos são fundidos (mesma sessão primeiro, depois sessões adjacentes, menor entrada primeiro), e as linhas guardam o rótulo de sessão e data, de modo que a separação de padrões continua visível no texto. Total de chamadas = N_h3, igual à H3.

### 1.1 Replay dirigido por erro, incerteza e abstenção (falha 1)
Prioridade de cada unidade (episódio/rodada/passo), todos os termos padronizados (z) e com peso 1, fixados a priori:
`p5 = z(surpresa) + z(incerteza) + z(detalhe) + z(erro_interno) + z(abstenção)`
- surpresa, incerteza (hedges) e detalhe: idênticos à v4.
- **erro_interno (sem vazamento):** sinal de "falha de recuperação" medido com **sondas autogeradas** a partir da própria unidade, sem modelo gerativo: a sonda é formada pelos 3 termos de maior idf da unidade (mais seus ids); com o MiniLM, margem = sim(sonda, própria unidade) − max sim(sonda, outra unidade da tarefa). `erro_interno = −margem` (unidade fácil de confundir = erro alto). Segundo sinal, pós-geração: **falha de fundamentação** dos pares P/R que o próprio sono gerou (seção 1.2); unidades com resposta autogerada não fundamentada recebem âncora verbatim com prioridade máxima. Log-probs do VLM não entram (o wrapper atual não os expõe de forma estável; registrar se passarem a existir, sem usar nesta rodada).
- **abstenção:** densidade de marcas de negação, ausência ou correção na unidade (léxico fixo: no, not, never, none, nothing, without, didn't, isn't, wasn't, can't, cannot, empty, zero, 0, "no longer", instead, actually, correction, changed) e, no EMemBench, passos em que o inventário/estado não muda ou ações falham (noop, "nothing happened").
- O replay usa as `R5` chamadas: unidades em ordem de `p5`, agrupadas em pedaços de até 1 500 tokens (o mesmo limite de entrada da H3).

### 1.2 Rehearsal generativo (falha 2)
Cada chamada de consolidação (protótipo ou replay) pede ao VLM, no lugar de um resumo corrido, **fatos atômicos** (uma linha por fato, com o id da unidade/imagem e a data) e **pares pergunta-resposta curtos** sobre aqueles episódios, incluindo pelo menos um par negativo quando houver evidência de ausência ("P: X aparece na sessão D3? R: Não há registro."). As notas de replay pedem prioritariamente P/R sobre os itens de erro e abstenção. É o mecanismo que a sumarização H3 não tem.
- **Verificação interna (sem gabarito):** um par P/R é mantido só se ≥ 50 % das palavras de conteúdo da resposta aparecem no texto-fonte do pedaço (texto + legendas). Pares não fundamentados são descartados, e suas unidades viram candidatas a âncora (erro interno pós-geração). Fatos atômicos passam pelo mesmo teste.
- **Poda homeostática:** linhas redundantes (Jaccard ≥ 0,8) descartadas, como na v4.

### 1.3 Memória de fidelidade mista (falha 3)
Dentro do teto `S = ⌊0,6·T_full⌋` (cabeçalhos incluídos), descontados os cabeçalhos:
- **70 % destilado:** fatos atômicos e P/R gerados.
- **30 % âncoras verbatim:** trechos curtos copiados das unidades de maior `p5` e das unidades com falha de fundamentação: a frase que contém os termos mais raros, prefixada por `[uid | ids de imagem]`. Dentro dos 30 %, até 3 pontos percentuais de S vão para o **registro de cobertura e ausência** (seção 1.4).
- As âncoras ficam dentro da nota do grupo que contém a unidade (para serem recuperadas junto); as linhas-chave da v4 são substituídas pelas âncoras.

### 1.4 Suporte à abstenção (evidência negativa)
1. **Registro de cobertura** determinístico por tarefa: lista compacta de sessões e datas cobertas (diálogos) ou faixa de passos e conjunto de objetos/criaturas/materiais **nunca observados** no episódio (EMemBench, vocabulário fixo do Crafter). Permite responder "não há evidência".
2. **P/R negativos** gerados no rehearsal, verificados contra o texto-fonte (a ausência só é afirmada se o termo não ocorre no pedaço nem no registro de cobertura da tarefa).
3. Unidades com alta `abstenção` entram no replay e recebem âncoras.
4. O prompt de resposta **não muda** (sem dica de abstenção), para a comparação com H3 continuar justa.

## 2. Orçamento (igual ao da H3 v2; ORCAMENTO.md §4b)
| Item | H3 v2 | H2 v5 |
|---|---|---|
| Chamadas de legenda | 1 por imagem (cache) | idênticas (mesmo cache) |
| Chamadas de consolidação | N_h3 = número de pedaços | `(N_h3 − R5)` protótipos + `R5` replay = N_h3 |
| Tokens gerados | ≤ G_h3 = Σ max(32, ⌊0,6·T_chunk⌋) | gerados + âncoras + registro ≤ G_h3 (âncoras e registro contam como gerados, regra conservadora herdada das linhas-chave da v4) |
| Memória guardada | ≤ S = ⌊0,6·T_full⌋, cabeçalhos incluídos | ≤ S, cabeçalhos incluídos; 70 % destilado / 30 % âncoras (registro ≤ 3 % de S dentro dos 30 %) |
| Consulta | top-3 notas (rag) ou todas até 16 000 tokens (full) | idêntica (top-3 / 16 000) |
| Embeddings | registrados, não contam | sondas MiniLM registradas (`n_probe_embeddings`), não contam |
Alocação: `avail = min(S − Σ cabeçalhos, G_h3)`; `A = ⌊0,30·avail⌋` (âncoras + registro), `D = avail − A` (teto de geração repartido entre as notas proporcionalmente a Σ T_full·w, w = 1 + 0,5·tanh(p5), notas de replay com ganho 0,5 como na v1–v4). `assert budget_ok` em `store()`: memória ≤ S, chamadas ≤ N_h3, teto de geração ≤ G_h3, e fração de âncoras realizada entre 0,25 e 0,35 da memória sem cabeçalhos (registrado em `anchor_frac`).

## 3. Hiperparâmetros (todos fixados agora, sem ajuste no conjunto de teste)
| Parâmetro | Valor | Justificativa |
|---|---|---|
| `replay_frac_v5` | 0,30 | a proposta pede replay efetivo; 0,25 (v1–v4) virou 0 na prática; 0,30 deixa ≥ 70 % das chamadas para cobertura por protótipos |
| `distilled_frac` / `anchor_frac` | 0,70 / 0,30 | proporção da proposta |
| `ledger_frac_max` | 0,03 de S | registro de cobertura curto, sem tirar fidelidade |
| pesos de `p5` | 1, 1, 1, 1, 1 (z-scores) | sem ajuste; termos com a mesma escala |
| termos da sonda | 3 de maior idf + ids | curto, discriminativo, sem modelo gerativo |
| limiar de fundamentação | 0,50 das palavras de conteúdo | regra simples, conservadora |
| Jaccard da poda | 0,8 | igual à v4 |
| entrada por pedaço | 1 500 tokens | igual à H3 |
| recuperação | v4 inalterada (top-3, vizinho de mesma sessão, BM25+RRF k=60, k1=1,2, b=0,75, gatilho idf ≥ 2,0, reforço de id 1,0) | isola o efeito no armazenamento |
| semente | 0 | determinismo |
| cache | `data/cache/sleep_h2v5` (versão na chave) | não mistura com v1–v4 |

## 4. Garantia de não vazamento
- `store()` recebe só as unidades (diálogo, legendas, ids, datas). As perguntas e respostas de teste só são lidas pelo avaliador **depois** de `store()` terminar; a v5 não tem nenhum parâmetro que receba QA.
- Todos os sinais de erro são internos: margem de recuperação de sondas autogeradas e falha de fundamentação de P/R autogerados contra o próprio texto-fonte.
- Teste unitário: com um VLM de mentira que registra todos os prompts, nenhum texto de pergunta de teste aparece em prompt algum do sono, e a memória gerada é idêntica com ou sem as QAs na tarefa.

## 5. Plano de implementação
1. Branch `h2v5` num `git worktree` separado (`../sono-memoria-agentes-v5`), para não mudar o código usado pelo T3 e pelas ablações na árvore principal.
2. `src/sono/sleep_v5.py`: `SleepMemoryV5(SleepMemory)` com `store()` próprio (prioridade p5, reserva R5, rehearsal, verificação, âncoras, registro); consulta herdada da v4. `SleepConfig.version = "h2v5"` passa a usar os caminhos da v4 na consulta (`v4` verdadeiro para h2v4 e h2v5); v1–v4 inalterados.
3. Prompts novos `REHEARSAL_PROMPT_V5` e `REPLAY_PROMPT_V5`.
4. `eval/run_emembench.py` e `eval/run_dialog_bench.py`: `--sleep-version h2v5` instancia `SleepMemoryV5`.
5. Testes: `budget_ok`, divisão 70/30, guarda de vazamento, determinismo, replay efetivo (`n_replay_calls ≥ 1`), v1–v4 e ablações inalterados (todos os testes antigos passando).
6. `experiments/2026-12-15_h2v5/run_v5.sh`: retomável, `nice -n 10`, ≤ 2 threads, uma etapa por vez; só é lançado depois das ablações (que só começam depois do T3).

## 6. Tempo estimado (nice, ≤ 2 threads, uma etapa por vez)
Consolidação com o mesmo número de chamadas e teto de tokens da H3: ≈ 2 min por episódio do EMemBench (4), ≈ 19 min MemEye, ≈ 19 min Mem-Gallery → ≈ 46 min, mais as sondas MiniLM (segundos). Respostas: rag ≈ 650×3,8 s + 371×3,7 s + 298×2 s ≈ 74 min; full ≈ 650×6,5 s + 371×21 s + 298×11 s ≈ 4,3 h. Total ≈ 6,3 h; com nice e 2 threads (o MLX roda na GPU, o MiniLM fica mais lento), estimar **≈ 7–8 h**. H3 v2 e Fase 1 são reaproveitadas da amostra maior.

## 7. Pré-registro da avaliação (fiel à proposta)
- Mesmos 3 benchmarks e **mesmos splits da rodada maior** (EMemBench 650: seeds 1–4, dificuldades −1 e 50; MemEye 371; Mem-Gallery 298). Sistemas: **H2 v5 × H3 v2 × Fase 1 (dense_rag, full_context)**; H3 v2 e Fase 1 reaproveitados da amostra maior (`full_context` nos mesmos subconjuntos: MemEye 96, Mem-Gallery 60).
- **Primário:** os mesmos 6 testes (3 benchmarks × rag/full, v5 − H3 v2, métrica principal: acurácia / EM sem viés / F1), **Holm** sobre os 6, **TOST ±0,05**, **bootstrap pareado** (10 000, semente 20261212) **+ IC em 2 níveis** (grupo = episódio/tarefa/cenário). Classificação como no desenho da amostra maior (melhor/pior por Holm; equivalente se IC 95 % ⊂ ±0,05; senão inconclusivo).
- **Secundário novo:** acurácia separada em **factuais × "not answerable"** no EMemBench (rag e full). A v5 precisa recuperar a perda de abstenção da v4 sem perder o ganho factual do rag.
- Também (descritivo): agregado dos 3 benchmarks por modo (permutação padronizada + DerSimonian–Laird, Holm nos 2 modos), memória/redução, chamadas e tokens, v5 contra Fase 1.
- **Critério de sucesso declarado:** H2 v5 melhor que H3 v2 em **≥ 1 teste primário com Holm < 0,05** **E** **sem perda no agregado full** (agregado full sem diferença negativa significativa após Holm).
- Carga limitada no Mac: nice, ≤ 2 threads, uma etapa por vez. Só rodar depois do T3 (e, por decisão operacional, depois da fila de ablações já registrada).
- **Não fazer:** aumentar o orçamento de memória; trocar o VLM.

## 8. Adendo de implementação (13/12/2026, antes de qualquer inferência da v5)
Esclarecimentos surgidos ao implementar e testar com modelos falsos; nada disso olhou resultados:
- `replay_gain` da v5 = 1,0 (na v1–v4 era 0,5): com 0,5, notas de replay recebiam teto menor que o mínimo de 16 tokens e não geravam texto (o mesmo problema que zerou o replay da v4). As notas de replay passam a ter o mesmo peso por token que os protótipos.
- A divisão 70/30 é garantida **por construção** no teto: âncoras + registro ≤ `A = ⌊0,30·avail⌋` e geração ≤ `avail − A`. A fração realizada (`anchor_frac`) é registrada, mas pode passar de 0,30 quando o modelo gera menos que o teto ou quando a verificação descarta linhas; por isso o `assert budget_ok` verifica o teto (`anchor_tokens + ledger_tokens ≤ A`), não a fração realizada.
- Âncoras escolhem a frase de maior idf que tenha conteúdo além de ids e datas.
- Respostas sem palavras de conteúdo (por exemplo "No") passam na verificação; a negação não é checada termo a termo nesta versão.
- Sinais de erro: sonda MiniLM por unidade (`n_probe_embeddings` registrado) e falha de fundamentação de P/R autogerados. Nenhum sinal usa perguntas ou respostas de teste (teste `test_v5_leakage_guard_no_test_question_visible`).
- `SleepConfig.v4` passa a valer para `h2v4` e `h2v5` (a v5 herda a consulta da v4); v1–v4 e as flags de ablação não mudam (todos os testes antigos passam).
