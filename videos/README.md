# Research videos / Vídeos da pesquisa

[English README](../README.md) · [README em português](../README.pt-BR.md)

This folder contains the two short research videos made for the FUNCEME/UNIFOR research group, plus a Portuguese transcript of each. Both videos are in **Portuguese** (audio and on-screen text). They are committed directly to the repository (both under 20 MB), so they can be viewed or downloaded from GitHub.

Esta pasta contém os dois vídeos curtos da pesquisa produzidos para o grupo de pesquisa FUNCEME/UNIFOR, com a transcrição de cada um. Os dois vídeos estão em **português**.

## Overview / Visão geral

| # | File | Date | Duration | Size | Format | Language |
|---|---|---|---|---|---|---|
| 1 | [01-sono-computacional-explicacao-pt-br.mp4](01-sono-computacional-explicacao-pt-br.mp4) | 19 Dec 2026 | 1:02 (62.2 s) | 17.0 MB (17,011,833 bytes) | MP4, H.264 1920x1080, 25 fps, AAC | Portuguese |
| 2 | [02-ganhos-positivos-tres-vlms-pt-br.mp4](02-ganhos-positivos-tres-vlms-pt-br.mp4) | 20 Dec 2026 | 1:16 (75.6 s) | 2.8 MB (2,838,648 bytes) | MP4, H.264 1280x720, 30 fps, AAC | Portuguese |

Transcripts / Transcrições: [video 1](01-sono-computacional-explicacao-pt-br.transcricao.txt) · [video 2](02-ganhos-positivos-tres-vlms-pt-br.transcricao.txt)

---

## Video 1: Computational sleep, the idea, the honest result and the next step
## Vídeo 1: Sono computacional, a ideia, o resultado honesto e o próximo passo

- **File:** [01-sono-computacional-explicacao-pt-br.mp4](01-sono-computacional-explicacao-pt-br.mp4) · **Transcript:** [01-sono-computacional-explicacao-pt-br.transcricao.txt](01-sono-computacional-explicacao-pt-br.transcricao.txt)
- **Format:** Nauber speaking on camera, alternating with illustrations. Shared with both FUNCEME/UNIFOR WhatsApp groups on 19 Dec 2026 (11:35 Fortaleza time, UTC-3).
- **Research phase:** Study 1, the pre-registered test of computational sleep, and the transition to Study 2.

**English.** The video explains the starting question of the project: can imitating human sleep help an AI agent remember better what it saw? It describes computational sleep (while the agent is idle it revisits what it saw, separates similar episodes, builds summaries with prototypes, and forgets less important content while keeping where each piece of information came from), says the idea was tested fairly and pre-registered against simple summarization with exactly the same budget, and gives the honest result: sleep, as tested, did not beat simple summarization; what made a difference was retrieving the stored information well and knowing when the answer is not in memory. It ends with the next step, improving the fidelity of the memory with pointers to the original material, and the line "science testing an idea to the end, even when the answer is no". In the paper this corresponds to the falsification of computational sleep (H2 v4 and H2 v5 vs H3 v2) and to the motivation for the evidence-fusion system FULL. The video was recorded while the research was still in progress.

**Português.** O vídeo explica a pergunta inicial do projeto: será que imitar o sono humano ajuda um agente de IA a lembrar melhor do que viu? Apresenta o sono computacional (enquanto o agente está parado, ele revisita o que viu, separa episódios parecidos, cria resumos com protótipos e esquece o que é menos importante, guardando de onde cada informação veio), conta que a ideia foi testada de forma justa e pré-registrada contra um método simples de resumir com exatamente o mesmo orçamento, e dá o resultado honesto: o sono, do jeito que foi testado, não venceu o resumo simples; o que fez diferença foi buscar bem a informação guardada e saber quando a resposta não está na memória. Termina com o próximo passo, melhorar a fidelidade da memória com ponteiros para o material original, e com a frase "é ciência testando uma ideia até o fim, mesmo quando a resposta é não". No artigo, corresponde à falsificação do sono computacional (H2 v4 e H2 v5 vs H3 v2) e à motivação do sistema de fusão de evidências FULL. O vídeo foi gravado quando a pesquisa ainda estava em andamento.

### Transcript / Transcrição (video 1)

```
[00:00] Olá, pessoal, eu sou o Nauber e quero explicar de forma simples a nossa pesquisa sobre sono computacional.
[00:05] Imagine um agente de inteligência artificial que passa horas vendo imagens e conversando.
[00:11] Ele não consegue guardar tudo na memória, porque o espaço é limitado.
[00:14] A nossa pergunta foi: será que imitar o sono humano ajuda esse agente a lembrar melhor?
[00:18] No sono computacional, enquanto o agente está parado, ele revisita o que viu, separa episódios parecidos para não confundir,
[00:24] cria uma espécie de resumo com protótipos e esquece o que é menos importante, mas guardando de onde cada informação veio.
[00:31] Nós testamos essa ideia de forma justa e pré-registrada. Comparamos com um método simples de resumir, usando exatamente o mesmo orçamento.
[00:42] O resultado foi honesto: o sono, do jeito que testamos, não venceu o resumo simples.
[00:47] O que realmente fez diferença foi buscar bem a informação guardada e saber quando a resposta não está na memória.
[00:54] O próximo passo é melhorar a fidelidade dessa memória, com ponteiros para o material original.
[00:58] É ciência testando uma ideia até o fim, mesmo quando a resposta é não.
```

---

