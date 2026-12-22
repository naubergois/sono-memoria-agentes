# paper/ — manuscrito da nova tese

Manuscrito em inglês, formatado para a **Information Fusion** (Elsevier): classe `\documentclass[preprint,12pt]{elsarticle}`, `\journal{Information Fusion}`, `frontmatter` com autores e afiliações, resumo, palavras-chave e `highlights`, e bibliografia `elsarticle-num` (referências numeradas, como pede o guia da revista). **Não foi compilado**: nem o Mac mini nem a box têm LaTeX instalado; compilar depois, com o pacote `elsarticle` instalado: `pdflatex main && bibtex main && pdflatex main && pdflatex main`.

## Revista escolhida: Information Fusion (Elsevier)

Entre os alvos registrados da pesquisa (TPAMI, Information Fusion e Neural Networks), a **Information Fusion** é a melhor opção para este manuscrito:
- O objeto central é a fusão de evidências na memória episódica comprimida: recuperação híbrida em dois estágios (M1, que combina busca densa e léxica) com registro de cobertura (M2), índice com releitura de originais (M3) e marcas de fonte (M4). Isso cai diretamente no escopo de fusão de informação.
- A revista usa revisão simples-cega e publica estudos empíricos de sistemas com avaliação rigorosa; o desenho pré-registrado, a confirmação em seeds inéditas e a replicação com um segundo VLM se encaixam nesse perfil.
- **TPAMI** é a mais seletiva e voltada a avanços de visão computacional e reconhecimento de padrões; com a tese não replicada no Gemma 3 4B e ganho dependente de modelo e benchmark, a chance de aceite é menor.
- **Neural Networks** privilegia contribuições sobre modelos e arquiteturas neurais; aqui os VLMs são ferramentas fixas (Qwen3-VL-4B e Gemma 3 4B) e a contribuição é sobre memória, recuperação e avaliação.

Normas conferidas no *Guide for authors* da Information Fusion (cópia arquivada de 26/02/2024 no Wayback Machine; a página atual da ScienceDirect não pôde ser lida daqui): classe `elsarticle` recomendada com BibTeX; referências numeradas entre colchetes, na ordem de aparição; *highlights* obrigatórios, 3 a 5 itens de até 85 caracteres, enviados em arquivo separado; no máximo 6 palavras-chave; contribuições dos autores pela taxonomia CRediT quando solicitadas; um autor correspondente com e-mail e endereço postal.

## Autores

Lista tirada do artigo de incêndios do Nauber, na mesma ordem. Fontes: `/Volumes/My Passport/NAUBER-arquivo/Downloads/GOES_16_Thermal_Anomaly_Detection_for_Potential_Wildfire_and_Burn_Scar_Analysis_Using_Unsupervised_Machine_Learning.pdf` (e o `.tex` na pasta de mesmo nome "(2)"), `GOES-16_Thermal_Anomaly_Detection_for_Potential_Wildfire_and_Burn_Scar_Analysis_.docx`, e o PDF do artigo irmão `Enhanced_GOES_16_Fire_and_Burn_Scar_Detection_Using_Game_Theory_Driven_Centroid_Calculation_and_Reinforcement_Learning_Based_Robust_Cluster_Validation.pdf`, que traz as afiliações e os e-mails. A notícia da Pós-Unifor (`Pós-Unifor_ pesquisa desenvolve métodos para detecção precoce de incêndios florestais - Pós-Graduação.pdf`) confirma a equipe.

| Ordem | Autor | Afiliação usada | E-mail |
|---|---|---|---|
| 1 | Francisco Nauber Bernardo Gois (autor correspondente) | CGE Ceará; UNIFOR, PPGIA | francisco.gois@cge.ce.gov.br; naubergois@gmail.com |
| 2 | Lucas Alberto Fumagalli Coelho | FUNCEME | lucasfumagalli@gmail.com |
| 3 | Daniel Valente de Macedo | Saxion University of Applied Sciences | Danielvalentemacedo@gmail.com |
| 4 | Vládia Célia Monteiro Pinheiro | UNIFOR, PPGIA | vladiacelia@gmail.com |
| 5 | Adriano Bessa Albuquerque | UNIFOR, PPGIA | adrianoba@unifor.br |

