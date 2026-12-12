# PROTOCOLO — Dormir para lembrar, separar para esquecer

**Título de trabalho:** *Dormir para lembrar, separar para esquecer: consolidação offline com separação de padrões e esquecimento ativo para memória episódica visual em agentes VLM.*

**Responsável:** Nauber Gois · **Fase atual:** 2 (controle H3 de sumarização de mesmo custo; Fase 1 concluída) · **Início:** 11/12/2026
**Alvos de publicação:** IEEE TPAMI, Information Fusion, Neural Networks.

## 1. Objetivo

Testar se um "ciclo de sono" offline aplicado à memória episódica visual de um agente VLM (modelo de visão e linguagem) melhora a acurácia de recordação e reduz o tamanho da memória em relação a baselines padrão (contexto completo, RAG denso e memória só de legendas), sob orçamento computacional controlado.

## 2. Hipóteses

- **H1 (separação de padrões).** Uma codificação esparsa/ortogonalizante inspirada no giro denteado reduz a interferência entre episódios visuais semelhantes. Medida: acurácia em perguntas sobre episódios quase duplicados (pares de alta similaridade visual) e taxa de recuperação do episódio errado.
- **H2 (ciclo de sono).** Replay priorizado por surpresa e incerteza, consolidação em protótipos e em grafo, e poda homeostática com proveniência **melhoram a acurácia** e **reduzem a memória em ≥ 40 %** (bytes/tokens/itens armazenados) em relação ao melhor baseline zero de mesmo custo.
- **H3 (controle que pode derrubar a tese).** Se uma **sumarização simples de mesmo custo** (mesmo número de chamadas/tokens de consolidação, sem replay priorizado) obtiver o mesmo ganho que H2, a tese do replay cai. H3 é tratada como hipótese nula a ser rejeitada, não como detalhe.

## 3. Benchmarks

| Benchmark | Tipo | Fonte | Métrica oficial usada |
|---|---|---|---|
| Mem-Gallery (ACL 2026) | conversas multissessão com imagens; QA aberto (FR, MR, VS, AR, KR, CD, …) | github.com/YuanchenBei/Mem-Gallery · HF `Ethan-Bei/Mem-Gallery` | F1 token (stemming) e EM do repositório oficial; BLEU-1. LLM-juiz **não** usado (exigiria API paga) |
| MemEye (2026) | memória visual centrada em imagem, eixos X (granularidade visual) × Y (profundidade de raciocínio); MCQ com 4 rotações | github.com/MinghoKwok/MemEye · HF `MemEyeBench/MemEye` | EM de múltipla escolha "debiased" (média nas 4 rotações) com `extract_choice` oficial |
| EMemBench (EMNLP 2026 Findings) | gerador de QA a partir da trajetória do próprio agente; parte visual = Crafter | github.com/InternLM/EMemBench | `eval_score.py` oficial (ANLS / tolerância numérica / listas) → acc e F1 sensível a "not answerable" |

Detalhes de versão, licença, tamanho e split ficam em `data/README.md`.

## 4. Baselines zero (Fase 1)

Todos com o **mesmo VLM local** (Qwen3-VL-4B-Instruct, 4 bits, MLX) e o mesmo prompt do benchmark.

1. **Contexto completo (full-context).** Toda a história (texto + imagens) no prompt até o orçamento de tokens. Política de truncamento: ordem cronológica; se exceder o orçamento, primeiro substituem-se as imagens **mais antigas** por `[image omitted]`, depois descartam-se as rodadas mais antigas.
2. **RAG denso.** Cada rodada/passo vira uma unidade com embedding de texto (all-MiniLM-L6-v2) e de imagem (SigLIP2-base-384). Pontuação = 0,5·z(texto) + 0,5·z(imagem), top-k = 10 (padrão Mem-Gallery/MemEye), unidades recuperadas em ordem cronológica, com as imagens originais.
3. **Só legendas (caption-only).** Na escrita, o próprio VLM legenda cada imagem; só as legendas são guardadas (imagens descartadas); a resposta usa apenas texto.

Fases seguintes acrescentam: sumarização de mesmo custo (controle H3), separação de padrões (H1) e ciclo de sono completo (H2), com ablações de cada componente.

