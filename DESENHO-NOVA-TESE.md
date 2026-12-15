# DESENHO — nova tese: fidelidade da memória comprimida, busca, índice e abstenção

Escrito em 15/12/2026 (Fortaleza, UTC-3), **antes de qualquer código desta proposta e antes de qualquer inferência dela**, e **antes de a rodada da H2 v5 terminar** (a v5 não foi analisada para escrever este desenho; ver §0). Só desenho: nenhuma linha de código nova, nenhuma inferência. Tudo local, gratuito, sem treino, mesmo VLM (Qwen3-VL-4B-Instruct 4 bits, decodificação gulosa) e mesmo MiniLM.

## 0. Estado da v5 no momento da escrita (sem análise)
`experiments/2026-12-15_h2v5/logs/driver.log` (worktree `../sono-memoria-agentes-v5`), último trecho às 07:27 (Fortaleza): `done emembench_s4/sleep_full rc=0 2026-12-15 07:00:51`, `start memgallery/sleep_full 2026-12-15 07:00:52`. O processo `run_v5.sh` (PID 22784) estava vivo, com 3 h 59 min de execução. Faltavam o Mem-Gallery full e o MemEye full. Nenhum número da v5 foi lido para este desenho; a v5 entra abaixo só como comparador descritivo quando existir.

## 1. O que já existe no projeto (e em que esta proposta difere)
Este é o ponto mais importante do desenho: **dois dos quatro mecanismos já têm uma versão implementada**; a proposta não os "descobre", testa-os de outro jeito.

| Mecanismo | O que já foi feito | Resultado já observado | O que a proposta nova muda |
|---|---|---|---|
| **M1 Busca híbrida (densa + BM25 + reordenação)** | **v3** (commit `ca11063`): BM25 (k1 = 1,2, b = 0,75) + RRF (k = 60) + reforço de id citado, **sempre ligado**, sobre notas do sono; índice lexical = **só linhas-chave + ids** (≈ 20 % da nota). **v4** (`e11e543`): mesma fusão, **condicionada** (id citado ou termo de idf ≥ 2,0), mesmo índice (linhas-chave + ids), mais vizinho temporal da mesma sessão. Ablação `no_bm25` (2026-12-14). | v3: pior que H3 v2 em MemEye rag e Mem-Gallery rag (nota de evidência no top-3: 0,500 / 0,600 contra 0,594 / 0,800 da H3); resolveu o "step N" do EMemBench (1,000 contra 0,180). v4: BM25 ligado em 93/161, 17/32, 36/40 das perguntas. Ablação: retirar o BM25 piora só o Mem-Gallery (v4 − `no_bm25` = +0,100 [+0,056; +0,145], Holm 0,005); EMemBench e MemEye equivalentes. | (i) índice lexical sobre o **texto inteiro da nota guardada**, não só linhas-chave; (ii) aplicado à **memória da H3 (sumarização)**, onde nunca foi testado; (iii) **passagens** (linhas da nota) além da nota; (iv) **duas etapas** (recuperar 8 candidatas, reordenar por evidência de passagem) — a v3/v4 não tinham reordenação, só fusão de rankings; (v) sem gatilho (o gatilho da v4 vira ablação). Hipótese a testar: o ganho do BM25 no Mem-Gallery é de **recuperação** e se repete em outros benchmarks quando o índice cobre o texto completo. |
| **M2 Registro de cobertura** | **v5** (`DESENHO-V5.md` §1.4, em execução; resultado desconhecido): lista **estática** de sessões/datas cobertas (diálogos) ou faixa de passos e objetos do Crafter **nunca observados** (vocabulário fixo), ≤ 3 % de S, dentro dos 30 % de âncoras; os P/R negativos do rehearsal são verificados contra ele. O prompt de resposta não muda. | Nenhum ainda (a v5 não terminou). Na v4, a perda no full veio das perguntas "not answerable": −0,123 [−0,199; −0,048]. | Registro de **vocabulário perdido** (termos que estavam nos originais e não estão nas notas), consultado **na hora da pergunta** por uma sonda determinística que escreve uma linha curta de evidência no contexto. A v5 não tem sonda de consulta. A v5 entra como ablação (registro estático da v5 × sonda nova × placebo), de modo que o resultado fica interpretável **qualquer que seja** o resultado da v5. |
| **M3 Índice hipocampal** | Nada. As notas da H3/sono guardam ids de proveniência (uid, id de imagem), mas as imagens e o texto bruto são descartados após a legendagem e **nenhuma imagem entra no contexto** das memórias comprimidas. | — | Ponteiros por fato (sessão, turno, id de imagem) e releitura do original apontado na hora da pergunta, **com o original guardado dentro de S** (§4.3). |
| **M4 Monitoramento da fonte** | Nada. | — | Marca de origem por fato (V visto na imagem, T dito no texto, I inferido pelo modelo) e verificação de evidência na consulta. **Diferença do M2:** o M2 responde "este **termo** nunca apareceu?" (cobertura da tarefa, global); o M4 responde "o **fato** recuperado vem de que **tipo de fonte**, e a pergunta é sustentada por fonte observada ou só por inferência?" (confiabilidade do fato, local). Um pode funcionar sem o outro, e as ablações os separam. |