## Video 2: Positive pre-registered gains across 3 VLM families
## Vídeo 2: Ganhos positivos pré-registrados em 3 famílias de VLMs

- **File:** [02-ganhos-positivos-tres-vlms-pt-br.mp4](02-ganhos-positivos-tres-vlms-pt-br.mp4) · **Transcript:** [02-ganhos-positivos-tres-vlms-pt-br.transcricao.txt](02-ganhos-positivos-tres-vlms-pt-br.transcricao.txt)
- **Format:** six narrated slides (no presenter on screen). Shared with the WhatsApp group Projeto FUNCEME/UNIFOR on 20 Dec 2026 (08:34 Fortaleza time, UTC-3).
- **Research phase:** Study 2 (FULL), confirmation on unseen seeds and replication across three VLM families.

**English.** The slides summarize the results of the evidence-fusion system FULL:
1. Title slide: "compressed visual episodic memory in agents; hybrid retrieval, coverage and abstention validated in 3 independent VLM families", with >= 40 % less memory.
2. Pre-registered protocol on Qwen3-VL-4B, Gemma 3 4B and Ministral-3-3B (local 4-bit), 40-43 % fewer stored tokens, 0 context-budget violations.
3. EMemBench: Qwen3-VL-4B +3.9 pp (p = 0.0189), confirmed with +3.4 pp on unseen seeds 5-8 (p = 0.0109); Ministral-3-3B +8.6 pp (p = 0.0003); Gemma 3 4B +4.7 pp in full mode (p = 0.0006) and +1.8 pp in rag (equivalent).
4. Mem-Gallery (rag): Gemma 3 4B +9.0 pp (p = 0.0009) and +8.2 pp vs control C1 (p = 0.0033); Qwen3-VL-4B +5.5 pp (p = 0.0276); Ministral-3-3B +1.2 pp (inconclusive).
5. Abstention on "not answerable" questions: Gemma 3 4B +24.7 pp (full mode), Ministral-3-3B +17.8 pp (rag) and +11.0 pp (full), Qwen3-VL-4B +10.9 pp (seeds 5-8), Ministral-3-3B +9.6 pp vs C1.
6. Summary and next step: review of the manuscript by the FUNCEME/UNIFOR group, target journal Information Fusion.

In the paper this corresponds to the primary evaluation of FULL, the confirmation on unseen EMemBench seeds 5-8, the Gemma 3 4B and Ministral-3-3B replications, the abstention analyses and the three-family summary.

**Português.** Os slides resumem os resultados do sistema de fusão de evidências FULL: o protocolo pré-registrado nas 3 famílias (Qwen3-VL-4B, Gemma 3 4B e Ministral-3-3B, 4 bits locais) com 40-43 % menos memória e 0 violações de orçamento de contexto; os ganhos no EMemBench e no Mem-Gallery por família; os ganhos de abstenção em perguntas sem resposta; e a síntese com o próximo passo (revisão do manuscrito pelo grupo FUNCEME/UNIFOR, revista alvo Information Fusion). No artigo, corresponde à avaliação primária do FULL, à confirmação nas seeds inéditas 5-8 do EMemBench, às replicações com Gemma 3 4B e Ministral-3-3B, às análises de abstenção e ao resumo das três famílias.

> **Wording note / Nota sobre a redação:** the video, its slides and the WhatsApp caption say "zero regressões" / "0 Regressões" / "sem nenhuma regressão". The manuscript uses the more precise wording **"no statistically detected regressions on the pre-specified contrasts"**. Please cite the paper. / O vídeo, os slides e a legenda do WhatsApp dizem "zero regressões"; o manuscrito usa a formulação mais precisa **"nenhuma regressão estatisticamente detectada nos contrastes pré-especificados"**. Cite o artigo.

### Transcript / Transcrição (video 2)

```
[00:00] Olá, pessoal da FUNCEME e da Unifor. Temos uma ótima notícia da nossa pesquisa sobre memória episódica visual comprimida em agentes.
[00:06] Conseguimos resultados positivos, pré-registrados e sem nenhuma regressão.
[00:10] Testamos o método em três famílias independentes de modelos visão-linguagem locais em 4 bits, Qwen 3, Gemma 3 e Ministral 3,
[00:16] sempre reduzindo de 40 a 43% da memória, com zero violações de contexto.
[00:21] No EMemBench, em modo RAG, ganhamos mais 3,9 pontos percentuais no Qwen 3, confirmado com mais 3,4 pontos nas seeds inéditas,
[00:27] e mais 8,6 pontos no Ministral 3, com intervalo em dois níveis acima de zero.
[00:32] No Gemma 3, houve ganho de mais 4,7 pontos no modo completo.
[00:36] No Mem-Gallery, em modo RAG, o padrão positivo se repetiu: mais 5,5 pontos no Qwen 3 e mais 9 pontos no Gemma 3,
[00:44] superando também o controle C1 em mais 8,2 pontos, sem regressão no Ministral 3.
[00:51] O destaque especial é a abstenção em perguntas sem resposta.
[00:54] O Gemma 3 ganhou mais 24,7 pontos no modo completo, o Qwen 3 mais 10,9 pontos nas seeds inéditas
[01:00] e o Ministral 3 chegou a mais 17,8 pontos em RAG, melhorando também as perguntas factuais.
[01:06] Com recuperação híbrida, cobertura e abstenção validadas em três famílias,
[01:10] o manuscrito está sólido e pronto para a revisão do grupo FUNCEME e Unifor rumo à Information Fusion.
```
