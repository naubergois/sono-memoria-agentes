# Fusão de Evidências Multi-Fonte para Memória Episódica Visual Comprimida em Agentes VLM

[English](README.md) · **Português (Brasil)** · [Vídeos da pesquisa](videos/README.md)

Código, pré-registros, resultados experimentais, manuscrito e vídeos do estudo preparado para submissão à **Information Fusion** (Elsevier):

> *Multi-Source Evidence Fusion for Compressed Visual Episodic Memory in VLM Agents under a Strict Storage Budget.*
> Francisco Nauber Bernardo Gois, Lucas Alberto Fumagalli Coelho, Daniel Valente de Macedo, Vládia Célia Monteiro Pinheiro, Adriano Bessa Albuquerque, Alexandre Lobo.

Repositório: https://github.com/naubergois/sono-memoria-agentes

**Comece por aqui**

| Quero... | Vá para |
|---|---|
| Entender a pesquisa em linguagem simples | [Visão geral e motivação](#1-visão-geral-e-motivação) |
| Acompanhar a evolução da pesquisa (falsificação do sono -> fusão de evidências) | [Arco da pesquisa](#2-arco-da-pesquisa-ciência-honesta) |
| Ver os números verificados e as limitações | [Resultados](#3-principais-resultados-verificados) e [Limitações](#4-limitações-relatadas-no-artigo) |
| Assistir aos vídeos curtos | [Vídeos da pesquisa](#5-vídeos-da-pesquisa) · [`videos/`](videos/README.md) |
| Ler o manuscrito | [`paper/main.pdf`](paper/main.pdf) (35 páginas, em inglês) |
| Pegar os arquivos da submissão à revista | [`paper/submission_IF/`](paper/submission_IF/) |
| Conferir se cada número do artigo bate com os dados | `python3 paper/audit_manuscript.py` (saída esperada: `checks: 699 failures: 0`) |

## Resumo

Agentes baseados em modelos de visão-linguagem (VLMs) com históricos multimodais longos precisam comprimir a memória episódica, mas a compressão descarta identificadores lexicais, a proveniência por modalidade e detalhes não registrados. Formulamos a fidelidade da memória comprimida como um problema de **fusão de evidências multi-fonte** sob um orçamento estrito de armazenamento (no máximo 60 % da memória de contexto completo, isto é, redução de pelo menos 40 %) e um orçamento de contexto na hora da pergunta igual ao da sumarização de mesmo custo (H3 v2).

1. **Estudo 1 (falsificação pré-registrada).** A consolidação por "sono" computacional (replay, protótipos, separação de padrões; H2 v4 e H2 v5) não superou o H3 v2 com o Qwen3-VL-4B. A fusão de recuperação léxica-densa foi o único sinal positivo.
2. **Estudo 2 (FULL).** Um sistema de fusão de evidências que preserva o orçamento, combinando fusão de rankings léxica-densa em dois estágios (M1), um registro de cobertura (M2), um índice inspirado no hipocampo com releitura seletiva de originais retidos (M3) e etiquetas de proveniência por fato (M4).
3. **Confirmação e replicação.** O FULL foi confirmado em seeds inéditas 5-8 do EMemBench e testado em duas replicações independentes (Gemma 3 4B e Ministral-3-3B). Cada um dos dois ganhos de recuperação reapareceu em uma das duas replicações (EMemBench no Ministral-3-3B, Mem-Gallery no Gemma 3 4B), e as três famílias cumprem a redução de armazenamento, sem regressões estatisticamente detectadas nos contrastes pré-especificados.

Todos os modelos são VLMs locais em 4 bits, executados com MLX em Apple Silicon; não foram usadas APIs pagas nem juiz LLM.

## 1. Visão geral e motivação

**O problema.** Um agente baseado em VLM acumula um *histórico episódico* longo: conversas com imagens, ou a sequência de observações e ações de um agente em um ambiente simulado. Em algum momento esse histórico não cabe mais na janela de contexto do modelo nem no orçamento de armazenamento. A solução comum é a **compressão**: o próprio modelo reescreve o histórico em notas textuais mais curtas (sumarização), e as perguntas posteriores são respondidas a partir dessas notas.

**Por que a sumarização perde fidelidade.** Comprimir tem custo. Os resumos tendem a perder nomes, códigos e outros identificadores exatos; confundem se um fato foi *visto* em uma imagem, *dito* no diálogo ou apenas *inferido*; e não guardam registro do que ficou de fora. Quando a pergunta depende justamente desses detalhes, o agente responde pior do que responderia com o histórico bruto. Nos nossos dados, a recuperação densa sobre as unidades brutas, sem compressão, supera a sumarização de mesmo custo (H3 v2) no modo de recuperação em +0,045 (EMemBench), +0,121 (MemEye) e +0,101 (Mem-Gallery).

**O orçamento.** Todo sistema de memória deste estudo pode armazenar no máximo `S = floor(0,6 x T_full)` tokens de conteúdo, onde `T_full` é o tamanho da memória de contexto completo, ou seja, uma redução de **pelo menos 40 %**. Cabeçalhos, metadados escritos pelos mecanismos e originais retidos contam dentro de `S`. Na hora da pergunta, o contexto entregue ao modelo não pode passar do contexto que o H3 v2 monta para a mesma pergunta. Índices derivados (BM25, embeddings de passagens, sondas) são metadados de consulta e são reportados em bytes fora de `S`.

**A ideia.** Tratamos a recuperação da fidelidade perdida como um problema de **fusão de evidências multi-fonte**: em vez de confiar em um único texto comprimido e em uma única pontuação de similaridade densa, o agente combina vários canais de evidência complementares (rankings de recuperação lexical e densa, sinais de cobertura, etiquetas de proveniência e registros originais selecionados), sem ultrapassar o orçamento de armazenamento ou de contexto da sumarização simples.

## 2. Arco da pesquisa (ciência honesta)

### Estudo 1: falsificação pré-registrada do sono computacional (H2 v4 / H2 v5 vs H3 v2)

- **Hipótese.** Inspirado na neurociência, o projeto partiu da ideia de que um ciclo offline de "sono", com replay priorizado por surpresa, consolidação em protótipos, grafo episódico, poda homeostática e separação de padrões para reduzir interferência, ajudaria um agente VLM a lembrar melhor, reduzindo a memória em pelo menos 40 %.
- **Teste.** A sumarização de mesmo custo (H3 v2) foi declarada *de antemão* como controle de falsificação. Os sistemas de sono H2 v4 e H2 v5 foram comparados com ela no Qwen3-VL-4B (4 bits), em três benchmarks públicos de memória episódica multimodal: EMemBench (parte visual, Crafter), MemEye e Mem-Gallery.
- **Resultado: a hipótese não foi sustentada.**
  - O H2 v4 não foi melhor em nenhum dos seis testes primários (todos com Holm p >= 0,249) e, no agregado pré-registrado dos três benchmarks em modo completo, foi *pior* (média padronizada -0,082, Holm p = 0,005).
  - O H2 v5 recuperou a abstenção perdida pelo v4, mas não cumpriu seu critério de sucesso: nenhum teste primário o favoreceu com Holm < 0,05 (o mais próximo: EMemBench rag, +0,039, Holm p = 0,0505), e ele foi pior no Mem-Gallery em modo completo (-0,078, Holm p = 0,001).
  - Ablações: os protótipos do v4 colapsaram para os blocos do H3; forçar o replay não ajudou e prejudicou no Mem-Gallery; a prioridade por surpresa foi igual ou pior que a seleção aleatória; a separação de padrões não foi sustentada.
  - As duas versões de sono e o H3 v2 reduzem a memória em pelo menos 40 %, então a compressão sozinha não diferencia sono de sumarização.
- **O que sobrou.** O único componente com efeito positivo demonstrado foi a **fusão de recuperação léxica-densa** (BM25 combinado com recuperação densa por fusão de rankings recíprocos), e apenas no Mem-Gallery. Esse resultado negativo motivou o Estudo 2.

O escopo da falsificação do sono é o Qwen3-VL-4B; o artigo registra que uma replicação pré-registrada com o Gemma 3 4B estava em andamento e não é relatada no manuscrito.

### Estudo 2: fusão de evidências multi-fonte (FULL = M1 + M2 + M3 + M4)

A nova tese: a precisão perdida pela memória comprimida vem de uma perda de *fidelidade de fusão* durante a compressão, e pode ser parcialmente recuperada combinando evidências complementares, e não por replay offline. O **FULL** mantém o mesmo teto de tokens armazenados (<= 60 %) e o mesmo orçamento de contexto do H3 v2, e acrescenta quatro canais:

| Canal | O que faz |
|---|---|
| **M1: fusão de rankings léxica-densa em dois estágios, com reforço de identificadores** | O estágio 1 combina três rankings das notas (similaridade densa da nota, similaridade densa da sua melhor passagem e ranking lexical BM25) por fusão de rankings recíprocos (k = 60), com reforço quando a pergunta cita um identificador presente na nota; as 8 melhores candidatas são reordenadas no estágio 2 por fusão léxica-densa no nível de passagem. As 3 melhores notas vão para o contexto. |
| **M2: registro determinístico de cobertura** | Ao escrever as notas, um procedimento determinístico lista os radicais de palavras de conteúdo que aparecem nos textos e legendas originais, mas em nenhuma nota (até 3 % de S). Na hora da pergunta, pode sinalizar termos "vistos mas não mantidos nas notas" ou sem registro. |
| **M3: índice inspirado no hipocampo com releitura seletiva de originais retidos** | Os itens das notas recebem ponteiros para a origem (sessão:turno; id da imagem). Um arquivo guarda, dentro de 20 % de S, as unidades originais com maior lacuna de fidelidade por token. Na hora da pergunta, ficam as 2 melhores notas e o restante do orçamento de contexto é preenchido com originais retidos apontados por essas notas. |
| **M4: etiquetas de proveniência por modalidade e por fato** | Cada item de nota recebe a etiqueta V (visto), T (dito), VT (ambos) ou I (inferido). Se os itens recuperados que correspondem à pergunta forem todos inferidos, é acrescentada a linha "[source] only inferred, no observed record". |

M2 e M4 compartilham um bloco de evidência de no máximo 40 tokens. Para pagar pelo registro, pelas etiquetas e pelo arquivo dentro do mesmo orçamento, as notas são regeneradas com um limite um pouco menor (a "reserva"); os controles **C0** e **C1** usam as mesmas notas mais curtas sem nenhum mecanismo e, assim, medem essa "taxa da reserva".

Como a nova tese foi formulada depois de ver os resultados do Estudo 1 nos mesmos benchmarks, seu desenho, contrastes e critérios de decisão foram **pré-registrados antes da avaliação**; o ganho no EMemBench foi verificado em **seeds inéditas 5-8**; e o sistema foi replicado, com pré-registros separados, em **mais duas famílias de VLMs**.

## 3. Principais resultados verificados

As diferenças são FULL - H3 v2 no modo de recuperação (rag), salvo indicação; "Holm p" é o p-valor após a correção de Holm dentro da família pré-registrada. Métricas: acurácia (EMemBench), correspondência exata com correção de viés (MemEye), F1 de tokens (Mem-Gallery).

| VLM (4 bits, local) | EMemBench | MemEye | Mem-Gallery | Veredito pré-registrado |
|---|---|---|---|---|
| Qwen3-VL-4B, seeds 1-4 | **+0,0394**, Holm p = 0,0189 | +0,0047, equivalente | **+0,0545**, Holm p = 0,0276 | Sustentada |
| Qwen3-VL-4B, seeds inéditas 5-8 | **+0,0338**, p = 0,0109 | não executado | não executado | Confirmada |
| Gemma 3 4B, seeds 1-4 | +0,0181, Holm p = 0,3408 (equivalente) | -0,0040, equivalente | **+0,0901**, Holm p = 0,0009 | Não replicada (critério do EMemBench) |
| Ministral-3-3B, seeds 1-4 | **+0,0862**, Holm p = 0,0003 | +0,0034, equivalente | +0,0119, inconclusivo | Replicada |

**Resumo das três famílias.** O ganho de recuperação no EMemBench aparece em 2 de 3 famílias (Qwen3-VL-4B e Ministral-3-3B) e o do Mem-Gallery em 2 de 3 (Qwen3-VL-4B e Gemma 3 4B). Essas contagens incluem o Qwen3-VL-4B, onde os efeitos foram observados primeiro: entre as duas replicações independentes, cada ganho reaparece em uma. As 3 famílias cumprem o teto de >= 40 % de redução dos tokens de conteúdo armazenados e as restrições de contexto, sem regressões estatisticamente detectadas nos contrastes pré-especificados.

Outros resultados relatados no artigo:

- **Armazenamento.** Com o Qwen3-VL-4B, o FULL reduziu a memória armazenada em 41,1 % (EMemBench), 41,0 % (MemEye) e 43,2 % (Mem-Gallery) nas seeds 1-4, e de 41,0 % a 45,9 % nas seeds 5-8; Ministral-3-3B: 40,4-42,9 %; Gemma 3 4B: redução mínima de 40,55 %.
- **Checagem de segurança.** No EMemBench em modo completo, o FULL foi equivalente ao H3 v2 com Qwen3-VL-4B (+0,0016) e Ministral-3-3B (+0,0144) e melhor com Gemma 3 4B (+0,0473, p = 0,0006).
- **Atribuição contra o controle de reserva C1.** FULL - C1 no EMemBench rag: +0,0373 (Qwen3-VL-4B, seeds 1-4), +0,0337 (seeds 5-8, Holm p = 0,0210), +0,0458 (Ministral-3-3B, Holm p = 0,0072), -0,0070 (Gemma 3 4B, equivalente).
- **Abstenção em perguntas "sem resposta" do EMemBench.** O Ministral-3-3B replicou (FULL - C1 rag +0,0959, Holm p = 0,0356). Com o Qwen3-VL-4B nas seeds 5-8, FULL - H3 v2 foi +0,1087 (Holm p = 0,0440), mas o contraste pré-registrado de abstenção FULL - C1 foi inconclusivo (+0,0942, Holm p = 0,0855). O Gemma 3 4B ganhou +0,2466 em modo completo (Holm p = 0,0003), mas foi inconclusivo em rag.
- **Contrastes post hoc (não pré-registrados; `experiments/2026-12-31_contrastes_posthoc`).** Com o Qwen3-VL-4B, o FULL não mostrou ganho detectável sobre a recuperação híbrida sozinha (M1_h3) em nenhum benchmark. O FULL superou o M1_h3 com o Ministral-3-3B no EMemBench (+0,0568, Holm p = 0,0009) e com o Gemma 3 4B no Mem-Gallery (+0,0505, Holm p = 0,0417, IC agrupado inclui zero). FULL - H2 v5: +0,0001 no EMemBench, +0,0263 no MemEye (inconclusivo), +0,1134 no Mem-Gallery (Holm p = 0,0003).
- **Agregado secundário (Qwen3-VL-4B).** Positivo nos três benchmarks (permutação padronizada z = +0,090, p = 0,0007).

## 4. Limitações relatadas no artigo

- **Nenhum mecanismo isolado explica o ganho.** As ablações leave-one-out não mostraram que algum canal seja indispensável; no EMemBench, remover M2 ou M4 deu médias ligeiramente maiores que o FULL. As contribuições individuais de M2-M4 são nulas ou inconclusivas isoladamente. O ganho é do sistema como um todo.
- **Intervalos de confiança agrupados.** No Qwen3-VL-4B, os ICs de 95 % em dois níveis dos principais ganhos incluem zero (seeds 1-4 e 5-8). No Ministral-3-3B, os ICs agrupados excluem zero para os ganhos de recuperação no EMemBench; no Gemma 3 4B, para o Mem-Gallery.
- **Heterogeneidade entre modelos.** O Gemma 3 4B não replicou o ganho de recuperação no EMemBench, e o Ministral-3-3B foi inconclusivo no Mem-Gallery. A confirmação em seeds inéditas foi feita apenas no Qwen3-VL-4B e apenas no EMemBench.
- **Fatos de implementação.** O M3 não releu nada no EMemBench (0 de 650 perguntas); imagens raramente foram retidas; o registro do M2 nunca ficou completo, então "no record of" nunca foi emitido; muitas etiquetas do M4 foram removidas por orçamento.
- **Hipótese adaptativa.** A nova tese foi formulada depois de ver resultados nos mesmos benchmarks; a confirmação nas seeds 5-8 mitiga isso apenas para o EMemBench.
- **Baselines.** As comparações se restringem à sumarização de mesmo custo H3 v2, aos controles de reserva C0/C1 e aos sistemas de sono H2 v4/v5.

## 5. Vídeos da pesquisa

Dois vídeos curtos em português foram produzidos para o grupo de pesquisa FUNCEME/UNIFOR. Os arquivos estão diretamente em [`videos/`](videos/README.md), com transcrição.

| # | Vídeo | Data | Duração | Tamanho | O que explica | Relação com o artigo |
|---|---|---|---|---|---|---|
| 1 | [Sono computacional: a ideia, o resultado honesto e o próximo passo](videos/01-sono-computacional-explicacao-pt-br.mp4) | 19/12/2026 | 1:02 | 17,0 MB | O Nauber apresenta, em câmera e com ilustrações, a ideia do sono computacional (replay, separação de episódios parecidos, protótipos, esquecer o menos importante guardando a proveniência), a comparação pré-registrada com a sumarização simples no mesmo orçamento, o resultado honesto (o sono não venceu o resumo simples; o que ajudou foi buscar bem a informação guardada) e o próximo passo (fidelidade com ponteiros para o material original). | Estudo 1 (falsificação do sono computacional) e motivação do Estudo 2 |
| 2 | [Ganhos positivos pré-registrados em 3 famílias de VLMs](videos/02-ganhos-positivos-tres-vlms-pt-br.mp4) | 20/12/2026 | 1:16 | 2,8 MB | Slides narrados: protocolo no Qwen3-VL-4B, Gemma 3 4B e Ministral-3-3B com 40-43 % menos memória; resultados no EMemBench e no Mem-Gallery por família; ganhos de abstenção; síntese e próximo passo (revisão do grupo, Information Fusion). | Resultados do Estudo 2, confirmação e replicação entre famílias |

Observações:

- O vídeo 1 foi gravado quando a pesquisa ainda estava em andamento; o "próximo passo" anunciado (a tese de fidelidade, então chamada H-FID) se tornou o Estudo 2 (FULL).
- O vídeo 2 e sua legenda no WhatsApp usam "zero regressões" / "0 Regressões". A formulação precisa do manuscrito é **"nenhuma regressão estatisticamente detectada nos contrastes pré-especificados"**; cite o artigo.

## Mapa do repositório

```
README.md             Guia completo em inglês
README.pt-BR.md       Este guia em português
videos/               Dois vídeos da pesquisa (MP4) + transcrições + videos/README.md
paper/                Manuscrito (main.tex, main.pdf, highlights.txt, cover_letter_IF.md), figures/,
                      scripts das figuras, references.bib e audit_manuscript.py
paper/submission_IF/  Pacote de submissão para o Editorial Manager da Information Fusion (PDF do manuscrito,
                      zip dos fontes LaTeX, highlights, cover letter, declaração de conflito de interesses,
                      página de título + CRediT, figuras, SUBMISSION_CHECKLIST.md)
src/sono/             Biblioteca: backend de VLM local (MLX), carregadores de dados, sistemas de memória
                      (sumarização, variantes de sono, recuperação híbrida, registro de cobertura,
                      releitura indexada, etiquetas de fonte) e pontuação
eval/                 Executores dos benchmarks: run_dialog_bench.py (Mem-Gallery, MemEye), run_emembench.py
tests/                Testes unitários (pytest)
experiments/          Uma pasta datada por rodada experimental (tabela abaixo)
data/README.md        Fontes dos benchmarks, revisões fixadas, licenças e amostragem (dados brutos não incluídos)
models/README.md      Checkpoints e revisões dos modelos (pesos não incluídos)
PROTOCOLO.md, DESENHO-*.md, PROPOSTA-H2V5.md   Protocolo e desenhos pré-registrados
requirements.txt, requirements.lock.txt         Dependências Python
```

## Rodadas experimentais

| Pasta | Conteúdo |
|---|---|
| `experiments/2026-12-11_baselines_zero` | Baselines zero da Fase 1 (só legenda, RAG denso, contexto completo) |
| `experiments/2026-12-11_h2_sono`, `2026-12-12_h2v2_sono` ... `h2v4_sono` | Variantes de sono computacional H2 v1-v4 |
| `experiments/2026-12-11_h3_sumarizacao` | Baseline de sumarização de mesmo custo H3 (regra de orçamento v2 em `ORCAMENTO.md`) |
| `experiments/2026-12-13_amostra_maior` | Análise de significância com amostra maior |
| `experiments/2026-12-14_ablacoes` | Ablações |
| `experiments/2026-12-15_h2v5` | Estudo 1: H2 v5 vs H3 v2 pré-registrado |
| `experiments/2026-12-15_nova_tese` | Estudo 2: FULL e suas ablações, Qwen3-VL-4B, seeds 1-4 |
| `experiments/2026-12-18_confirmacao_seeds` | Confirmação pré-registrada nas seeds inéditas 5-8 do EMemBench |
| `experiments/2026-12-18_replicacao_vlm2` | Replicação pré-registrada com Gemma 3 4B |
| `experiments/2026-12-19_replicacao_vlm3` | Replicação pré-registrada com Ministral-3-3B-Instruct-2512 |

Cada pasta de execução contém a configuração, as predições por pergunta (`predictions.jsonl`), as notas de memória geradas, `metrics.json` e logs; cada rodada contém seu documento de pré-registro/desenho, script de execução, script e JSON de análise, e relatório.

## Dados incluídos e excluídos

**Incluídos:** todas as saídas experimentais produzidas pelo estudo (predições, notas de memória, métricas, JSONs de análise, tabelas, logs, figuras), todo o código, os pré-registros e o manuscrito.

**Não incluídos (ver `.gitignore`):** `data/raw/` (dados de terceiros dos benchmarks, cerca de 6,6 GB), `data/cache/` (caches regeneráveis, cerca de 30 GB), pesos em `models/` e clones em `third_party/`. As saídas derivadas contêm trechos curtos de perguntas, respostas e notas geradas sobre o conteúdo dos benchmarks e continuam sujeitas às licenças de origem.

## Benchmarks e licenças

| Benchmark | Fonte | Revisão fixada | Licença de origem |
|---|---|---|---|
| Mem-Gallery (Bei et al., ACL 2026, arXiv:2601.03515) | código https://github.com/YuanchenBei/Mem-Gallery ; dados https://huggingface.co/datasets/Ethan-Bei/Mem-Gallery | código `a93959e`, dados `af912da` | MIT |
| MemEye (Guo et al., 2026, arXiv:2605.15128) | código https://github.com/MinghoKwok/MemEye ; dados https://huggingface.co/datasets/MemEyeBench/MemEye | código `0358e70`, dados `f139f89` | Apache-2.0 |
| EMemBench, parte visual / Crafter (Li et al., Findings of EMNLP 2026, arXiv:2601.16690) | código https://github.com/InternLM/EMemBench | código `68fc5c2` | código Apache-2.0; dados CC BY-NC 4.0 |

Modelos: `mlx-community/Qwen3-VL-4B-Instruct-4bit`, `sentence-transformers/all-MiniLM-L6-v2`, `google/siglip2-base-patch16-384` (Apache-2.0); modelos de replicação Gemma 3 4B (Gemma Terms of Use) e `mlx-community/Ministral-3-3B-Instruct-2512-4bit`.

Licença deste repositório: a confirmar pelos autores.

## Reprodutibilidade

### 1. Verificar os números do manuscrito (sem modelo)

```bash
git clone https://github.com/naubergois/sono-memoria-agentes
cd sono-memoria-agentes
python3 paper/audit_manuscript.py
```

A auditoria compara cada célula de tabela e um conjunto de afirmações de `paper/main.tex` com os JSONs de análise e confere citações, referências e autores. Saída esperada: `checks: 699 failures: 0`.

As análises por rodada podem ser recalculadas a partir das predições armazenadas, por exemplo:

```bash
python3 experiments/2026-12-18_confirmacao_seeds/analise_confirm.py
python3 experiments/2026-12-18_replicacao_vlm2/analise_vlm2.py
python3 experiments/2026-12-19_replicacao_vlm3/analise_vlm3.py
```

### 2. Reexecutar os sistemas (VLM local, Apple Silicon)

```bash
uv venv --python 3.11 .venv && source .venv/bin/activate
uv pip install -r requirements.lock.txt
python -m pytest -q tests

# baixar os benchmarks em data/raw/ e os repositórios oficiais em third_party/ (data/README.md)
# baixar os pesos dos modelos em models/ (models/README.md)

bash experiments/2026-12-15_nova_tese/run_nt.sh
bash experiments/2026-12-18_confirmacao_seeds/run_confirm.sh
```

A decodificação é gulosa (greedy), então reexecutar uma pergunta com configuração inalterada reproduz a predição armazenada.

### 3. Compilar o manuscrito

```bash
cd paper && tectonic main.tex     # ou: pdflatex main && bibtex main && pdflatex main && pdflatex main
```

## Contato

Francisco Nauber Bernardo Gois (autor correspondente): francisco.gois@cge.ce.gov.br