## 2. Tese e hipóteses
**Tese.** A perda de acurácia da memória comprimida em relação ao RAG denso e ao contexto completo vem da **perda de fidelidade na compressão**, e é recuperável pela forma como a memória é **buscada**, pelo que ela guarda sobre a **origem** dos fatos e **sobre o que não foi observado**, e pela possibilidade de **reler o original** pontado, e não por replay nem por separação de padrões.

Evidências que motivam (todas de rodadas já feitas; **a tese foi formulada depois de ver esses resultados, nos mesmos benchmarks — ver §10, limite de confirmação**): sono (v4) e sumarização (H3 v2) ficam abaixo da Fase 1 em 9/12 e 10/12 contrastes; v4 ≈ H3 (os protótipos da v4 são os blocos da H3: `no_proto` muda ≤ 0,004); replay forçado não ajuda e piora o Mem-Gallery (F1, F3 das ablações); H1 não apoiada; único componente com efeito comprovado: BM25+RRF, só no Mem-Gallery; a perda da v4 no full vem das perguntas "not answerable". Referência de teto: `dense_rag` ganha de H3 v2 por +0,046 (EMemBench), +0,121 (MemEye) e +0,100 (Mem-Gallery).

Hipóteses (rag, salvo indicação; "melhor" = diferença pareada > 0 com p Holm < 0,05 na família indicada):
- **HT (sistema):** o sistema completo `FULL` (M1+M2+M3+M4) supera a H3 v2 em pelo menos um benchmark, sem perda em nenhum.
- **H-M1 (busca):** M1 sobre as **mesmas notas da H3 v2** supera a recuperação densa da H3 (efeito de recuperação puro, sem mudar orçamento).
- **H-M2 / H-M4 (abstenção):** no EMemBench, M2 e M4 aumentam a acurácia em "not answerable" **sem** perder em factuais (não inferioridade, margem −0,05). Nos outros benchmarks só se exige "não piora" (TOST ±0,05).
- **H-M3 (fidelidade):** reler originais pontados melhora MemEye e Mem-Gallery (benchmarks em que a imagem importa), dentro do mesmo orçamento.
- **H-recuperação:** o sistema fecha ≥ 50 % da distância entre H3 v2 e `dense_rag` (descritivo, agregado padronizado).
- **H-nula (falsificação):** se `FULL` for equivalente à H3 (TOST ±0,05) nos 3 benchmarks, ou pior, a tese "fidelidade/busca/origem" **não** é apoiada, e o limite está na própria compressão sob este orçamento e VLM.

## 3. Orçamento (igual ao da H3 v2; PROTOCOLO §4b e `ORCAMENTO.md` v2)
Mesmo VLM, mesmo MiniLM, mesmas legendas em cache. **A memória guardada total, incluindo tudo o que os mecanismos acrescentam, fica ≤ S = ⌊0,6·T_full⌋** (cabeçalhos incluídos), com redução ≥ 40 % verificada por tarefa.

