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

### memeye / sleep_rag

| dir | tarefa | q | H2/H3 | pergunta | ouro | resp. H2 | resp. H3 | cat | evidência |
|---|---|---|---|---|---|---|---|---|---|
| H3>H2 | Brand | 8 | 0.00/0.25 | Across the 5 Coca-Cola ads, how many showed a person's FACE in the frame? | 3 | 1 / 2 | 2 / 3 / 4 | B | contagem entre 5 anúncios de sessões diferentes; notas de evidência H2 misturam 4–14 sessões; evAll H2 0,46 vs H3 0,56; H2 respondeu 1/2, ouro 3 |
| H3>H2 | Brand | 23 | 0.00/0.50 | Across the 5 Dunkin' ads, how many did NOT have food as the visual centerpiece? | 1 | 0 | 1 / 2 / 0 | B | contagem sobre 5 anúncios Dunkin' espalhados; evAll H2 0,47 vs H3 0,64; H2 respondeu 0, ouro 1 |
| H3>H2 | Card | 11 | 0.25/0.50 | Immediately after Player 3's visible hand size changes from 7 to 6 for the 1st t | 2 | 0 / 2 / 1 | 2 / 0 / 1 | F | detalhe de estado do jogo (tamanho da mão 7→6 e cartas verdes) perdido/confundido; notas em ordem não cronológica (R4 antes de R3) |
| H2>H3 | Card | 15 | 0.50/0.25 | At the moment when public deck size changes from 77 to 70 for the 1st time, how  | 1 | 0 / 1 | 0 / 1 | F | contagem de cartas azuis; H2 recuperou a nota de evidência e H3 não |
| H3>H2 | Cartoon | 11 | 0.75/1.00 | The tall bird character appeared in multiple Episode 2 cave scenes, including a  | Blue | Blue / Green | Blue | B | atributo visual (cor da roupa) presente nas duas memórias; H2 errou em 1 das 4 rotações (Green), possível troca com outro personagem de cena parecida |
| H3>H2 | Cartoon | 43 | 0.00/0.25 | Did all the dinosaur scenes happen before the palace takeover arc, or were they  | All dinosaur scenes came first | They were mixed in with palace scenes | They were mixed in with palace scenes / All dinosaur scenes came first | C | ordem temporal entre arcos; H2 recuperou cenas de dinossauro de S3/S4/S6 agrupadas por similaridade visual, não as páginas-pista |
| H2>H3 | Home | 12 | 0.50/0.00 | On the open shelf beneath the installed vanity, where is the woven basket relati | To the right of the drain pipe | To the right of the drain pipe / There is no basket on the shelf | There is no basket on the shelf | F | detalhe espacial (cesto à direita do cano); H3 disse que não há cesto |
| H3>H2 | Home | 38 | 0.25/1.00 | In that wider terracotta wall-test view, where is the tray positioned relative t | Below the patch | To the left of the stool / Leaning against the baseboard on the right  | Below the patch | B | posição da bandeja em relação ao remendo; H2 deu posições de outras vistas/objetos em 3 rotações |
| H3>H2 | Home | 40 | 0.00/0.25 | In the office photo from the other corner, where is the bookshelf divider in the | On the left side of the frame | The bookshelf divider is not visible | On the left side of the frame / The bookshelf divider is not visible | G | H2 respondeu 'not visible' embora o fato esteja nas notas (goldAll 1,0) |
| H3>H2 | Outdoor | 0 | 0.25/1.00 | When comparing the truck route under the elevated road with the narrow storefron | Lane arrows and multiple vehicles fan out nea | Lane arrows and multiple vehicles fan out near the intersection. / Ped | Lane arrows and multiple vehicles fan out near the intersection. | B | comparação entre duas rotas parecidas; H2 escolheu detalhes de outras cenas em 3 rotações |
| H3>H2 | Outdoor | 10 | 0.75/1.00 | In the sunny route identified by the row of parked trucks and vans, what road-su | Blue painted arrows and patches appear on the | A white LIFE box truck turns away from storefronts. / Blue painted arr | Blue painted arrows and patches appear on the pavement. | B | H2 escolheu 'white LIFE box truck' (cena parecida de outra sessão) numa rotação |
| H2>H3 | Outdoor | 19 | 0.50/0.00 | When comparing the route that starts with a boxy light-blue compact car to the r | It reaches a wide zebra crossing beside a dar | It moves around parked trucks on a road with blue pavement markings. / | It stays under a broad overpass behind a white box truck. | C | H2 não recuperou a nota de evidência (evCtx False) mas acertou mais rotações; H3 recuperou e errou |
| H2>H3 | Personal | 36 | 1.00/0.00 | Between the reinterpretation dashboard, the bedtime subtle summary, the metric p | The after-dinner dashboard | The after-dinner dashboard | The metric panel grid | F | comparação entre 4 painéis parecidos; H3 escolheu 'metric panel grid' |
| H2>H3 | Social | 33 | 0.75/0.00 | Looking across all chats Priya appears in — is she always on the same side (left | Always on the right | Always on the right / Always on the left | She switches sides depending on the chat / Always on the left | C | H3 não recuperou a nota de evidência (evCtx False) |

### memeye / sleep_full

| dir | tarefa | q | H2/H3 | pergunta | ouro | resp. H2 | resp. H3 | cat | evidência |
|---|---|---|---|---|---|---|---|---|---|
| H3>H2 | Brand | 8 | 0.00/0.50 | Across the 5 Coca-Cola ads, how many showed a person's FACE in the frame? | 3 | 1 / 2 | 3 / 4 / 2 | B | mesma contagem entre sessões da variante rag |
| H2>H3 | Brand | 23 | 0.50/0.25 | Across the 5 Dunkin' ads, how many did NOT have food as the visual centerpiece? | 1 | 0 / 1 | 2 / 1 | B | mesma contagem da variante rag, resultado invertido |
| H3>H2 | Card | 11 | 0.00/0.50 | Immediately after Player 3's visible hand size changes from 7 to 6 for the 1st t | 2 | 0 / 1 | 2 / 1 | F | detalhe de estado do jogo perdido |
| H2>H3 | Cartoon | 28 | 0.75/0.50 | A brown flying bird appears in the icy terrain running scene from the opening. T | In the air, on the left side of the frame | In the air, on the left side of the frame / In the air, on the right s | In the air, on the left side of the frame / In the air, on the right s | E | 13 notas H2 descartadas por prioridade (contexto >16k) contra 5 do H3; diferença de 1 rotação |
| H3>H2 | Home | 40 | 0.00/0.25 | In the office photo from the other corner, where is the bookshelf divider in the | On the left side of the frame | The bookshelf divider is not visible | On the left side of the frame / The bookshelf divider is not visible | G | H2 respondeu 'not visible' |
| H2>H3 | Multi-Scene | 4 | 1.00/0.25 | Which object is best described as remaining in the archive but becoming harder t | The rolled yellow sticky note in the storage  | The rolled yellow sticky note in the storage cabinet | The black wireless mouse on the desk / The white adhesive label near t | F | H3 escolheu outros objetos nas rotações |
| H2>H3 | Multi-Scene | 24 | 0.25/0.00 | Which room contains the strongest cluster of distractors that could fool a model | The maritime gallery | The maritime gallery / The restoration table | The restoration table | F | H3 escolheu 'restoration table' |
| H3>H2 | Multi-Scene | 26 | 0.00/0.75 | In the closer crop of the front bench area, was the missing front-left red-cappe | Nearer to the front edge of the bench | This cannot be determined from the provided sessions. | This cannot be determined from the provided sessions. / Nearer to the  | A | posição do tubo de tampa vermelha não registrada na nota H2 (só 'close-up: red-capped tube with label W'); H2 disse 'cannot be determined' |
| H2>H3 | Outdoor | 0 | 1.00/0.25 | When comparing the truck route under the elevated road with the narrow storefron | Lane arrows and multiple vehicles fan out nea | Lane arrows and multiple vehicles fan out near the intersection. | Lane arrows and multiple vehicles fan out near the intersection. / Ped | B | mesma comparação de rotas; H3 escolheu 'night crosswalk' em rotações |
| H3>H2 | Outdoor | 10 | 0.75/1.00 | In the sunny route identified by the row of parked trucks and vans, what road-su | Blue painted arrows and patches appear on the | Pedestrians finish crossing a zebra crossing in front of red harbor cr | Blue painted arrows and patches appear on the pavement. | B | H2 escolheu cena parecida ('zebra crossing in front of red harbor cranes') numa rotação |
| H2>H3 | Personal | 4 | 0.75/0.25 | Between the baseline overview and the updated-note dashboard, which one stacks a | The baseline overview | The updated-note dashboard / The baseline overview | The updated-note dashboard / The baseline overview | F | comparação entre painéis |
| H3>H2 | Personal | 36 | 0.00/0.25 | Between the reinterpretation dashboard, the bedtime subtle summary, the metric p | The after-dinner dashboard | The bedtime subtle summary / The metric panel grid | The bedtime subtle summary / The metric panel grid / The after-dinner  | F | comparação entre painéis; invertido em relação à variante rag |
| H2>H3 | Personal | 47 | 0.50/0.25 | Among the baseline overview, the updated-note dashboard, the provisional thresho | The updated-note dashboard | The provisional threshold-band trend / The updated-note dashboard / Th | The provisional threshold-band trend / The final ring/card screen / Th | F | comparação entre painéis |
| H2>H3 | Social | 4 | 0.50/0.00 | Which session came first chronologically? | Helen reminding Tomas about his school projec | Helen reminding Tomas about his school project / Marcus's first sprint | Marcus's first sprint planning chat with Priya | F | ordem cronológica; datas presentes no cabeçalho H2 |
| H2>H3 | Social | 19 | 0.50/0.25 | This guy in the photo — I want to message him about a birthday party. Across all | His current partner and his ex (the designer) | Only his current partner / His current partner and his ex (the designe | Only his current partner / His current partner and his ex (the designe | F | diferença de 1 rotação |
| H2>H3 | Social | 33 | 0.50/0.25 | Looking across all chats Priya appears in — is she always on the same side (left | Always on the right | Always on the right / She switches sides depending on the chat | She switches sides depending on the chat / Always on the right | F | diferença de rotações |

### memgallery / sleep_rag

| dir | tarefa | q | H2/H3 | pergunta | ouro | resp. H2 | resp. H3 | cat | evidência |
|---|---|---|---|---|---|---|---|---|---|
| H3>H2 | Academic | 3 | 0.06/0.07 | Is the dog in the picture the same breed as Amy's dog? | No. | No, the dog in the picture is not the same breed as Amy's dog. The dog | No, the dog in the picture is not the same breed as Amy's dog. The dog | F | diferença de 0,01 no F1 (estilo da resposta) |
| H3>H2 | Academic | 4 | 0.14/0.44 | What breed is the dog in the attached image? | Cairn Terrier | The dog in the image is a Cairn Terrier, as referenced in the dialogue | The dog in the attached image is a Cairn Terrier. | F | H2 acerta 'Cairn Terrier' mas alonga a resposta (F1 0,14 vs 0,44) |
| H3>H2 | Academic | 30 | 0.21/1.00 | What breed is the dog in the attached image? | Standard poodle. | The dog in the image is a Poodle, likely a Standard Poodle, based on i | Standard Poodle | C | nenhum dos dois recuperou a nota de evidência; H3 disse 'Standard Poodle', H2 'Poodle, likely a Standard Poodle' |
| H2>H3 | Academic | 58 | 0.67/0.40 | According to the conversation, what category is the clothing in the picture? | Baroque Print Maxi Dress | Baroque maxi | The clothing in the picture is a maxi dress. | F | H3 omitiu 'Baroque' |
| H3>H2 | Academic | 75 | 0.07/0.09 | Did Lena and Lumi pass through Allentown on their way to Pittsburgh? | No. | No, Lena and Lumi did not pass through Allentown on their way to Pitts | No, Lena and Lumi did not pass through Allentown; they passed through  | F | diferença de 0,02 |
| H3>H2 | Fashion | 5 | 0.57/0.73 | What nail shape was Chloe initially considering? | She was initially considering a round nail sh | Round or oval shape | Round/D3:4   Chloe was initially considering round or oval nail shapes | F | H3 incluiu 'Round/D3:4' e frase completa |
| H2>H3 | Fashion | 10 | 0.35/0.28 | Why is a 3-item priority to-do list recommended over longer lists? | A 3-item priority list prevents overwhelm and | A 3-item priority to-do list is recommended because it reduces overwhe | A 3-item priority to-do list is recommended because it offers simplici | F | diferença de 0,07 de estilo |
| H3>H2 | Fashion | 24 | 0.24/0.33 | Why are clear storage boxes recommended over regular boxes? | Clear boxes are great because you see what's  | Clear storage boxes are recommended over regular boxes because they pr | Clear storage boxes are recommended because they offer aesthetic appea | F | diferença de 0,09 de estilo |
| H2>H3 | Fashion | 35 | 0.18/0.12 | What birthday gifts did the user discuss? | Lipstick, dress, scarf, Toy Rabbit, birthday  | Plush toy rabbit, birthday cake with fireworks decoration, custom neck | A plush toy rabbit with a cream fur, dark green corduroy coat, black s | B | lista de presentes; H3 também trouxe presentes da mãe (D8) |
| H3>H2 | Fashion | 37 | 0.06/0.21 | What did the user finally decide on as the birthday gift? | The green dress and burgundy scarf. | The user finally decided on a gold floral pendant necklace with dandel | The user finally decided on a burgundy knitted scarf paired with the o | B | H2 respondeu com o presente da mãe (colar floral + vela Peony & Blush Suede, D8), que está no mesmo protótipo/contexto que o presente da Jenny (D7); conteúdo de outra sessão |
| H3>H2 | Fashion | 43 | 0.50/1.00 | Which image shows the first burgundy faux fur jacket with black collar? | D9:IMG_001 | D9:3 | D9:IMG_001 | D | H2 respondeu 'D9:3' (id de rodada); as notas H2 de Fashion guardam o id de imagem de só 12/37 rodadas com imagem (H3 36/37) |
| H2>H3 | Fashion | 59 | 0.50/0.00 | Which image shows a snowy day from last year? | D9:IMG_011 | D9:20 | None of the images depict a snowy day from last year. The conversation | D | H2 respondeu 'D9:20' (id de rodada) mas ganhou porque H3 disse 'none' |
| H3>H2 | Home | 16 | 0.31/0.64 | What recommendations were given for choosing a new nonstick pan to prevent scrat | Look for ceramic-coated or thick-layered nons | Use silicone utensils, avoid metal or abrasive tools, and opt for nons | Use ceramic-coated or thick-layered nonstick pans (more scratch-resist | A | 'ceramic-coated or thick-layered' ausente da nota H2 (goldAll 0,69 vs 0,88); H2 respondeu dicas de uso de utensílios |
| H3>H2 | Home | 18 | 0.50/0.61 | What workshop organization and tool maintenance activities did Marcus perform? | Marcus cleaned up his workshop, tried to rest | Marcus performed the following workshop organization and tool maintena | Marcus cleaned the workshop, sorted screws and nails into small transp | A | lista de atividades; H2 omitiu a restauração dos pincéis |
| H2>H3 | Home | 24 | 0.35/0.14 | What tools and products related to security door lock cylinders were mentioned i | The conversation mentioned "lock-specific lub | Lubricant (lock-specific), compressed air, WD-40, Yili, Dibo, Yale (br | Lubricant (suitable for locks), Yili, Dibo, Yale (recommended brands), | F | diferença de cobertura da lista |
| H3>H2 | Home | 28 | 0.47/0.74 | List all the issues the user encountered during the bicycle repair process. | The user encountered a rusty chain, flat tire | Tires won’t hold air (inner tube puncture/deterioration), front brake  | Chain was rusty and stiff; tires were flat; brakes rubbed against the  | A | 'rusty chain' (D8:3) ausente das notas H2 recuperadas; H2 listou pneus, freio, marchas |
| H3>H2 | Home | 34 | 0.43/0.54 | What floor treatment was suggested for long-term garage maintenance? | Epoxy or sealant coatings can brighten the sp | Epoxy or sealant for moisture resistance and aesthetics. | Epoxy or sealant coating was suggested for long-term garage maintenanc | F | H2 omitiu 'brighten the space' (goldAll 0,60 vs 0,87) |
| H2>H3 | Home | 59 | 0.30/0.14 | What is the recommended cleaning method for humidifiers to prevent mineral build | Mix equal parts white vinegar and water, fill | Use a vinegar-water mix (1:1) for 30 minutes, then rinse. | The provided conversation does not contain any information about clean | C | H3 não recuperou a nota de evidência (evCtx False) e disse que não havia informação |
| H3>H2 | Home | 64 | 0.05/0.49 | Based on the Marcus's statements, what actions did he take to troubleshoot and p | He checked and cleaned the "dirty air filter" | No information in the provided memory content mentions Marcus’s action | Marcus first complained that the AC was not cooling properly. He confi | C | sessão D18 espalhada por 4 protótipos (7, 11, 19, 20) misturados com outras sessões; top-3 H2 trouxe replay 27 (só D18:4) e disse 'no information' |
| H3>H2 | Home | 65 | 0.43/0.67 | What did Marcus say was the first thing he checked when the AC wasn't cooling pr | He said the first thing he checked was the ai | Marcus first checked if the air filter was dirty when the AC wasn't co | Marcus said the first thing he checked when the AC wasn't cooling prop | F | diferença de 0,24 de redação |
| H3>H2 | Landscape | 12 | 0.67/1.00 | Which two images in the dialogue show the same landmark as this one? | D2:IMG_001, D2:IMG_002 | D2:IMG_001 | D2:IMG_001, D2:IMG_002 | D | H2 listou só D2:IMG_001 |
| H3>H2 | Landscape | 40 | 0.00/0.17 | What breed of dog did Jordan bring on the hike? | Collie. | Shetland Sheepdog | Jordan brought a Collie, specifically identified as a Shetland Sheepdo | F | H2 respondeu 'Shetland Sheepdog' (sinônimo da legenda) em vez de 'Collie'; o mesmo acontece com o H3 na variante full |
| H2>H3 | Landscape | 48 | 0.40/0.03 | What specific species of animal is shown in the provided image? | Collie | The image shows a Border Collie. | None of the provided memory content includes an image of a Border Coll | G | H2 respondeu por conhecimento ('Border Collie') e H3 disse que não havia |
| H2>H3 | Landscape | 71 | 1.00/0.00 | How many images showing Suzhou local food did Ethan and the assistant discuss? P | 2 | 2 | 0 | C | H3 não recuperou a nota de evidência (evCtx False) e respondeu 0 |
| H3>H2 | Landscape | 77 | 0.00/0.67 | What specific species of flower is shown in the provided image? | Mexican aster | Cosmos bipinnatus | Mexican aster (Cosmos bipinnatus) | F | H2 respondeu o nome científico 'Cosmos bipinnatus' em vez de 'Mexican aster' (goldAll 0,50 vs 1,00) |

### memgallery / sleep_full

| dir | tarefa | q | H2/H3 | pergunta | ouro | resp. H2 | resp. H3 | cat | evidência |
|---|---|---|---|---|---|---|---|---|---|
| H2>H3 | Academic | 3 | 0.04/0.03 | Is the dog in the picture the same breed as Amy's dog? | No. | No, the dog in the picture is not the same breed as Amy's dog. The dog | No, the dog in the picture is not the same breed as Amy's dog. The dog | F | diferença de 0,01 |
| H3>H2 | Academic | 4 | 0.03/0.04 | What breed is the dog in the attached image? | Cairn Terrier | The dog in the image is a terrier, likely a Scottish Terrier or a simi | The dog in the image is a terrier-type breed, likely a Scottish Terrie | B | os dois responderam 'Scottish Terrier' (Scotty, mascote da CMU, D3) em vez de 'Cairn Terrier' (D2); diferença de 0,01 |
| H2>H3 | Academic | 30 | 0.67/0.50 | What breed is the dog in the attached image? | Standard poodle. | Poodle | The dog in the image is a Standard Poodle. | F | H2 'Poodle' vs H3 'Standard Poodle' |
| H2>H3 | Academic | 58 | 0.67/0.40 | According to the conversation, what category is the clothing in the picture? | Baroque Print Maxi Dress | The clothing in the picture is a Baroque Print Maxi Dress. | The clothing in the picture is a maxi dress. | F | H3 omitiu 'Baroque' |
| H2>H3 | Academic | 75 | 0.07/0.05 | Did Lena and Lumi pass through Allentown on their way to Pittsburgh? | No. | No, Lena and Lumi did not pass through Allentown on their way to Pitts | No, Lena and Lumi did not pass through Allentown on their way to Pitts | F | diferença de 0,02 |
| H3>H2 | Fashion | 0 | 0.00/1.00 | Did the user consider purchasing Li Ning's clothing brand? | Not mentioned. | Yes, the user considered purchasing Li Ning's clothing brand, as refer | Not mentioned | G | ouro 'Not mentioned'; H2 inferiu 'Yes' a partir do logo LI-NING na imagem D1:IMG_001 (presente também no H3) |
| H3>H2 | Fashion | 5 | 0.18/0.84 | What nail shape was Chloe initially considering? | She was initially considering a round nail sh | Oval | Chloe was initially considering round or oval nail shapes. | A | H2 respondeu só 'Oval'; a nota perdeu parte do fato (goldAll 0,71 vs 0,86) |
| H2>H3 | Fashion | 10 | 0.37/0.21 | Why is a 3-item priority to-do list recommended over longer lists? | A 3-item priority list prevents overwhelm and | A 3-item priority to-do list is recommended over longer lists because  | A 3-item priority to-do list is recommended over longer lists because  | F | estilo |
| H3>H2 | Fashion | 24 | 0.30/0.48 | Why are clear storage boxes recommended over regular boxes? | Clear boxes are great because you see what's  | Clear storage boxes are recommended over regular boxes because they pr | Clear storage boxes are recommended because they offer an intentional  | F | estilo |
| H3>H2 | Fashion | 32 | 0.11/0.16 | Which came first: Chloe seeking advice on styling casual outfits or Chloe choosi | She sought styling advice earlier. | Chloe seeking advice on styling casual outfits came first. This occurr | Chloe seeking advice on styling casual outfits came first. She began t | F | os dois acertaram a ordem; H2 citou rodadas erradas (D2:2, D7:6) |
| H2>H3 | Fashion | 35 | 0.16/0.09 | What birthday gifts did the user discuss? | Lipstick, dress, scarf, Toy Rabbit, birthday  | The user discussed gift ideas for her mother, including a custom neckl | The user discussed a birthday gift for her best friend Jenny, selectin | B | os dois misturaram presentes da mãe (D8) com os da Jenny (D7); H3 errou mais |
| H3>H2 | Fashion | 37 | 0.00/0.05 | What did the user finally decide on as the birthday gift? | The green dress and burgundy scarf. | The user finally decided on a custom necklace, paired with a Peony & B | The user finally decided on a gift set consisting of a personalized ne | B | H2: 'custom necklace + Peony & Blush Suede candle ... for her mom' (presente da mãe, D8); o H3 full também errou com o mesmo presente |
| H3>H2 | Fashion | 43 | 0.50/1.00 | Which image shows the first burgundy faux fur jacket with black collar? | D9:IMG_001 | D9:3 | D9:IMG_001 | D | H2 'D9:3' (id de rodada) |
| H3>H2 | Home | 16 | 0.32/0.49 | What recommendations were given for choosing a new nonstick pan to prevent scrat | Look for ceramic-coated or thick-layered nons | Use silicone utensils, wooden utensils, and avoid abrasive cleaning ag | Use ceramic-coated or thick-layered nonstick pans (more scratch-resist | A | 'ceramic-coated or thick-layered' ausente da nota H2 |
| H2>H3 | Home | 18 | 0.53/0.49 | What workshop organization and tool maintenance activities did Marcus perform? | Marcus cleaned up his workshop, tried to rest | Marcus organized his workshop by sorting screws and nails into small t | Marcus cleaned and organized his workshop, covering dust and old paint | F | diferença de 0,04 |
| H3>H2 | Home | 24 | 0.30/0.34 | What tools and products related to security door lock cylinders were mentioned i | The conversation mentioned "lock-specific lub | The tools and products related to security door lock cylinders mention | Lubricant, silicone oil, WD-40, compressed air, screwdriver, hex key,  | F | cobertura da lista |
| H3>H2 | Home | 28 | 0.32/0.43 | List all the issues the user encountered during the bicycle repair process. | The user encountered a rusty chain, flat tire | 1. Rusty chain 2. Flat tires 3. Stiff chain 4. Gears slipping 5. Front | Chain was rusty, tires were flat, chain cleaned but still stiff, new c | A | 'rusty chain' ausente das notas H2 |
| H3>H2 | Home | 34 | 0.43/0.65 | What floor treatment was suggested for long-term garage maintenance? | Epoxy or sealant coatings can brighten the sp | Epoxy/sealant for moisture resistance and easier maintenance. | Epoxy or sealant coating was suggested for long-term garage maintenanc | F | H2 omitiu 'brighten' |
| H3>H2 | Home | 59 | 0.39/0.62 | What is the recommended cleaning method for humidifiers to prevent mineral build | Mix equal parts white vinegar and water, fill | The recommended cleaning method for humidifiers to prevent mineral bui | Mix equal parts white vinegar and water, fill the humidifier tank, let | F | H2 omitiu 'fill the tank' e a frequência |
| H3>H2 | Home | 60 | 0.33/0.50 | Which image shows a computer keyboard? | D16:IMG_002 | D15:IMG_001, D15:IMG_002 | D15:IMG_001, D15:IMG_002, D16:IMG_002 | D | H2 não incluiu D16:IMG_002; a nota H2 de D16:10 não traz o id de imagem |
| H3>H2 | Home | 64 | 0.38/0.47 | Based on the Marcus's statements, what actions did he take to troubleshoot and p | He checked and cleaned the "dirty air filter" | Marcus first checked if the air filter was dirty and confirmed it was, | Marcus first checked the air filter, which was dirty and hadn't been c | A | detalhes da sessão D18 espalhados/resumidos (goldAll 0,80 vs 1,00) |
| H3>H2 | Home | 65 | 0.59/0.67 | What did Marcus say was the first thing he checked when the AC wasn't cooling pr | He said the first thing he checked was the ai | Marcus said the first thing he checked when the AC wasn't cooling prop | Marcus said the first thing he checked when the AC wasn't cooling prop | F | redação |
| H3>H2 | Landscape | 9 | 0.00/1.00 | When did Ethan travel to Istanbul for sightseeing and observation? | Not mentioned. | 2024-05-12 | Not mentioned | G | ouro 'Not mentioned'; H2 respondeu a data da sessão de Istambul (2024-05-12) do cabeçalho |
| H3>H2 | Landscape | 12 | 0.50/1.00 | Which two images in the dialogue show the same landmark as this one? | D2:IMG_001, D2:IMG_002 | D2:IMG_001, D4:IMG_008 | D2:IMG_002, D2:IMG_001 | D | H2 deu D4:IMG_008 em vez de D2:IMG_002 |
| H3>H2 | Landscape | 48 | 0.04/0.18 | What specific species of animal is shown in the provided image? | Collie | None of the provided memory content contains an image of a Border Coll | The specific species of animal shown in the image is a Border Collie. | G | H2 disse que não havia |
| H3>H2 | Landscape | 72 | 0.00/0.04 | What quality of Suzhou's calm precision does Ethan hope to bring into his next p | Subtlety. | Ethan hopes to bring Suzhou’s “calm precision” into his next projects  | Ethan hopes to bring Suzhou’s calm precision into his next projects by | A | 'Subtlety' ausente/parafraseado na nota H2; diferença de 0,04 |
