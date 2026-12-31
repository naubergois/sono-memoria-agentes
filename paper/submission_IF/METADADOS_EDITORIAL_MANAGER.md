# Metadados para submissão no Editorial Manager — Information Fusion (Elsevier)

Preparado em 28/12/2026 por Kimi (card #21). **Nada foi submetido, enviado por e-mail ou publicado.** Este arquivo reúne os campos prontos para copiar/colar no Editorial Manager quando o Nauber decidir submeter, e marca explicitamente o que ainda depende de confirmação dele ou dos coautores.

- **Article type:** Research article
- **Journal:** Information Fusion (Elsevier)
- **Versão do manuscrito conferida:** ramo `claude/criticas-31dez` (31/12/2026, sem merge; a `main` continua na Revisão 4, commit `50f4b04`), 35 páginas (limite 10–35), 49 referências (limite 50; 12 da *Information Fusion*), resumo com até 250 palavras (contagem por espaços: 250) (≤ 250), auditoria automática `checks: 813 failures: 0`. PDF para revisão: `paper/submission_IF/Manuscript_Information_Fusion.pdf` (SHA-256 `89e7076758cfe1a45403f9b6614251569fcb3e8b93caf784c733fcf3fbfca88e`, idêntico a `paper/main.pdf`).
- **Pendências bloqueadoras antes de clicar em "Approve Submission":**
  1. Revisão crítica humana dos coautores (especialmente Seções 2 e 5) e retorno do Alexandre Lobo — card #17 / crítica `ibd11910585` **continuam abertos**.
  2. Confirmação explícita dos 6 autores sobre ordem de autoria, papéis CRediT e declarações.
  3. Decisão de licença (Apache-2.0 vs MIT), DOI Zenodo se entrar na submissão, e alinhamento da cópia `/workspace/sono-nt` — card #20 (rascunhos em `NOTA_LICENCA_ZENODO_RASCUNHO.md` e `draft.zenodo.json`).

## 1. Title

Multi-Source Evidence Fusion for Compressed Visual Episodic Memory in VLM Agents under a Strict Storage Budget

> **Revisão de 31/12/2026, ramo `claude/criticas-31dez`, ainda sem merge na `main`:** quatro críticas tratadas (pré-registro, Tabela 13 post hoc FULL − M1_h3 e FULL − H2 v5, famílias de Holm, contagem 2/3). O pacote deste ramo corresponde ao manuscrito do ramo.

## 2. Abstract

(Copiar de `Title_Page_and_CRediT.md` — 250 palavras por espaços, sem códigos H3 v2/H2 v4/H2 v5, voz impessoal.)

Vision–language model (VLM) agents with long multimodal histories must compress episodic memory, but compression discards lexical identifiers, modality provenance, and unrecorded details. Compressed-memory fidelity is formulated as a multi-source evidence fusion problem under a strict stored-token budget: stored content tokens, including auxiliary metadata and retained originals, may use at most S=⌊ 0.6 T_full⌋ tokens (≥ 40 % reduction), and query context cannot exceed equal-cost textual summarization. First, a pre-registered falsification with Qwen3-VL-4B found that computational “sleep” consolidation (replay, prototypes, pattern separation) did not outperform equal-cost summarization: neither sleep variant won a primary test; lexical–dense retrieval fusion was the sole positive signal. This work proposes FULL, the complete budget-preserving system that fuses four evidence channels: two-stage lexical–dense rank fusion, a coverage register, a hippocampal-style index with selective re-reading of retained originals, and per-fact provenance tags. With Qwen3-VL-4B, FULL beat equal-cost summarization in retrieval mode on EMemBench (+0.0394, Holm p=0.0189) and Mem-Gallery (+0.0545, Holm p=0.0276) and was equivalent on MemEye; the EMemBench gain was confirmed on unseen seeds 5–8 (+0.0338, p=0.0109). Ablations isolated no single dominant mechanism, two-level clustered confidence intervals on Qwen3-VL-4B include zero, and a post-hoc contrast detected no gain over hybrid retrieval alone with this model. Pre-registered replications with two further VLM families were mixed, each reproducing one of the two gains: Gemma 3 4B on Mem-Gallery only, and Ministral-3-3B on EMemBench only, where it also improved abstention (inconclusive with Qwen3-VL-4B). All three families met the ≥ 40 % stored-token cap with no statistically detected regressions on pre-specified contrasts.

## 3. Keywords (máximo 6 — temos 6)

Evidence fusion; Visual episodic memory; Memory compression; Hybrid retrieval; Vision–language models; Pre-registration

## 4. Autores na ordem (dados pessoais, e-mails, ORCIDs e Lattes)

Fontes: `paper/submission_IF/Title_Page_and_CRediT.md` (e-mails, afiliações e ORCID do manuscrito) e cadastro `pesquisadores` da ficha `sono-computacional-memoria-episodica-visual-comprimida-em-ag` na ponte local (ORCIDs, Lattes e currículos). **Importante:** só o ORCID de Alexandre Lobo consta no manuscrito; os demais ORCIDs vêm do cadastro da ponte e cada coautor deve confirmar (ou vincular) o seu no Editorial Manager (o sistema permite a cada autor vincular o próprio ORCID por OAuth).

| # | Nome completo | Papel | E-mail(s) | ORCID | Lattes | Afiliação no manuscrito |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Francisco Nauber Bernardo Gois | Corresponding author | `francisco.gois@cge.ce.gov.br`; `naubergois@gmail.com` | `0000-0001-9361-8659` (ponte) | `7120891792554138` | CGE Ceará, Fortaleza, Brazil; UNIFOR, PPGIA, Fortaleza, Brazil |
| 2 | Lucas Alberto Fumagalli Coelho | Co-author | `lucasfumagalli@gmail.com` | `0000-0002-9884-3529` (ponte) | `5854733866085475` | FUNCEME, Fortaleza, Brazil |
| 3 | Daniel Valente de Macedo | Co-author | `Danielvalentemacedo@gmail.com` (manuscrito) ou `d.valentedemacedo@saxion.nl` (Gêmeo/Transfer EO — confirmar preferência) | `0000-0003-4720-6850` (consta nos `.tex` de Gêmeo e Transfer EO — **confirmar com Daniel**) | `1108754668964591` | Saxion University of Applied Sciences, Deventer, The Netherlands |
| 4 | Vládia Célia Monteiro Pinheiro | Co-author | `vladiacelia@gmail.com` | `0000-0002-9851-8304` (ponte) | `2991281565518934` | UNIFOR, PPGIA, Fortaleza, Brazil |
| 5 | Adriano Bessa Albuquerque | Co-author | `adrianoba@unifor.br` | `0000-0002-1491-655X` (ponte) | `2680368743615023` | UNIFOR, PPGIA, Fortaleza, Brazil |
| 6 | Alexandre Lobo | Co-author | `alexandre.lobo@usj.edu.mo` | `0000-0002-6472-8784` (no manuscrito e na ponte) | — | University of Saint Joseph, Macau, China (Laboratory of Applied Neurosciences, Faculty of Business and Law — nome completo da unidade no cadastro da ponte) |

Nome completo de Alexandre Lobo no cadastro da ponte: "Alexandre Lobo (João Alexandre Lobo Marques)". Usar "Alexandre Lobo" como no manuscrito, salvo pedido contrário dele.

## 5. Endereços postais completos (M4)

O manuscrito informa apenas instituição, cidade e país. Abaixo estão os endereços postais de sede obtidos em páginas institucionais oficiais. Cada autor deve confirmar a unidade/prédio/sala correta onde deseja receber correspondência.

| Instituição | Endereço postal completo sugerido | Status / fonte |
| --- | --- | --- |
| **CGE Ceará** (Nauber) | Controladoria e Ouvidoria Geral do Estado do Ceará (CGE), Av. General Afonso Albuquerque Lima, s/n — Centro Administrativo Governador Virgílio Távora (Edifício SEPLAG), Cambeba, Fortaleza-CE, **CEP 60822-325**, Brazil | CEP **60.822-325** confirmado no site oficial `cge.ce.gov.br` (páginas `canais-de-acesso-pelo-cidadao/` e rodapé oficial) e endereço da Av. General Afonso Albuquerque Lima, Ed. SEPLAG, Cambeba também consta em `cge.ce.gov.br`. Nauber confirmar andar/sala e **escolher se o endereço postal principal do corresponding author será CGE ou UNIFOR**. |
| **UNIFOR PPGIA** (Nauber, Vládia, Adriano) | Universidade de Fortaleza (UNIFOR), Programa de Pós-Graduação em Informática Aplicada (PPGIA), Av. Washington Soares, 1321, Edson Queiroz, Fortaleza-CE, **CEP 60811-905**, Brazil | Endereço oficial de correspondência da UNIFOR (domínio `unifor.br`); Vládia/Adriano confirmam se há bloco/sala do PPGIA a incluir. |
| **FUNCEME** (Lucas) | Fundação Cearense de Meteorologia e Recursos Hídricos (FUNCEME), Rua São Pedro, 354, Centro, Fortaleza-CE, **CEP 60010-010**, Brazil | Endereço oficial da sede da FUNCEME (domínio `funceme.br`); Lucas confirma. |
| **Saxion** (Daniel) | Saxion University of Applied Sciences, M.H. Tromplaan 28, **7513 AB** Deventer, The Netherlands | Campus Deventer (fonte oficial `saxion.edu`). Daniel confirma prédio/departamento/sala. |
| **USJ** (Alexandre) | University of Saint Joseph (USJ), Estrada Marginal da Ilha Verde, 14-17, Macau, China (Ilha Verde Campus) | Endereço publicado na página oficial `usj.edu.mo/en/contacts/` para o campus da Ilha Verde. Alexandre confirma se usa Ilha Verde ou campus NAPE e se inclui Laboratory of Applied Neurosciences / Faculty of Business and Law. |

## 6. CRediT authorship contribution statement (idêntico ao manuscrito)

- **Francisco Nauber Bernardo Gois:** Conceptualization, Methodology, Software, Investigation, Data curation, Formal analysis, Visualization, Writing – original draft
- **Lucas Alberto Fumagalli Coelho:** Methodology, Validation, Formal analysis, Writing – review & editing
- **Daniel Valente de Macedo:** Methodology, Validation, Resources, Writing – review & editing
- **Vládia Célia Monteiro Pinheiro:** Validation, Investigation, Supervision, Writing – review & editing
- **Adriano Bessa Albuquerque:** Validation, Project administration, Supervision, Writing – review & editing
- **Alexandre Lobo:** Conceptualization, Supervision, Validation, Writing – review & editing

## 7. Biografias curtas (M5 — fornecer só se o portal/editor exigir)

Não foi encontrada exigência textual obrigatória de biografia na revisão do checklist (item M5); a revista menciona biosketches na linha de limite de páginas. Os textos abaixo foram traduzidos fielmente dos currículos reais registrados no cadastro `pesquisadores` da ponte — **nada foi inventado**, mas cada coautor deve revisar e aprovar o próprio texto antes do uso:

1. **Francisco Nauber Bernardo Gois:** Coordinator of the Strategic Information and Innovation Office (ASESI) at the State Comptroller and Ombudsman Office of Ceará (CGE Ceará), internal control auditor, and AI researcher. PhD in Applied Informatics from the University of Fortaleza (UNIFOR, 2017) and postdoctoral fellow in Applied Neuroscience at the University of Saint Joseph, Macau (2022–2025). His research interests include machine learning, deep learning, AutoML, and software testing.
2. **Lucas Alberto Fumagalli Coelho:** Researcher-meteorologist and weather forecaster at the Cearense Foundation for Meteorology and Water Resources (FUNCEME). He holds a BSc (2019) and MSc (2021) in Meteorology from the Federal University of Pelotas (UFPel) and completed his PhD in Meteorology at INPE with a 2026 thesis on Rossby wave breaking and extreme frosts in Paraná. His research covers dynamic meteorology, teleconnections, and extreme events.
3. **Daniel Valente de Macedo:** Lecturer and researcher at Saxion University of Applied Sciences in the Netherlands and an Unreal Authorized Instructor (Epic Games). He earned his PhD in Applied Informatics from the University of Fortaleza (UNIFOR, 2017), with a thesis on hybrid rendering and GPU ray tracing. His research interests include games, animation, virtual reality, game engines, GPU programming, and computer vision.
4. **Vládia Célia Monteiro Pinheiro:** Full professor at the Graduate Program in Applied Informatics (PPGIA), University of Fortaleza (UNIFOR) since 2011, and program coordinator. She holds a PhD in Computer Science from the Federal University of Ceará (UFC, 2010) and was a postdoctoral researcher at Rensselaer Polytechnic Institute (RPI), USA (2024–2025). Her research focuses on AI, natural language processing, computational linguistics, and the Semantic Web, including RAG and LLM explainability.
5. **Adriano Bessa Albuquerque:** Professor at the University of Fortaleza (UNIFOR). He holds a BSc in Computer Science from UFC (1990), an MSc in Applied Informatics from UNIFOR (2001), and a PhD in Systems Engineering and Computer Science from UFRJ (2008). His research focuses on software engineering, with emphasis on process quality and improvement, metrics, and maturity models (CMMI, MPS.BR), for which he is an official assessor and evaluator.
6. **Alexandre Lobo:** Vice-Rector for Research and Innovation and full professor at the University of Saint Joseph (USJ), Macau, and founder of the Laboratory of Applied Neurosciences (LAN/USJ). He holds a PhD in Engineering (UFC, 2010) and an MSc in Artificial Intelligence (UFC, 2007). His research interests include applied neuroscience in management, business analytics, project management, signal processing, and AI/deep learning.

## 8. Revisores sugeridos (M6 — 5 candidatos com e-mail verificado nesta janela)

Critério usado: especialistas com publicações citadas no manuscrito ou diretamente ligadas às referências da *Information Fusion* e ao problema (rank fusion, fusão de evidência, memória episódica em VLM/LLM, índice hipocampal e avaliação estatística de recuperação). E-mails e afiliações foram confirmados nesta data em páginas oficiais institucionais, homepages pessoais ou arXiv HTML dos próprios autores.

| Nome | Afiliação atual confirmada | E-mail institucional (verificado) | Por que é adequado | Fonte da verificação |
| --- | --- | --- | --- | --- |
| **David E. Losada** | Full Professor, Dept. of Computer Science and AI / CiTIUS, Universidade de Santiago de Compostela (USC), Spain | `david.losada@usc.es` | Autor de rank fusion baseado em distribuições de escore na *Information Fusion* (Losada, Parapar & Barreiro, 2018 — `losada2018rankfusion`, citado no manuscrito), diretamente ligado à escolha de RRF sem escala comum entre BM25 e cosseno; expert sênior em avaliação de recuperação. | Página oficial USC (`usc.gal/es/departamento/electronica-computacion/directorio/david-enrique-losada-carril-3847`) e perfil CiTIUS (`citius.gal/en/team/david-enrique-losada-carril/`) |
| **Yongfeng Zhang** | Associate Professor of Computer Science, Rutgers University, New Brunswick, NJ, USA | `yongfeng.zhang@rutgers.edu` | Líder do trabalho A-MEM (`xu2025amem`, referência-chave citada no manuscrito e listada na Q1) e pesquisador em memória de agentes (H-Mem, MemRec) e fusão de informação para recuperação/recomendação. | arXiv HTML de A-MEM (`arxiv.org/html/2502.12110v8`) e página `yongfeng.me` |
| **Aixin Sun** | Associate Professor & Associate Dean (UG Education), College of Computing and Data Science (CCDS), Nanyang Technological University (NTU), Singapore | `axsun@ntu.edu.sg` | Último autor (sênior) do EMemBench (`li2026emembench`), um dos três benchmarks centrais do artigo; expert sênior em IR, avaliação de recuperação e redação editorial (membro de corpo editorial de TOIS e Information Retrieval Journal). | Página oficial NTU (`ntu.edu.sg/research/research-focus/research-cluster-1-artificalandaugumentedintelligence/our-people/2`) e homepage `personal.ntu.edu.sg/axsun/` |
| **Bernal Jimenez Gutierrez** | Postdoctoral Research Fellow (lab of Prof. Mark Dredze), Johns Hopkins University, USA (PhD Ohio State University, 2025) | `jimenezgutierrez.1@osu.edu` *(e-mail listado como contato ativo na homepage pessoal atual; confirmar no Editorial Manager se já há endereço JHU)* | Primeiro autor de HippoRAG (`gutierrez2024hipporag`) e de *From RAG to Memory* (HippoRAG 2): referência direta para a memória inspirada no hipocampo (M3), fusão de recuperação e indexação associativa. | Homepage oficial pessoal `https://bernaljg.github.io/` (confirma pós-doutorado na JHU desde 09/2025 e o `mailto:` listado) |
| **Javier Parapar** | Information Retrieval Lab (IRLab), Department of Computer Science, Universidade da Coruña (UDC), Spain | `javier.parapar@udc.es` | Coautor do artigo de rank fusion na *Information Fusion* (Losada, Parapar & Barreiro, 2018) e de trabalhos sobre testes estatísticos de significância na avaliação de IR — tema central dos nossos testes pareados, Holm e TOST. | Homepage pessoal oficial UDC `https://www.dc.fi.udc.es/~parapar/` (`mailto:` confirmado) |

**Observações obrigatórias para o Nauber antes de preencher no portal:**
- **Conflito de interesses:** nenhum destes nomes consta como coautor nosso no manuscrito, e nenhum pertence às instituições dos autores. Mesmo assim, o Nauber **precisa confirmar ausência de coautorias recentes, colaborações em projetos, vínculo institucional atual ou orientações conjuntas** com qualquer deles (especialmente Bernal Jimenez Gutierrez ou Aixin Sun caso tenham interagido com Alexandre Lobo ou Lucas Coelho). Se houver conflito, excluir o candidato em vez de indicá-lo.
- **Diversidade:** David E. Losada e Javier Parapar são coautores frequentes entre si no mesmo tema (rank fusion em Galicia). Se o portal pedir poucos nomes ou o Nauber preferir maior diversidade de grupos, sugerir **apenas um dos dois** (prioridade sugerida: Losada, por ser professor titular e pesquisador principal do grupo de fusão/RI) junto com Yongfeng Zhang, Aixin Sun e Bernal Jimenez Gutierrez.
- Ser autor de referência citada (inclusive benchmark/baseline avaliado) é normal em indicações de revisores, mas o editor decide independentemente.

## 9. Graphical abstract (M7 — opcional)

- **Recomendação: não é obrigatório** ("Optional (encouraged)" no checklist). Para não atrasar a submissão nem criar material novo sem revisão humana, **não preparar agora**.
- Se Nauber e coautores decidirem incluir depois: a base já existente é a **Figura 1** (`paper/figures/fig_method_full_architecture.pdf`, arquitetura completa da fusão FULL — já está no pacote `submission_IF/figures/Figure_1_*.pdf` e em PNG 300 dpi), que pode ser submetida como arquivo separado de Graphical Abstract se o portal aceitar reúso da figura de arquitetura.

## 10. Conferência do pacote `paper/submission_IF` (feita em 28/12/2026)

| Arquivo | Tamanho (bytes) | Conferência |
| --- | --- | --- |
| `Manuscript_Information_Fusion.pdf` | 489.234 | 35 páginas, SHA-256 idêntico a `paper/main.pdf` (`89e70767…a88e`) |
| `Manuscript_LaTeX_Source.zip` | 309.105 | `main.tex` e `references.bib` dentro do zip conferidos por leitura direta do zip: **byte-idênticos** aos de `paper/`; contém as 6 figuras PDF referenciadas |
| `Highlights.docx` / `Highlights.txt` | 36.990 / 416 | 5 bullets ≤ 85 caracteres (presentes; confirmar se portal aceita `.docx` ou `.txt`) |
| `Cover_Letter.docx` / `Cover_Letter.pdf` | 42.875 / 131.106 | **Regerados em 31/12/2026** a partir de `paper/cover_letter_IF.md` via `regenerar_cover_letter.py` (Q1 com as 5 referências-chave + 4 artigos extras da *Information Fusion* já citados; 12 IF citadas no total). Verificados reabrindo `.docx` (python-docx) e `.pdf` (pypdf, 5 páginas, fontes Times New Roman embutidas). |
| `Declaration_of_Interest.docx` / `.txt` | 37.392 / 1.379 | Texto padrão Elsevier "no known competing interests" com os 6 autores. Se o portal oferecer a ferramenta oficial Elsevier Declarations, gerar lá (não converter o `.docx` dela). |
| `Title_Page_and_CRediT.docx` / `.md` | 39.694 / 6.976 | Título, 6 autores, afiliações, e-mails, CRediT, funding, competência, IA generativa e disponibilidade. Arquivos datados de 24/12 09:42 (posteriores ao commit `50f4b04` de 23/12 20:27, cuja mensagem indica `submission_IF` atualizado); resumo atualizado em 31/12/2026 para o ramo `claude/criticas-31dez` (ORCIDs adicionais da ponte constam na Seção 4 acima). |
| `figures/` | 6 PDFs vetoriais + 6 PNGs 300 dpi + legendas | Mesmos arquivos de `paper/figures/` |
| `SUBMISSION_CHECKLIST.md` | atualizado 31/12/2026 | Ramo `claude/criticas-31dez` (sem merge), auditoria 813/813, 35p/49 refs e M1 atualizados |

## 11. Campos de formulário no portal (respostas sugeridas — conferir contra o texto do manuscrito)

- **Competing interests:** The authors declare that they have no known competing financial interests or personal relationships that could have appeared to influence the work reported in this paper.
- **Funding:** This research was supported by the Universidade de Fortaleza (UNIFOR) / Fundação Edson Queiroz. The funding institution had no involvement in the study design, in the collection, analysis and interpretation of data, in the writing of the report, or in the decision to submit the article for publication. (Sem número de grant — confirmar se UNIFOR exige informar número de edital/projeto interno.)
- **Originality / exclusive submission:** This manuscript is original, has not been published previously, and is not under consideration for publication elsewhere.
- **Generative AI declaration:** usar exatamente o parágrafo "Declaration of generative AI and AI-assisted technologies in the writing process" do manuscrito (`Title_Page_and_CRediT.md`), mencionando Claude (Anthropic) para código, verificação estatística, formatação LaTeX e edição de inglês (e incluir outras ferramentas de IA caso o Nauber julgue necessário refletir uso adicional na preparação/revisão final — **manter coerência com a declaração do manuscrito**).
- **Data/code availability:** dados e código no GitHub `https://github.com/naubergois/sono-memoria-agentes` (DOI Zenodo a inserir **somente se** o DOI real tiver sido gerado no card #20 antes da submissão). Raw datasets e pesos de modelos não redistribuídos; licenças upstream respeitadas (EMemBench CC BY-NC 4.0).
- **SSRN preprint (M9):** deixar desmarcado, salvo aprovação prévia dos coautores.
- **Etapa final:** nada foi submetido. Após preencher todos os campos e anexar os arquivos na ordem do Editorial Manager, revisar o PDF compilado pelo portal e só clicar em **"Approve Submission"** após aprovação explícita do Nauber e dos coautores.