| Item | H3 v2 | Sistemas novos |
|---|---|---|
| Chamadas de legenda | N_cap (cache) | idênticas (mesmo cache) |
| Chamadas de consolidação | N_h3 pedaços | **iguais a N_h3** (mesmos pedaços de ≤ 1 500 tokens de entrada) |
| Tokens gerados | ≤ G_h3 | ≤ G_h3, com tetos **menores** (reservas, §3.1); o que o código escreve (tags, registro, ponteiros) conta como gerado (regra conservadora herdada da v4/v5) |
| Memória guardada | ≤ S | notas + marcas + registro + ponteiros + **arquivo de originais retidos** ≤ S (originais contam: texto pelo `count_text_tokens`, imagem pelo `image_tokens` da contagem de T_full) |
| Índices derivados (BM25, embeddings de passagem, sonda) | embeddings de nota (bytes registrados, não contam em tokens) | mesma regra: **metadado de consulta**, derivado do texto já guardado, reportado em bytes, fora de S (como o índice BM25 da v3/v4) |
| Consulta | top-3 notas (rag) ou todas até 16 000 tokens (full) | **contexto ≤ B_q(q) = tokens do contexto que a H3 v2 monta para a mesma pergunta** (calculado offline com as notas em cache e só o texto da pergunta). Itens que passam do limite são cortados pela regra fixa do §4.3 |

### 3.1 Reservas e as duas famílias de notas
Para caber o registro, as marcas e o arquivo dentro de S sem mexer no teto, as **notas são regeradas com teto menor** (mesmo número de chamadas; o corte de memória continua ≥ 40 %):
- **N_leve**: teto de notas = (1 − r)·0,6·T_chunk com **r = 0,06** (3 % registro M2 + 3 % marcas M4). Usada por C0, M2, M4 e M1 (variante em N_leve).
- **N_idx**: r = 0,06 + ρ, com **ρ = 0,20** (fração de S para o arquivo de originais, M3). Usada por C1, M3, FULL e leave-one-out.
- **Notas da H3 v2 originais (cache existente)**: usadas **só** por `M1_h3`, que não muda o orçamento (efeito de recuperação puro, comparação totalmente pareada com a H3 v2 já rodada).
- Controles de custo: **C0** (N_leve, recuperação densa da H3, sem mecanismos) e **C1** (N_idx, idem). Eles medem o "imposto da reserva" (efeito de encolher as notas) e permitem atribuir o efeito do mecanismo à informação, não ao tamanho. Todas as notas regeradas usam os mesmos prompts da H3 v2 (só muda o teto).
- Lembrete de risco já registrado: a H3 v2 do Mem-Gallery foi regerada e coincide só em 17–18 de 40 predições antigas (causa não confirmada). Por isso **a comparação de atribuição é sempre contra C0/C1** (mesmo processo de geração), e a H3 v2 é a referência pré-registrada do critério de sucesso.

## 4. Os quatro mecanismos

