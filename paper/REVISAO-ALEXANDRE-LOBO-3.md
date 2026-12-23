# Revisão 3 — comentários do Alexandre Lobo (23/12/2026)

Dois pontos pedidos pelo Alexandre em 23/12/2026. A revisão 2 (21/12) está em `REVISAO-ALEXANDRE-LOBO-2.md`.

| Ponto do Alexandre | O que mudou no `main.tex` |
|---|---|
| No resumo, não utilizar primeira pessoa. Ele marcou especificamente "We therefore design FULL" e sugeriu "This work proposes FULL, (followed by a proper definition)". | O resumo passou para voz impessoal. "We formulate compressed-memory fidelity" virou "Compressed-memory fidelity is formulated". "We therefore design FULL" virou "This work proposes FULL, the complete budget-preserving system that fuses four evidence channels: ...", com a definição logo em seguida (fusão léxico-densa em dois estágios, registro de cobertura, índice com releitura seletiva de originais e marcas de proveniência). O resumo continua sem os códigos internos H3 v2 / H2 v4 / H2 v5 e com 239 palavras (`texcount`), abaixo do limite de 250. |
| Nas limitações, minimizar um pouco a lista enorme; deixar a lista, mas fazer um comentário ao final de que elas não invalidam a proposta do artigo. | A lista estruturada foi mantida com os 12 itens e todas as ressalvas científicas (M3 sem releitura no EMemBench, imagens raramente retidas, registro M2 incompleto, tags M4 cortadas pelo orçamento, ICs agrupados, hipóteses adaptativas, heterogeneidade entre VLMs, H3 v2 regenerado, geração não reproduzível, escopo dos baselines, escopo da falsificação do sono, política aleatória do EMemBench). A prosa de cada item foi enxugada (cerca de 415 para 350 palavras nos itens). Ao final da lista entrou um parágrafo: as limitações delimitam o escopo (atribuição por mecanismo, testes incompletos de M2–M4, seeds inéditas só no Qwen3-VL-4B, falsificação do sono só nesse modelo) e não invalidam a proposta central — o FULL como fusão de evidências multi-fonte sob orçamento estrito de armazenamento — nem os achados empíricos verificados. |

Outros ajustes:
- O PDF continua com 35 páginas e 49 referências.
- A auditoria terminou com `checks: 699 failures: 0`.
- O PDF de submissão, o zip dos fontes, a Title Page (`.md` e `.docx`) e a checklist foram atualizados.
