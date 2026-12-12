import json
from collections import Counter, defaultdict
L = {
# (bench, variant, task prefix, qa_index): (category, evidence)
("memeye","sleep_rag","Brand",8):("B","contagem entre 5 anúncios de sessões diferentes; notas de evidência H2 misturam 4–14 sessões; evAll H2 0,46 vs H3 0,56; H2 respondeu 1/2, ouro 3"),
("memeye","sleep_rag","Brand",23):("B","contagem sobre 5 anúncios Dunkin' espalhados; evAll H2 0,47 vs H3 0,64; H2 respondeu 0, ouro 1"),
("memeye","sleep_rag","Card",11):("F","detalhe de estado do jogo (tamanho da mão 7→6 e cartas verdes) perdido/confundido; notas em ordem não cronológica (R4 antes de R3)"),
("memeye","sleep_rag","Card",15):("F","contagem de cartas azuis; H2 recuperou a nota de evidência e H3 não"),
("memeye","sleep_rag","Cartoon",11):("B","atributo visual (cor da roupa) presente nas duas memórias; H2 errou em 1 das 4 rotações (Green), possível troca com outro personagem de cena parecida"),
("memeye","sleep_rag","Cartoon",43):("C","ordem temporal entre arcos; H2 recuperou cenas de dinossauro de S3/S4/S6 agrupadas por similaridade visual, não as páginas-pista"),
("memeye","sleep_rag","Home_Re",12):("F","detalhe espacial (cesto à direita do cano); H3 disse que não há cesto"),
("memeye","sleep_rag","Home_Re",38):("B","posição da bandeja em relação ao remendo; H2 deu posições de outras vistas/objetos em 3 rotações"),
("memeye","sleep_rag","Home_Re",40):("G","H2 respondeu 'not visible' embora o fato esteja nas notas (goldAll 1,0)"),
("memeye","sleep_rag","Outdoor",0):("B","comparação entre duas rotas parecidas; H2 escolheu detalhes de outras cenas em 3 rotações"),
("memeye","sleep_rag","Outdoor",10):("B","H2 escolheu 'white LIFE box truck' (cena parecida de outra sessão) numa rotação"),
("memeye","sleep_rag","Outdoor",19):("C","H2 não recuperou a nota de evidência (evCtx False) mas acertou mais rotações; H3 recuperou e errou"),
("memeye","sleep_rag","Personal",36):("F","comparação entre 4 painéis parecidos; H3 escolheu 'metric panel grid'"),
("memeye","sleep_rag","Social",33):("C","H3 não recuperou a nota de evidência (evCtx False)"),
("memeye","sleep_full","Brand",8):("B","mesma contagem entre sessões da variante rag"),
("memeye","sleep_full","Brand",23):("B","mesma contagem da variante rag, resultado invertido"),
("memeye","sleep_full","Card",11):("F","detalhe de estado do jogo perdido"),
("memeye","sleep_full","Cartoon",28):("E","13 notas H2 descartadas por prioridade (contexto >16k) contra 5 do H3; diferença de 1 rotação"),
("memeye","sleep_full","Home_Re",40):("G","H2 respondeu 'not visible'"),
("memeye","sleep_full","Multi",4):("F","H3 escolheu outros objetos nas rotações"),
("memeye","sleep_full","Multi",24):("F","H3 escolheu 'restoration table'"),
("memeye","sleep_full","Multi",26):("A","posição do tubo de tampa vermelha não registrada na nota H2 (só 'close-up: red-capped tube with label W'); H2 disse 'cannot be determined'"),
("memeye","sleep_full","Outdoor",0):("B","mesma comparação de rotas; H3 escolheu 'night crosswalk' em rotações"),
("memeye","sleep_full","Outdoor",10):("B","H2 escolheu cena parecida ('zebra crossing in front of red harbor cranes') numa rotação"),
("memeye","sleep_full","Personal",4):("F","comparação entre painéis"),
("memeye","sleep_full","Personal",36):("F","comparação entre painéis; invertido em relação à variante rag"),
("memeye","sleep_full","Personal",47):("F","comparação entre painéis"),
("memeye","sleep_full","Social",4):("F","ordem cronológica; datas presentes no cabeçalho H2"),
("memeye","sleep_full","Social",19):("F","diferença de 1 rotação"),
("memeye","sleep_full","Social",33):("F","diferença de rotações"),
# Mem-Gallery
("memgallery","sleep_rag","Academic",3):("F","diferença de 0,01 no F1 (estilo da resposta)"),
("memgallery","sleep_rag","Academic",4):("F","H2 acerta 'Cairn Terrier' mas alonga a resposta (F1 0,14 vs 0,44)"),
("memgallery","sleep_rag","Academic",30):("C","nenhum dos dois recuperou a nota de evidência; H3 disse 'Standard Poodle', H2 'Poodle, likely a Standard Poodle'"),
("memgallery","sleep_rag","Academic",58):("F","H3 omitiu 'Baroque'"),
("memgallery","sleep_rag","Academic",75):("F","diferença de 0,02"),
("memgallery","sleep_rag","Fashion",5):("F","H3 incluiu 'Round/D3:4' e frase completa"),
("memgallery","sleep_rag","Fashion",10):("F","diferença de 0,07 de estilo"),
("memgallery","sleep_rag","Fashion",24):("F","diferença de 0,09 de estilo"),
("memgallery","sleep_rag","Fashion",35):("B","lista de presentes; H3 também trouxe presentes da mãe (D8)"),
("memgallery","sleep_rag","Fashion",37):("B","H2 respondeu com o presente da mãe (colar floral + vela Peony & Blush Suede, D8), que está no mesmo protótipo/contexto que o presente da Jenny (D7); conteúdo de outra sessão"),
("memgallery","sleep_rag","Fashion",43):("D","H2 respondeu 'D9:3' (id de rodada); as notas H2 de Fashion guardam o id de imagem de só 12/37 rodadas com imagem (H3 36/37)"),
("memgallery","sleep_rag","Fashion",59):("D","H2 respondeu 'D9:20' (id de rodada) mas ganhou porque H3 disse 'none'"),
("memgallery","sleep_rag","Home_Re",16):("A","'ceramic-coated or thick-layered' ausente da nota H2 (goldAll 0,69 vs 0,88); H2 respondeu dicas de uso de utensílios"),
("memgallery","sleep_rag","Home_Re",18):("A","lista de atividades; H2 omitiu a restauração dos pincéis"),
("memgallery","sleep_rag","Home_Re",24):("F","diferença de cobertura da lista"),
("memgallery","sleep_rag","Home_Re",28):("A","'rusty chain' (D8:3) ausente das notas H2 recuperadas; H2 listou pneus, freio, marchas"),
("memgallery","sleep_rag","Home_Re",34):("F","H2 omitiu 'brighten the space' (goldAll 0,60 vs 0,87)"),
("memgallery","sleep_rag","Home_Re",59):("C","H3 não recuperou a nota de evidência (evCtx False) e disse que não havia informação"),
("memgallery","sleep_rag","Home_Re",64):("C","sessão D18 espalhada por 4 protótipos (7, 11, 19, 20) misturados com outras sessões; top-3 H2 trouxe replay 27 (só D18:4) e disse 'no information'"),
("memgallery","sleep_rag","Home_Re",65):("F","diferença de 0,24 de redação"),
("memgallery","sleep_rag","Landscape",12):("D","H2 listou só D2:IMG_001"),
("memgallery","sleep_rag","Landscape",40):("F","H2 respondeu 'Shetland Sheepdog' (sinônimo da legenda) em vez de 'Collie'; o mesmo acontece com o H3 na variante full"),
("memgallery","sleep_rag","Landscape",48):("G","H2 respondeu por conhecimento ('Border Collie') e H3 disse que não havia"),
("memgallery","sleep_rag","Landscape",71):("C","H3 não recuperou a nota de evidência (evCtx False) e respondeu 0"),
("memgallery","sleep_rag","Landscape",77):("F","H2 respondeu o nome científico 'Cosmos bipinnatus' em vez de 'Mexican aster' (goldAll 0,50 vs 1,00)"),
("memgallery","sleep_full","Academic",3):("F","diferença de 0,01"),
("memgallery","sleep_full","Academic",4):("B","os dois responderam 'Scottish Terrier' (Scotty, mascote da CMU, D3) em vez de 'Cairn Terrier' (D2); diferença de 0,01"),
("memgallery","sleep_full","Academic",30):("F","H2 'Poodle' vs H3 'Standard Poodle'"),
("memgallery","sleep_full","Academic",58):("F","H3 omitiu 'Baroque'"),
("memgallery","sleep_full","Academic",75):("F","diferença de 0,02"),
("memgallery","sleep_full","Fashion",0):("G","ouro 'Not mentioned'; H2 inferiu 'Yes' a partir do logo LI-NING na imagem D1:IMG_001 (presente também no H3)"),
("memgallery","sleep_full","Fashion",5):("A","H2 respondeu só 'Oval'; a nota perdeu parte do fato (goldAll 0,71 vs 0,86)"),
("memgallery","sleep_full","Fashion",10):("F","estilo"),
("memgallery","sleep_full","Fashion",24):("F","estilo"),
("memgallery","sleep_full","Fashion",32):("F","os dois acertaram a ordem; H2 citou rodadas erradas (D2:2, D7:6)"),
("memgallery","sleep_full","Fashion",35):("B","os dois misturaram presentes da mãe (D8) com os da Jenny (D7); H3 errou mais"),
("memgallery","sleep_full","Fashion",37):("B","H2: 'custom necklace + Peony & Blush Suede candle ... for her mom' (presente da mãe, D8); o H3 full também errou com o mesmo presente"),
("memgallery","sleep_full","Fashion",43):("D","H2 'D9:3' (id de rodada)"),
("memgallery","sleep_full","Home_Re",16):("A","'ceramic-coated or thick-layered' ausente da nota H2"),
("memgallery","sleep_full","Home_Re",18):("F","diferença de 0,04"),
("memgallery","sleep_full","Home_Re",24):("F","cobertura da lista"),
("memgallery","sleep_full","Home_Re",28):("A","'rusty chain' ausente das notas H2"),
("memgallery","sleep_full","Home_Re",34):("F","H2 omitiu 'brighten'"),
("memgallery","sleep_full","Home_Re",59):("F","H2 omitiu 'fill the tank' e a frequência"),
("memgallery","sleep_full","Home_Re",60):("D","H2 não incluiu D16:IMG_002; a nota H2 de D16:10 não traz o id de imagem"),
("memgallery","sleep_full","Home_Re",64):("A","detalhes da sessão D18 espalhados/resumidos (goldAll 0,80 vs 1,00)"),
("memgallery","sleep_full","Home_Re",65):("F","redação"),
("memgallery","sleep_full","Landscape",72):("A","'Subtlety' ausente/parafraseado na nota H2; diferença de 0,04"),
("memgallery","sleep_full","Landscape",9):("G","ouro 'Not mentioned'; H2 respondeu a data da sessão de Istambul (2024-05-12) do cabeçalho"),
("memgallery","sleep_full","Landscape",12):("D","H2 deu D4:IMG_008 em vez de D2:IMG_002"),
("memgallery","sleep_full","Landscape",40):("F","sinônimo Shetland Sheepdog"),
("memgallery","sleep_full","Landscape",48):("G","H2 disse que não havia"),
("memgallery","sleep_full","Landscape",77):("F","nome científico"),
}
CATS={"A":"fato ausente/incompleto nas notas (perda na compressão)","B":"interferência entre episódios parecidos (de outra sessão ou da mesma)","C":"recuperação/grafo escolheu notas erradas ou fragmentou a evidência","D":"proveniência/id de imagem perdido ou confundido","E":"descarte por orçamento de contexto (notas de baixa prioridade)","F":"estilo/formato da resposta ou raciocínio com fato presente","G":"abstenção/alucinação ('not mentioned', 'not visible')"}
rows=json.load(open('features.json'))
cnt=defaultdict(Counter); used=set(); missing=[]
for r in rows:
    a,c=r['h2']['score'],r['h3']['score']
    if abs(a-c)<1e-9: continue
    k=next((kk for kk in L if kk[0]==r['bench'] and kk[1]==r['variant'] and r['task'].startswith(kk[2]) and kk[3]==r['qa_index']),None)
    if k is None: missing.append((r['bench'],r['variant'],r['task'],r['qa_index'])); continue
    used.add(k)
    d='H3>H2' if c>a else 'H2>H3'
    cnt[(r['bench'],r['variant'],d)][L[k][0]]+=1
print('missing',missing); print('unused',[k for k in L if k not in used])
for k in sorted(cnt): print(k, dict(sorted(cnt[k].items())), 'total', sum(cnt[k].values()))
json.dump({"|".join(map(str,k)):v for k,v in L.items()},open('labels.json','w'),ensure_ascii=False,indent=1)
