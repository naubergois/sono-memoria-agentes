# Análise de erros: H2 (ciclo de sono) × H3 v2 (sumarização de mesmo custo)

Data: 11/12/2026. Só análise: nenhuma chamada nova ao VLM e nenhuma mudança de desenho.
As notas guardadas foram reconstruídas a partir dos caches (`data/cache/sleep_h2`, `data/cache/summaries_v2`; no Mem-Gallery o H3 é o v1, que é o que foi rodado), com a geração proibida. Os totais de tokens reconstruídos batem com o `memory_footprint_total` de cada `metrics.json` (0 faltas no cache).

## 1. Dados e método

- Previsões: `predictions.jsonl` de H2 (`sleep_rag`, `sleep_full`) e de H3 (`summ_rag`, `summ_full`) em MemEye (32 perguntas), Mem-Gallery (40) e EMemBench (161).
- Notas: `analise/rebuild_notes.py` → `analise/notes/*.json` (unidades originais com legenda, notas H3, notas H2 com proveniência, tipo protótipo/replay e grafo).
- Atributos por pergunta: `analise/features.py` → `analise/features.json`. Para cada sistema: notas recuperadas, se alguma nota no contexto contém a rodada-pista (`clue`), cobertura dos tokens de conteúdo da evidência em todas as notas (`ev_in_all`) e no contexto, cobertura do texto-ouro, e quantas sessões há nas notas H2 que contêm a evidência (`mix`).
- Rastreio da resposta errada: `analise/srcs.py` procura os tokens da resposta que não estão no ouro, na pergunta nem na evidência e vê se aparecem em linhas de outras sessões dentro das notas do contexto.
- Categorização manual de todas as perguntas discordantes (81 linhas: 14+16 no MemEye, 25+26 no Mem-Gallery), com leitura das notas. Os rótulos estão em `analise/labels.json` e a tabela completa no apêndice (`analise/tabela_casos.md`).

Categorias:

| Cód. | Categoria |
|---|---|
| A | fato ausente ou incompleto nas notas (perda na compressão) |
| B | interferência entre episódios parecidos (de outra sessão = problema H1; ou da mesma sessão) |
| C | recuperação/grafo escolheu notas erradas, ou a evidência ficou fragmentada em várias notas |
| D | proveniência ou id de imagem perdido/confundido |
| E | descarte de notas de baixa prioridade pelo limite de 16k do contexto |
| F | estilo/formato da resposta, ou erro de raciocínio com o fato presente |
| G | abstenção/alucinação ("not mentioned", "not visible", "cannot be determined") |

## 2. Visão geral

| Benchmark / variante | H2 | H3 | H2 melhor | H3 melhor | empate |
|---|---|---|---|---|---|
| MemEye sleep_rag | 0,375 | 0,391 | 5 | 9 | 18 |
| MemEye sleep_full | 0,414 | 0,367 | 10 | 6 | 16 |
| Mem-Gallery sleep_rag (F1) | 0,393 | 0,443 | 8 | 17 | 15 |
| Mem-Gallery sleep_full (F1) | 0,337 | 0,449 | 7 | 19 | 14 |
| EMemBench sleep_rag | 0,267 | 0,202 | 20 | 10 | 131 |
| EMemBench sleep_full | 0,211 | 0,217 | 7 | 8 | 146 |

Atributos médios (todas as perguntas com pista):

| Benchmark / variante | nota de evidência no contexto H2 / H3 | cobertura da evidência em todas as notas H2 / H3 | cobertura do ouro em todas as notas H2 / H3 |
|---|---|---|---|
| MemEye rag | 0,78 / 0,59 | 0,70 / 0,77 | 0,69 / 0,74 |
| MemEye full | 1,00 / 1,00 | 0,70 / 0,77 | 0,69 / 0,74 |
| Mem-Gallery rag | 0,86 / 0,80 | 0,61 / 0,80 | 0,83 / 0,88 |
| Mem-Gallery full | 1,00 / 1,00 | 0,61 / 0,80 | 0,83 / 0,88 |

Leitura: no modo rag a recuperação do H2 acha a nota de evidência com a mesma frequência ou mais que a do H3. O que muda é o conteúdo: o H2 guarda menos da evidência (Mem-Gallery 0,61 contra 0,80). No MemEye rag, nas 9 perguntas em que H3 > H2, o H2 tinha a nota de evidência no contexto em 100% dos casos (H3 em 78%), mas cobria menos da evidência (0,67 contra 0,77).

## 3. Contagem por categoria

Formato: número de perguntas (H3 > H2 | H2 > H3).

