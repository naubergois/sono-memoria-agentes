# H2 v2 — desenho (2026-12-12)

Origem: `../2026-12-11_h2_sono/ANALISE_ERROS.md` (commit f318e87). O H2 v1 perdeu do H3 v2 no Mem-Gallery e no MemEye rag
por três motivos diagnosticados: (D) ids de imagem perdidos nas notas (MemEye 52/438 rodadas com id contra 430/438 no H3;
Mem-Gallery 70/189 contra 184/189); (A) detalhes raros comprimidos numa linha de "padrão comum" (cobertura da evidência
Mem-Gallery 0,61 contra 0,80); (B) protótipos misturando 4–14 sessões. No EMemBench o ganho do v1 era quase só "not answerable"
(0,868 contra 0,500), com 0,081 nas factuais, porque as notas não guardavam a ação de cada passo (MOVE_LEFT 0 vez contra 8 no H3).

## O que muda (só no modo `--sleep-version h2v2`; `h2v1` continua reprodutível, é o padrão)

1. **Linhas-chave determinísticas por episódio** (`SleepMemory._key_line/_key_block`). Antes do texto do VLM, cada nota recebe,
   sem geração, uma linha por episódio: `- [uid | image ids] (data, se a nota tem várias datas) AÇÕES: tokens raros`.
   Os tokens raros vêm da legenda/texto do episódio, ordenados por idf no conjunto da tarefa, com bônus para números e palavras
   com maiúscula (nomes, marcas, texto visível); ignoram pedaços do uid e ids de quadro do EMemBench (`frame_*`). O espaço é
   repartido entre episódios na proporção da prioridade (surpresa × peso). Alvo do bloco: `max(0,35·mx, min(mx, 8·n_eps))`
   tokens da nota (`key_frac=0.35`); esses tokens saem do `max_new` da chamada ao VLM, então o teto da nota não cresce.
   Ataca D (id literal) e A (detalhe raro e ação por episódio, inclusive no EMemBench).
2. **Prompt do protótipo sem "padrão comum"** (`PROTO_PROMPT_V2`): uma bala por episódio, começando pelo id do episódio como
   está na entrada (o exemplo do prompt é o próprio id do primeiro episódio, para não induzir ids no formato de outro benchmark),
   nomes exatamente como ditos no diálogo.
3. **Separação de padrões (H1).** Variante principal: `separation=session` — o agrupamento guloso por similaridade roda dentro
   de cada sessão; nenhum protótipo mistura sessões. Ablação pequena: `separation=label` — agrupamento entre sessões como no v1,
   mas as linhas-chave são agrupadas sob `# session S (datas)`. Escolhi `session` como principal porque a análise mostrou que o
   dano da mistura é mais diluição/fragmentação da evidência do que troca de conteúdo; separar na origem resolve as duas coisas e
   não gasta tokens com rótulos.
4. **Vizinho da mesma sessão na consulta** (opcional, ligado): na expansão por vizinho, candidatos passam a ser notas da mesma
   sessão com unidades sobrepostas ou consecutivas (`_temporal_same_session`). A consulta continua devolvendo 3 notas (rag) e o
   contexto continua ≤ 16k — o orçamento de consulta não muda.
5. **Resposta curta (só Mem-Gallery, `--answer-style short`)**: dica acrescentada ao prompt de resposta pedindo a frase mais curta,
   o nome usado na conversa, ids de imagem no formato `D9:IMG_001` e "Not mentioned." quando faltar a informação (categoria F/G
   da análise). **Confusão:** isso muda o prompt de consulta em relação ao H3/H2 v1. Para separar efeito de memória e de prompt,
   há a execução de controle `memgallery/sleep_rag_defaultprompt` (memória v2, prompt padrão). MemEye (múltipla escolha) e
   EMemBench (esquema JSON oficial) usam o prompt padrão.

## Orçamento (ORCAMENTO.md v2 / PROTOCOLO 4b) e como é verificado

- Mesmas chamadas de legenda (cache de legendas compartilhado; `n_caption_calls` igual ao H3).
- Chamadas de consolidação ≤ H3 e teto de tokens gerados ≤ teto H3 (`h3_calls_budget`, `h3_gen_tokens_budget`); as linhas-chave
  consomem o teto (o `max_new` encolhe), e se sobrar menos que `min_note_tokens` a chamada ao VLM nem é feita.
- Memória guardada, cabeçalhos e linhas-chave incluídos, ≤ ⌊0,6·T_full⌋ (corte do fim do corpo gerado; depois linhas, depois notas).
- `budget_ok` é um `assert` em `store()`: a execução falha se qualquer limite estourar. `key_tokens` registra quanto do teto foi
  para as linhas-chave. `make_results.py` reconfere tudo contra os artefatos do H3 e da Fase 1.
- Mesmo orçamento de consulta (top-3 notas rag / todas no full, 16k).

## Execuções (`run.sh`, retomável; pula o que já tem `metrics.json`)

EMemBench (seed 1, dificuldades −1 e 50, N=161), MemEye (8 tarefas × 4, 4 rotações), Mem-Gallery (4 tarefas × 10):
`sleep_rag` e `sleep_full` nos três; ablação `sleep_rag_label` em MemEye e Mem-Gallery; controle `sleep_rag_defaultprompt` no
Mem-Gallery. Cache de consolidação separado (`data/cache/sleep_h2v2`). As notas de cada tarefa são despejadas em
`<bench>/<run>/notes/*.json` (EMemBench: `notes_dif*.json`) para os diagnósticos.

## Diagnósticos em `results.md`

Retenção de id de imagem, cobertura léxica da evidência (`clue`) e "nota de evidência no contexto" (rag), com a mesma função de
`analise/features.py`; no EMemBench, fração de passos cuja ação está numa nota que contém o passo, contagem de ações nas notas
e divisão factual / not-answerable.

## Incidente registrado

Primeiro lançamento (07:30) abortado após ~4 min: o exemplo fixo `[D9:3 | D9:IMG_001]` no prompt fazia o VLM inventar ids nesse
formato nas notas do EMemBench. Corrigido (commit 3b777a3: exemplo tirado do próprio episódio), cache v2 apagado e tudo relançado.