## 4b. Controle H3 e orçamento de custo igual

O controle H3 é a memória `summarize-then-store` (`src/sono/summary.py`). Depois de ingerir o fluxo, o mesmo VLM legenda as imagens e escreve uma nota-resumo por pedaço de ≤ 1 500 tokens, com a nota guardada, **incluindo o cabeçalho**, limitada a `⌊0,6·T_full(pedaço)⌋` tokens (regra v2, 11/12/2026; na v1 os cabeçalhos ficavam fora do teto). As unidades brutas e as imagens são descartadas. Na consulta, recuperam-se as notas (top-3 MiniLM) ou usam-se todas (≤ 16 000 tokens).

O **orçamento offline** é a tupla (chamadas de legenda, chamadas de consolidação, teto de tokens de geração, teto de memória guardada = 0,6·T_full, cabeçalhos incluídos). Ele está definido em `experiments/2026-12-11_h3_sumarizacao/ORCAMENTO.md` e é **obrigatório** para a H2 e as ablações.

## 4c. H2 — ciclo de sono

`src/sono/sleep.py` (`SleepMemory`). Tem três partes:
- replay priorizado por surpresa, incerteza (por proxy) e detalhe;
- consolidação em protótipos de episódios semelhantes, mais notas de replay dos episódios prioritários e um grafo episódico (arestas temporais, de similaridade e de entidades);
- poda homeostática com proveniência.

Roda **exatamente** no orçamento da H3 v2 (4b), verificado por asserção em cada tarefa. O desenho completo e as flags de ablação estão em `experiments/2026-12-11_h2_sono/DESENHO.md`.

## 5. Métricas registradas em toda execução

- **Acurácia** por benchmark e por tipo de tarefa (métrica oficial de cada benchmark).
- **Pegada de memória:** itens armazenados, imagens armazenadas, bytes persistidos (texto + imagens + embeddings) e tokens necessários para colocar a memória inteira no contexto.
- **Latência** por pergunta e por chamada do VLM; tokens de prompt por chamada.
- **Tempo de parede** total e tempo de escrita da memória (legendagem, embeddings).
- **Pico de RAM:** RSS máximo do processo e pico de memória MLX/Metal.
- **Custo:** US$ 0 (tudo local); registra-se apenas tempo e energia locais.

## 6. Reprodutibilidade

- Seeds fixas para amostragem de perguntas (`--seed`), política aleatória do Crafter (`--policy-seed`), mapa do Crafter (`--seed`) e decodificação gulosa (temperatura 0).
- Versões de Python e bibliotecas em `requirements.lock.txt` e em `env` dentro de cada `metrics.json`; commits dos repositórios oficiais e SHAs dos datasets em `data/README.md`.
- Hardware registrado em cada execução (Mac, Apple Silicon, RAM).
- Cada execução vive em `experiments/AAAA-MM-DD_<nome>/` com configs, predições brutas (`predictions.jsonl`), `metrics.json` e `results.md`.
- Subconjuntos (quando a execução completa passar de ~2 h) são fixos, semeados e documentados com N explícito, junto com a estimativa de tempo da execução completa.

## 7. Regras do projeto

- Sem treino pesado (Fase 1 não treina nada).
- **Sem nuvem paga nem APIs pagas.** Peças que só funcionem via API paga (ex.: LLM-juiz, parafraseador GPT-4o do EMemBench) são desligadas e o desvio é documentado.
- Git **apenas local**: commits locais, **sem push e sem remote**.
- Não apagar nem sobrescrever arquivos existentes do usuário.
- Nunca reportar números que não foram de fato executados.
- A fundação anterior (protocolo + esqueleto testado feito com o Muse) será integrada em fase posterior.

## 8. Desvios conhecidos da Fase 1

Ver `experiments/*/results.md`. Principais: (i) sem LLM-juiz; (ii) EMemBench em modo de exposição controlada com política aleatória semeada no lugar do agente VLM e sem paráfrase GPT-4o; (iii) subconjuntos semeados quando necessário; (iv) VLM pequeno (4B, 4 bits) por limite de 16 GB de RAM.