Observação: dos cinco, a UNIFOR/PPGIA aparece como afiliação de Nauber, Vládia e Adriano. Lucas é da FUNCEME e Daniel da Saxion; eles foram incluídos porque são coautores do artigo de incêndios, conforme o pedido de tirar os autores desse artigo. Alexandre Lobo, coautor do artigo de gêmeo digital de queimadas, não está no artigo de incêndios e não foi incluído.

## Arquivos
- `main.tex`: manuscrito completo, no template da Information Fusion.
- `highlights.txt`: os 5 destaques (highlights) exigidos pela Information Fusion, para enviar como arquivo separado chamado "Highlights".
- `references.bib`: 49 entradas (12 da Information Fusion), as 38 primeiras conferidas em 18–20/12/2026 e as 11 novas no Crossref em 22/12/2026, em fontes primárias (API do arXiv, Crossref, OpenAlex, DOIs da ACL Anthology e cartão do modelo no Hugging Face). Não resta nenhum `% TODO: verify DOI/venue`.
- `README.md`: este guia.
- `make_figures.py`: gera as três figuras do Qwen3-VL-4B (matplotlib; rodar `python3 make_figures.py` dentro de `paper/`). Os valores estão no próprio script, copiados dos JSONs de análise, e são conferidos contra os números arredondados das tabelas.
- `figures/fig1_main_results.{pdf,png}`: forest plot de FULL − H3 v2 e FULL − C1 na T1 (seeds 1–4, incluindo a segurança em EMemBench full) e na confirmação (EMemBench seeds 5–8), com IC 95 %, p de Holm e redução de memória do FULL.
- `figures/fig2_ablations.{pdf,png}`: forest plot das ablações T2 (mecanismos isolados, incluindo `M1_leve` − C0 e `M1_h3` − H3 v2), T3 (leave-one-out), F3 (seeds 5–8), teto `M3_unlim` (fora do orçamento) e FULLB.
- `figures/fig3_abstention_sleep.{pdf,png}`: (a) sono computacional H2 v4 e H2 v5 vs H3 v2; (b) abstenção e não inferioridade factual nas seeds 5–8.
- `make_figure_vlm2.py`: gera a figura da replicação com o Gemma 3 4B (`python3 make_figure_vlm2.py` dentro de `paper/`), com valores copiados de `../experiments/2026-12-18_replicacao_vlm2/analise_vlm2.json` e dos JSONs do Qwen (comparação descritiva).
- `figures/fig4_vlm2_replication.{pdf,png}`: forest plot dos contrastes pré-registrados G1–G5 do Gemma 3 4B ao lado dos resultados descritivos do Qwen3-VL-4B, com IC 95 % e a faixa de equivalência ±0,05.
- Os PDF são vetoriais e os PNG têm 300 dpi. As figuras foram geradas e inspecionadas na box.

## Estrutura do `main.tex`
1. Introduction — memória episódica visual comprimida sob orçamento ≥ 40 %, falsificação do sono computacional e virada para fidelidade e busca híbrida.
2. Related Work — cinco subseções: (2.1) benchmarks EMemBench, MemEye e Mem-Gallery; (2.2) memória de longo prazo em agentes LLM/VLM (Generative Agents, MemGPT, HippoRAG, A-MEM, Mem0, surveys); (2.3) compressão, sumarização e recuperação híbrida (RAG, DPR, BM25, Sentence-BERT, MiniLM, RRF, lost in the middle); (2.4) consolidação inspirada no sono, replay e separação de padrões (CLS de McClelland et al. e Kumaran et al., experience replay, generative replay); (2.5) abstenção e perguntas sem resposta (SQuAD 2.0, Self-RAG, Sufficient Context). Cada subseção contrasta o eixo com a contribuição deste trabalho.
3. Methodology — orçamento `budget_ok` (S = ⌊0,6·T_full⌋), famílias N_leve/N_idx e controles C0/C1, M1–M4, protocolo estatístico (bootstrap pareado 10 000, Holm, TOST ±0,05, IC em dois níveis) e controle de vazamento.
4. Experimental Setup — Qwen3-VL-4B-Instruct 4 bits, MiniLM, splits (EMemBench 650 seeds 1–4 e 643 seeds 5–8, MemEye 371, Mem-Gallery 298), sistemas.
5. Results — 5.1 sono (H2 v4 e v5 vs H3 v2); 5.2 T1; 5.3 atribuição (T2, T3, T4, abstenção, imposto de reserva, FULLB); 5.4 confirmação seeds 5–8; 5.5 replicação com o 2º VLM (Gemma 3 4B): **tese não replicada**, busca híbrida não replicada, abstenção inconclusiva.
6. Discussion and Limitations — todas as ressalvas.
7. Conclusion.

