# data/

`data/raw/` e `data/cache/` são ignorados pelo git. Baixados em 11/12/2026 no Mac (Apple Silicon, 16 GB).

## Mem-Gallery

- **Artigo:** Bei et al., *Mem-Gallery: Benchmarking Multimodal Long-Term Conversational Memory for MLLM Agents*, ACL 2026 (arXiv:2601.03515).
- **Código:** https://github.com/YuanchenBei/Mem-Gallery — commit `a93959e1e978a6a7d77798ae92c2ffe41c538c62` (clone em `third_party/Mem-Gallery`).
- **Dados:** https://huggingface.co/datasets/Ethan-Bei/Mem-Gallery — revisão `af912daba984e896e253016b7c7e334ef92c2a6f`.
- **Licença:** MIT (repositório e cartão do dataset).
- **Local:** `data/raw/mem-gallery/data/{dialog,image}` — 530 MB; 20 conversas (tarefas), 1.492 arquivos de imagem, 1.711 pares QA.
- **Split:** não há treino/validação; o conjunto inteiro é de avaliação.
- **Uso na Fase 1:** subconjunto semeado (seed 0): 4 tarefas sorteadas com `random.Random(0).sample(sorted(tarefas), 4)` = Academic_Animal_Pet_Research_Life, Fashion_Personal_Care_Lifestyle_Shopping, Home_Repair_Maintenance_Cleaning, Landscape_Travel_Architecture_Nature; 10 perguntas por tarefa (`random.Random("0:<tarefa>")`), N = 40.

## MemEye

- **Artigo:** Guo et al., *MemEye: A Visual-Centric Evaluation Framework for Multimodal Agent Memory*, 2026 (arXiv:2605.15128).
- **Código:** https://github.com/MinghoKwok/MemEye — commit `0358e70d714980980dfd8c87903384db474f0b16`.
- **Dados:** https://huggingface.co/datasets/MemEyeBench/MemEye — revisão `f139f89d08bf0f66986153b5ff010cac24ba383d`.
- **Licença:** Apache-2.0.
- **Local:** `data/raw/memeye/data/{dialog,image}` — 259 MB; 8 tarefas base (+ variantes `_Open` e `concat_*`), 499 arquivos de imagem, 371 perguntas (cada uma em MCQ com 4 rotações e em aberto).
- **Split:** só avaliação.
- **Uso na Fase 1:** variante MCQ das 8 tarefas base; 4 perguntas por tarefa (seed 0), N = 32 perguntas × 4 rotações = 128 chamadas.

## EMemBench (parte visual, Crafter)

- **Artigo:** Li et al., *EMemBench: Interactive Benchmarking of Episodic Memory for VLM Agents*, Findings of EMNLP 2026 (arXiv:2601.16690).
- **Código:** https://github.com/InternLM/EMemBench — commit `68fc5c216b4575f78f42a723da1b7a2065baab7c`.
- **Licença:** código Apache-2.0; dados CC BY-NC 4.0 (uso de pesquisa). Ambiente Crafter (danijar/crafter, MIT), `crafter` via pip.
- **Natureza:** não é um dataset fixo, é um **gerador**: jogar → registrar → gerar QA programático com gabarito verificável → responder → pontuar. A parte de texto (Jericho) exige ROMs não distribuídas e não foi usada.
- **O que geramos** (`data/raw/emembench/`, 4,5 MB):
  - trajetória `log/seed1/randompolicy_200steps_10rounds_20261211-085428/` (mapa seed 1, até 200 passos; o episódio terminou no passo 197; 198 frames 64×64);
  - QA em `generated_qa/seed1/<run>/DIF_-1` (80 perguntas, episódio inteiro) e `DIF_50` (81 perguntas, janela de horizonte 50).
- **Desvios** (sem API paga): (1) política **aleatória semeada** (`--policy-seed 0`, pesos em `eval/run_emembench.py`) no lugar do agente GPT, que injeta o cliente no `run_crafter_openai.py` oficial sem rede — equivale ao modo de "exposição controlada" do artigo (todas as baselines respondem sobre a mesma trajetória); (2) `paraphrase_text` (GPT-4o) substituída pela identidade e respostas com `--source question`; (3) `batch-size 1` em vez de 8 (o VLM 4B não segue o esquema de array JSON em lote).
- **Uso na Fase 1:** as 161 perguntas completas (sem subamostragem).

## Modelos (em `models/`, ignorados no git)

| Modelo | Revisão HF | Licença |
|---|---|---|
| mlx-community/Qwen3-VL-4B-Instruct-4bit | `2fd8dacbdb8f1e54b8c005f081ec5bf79c56376b` | Apache-2.0 |
| sentence-transformers/all-MiniLM-L6-v2 | `1110a243fdf4706b3f48f1d95db1a4f5529b4d41` | Apache-2.0 |
| google/siglip2-base-patch16-384 | `f775b65a79762255128c981547af89addcfe0f88` | Apache-2.0 |