| Categoria | MemEye rag | MemEye full | Mem-Gallery rag | Mem-Gallery full |
|---|---|---|---|---|
| A perda de fato na compressão | 0 \| 0 | 1 \| 0 | 3 \| 0 | 5 \| 0 |
| B interferência entre episódios parecidos | 6 \| 0 | 2 \| 2 | 1 \| 1 | 2 \| 1 |
| C recuperação/fragmentação | 1 \| 2 | 0 \| 0 | 2 \| 2 | 0 \| 0 |
| D proveniência/id de imagem | 0 \| 0 | 0 \| 0 | 2 \| 1 | 3 \| 0 |
| E descarte por limite de contexto | 0 \| 0 | 0 \| 1 | 0 \| 0 | 0 \| 0 |
| F estilo/formato/raciocínio | 1 \| 3 | 2 \| 7 | 9 \| 3 | 6 \| 6 |
| G abstenção/alucinação | 1 \| 0 | 1 \| 0 | 0 \| 1 | 3 \| 0 |
| **Total** | **9 \| 5** | **6 \| 10** | **17 \| 8** | **19 \| 7** |

Diferença líquida de pontuação (H2 − H3) somada por categoria, só nas perguntas discordantes:

| Categoria | MemEye rag | MemEye full | Mem-Gallery rag | Mem-Gallery full |
|---|---|---|---|---|
| A | 0 | −0,75 | −0,70 | −1,07 |
| B | −2,75 | +0,25 | −0,09 | +0,00 |
| C | +1,00 | 0 | −0,07 | 0 |
| D | 0 | 0 | −0,33 | −1,17 |
| E | 0 | +0,25 | 0 | 0 |
| F | +1,50 | +2,00 | −1,20 | −0,13 |
| G | −0,25 | −0,25 | +0,37 | −2,15 |

## 4. Onde o H2 perde

**Mem-Gallery (as duas variantes).** As perdas se espalham por quatro causas, e nenhuma domina:

1. **Estilo da resposta (F).** É a categoria mais numerosa, mas boa parte são diferenças pequenas de F1 com a resposta certa dita de outro jeito. Exemplos: Academic q4 rag (H2 "Cairn Terrier, as referenced in the dialogue…", F1 0,14; H3 "The dog in the attached image is a Cairn Terrier", 0,44); Academic q30 rag (H2 "Poodle, likely a Standard Poodle", 0,21; H3 "Standard Poodle", 1,00); Landscape q77 rag (H2 "Cosmos bipinnatus", nome científico que está na legenda, contra o ouro "Mexican aster"); Landscape q40 rag (H2 "Shetland Sheepdog", sinônimo que a própria legenda dá para o Collie).
2. **Perda de detalhes na compressão (A).** Home_Repair q16: o ouro é "ceramic-coated or thick-layered nonstick pans", e a nota H2 do protótipo 5 resume D5:9–17 como "scratch prevention (wooden/silicone utensils…)", sem a recomendação de compra (goldAll 0,69 contra 0,88). Home_Repair q28: "rusty chain" (D8:3) não aparece nas notas H2 recuperadas. Fashion q5 full: H2 respondeu só "Oval".
3. **Id de imagem perdido (D).** As notas H2 guardam o id de imagem de bem menos rodadas que as do H3:

   | Tarefa | rodadas com imagem | id guardado na nota H2 | id guardado na nota H3 |
   |---|---|---|---|
   | Mem-Gallery Academic | 45 | 14 | 44 |
   | Mem-Gallery Fashion | 37 | 12 | 36 |
   | Mem-Gallery Home_Repair | 43 | 17 | 43 |
   | Mem-Gallery Landscape | 64 | 27 | 61 |
   | MemEye (8 tarefas, total) | 438 | 52 | 430 |

   Consequência: Fashion q43 (as duas variantes), ouro D9:IMG_001, H2 respondeu "D9:3" (id da rodada). Home_Repair q60 full, ouro D16:IMG_002: a nota H2 diz só "D16:10: Keyboard change…", sem o id. Landscape q12 full: H2 deu "D2:IMG_001, D4:IMG_008".
4. **Abstenção/alucinação (G), só no full.** Landscape q9 (ouro "Not mentioned"): H2 respondeu "2024-05-12", que é a data da sessão de Istambul no cabeçalho do protótipo. Fashion q0 (ouro "Not mentioned"): H2 inferiu "Yes" do logo LI-NING na imagem D1:IMG_001, que também está nas notas H3. Landscape q48 full: H2 disse que não havia informação.