### 4.1 M1 — Busca híbrida em duas etapas (`hybrid.py`)
Alvo: recuperar a nota certa quando a similaridade densa da nota falha. Observação offline que motiva: o MiniLM trunca a entrada em 256 pedaços de palavra (`sentence_bert_config.json`), e **48,7 % dos 464 resumos em cache** (`data/cache/summaries_v2`, que mistura benchmarks) passam disso, então o embedding da nota ignora a parte final dela. O número será recalculado sobre as notas realmente guardadas antes de rodar (diagnóstico §8).
1. **Passagens.** Cada linha da nota (as notas são listas de itens) é uma passagem, com o id da nota. Notas sem quebras de linha são divididas em janelas de ≤ 48 palavras, sem sobreposição. Embeddings MiniLM das passagens (metadado de consulta).
2. **Etapa 1, recall (K_c = 8 candidatas, ou todas se houver menos).** RRF com pesos iguais e k = 60 sobre três rankings de notas: (a) denso da nota (idêntico ao da H3); (b) denso por passagem (maior similaridade entre as passagens da nota); (c) BM25 (k1 = 1,2, b = 0,75, idf de Robertson–Spärck Jones) sobre o **texto inteiro da nota guardada**, incluindo cabeçalho e ids. Tokenização e lista de parada: as de `_lex_tokens` da v3/v4 (comparabilidade). Reforço de id citado: `id_boost = 1,0`, regra da v3/v4 (`step N` → `t=N`/`frame_tN`; ids compostos), mantida porque funcionou.
3. **Etapa 2, reordenação.** Para as K_c candidatas, o escore de evidência da nota é o **maior escore de passagem**, onde o escore da passagem é o RRF (k = 60) entre o rank denso e o rank BM25 **dentro do conjunto de passagens das candidatas**; desempate pelo escore da etapa 1. As 3 melhores notas formam o contexto, **na ordem cronológica da H3** (a ordem não muda no primário). Sem vizinho de grafo (as ablações mostraram o grafo dispensável).
4. **Sem gatilho** (a v4 ligava a fusão condicionalmente). O gatilho idf ≥ 2,0 da v4 e a ordem por relevância viram ablações.
Hiperparâmetros: todos fixados acima, valores-padrão da literatura (Cormack et al. 2009; Robertson & Zaragoza), sem ajuste nos dados de teste.

### 4.2 M2 — Registro de cobertura com sonda de consulta (`coverage.py`)
Alvo: dar à memória uma noção do que **foi observado e não ficou nas notas**, para que a ausência de um termo (em EMemBench, "not answerable") possa ser sinalizada.
- **Escrita (determinística, sem VLM).** Para cada tarefa/episódio, lista de **vocabulário perdido**: radicais de palavras de conteúdo (minúsculas, ≥ 4 letras, fora da lista de parada) que ocorrem nos textos originais e legendas das unidades e **não** ocorrem em nenhuma nota. Ordenada por frequência bruta decrescente, truncada em L = ⌊0,03·S⌋ tokens (contados dentro de S). Guarda também a bandeira `completo` (todo o vocabulário perdido coube?) e as faixas de sessões/datas/passos cobertos. Nada vem de perguntas, respostas ou alternativas.
- **Consulta (determinística).** Termos de conteúdo da pergunta (≥ 4 letras, fora da lista de parada, fora de ids) são classificados em PRESENTE (aparece em alguma nota), PERDIDO (no registro, não nas notas) ou SEM REGISTRO (em nenhum). Linha de evidência (≤ 40 tokens, em inglês, no formato fixo `[coverage] no record of: x, y` ou `[coverage] seen but not kept in notes: z`): a primeira só é emitida quando o registro está **completo** (`completo` verdadeiro) e há ≥ 1 termo SEM REGISTRO; com registro truncado, nenhum aviso de ausência (estado "desconhecido" ≠ "ausente"). Fração de tarefas com registro completo é diagnóstico.
- **Diferença da v5:** a v5 guarda uma lista estática (sessões/datas, objetos do Crafter nunca vistos) e não consulta; aqui o registro cobre o vocabulário **dos benchmarks de diálogo também**, e a **sonda** escreve a linha no contexto da pergunta.
- Prompt de resposta **não muda** (sem dica de abstenção); a linha de evidência vai no bloco de memória.