## Fontes dos números
- `../DESENHO-NOVA-TESE.md` (na worktree principal `sono-memoria-agentes`)
- `experiments/2026-12-15_nova_tese/RELATORIO_T1.md` e `RELATORIO_ETAPAS_SEGUINTES.md`
- `experiments/2026-12-18_confirmacao_seeds/RELATORIO_CONFIRMACAO.md`
- `experiments/2026-12-18_replicacao_vlm2/PREREGISTRO_VLM2.md`, `analise_vlm2.json` e `RELATORIO_VLM2.md`
- `../sono-memoria-agentes-v5/experiments/2026-12-15_h2v5/RELATORIO_ETAPA.md`, `experiments/2026-12-13_amostra_maior/RELATORIO_ETAPA.md`, `experiments/2026-12-14_ablacoes/RELATORIO_ETAPA.md`

## Verificação das referências (18/12/2026)
- As 11 entradas originais foram conferidas: EMemBench (Findings of EMNLP 2026, DOI 10.18653/2026.findings-emnlp.905), MemEye (arXiv:2605.15128, sem venue localizado), Mem-Gallery (ACL 2026 Long Papers, DOI 10.18653/v1/2026.acl-long.1892), Qwen3-VL Technical Report (arXiv:2511.21631), MiniLM (NeurIPS 2020; a chave passou de `minilm` para `wang2020minilm`), Gemma 3 Technical Report (arXiv:2503.19786), BM25 (DOI 10.1561/1500000019), RRF (DOI 10.1145/1571941.1572114), Holm (Scand. J. Statist. 1979, 6:65–70; sem DOI registrado no Crossref/OpenAlex), TOST/Schuirmann (DOI 10.1007/BF01068419) e DerSimonian–Laird (DOI 10.1016/0197-2456(86)90046-2).
- 18 entradas novas, todas verificadas, para o Related Work.
- Todas as chaves `\cite{}` do `main.tex` existem no `.bib`, não há chaves duplicadas e todas as entradas são citadas.

## O que já está preenchido
Seções 1–4, 5.1–5.4, 6 e 7, com números copiados dos relatórios acima; Related Work expandido; três figuras do Qwen3-VL-4B integradas ao `main.tex` (`\usepackage{graphicx}`, `\graphicspath{{figures/}}`) com referências `\ref{fig:sleep-abstention}`, `\ref{fig:main}` e `\ref{fig:ablations}`. Seção 5.5 e Tabela `tab:vlm2` preenchidas com a análise pré-registrada do Gemma 3 4B (famílias G1–G5 e factuais), figura `fig:vlm2` acrescentada, e resumo, contribuições, discussão e conclusão atualizados. Não resta nenhuma marca PENDING.

## O que falta
- Confirmar com o Nauber a lista de autores, a ordem e as afiliações antes de submeter.
- Definir os papéis CRediT de cada autor, se a revista pedir (não foram atribuídos).
- Conferir se as tabelas cabem na largura da página do `elsarticle` em modo preprint (não compilado).
- Compilar o PDF (nem o Mac mini nem a box usada têm LaTeX; a sintaxe, as chaves `\cite`/`\ref`/`\label` e os ambientes foram conferidos por script Python). O template da Information Fusion já foi aplicado.
