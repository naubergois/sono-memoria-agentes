# Revisão 2 — comentários do Alexandre Lobo (áudios de 21/12/2026)

Os áudios do Alexandre no privado (21/12, 10:24–10:30) foram transcritos localmente com Whisper (large-v3-turbo). Esta revisão atende aos três pontos em aberto. Os quatro pontos do grupo já tinham entrado no commit bf8734d.

| Ponto do Alexandre | O que mudou no `main.tex` |
|---|---|
| As 4 contribuições além do FULL começam todas com "pre-registered" e parecem "forçação de barra"; não ficou claro o que é pré-registro | As contribuições passaram de 5 para 3: (1) o desenho do FULL; (2) o ganho sobre a sumarização, com confirmação em seeds inéditas e replicação em 3 famílias de VLM; (3) um único protocolo de avaliação fixado antes dos experimentos. A contribuição 3 explica em uma frase o que é pré-registro: hipóteses, contrastes, testes e regras de decisão escritos em documento público com data antes das execuções. A falsificação do sono computacional deixou de ser contribuição separada e virou a etapa do protocolo que levou ao FULL. |
| Related Work superficial; cobrir mais e citar artigos da própria Information Fusion | Nova subseção 2.1, "Information fusion for retrieval and multimodal question answering", com 11 artigos novos da Information Fusion (fusão em CBIR, fusão de rankings, fusão em VQA, RAG neuro-simbólico, grafos+LLM+agentes, KG-RAG com proveniência, RAG com fusão adaptativa de evidências, RAG em VQA médica, benchmark de fusão sequencial de evidências em LLMs, fusão evidencial e survey de VLMs). Também entraram: a Tabela 1, que compara o FULL com as abordagens mais próximas; frases novas nas subseções de agentes, recuperação híbrida e abstenção; e uma subseção 2.7, "Research gap". Todas as referências foram conferidas no Crossref em 22/12/2026. O total é de 49 referências, dentro do limite de 50 da revista, e 12 delas são da Information Fusion. |
| Resultados precisam estar claramente ligados às contribuições da Introdução | A Tabela 3, no início da Seção 5, liga cada contribuição às subseções e aos números que a sustentam. A Discussão agora abre retomando as contribuições 1, 2 e 3. |
| Texto feito só por agentes é detectado pelos revisores; é preciso crítica humana | Trechos com cara de texto gerado foram reescritos ("delivers a replicable system-level gain", "The most honest framing"). **Ainda falta a leitura crítica dos coautores humanos antes da submissão.** |

Outros ajustes:
- Para caber em 35 páginas, a margem passou de 1,5 in para 1,25 in. O PDF tem 35 páginas, no limite da revista.
- A auditoria terminou com `checks: 699 failures: 0`, e as 49 chaves citadas batem com as 49 entradas do `.bib`.
- O PDF de submissão, o zip dos fontes (testado com tectonic: 35 páginas) e a checklist foram atualizados.
- A Cover Letter **não** foi alterada: a Q1 ainda lista as mesmas 5 referências-chave.