### 4.3 M3 — Índice hipocampal: ponteiros e releitura (`indexed.py`)
Alvo: trazer de volta o detalhe perdido (inclusive imagem) sem guardar tudo.
- **Ponteiros.** Cada item de nota recebe, quando o gerador citou o episódio, um ponteiro curto `⟨sessão:turno ; id_de_imagem⟩` (as notas da H3/sono já citam rodadas e ids; o código normaliza o formato). O ponteiro é texto da nota e conta em S como qualquer outro token.
- **Arquivo de originais (conta em S).** Para cada tarefa guarda-se, por unidade, o **texto original** (fala, legenda oficial, linha de estado/ação do Crafter) e a **referência à imagem original** (a imagem em si fica no disco; seu custo é o `vlm.image_tokens` usado em T_full). O arquivo ocupa no máximo ρ·S = 0,20·S tokens, **contando texto e imagem** como no T_full. Isto responde à pergunta "o original conta?": **sim, conta**, e por isso as notas ficam menores (§3.1) para manter o corte ≥ 40 %.
- **Quais originais são retidos (regra fixa, sem perguntas).** Lacuna de fidelidade de uma unidade = soma dos idf (dentro da tarefa) das palavras de conteúdo da unidade que **não** aparecem na nota que a cobre, dividida pela soma dos idf de todas as suas palavras de conteúdo. Seleção gulosa por lacuna por token de custo, até encher ρ·S. Unidades não retidas ficam só com o ponteiro (a releitura devolve vazio).
- **Releitura na consulta.** O contexto é montado com as 2 melhores notas da M1 (em vez de 3) e **sobra** `r(q) = B_q(q) − tokens(2 notas + linha de evidência)` tokens para originais: candidatos = originais retidos apontados pelas **duas** notas escolhidas, ordenados pelo escore híbrido (RRF denso MiniLM + BM25 da pergunta contra o texto original); inclui-se um original por vez, com seu custo (texto ou texto + imagem), enquanto couber em r(q); a imagem entra como imagem ao VLM (384 px, como no RAG denso). Se nada couber, nenhum original. As notas ficam em 2 porque as N_idx são ≈ 26 % menores: duas delas ocupam cerca de 1,5 notas da H3, e o restante do B_q vira releitura. Esta regra evita aumentar o custo de consulta e é declarada antes.
- **Modo full:** sem recuperação não há a quem apontar a releitura (todas as notas já entram até 16 000 tokens); M3 só é avaliado em rag. O full usa as notas N_idx com M2/M4.
- **Se contar tudo quebrasse o corte de 40 %:** não quebra por construção (S total é o teto). A variante alternativa `arquivo_ilimitado` (todos os originais fora de S, redução 0 %) **não** é comparável em custo e serve só de **teto do índice** (§6, T4); os resultados dela nunca entram no critério de sucesso nem em alegação de redução de memória.
- Observação: M3 é o primeiro mecanismo em que **imagens entram no contexto** de uma memória comprimida; no MemEye (imagens ≈ 438 de 848 unidades) isso pode ser o maior efeito ou o maior risco (prompt mais longo, VLM de 4 B). Medido por ablação (§6).

### 4.4 M4 — Monitoramento da fonte (`source_tags.py`)
Alvo: distinguir o que foi visto, dito e inferido, para sustentar abstenção e reduzir alucinações do próprio sumarizador.
- **Marcas (determinísticas, depois da geração, sem chamada extra ao VLM).** Cada item (linha) da nota recebe `V` (visto: ≥ 50 % de suas palavras de conteúdo aparecem na legenda/imagem das unidades que ele cita), `T` (dito: ≥ 50 % no texto/diálogo/estado dessas unidades), `VT` (ambos) ou `I` (inferido: nenhum dos dois). Limiar 0,50, o mesmo da verificação de fundamentação da v5. Itens sem unidade citada são verificados contra todas as unidades do pedaço. A marca ocupa ≈ 2 tokens por item e conta em S (reserva de 3 %).
- **Consulta.** O VLM vê as marcas nas notas (parte do texto). Além disso, a **verificação de fonte** olha os itens das notas recuperadas que casam com os termos de conteúdo da pergunta: se há casamento e todos são `I`, escreve `[source] only inferred, no observed record`; se não há casamento nenhum entre os itens das notas recuperadas, não escreve nada (isso é papel do M2). A linha e a do M2 compartilham o mesmo bloco de ≤ 40 tokens.
- **Diferença do M2 e da v5:** a v5 registra cobertura de sessões/objetos por tarefa; o M4 marca a **modalidade de cada fato**; não depende de vocabulário fixo.

