# H2 v3 — desenho (2026-12-12)

Base: H2 v2 (commit 46b5066, `../2026-12-12_h2v2_sono/results.md`). A v2 resolveu a retenção (ids de imagem ~100 %, cobertura
da evidência ≈ H3, ações do EMemBench em 0,919 dos passos), mas o gargalo virou a recuperação: a nota de evidência chega ao
top-3 em 0,594 das perguntas do MemEye rag (v1 0,781) e 0,629 no Mem-Gallery rag (v1 0,857, H3 0,800). No MemEye full a v2
ganha de v1 e H3, então a memória guardada é boa; falta encontrá-la. As linhas-chave da v2 eram listas de palavras soltas
(15–31 % das palavras das notas), e a dica de resposta curta aumentava as falsas abstenções (12 contra 2 em 35 respondíveis).

## Mudanças (só com `--sleep-version h2v3`; `h2v1` e `h2v2` seguem reprodutíveis — teste `test_v2_unchanged_by_v3_fields`)

1. **Recuperação híbrida** (`SleepMemory._fused`). Para cada nota, um documento lexical = linhas-chave da nota + ids de
   proveniência (uids e ids de imagem de todos os episódios da nota). Tokenização: minúsculas, ids compostos inteiros
   (`d9:img_001`, `t=113`, `brand_s1:r1`) e também suas partes separadas por `:`/`=`. Pontuação lexical BM25
   (k1 = 1,2, b = 0,75, valores-padrão). Fusão: **reciprocal rank fusion** com pesos iguais e k = 60 (Cormack, Clarke &
   Büttcher, SIGIR 2009): `f = 1/(k+1+rank_sem) + 1/(k+1+rank_lex)`; notas sem nenhum casamento lexical recebem o pior rank
   lexical. **Reforço de id citado**: se a pergunta cita um id que pertence a uma nota (id composto na pergunta; no EMemBench,
   "step N" → `t=N`/`frame_tN`), soma-se `id_boost = 1,0` ao escore — maior que qualquer soma RRF (≤ 2/61), então essas notas
   vêm primeiro. O escore final é reescalado para [0, 1] e alimenta a mesma regra da v2: top-2 pelo escore + 1 vizinho
   temporal da mesma sessão (candidato com escore + 0,1·peso da aresta). Continua 3 notas por pergunta e contexto ≤ 16k.
   **Todos os pesos foram fixados a priori** (valores-padrão da literatura, sem olhar respostas de teste) e não foram ajustados.
2. **Linhas-chave compactas** (`SleepMemory._snippet_line`). Cada linha mantém `- [uid | ids de imagem] (data) AÇÕES`, seguida
   da(s) oração(ões) mais densas em detalhes raros **copiadas literalmente** da legenda/texto do episódio (escore = soma de idf
   com bônus para números e maiúsculas, dividido por √tokens; se a melhor oração não cabe, copia-se a janela contígua de
   palavras mais densa). Prefixos de fala viram o nome do falante ("Chloe:"), "user:/assistant:" são removidos, e o
   cabeçalho de passo do EMemBench é removido (a ação já está no início da linha). Fração reservada: `key_frac_v3 = 0,20`
   (v2: 0,35), com piso de 10 tokens por episódio (v2: 8) para ids + ação. O que sobra volta ao texto gerado.
3. **Sem dica de resposta curta** no Mem-Gallery: o prompt de consulta volta a ser o padrão (o mesmo de H3, H2 v1 e Fase 1),
   eliminando a confusão de prompt da v2.

Agrupamento dentro da sessão, prompts de consolidação, poda, grafo e orçamento são os da v2.

## Orçamento (ORCAMENTO.md v2 / PROTOCOLO 4b)

Igual à v2: mesmas chamadas de legenda que H3; chamadas de consolidação ≤ H3; teto de tokens gerados ≤ teto H3 (as
linhas-chave saem do `max_new`); memória guardada com cabeçalhos e linhas-chave ≤ ⌊0,6·T_full⌋; `assert budget_ok` em
`store()`. O índice BM25 é metadado de consulta derivado do texto já guardado e dos ids de proveniência (que já eram
guardados como metadado desde a v1); não entra no contexto. Mesmo orçamento de consulta. Cache de consolidação separado
(`data/cache/sleep_h2v3`).

## Execuções (`run.sh`, retomável)

EMemBench (seed 1, dificuldades −1 e 50, N = 161), MemEye (8 × 4, 4 rotações), Mem-Gallery (4 × 10): `sleep_rag` e
`sleep_full`. Sem ablações novas (o controle de prompt da v2 já mostrou que a dica não ajudava).

## Diagnóstico principal

Fração das perguntas com pista anotada cuja nota de evidência entra no top-3 (mesma definição do `results.md` da v2:
MemEye 32 perguntas, Mem-Gallery 35). Referências: v2 0,594 / 0,629; v1 0,781 / 0,857; H3 0,594 / 0,800.