**MemEye rag.** A maior parte da perda vem de B (6 de 9). São perguntas que comparam ou contam episódios parecidos espalhados por várias sessões: Brand q8 (quantos dos 5 anúncios Coca-Cola mostram um rosto; H2 respondeu 1/2, ouro 3) e q23 (Dunkin', H2 0, ouro 1); Outdoor q0 e q10 (H2 escolheu detalhes de cenas parecidas de outras sessões em algumas rotações); Home_Renovation q38 (posição da bandeja: H2 deu posições de outras vistas). Nesses casos as notas de evidência do H2 misturam de 4 a 14 sessões, e a cobertura da evidência é menor (Brand 0,46 contra 0,56).

## 5. Onde o H2 ganha

- **Recuperação temática (C).** As notas de replay e os protótipos agrupam por similaridade, e às vezes isso traz a evidência que o top-3 cronológico do H3 perdeu: Home_Repair q59 rag (H3 disse que não havia informação sobre o umidificador), Landscape q71 rag (contagem de imagens de comida de Suzhou: H2 = 2, H3 = 0 porque não recuperou a evidência), Social_Chat q33 rag.
- **Prioridade que preserva detalhes raros.** Landscape q71 rag: a nota H2 do protótipo 13 registra D10:11 (noodles, D10:IMG_002) e D10:13 (wontons, D10:IMG_003). Academic q58: H2 respondeu "Baroque maxi" e H3 só "maxi dress".
- **MemEye full.** O H2 ganha 10 contra 6, quase tudo em F (diferenças de rotação em perguntas de comparação). Ou seja, com todas as notas no contexto a desvantagem do H2 no MemEye some. A perda aparece no rag, onde entram a recuperação e a mistura entre sessões.

## 6. Teste da hipótese: o agrupamento entre sessões causa interferência (problema H1)?

**Quanto as notas misturam sessões.** Notas H2 por número de sessões (Mem-Gallery):

| Tarefa | notas H2 | 1 sessão | 2 sessões | ≥3 sessões |
|---|---|---|---|---|
| Academic | 20 | 3 | 8 | 9 |
| Fashion | 18 | 4 | 9 | 5 |
| Home_Repair | 30 | 8 | 6 | 16 |
| Landscape | 20 | 6 | 6 | 8 |

As notas H3 são todas de uma sessão só. No MemEye, de 6/8 a 57/92 notas por tarefa misturam sessões.

**Evidência direta de troca entre sessões.** Só um episódio mostra claramente a resposta errada do H2 vindo de outra sessão parecida:
- **Fashion q37** (as duas variantes), "What did the user finally decide on as the birthday gift?", ouro "green dress and burgundy scarf" (D7). O H2 rag respondeu "gold floral pendant necklace… paired with a Peony & Blush Suede candle", e o H2 full "custom necklace, paired with a Peony & Blush Suede candle… for her mom". Esse é o presente da mãe, da sessão D8. O rastreio mostra 13 dos 17 tokens errados em linhas de D8 dentro dos protótipos 10 e 11 do contexto (o protótipo 10 vai de D7:12 a D8:14). O protótipo 9 (D6:15 a D7:11) ainda tem o vestido e o cachecol. Então o fato não se perdeu: foi trocado pelo episódio parecido ("presente") de outra sessão.
- **Fashion q35** (lista de presentes) mostra o mesmo cruzamento D7/D8, mas o H3 também trouxe presentes de D8, e o H2 ficou um pouco melhor.
- **Academic q4 full**: os dois sistemas responderam "Scottish Terrier" (Scotty, mascote da CMU, D3) em vez de "Cairn Terrier" (D2). A confusão existe, mas não é exclusiva do H2.

**Evidência indireta.**
- No MemEye rag, 6 das 9 perdas do H2 são contagens ou comparações entre episódios parecidos de sessões diferentes (B). Mas isso depende da recuperação: no MemEye full, com todas as notas, B fica empatado (2 contra 2) e o H2 passa o H3 no total.
- A mistura não prevê o erro de forma monotônica. No Mem-Gallery, quando a nota de evidência tem ≥3 sessões, H2 0,319 contra H3 0,390 (rag); com ≤2 sessões, H2 0,283 contra H3 0,318. A diferença H2 − H3 é parecida nos dois grupos.
- Um efeito colateral do agrupamento por similaridade pesa mais que a troca em si: **a fragmentação**. Home_Repair q64 rag: a sessão D18 (o conserto do ar-condicionado) ficou espalhada por 4 protótipos (7, 11, 19, 20), cada um misturado com outras sessões. O top-3 do H2 trouxe o replay 27 (que tem só D18:4) e respondeu "No information…". O H3 tem D18 inteira numa nota só.

**Veredito: parcialmente sustentada, mas não é a causa principal.** A interferência entre sessões aparece de forma clara num caso (Fashion q37, nas duas variantes) e contribui para as contagens e comparações do MemEye rag. Mas, no Mem-Gallery, as perdas do H2 para o H3 vêm mais de perda de detalhes na compressão (A), de ids de imagem perdidos (D), de estilo de resposta (F) e de abstenção (G) do que de troca entre sessões. No MemEye full, a interferência não explica nada, porque o H2 ganha. A mistura entre sessões atrapalha mais por diluir e fragmentar a evidência (menos cobertura por nota, evidência repartida em várias notas) do que por fazer o modelo responder com o conteúdo de outra sessão.

## 7. EMemBench (resumo)

- O ganho do H2 com rag (0,267 contra 0,202) vem quase todo das perguntas cujo ouro é "not answerable": nessas 38 perguntas, H2 acerta 0,868 e H3 0,500. Nas 123 perguntas com resposta factual, H2 fica em 0,081 e H3 em 0,110.
- O H2 responde "not answerable" mais vezes (110 contra 77 no rag), e isso inclui 77 falsos "not answerable" (H3: 58).
- As notas H2 do EMemBench guardam quase nenhuma ação: MOVE_LEFT aparece 0 vez, MOVE_RIGHT 1, MOVE_UP 2, MOVE_DOWN 2, contra 8, 15, 15 e 15 no H3. Os protótipos resumem o "padrão comum" (terreno, status, inventário) e deixam cair a ação de cada passo. Exemplo: "What is the action at step 113?" → H2 "Not answerable".
- As notas H2 listam mais passos (143 de 197 contra 106), porque resumem passos parecidos em faixas. Mas isso não ajuda nas perguntas factuais.
- Não há sessões diferentes no EMemBench (uma trajetória só), então a interferência entre sessões não se aplica.

## 8. Mudanças de desenho sugeridas (ordenadas pelo impacto esperado)

1. **Guardar a proveniência por episódio dentro da nota e pedir respostas curtas.** Incluir deterministicamente, em cada linha de episódio, o id de imagem da rodada (hoje presente em ~30% das rodadas com imagem no H2 contra ~98% no H3). Isso ataca a categoria D (Mem-Gallery: −0,33 rag e −1,17 full de diferença líquida) sem mudar o agrupamento. Para respostas, instruir resposta curta e usar o nome que o diálogo usa (não o sinônimo da legenda): isso reduz F, que é numeroso mas de efeito pequeno por pergunta. **Orçamento:** os ids custam tokens (~3–5 por imagem), que precisam sair do texto da nota dentro do mesmo teto de 0,6. Resposta curta não mexe no armazenamento.
2. **Agrupar dentro da sessão, ou usar chaves de separação de padrões.** Restringir os protótipos a uma sessão (como o H3) e, dentro dela, agrupar por similaridade. Ou manter o agrupamento entre sessões, mas marcar cada linha com a sessão e a data e impedir que o replay junte episódios parecidos de sessões diferentes sem separá-los. Isso ataca B (MemEye rag −2,75; Fashion q37) e a fragmentação (Home_Repair q64). **Orçamento:** cabe no mesmo teto. Os cabeçalhos por sessão custam um pouco, mas o H3 já paga isso. Não precisa de chamadas extras.
3. **Preservar detalhes raros e ações por episódio.** Reservar parte do espaço de cada nota para fatos específicos do episódio que não aparecem no "padrão comum": atributos, números, ações (EMemBench) e recomendações pontuais (Home_Repair q16, q28). Uma opção é uma linha determinística por episódio com os tokens raros (nomes próprios, números, ações) copiados da legenda ou do texto. **Orçamento:** cabe no mesmo teto, trocando texto genérico do "Common pattern" por essas linhas. Não precisa de chamadas extras. É a mudança com mais efeito esperado no EMemBench factual e na categoria A do Mem-Gallery.
4. (Menor) **Recuperação:** subir o top-k quando a pergunta pede contagem ou comparação entre sessões, ou expandir pelos vizinhos temporais da mesma sessão em vez dos vizinhos de similaridade. Cabe no mesmo orçamento de consulta só se o total de tokens do contexto continuar ≤16k.

## 9. Limitações

- As amostras são pequenas (32 e 40 perguntas), e várias discordâncias diferem por menos de 0,1 de F1 ou por uma rotação.
- A categorização é manual e uma pergunta pode ter mais de uma causa. Foi atribuída a causa dominante.
- A cobertura de tokens (`ev_in_all`) é uma aproximação léxica da presença do fato.
- O Mem-Gallery H3 usa as notas v1 (não foi rerodado no v2).

## Apêndice: todas as perguntas discordantes com categoria