## 5. Como se combinam
Fluxo na consulta (`FULL`): (1) M1 ordena as notas (recall + reordenação por passagem); (2) M2 e M4 produzem o bloco de evidência (≤ 40 tokens); (3) M3 usa as 2 melhores notas e preenche o resto do B_q com originais pontados; (4) prompt de resposta do benchmark, inalterado. Interações previstas e testadas: M1 × M3 (a releitura depende de a nota certa ser escolhida); M2 × M4 (ambos geram a mesma linha de evidência; o bloco é único, sem somar tokens); M3 × M4 (originais releídos podem corrigir uma marca `I`).
Ordem de implementação: M1 → M4 → M2 → M3 (do que mais reusa código ao que mais mexe em contexto e orçamento).

## 6. Sistemas e ablações (cada mecanismo isolado)
Todos em rag nos 3 benchmarks, salvo indicação. `A − B` = diferença pareada.

| Camada | Sistema | Notas | Mecanismos | Para que serve |
|---|---|---|---|---|
| Ref. | **H3 v2** | originais | nenhum | referência do critério de sucesso (cache da amostra maior) |
| Ref. | v4, v5, dense_rag, full_context | — | — | comparadores (v5 só descritivo, quando houver) |
| Controle | **C0** | N_leve | nenhum (recuperação densa da H3) | imposto da reserva leve |
| Controle | **C1** | N_idx | nenhum | imposto da reserva com arquivo |
| T1 | **FULL** | N_idx | M1+M2+M3+M4 | sistema completo (primário) |
| T2 (isolados) | `M1_h3` | originais da H3 | M1 | recuperação pura, 100 % pareada com a H3 v2 |
| T2 | `M1_leve` | N_leve | M1 | M1 contra C0 |
| T2 | `M2` | N_leve | M2 | M2 contra C0 |
| T2 | `M4` | N_leve | M4 | M4 contra C0 |
| T2 | `M3` | N_idx | M3 (recuperação densa da H3 para escolher notas) | M3 contra C1 |
| T3 (leave-one-out) | `FULL−M1`, `FULL−M2`, `FULL−M3`, `FULL−M4` | N_idx | três dos quatro | contribuição marginal (FULL − ablação) |
| T4 (dentro do mecanismo, exploratório) | M1: sem reordenação; sem passagens; com gatilho da v4; sem `id_boost`; ordem por relevância. M2: registro estático da v5 (se o código da v5 for mesclado) × sonda nova × **placebo** (registro de outra tarefa, mesmo tamanho). M3: só texto; só imagem; `arquivo_ilimitado` (teto, sem alegação de custo). M4: marcas só na sonda (invisíveis ao VLM); marcas embaralhadas (placebo) | variados | variados | separar partes e checar que o efeito é informação, não tamanho |

Leitura das ablações: um mecanismo "contribui" se FULL − (FULL−mecanismo) > 0 com Holm < 0,05 (T3) **e** o isolado (T2) concorda em sinal; "atrapalha" se negativo e significativo; "dispensável/equivalente" se IC 95 % ⊂ ±0,05; senão "inconclusivo" (mesmas classes das ablações da v4). O efeito do imposto de reserva é C0 − H3 v2 e C1 − H3 v2.
Condicionais (declaradas antes): T2/T3 de M2 e M4 rodam **só no EMemBench** (onde existe abstenção) mais uma checagem de não piora em MemEye e Mem-Gallery apenas para o `FULL`. Se `FULL` for pior ou equivalente à H3 v2 em todos os 3 benchmarks e C1 também, T3 e T4 não rodam (a atribuição de um nulo não informa); `M1_h3` roda sempre por ser barato.

## 7. Pré-registro da avaliação
- **Dados:** os mesmos 3 benchmarks e **os mesmos splits da amostra maior**: EMemBench 650 (seeds 1–4, dificuldades −1 e 50; chave (seed, id, dificuldade)), MemEye 371 (chave (tarefa, qa_index); EM sem viés), Mem-Gallery 298 (F1). `full_context` nos mesmos subconjuntos de antes (MemEye 96, Mem-Gallery 60).
- **Comparadores:** H3 v2 (referência primária), H2 v4, H2 v5 (descritivo, só quando concluída, sem entrar no critério), `dense_rag`, `full_context`, C0 e C1.
- **Primário (família de 3 testes, Holm):** `FULL − H3 v2`, rag, um teste por benchmark. **Secundário de segurança (família de 1):** EMemBench full, `FULL − H3 v2`, para checar que não há perda no modo full.
- **Secundário de abstenção (EMemBench, rag e full, Holm sobre 4 testes):** acurácia em "not answerable" (n = 146 em 650; identificadas pelo gabarito, só na análise) para `FULL`, M2 e M4 contra C0/C1; e acurácia em factuais com **não inferioridade** (margem −0,05, TOST).
- **Estatística:** bootstrap pareado (10 000 repetições, semente 20261212), permutação por inversão de sinais, TOST ±0,05, McNemar só indicativo, IC em dois níveis (grupo = episódio/tarefa/cenário) como sensibilidade, DMD = 2,802·DP/√n, Holm dentro de cada família. Agregado dos 3 benchmarks por permutação padronizada e DerSimonian–Laird, secundário. Classes: melhor/pior se p Holm < 0,05; equivalente se IC 95 % ⊂ ±0,05; senão inconclusivo.
- **Descritivo:** memória (tokens guardados, redução, bytes de índice), chamadas, tokens de contexto, tempo; recuperação (nota de evidência no top-3 nas perguntas com pista anotada: MemEye 32, Mem-Gallery 35 — diagnóstico, nunca usado para ajustar); fração do hiato H3 → `dense_rag` fechada.
- **Critério de sucesso (declarado antes):** a tese (HT) é **apoiada** se, ao mesmo tempo, (i) `FULL` é melhor que a H3 v2 em ≥ 1 benchmark do primário com p Holm < 0,05; (ii) nenhum benchmark do primário é significativamente pior (Holm); (iii) EMemBench full não é significativamente pior que a H3 v2 (Holm); (iv) `budget_ok` e `contexto ≤ B_q` verdadeiros em todas as tarefas, com redução de memória ≥ 40 %. É **parcialmente apoiada** se (ii)–(iv) valem, (i) falha, mas há melhora significativa e não inferior em abstenção (H-M2/H-M4). É **refutada** se `FULL` é equivalente (IC ⊂ ±0,05) ou pior em todos os 3. As hipóteses por mecanismo seguem a leitura do §6. O resultado da v5 não altera este critério.
- **Controle de vazamento (obrigatório):** (a) `store()` recebe só unidades (diálogo, legendas, ids, datas, texto/estado do Crafter, imagens); (b) a consulta recebe apenas o texto da pergunta que o agente vê (como na H3 e no RAG denso, incluindo as alternativas do MemEye) e a memória; nunca o gabarito, o campo "not answerable", as anotações `clue` nem os rótulos de tarefa de teste; (c) as marcas V/T/I, o registro, a seleção de originais e a sonda não usam sinais de teste; (d) os gabaritos só são lidos pelo avaliador depois das respostas; (e) testes de unidade: VLM de mentira que registra todos os prompts (sem texto de pergunta de teste em prompt de escrita), memória e contextos **idênticos** com e sem as respostas/gabaritos/`clue` presentes ou embaralhados nas tarefas, e contexto ≤ B_q.
- **Reprodutibilidade:** semente 0, cache de consolidação próprio (`data/cache/nt_*`, versão e tetos na chave), 50 testes atuais continuam passando, H3 v2/v4/v5 inalteradas byte a byte (módulos novos, nada alterado nos antigos).

## 8. Plano de implementação (a executar só com aval, depois que a v5 terminar)
1. Worktree e ramo novos (`../sono-memoria-agentes-nt`, ramo `nova-tese`), como na v5, para não tocar a árvore principal nem a worktree da v5.
2. Módulos: `hybrid.py` (M1), `coverage.py` (M2), `indexed.py` (M3), `source_tags.py` (M4) e `IndexedMemory(SummaryMemory)` com `--memory indexed --mechs m1,m2,m3,m4 --notes {h3,leve,idx}`; as rotinas de consulta reusam `_BM25` e `_lex_tokens` da v3/v4 (importação, sem copiar).
3. Testes: orçamento (`budget_ok` por tarefa, S total com arquivo e marcas), contexto ≤ B_q, vazamento, determinismo, ponteiros, estados do M2 (presente/perdido/sem registro/desconhecido), marcas V/T/VT/I com unidades falsas, M1 reproduz a H3 quando passagens/BM25 são desligados.
4. **Diagnósticos offline, sem VLM e sem custo, antes de qualquer rodada** (para checar bugs e viabilidade, nunca para ajustar parâmetros): (a) fração de notas > 256 pedaços de palavra nas notas reais; (b) divisão de T_full em texto e imagem por benchmark (com `image_tokens` reais; a ordem de grandeza é imagens ≈ 144 tokens quando a imagem tem 384 px) para confirmar que ρ = 0,20 comporta originais úteis; (c) contagem de perguntas "not answerable" em cada benchmark; (d) fração de tarefas com registro M2 completo; (e) recuperação da nota de evidência no top-3, densa × M1, nas perguntas com `clue` (só diagnóstico). Se M1 ficar muito abaixo da densa, é sinal de erro de implementação a depurar, e não motivo para trocar hiperparâmetros.
5. Execução: `experiments/AAAA-MM-DD_nova_tese/run.sh`, retomável, `nice -n 10`, ≤ 2 threads, uma etapa por vez, só depois do fim da v5, em ordem: consolidação N_leve e N_idx → T1 (C0, C1, FULL rag; EMemBench full para C1 e FULL) → `M1_h3` → T2/T3 conforme as condicionais → full de MemEye e Mem-Gallery (FULL e C1) se o primário for promissor.

### Tempo estimado (nice, ≤ 2 threads; baseado no DESENHO-V5 §6)
Consolidação ≈ 46 min por família de notas (≈ 1,5 h as duas); rag ≈ 74 min por sistema nos 3 benchmarks (M3 deve ser mais lento: prompts com imagens); full ≈ 4,3 h por sistema nos 3 benchmarks (≈ 70 min só EMemBench). T1 rag + EMemBench full ≈ 1,5 + 3,7 + 2,3 ≈ **7–8 h**; T2 ≈ 5 h; T3 ≈ 5 h; full de MemEye/Mem-Gallery (2 sistemas) ≈ 6 h. Total ≈ 23 h se tudo rodar; ≈ 8 h até o veredito do primário. A v5 está rodando mais rápido que a estimativa do desenho dela, então estes números são limites superiores.

## 9. Não fazer
Aumentar S ou o contexto além de B_q; trocar o VLM ou o embedder; usar LLM-juiz ou API paga; mudar o prompt de resposta; ajustar qualquer hiperparâmetro depois de ver resultados; contar o arquivo ilimitado como memória comparável; usar os resultados da v5 para escolher parâmetros daqui.

## 10. Limites e riscos declarados
- **Confirmação limitada:** a tese nasce de resultados já observados nestes mesmos benchmarks, e as hipóteses são adaptativas. Mitigações: hiperparâmetros fixados antes, nenhum ajuste nos dados, mesma família de testes. Para uma confirmação real do eixo de abstenção, o EMemBench permite **seeds novas (5–8)** com política aleatória semeada, nunca avaliadas; é uma etapa opcional (H3 v2, C1 e FULL, rag e full), a definir se o primário for promissor. MemEye e Mem-Gallery não têm dados novos.
- Um só VLM (Qwen3-VL-4B 4 bits); EMemBench com política aleatória semeada e sem paráfrase GPT-4o; `full_context` só em subconjunto nos outros dois; H3 do Mem-Gallery regerada (por isso C0/C1).
- Imagens relidas podem aumentar a latência e confundir o VLM pequeno; o M3 pode piorar o resultado, e a ablação "só texto" existe para isso.
- Abstenção em MemEye/Mem-Gallery pode não existir (confirmar no diagnóstico c); nesse caso M2/M4 ali só têm teste de não piora.
- O registro M2 pode estar truncado em tarefas grandes (então emite poucos avisos); isso é medido, não corrigido.
- A v5 ainda não terminou; se o registro estático dela funcionar, o M2 novo precisa mostrar vantagem sobre ele (T4) para ser contado como contribuição.
