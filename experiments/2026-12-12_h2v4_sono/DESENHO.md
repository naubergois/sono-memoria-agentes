# H2 v4 — desenho (escrito e commitado antes das execuções, 2026-12-12)

Base: H2 v2 (commit 46b5066) e H2 v3 (commit 4a553fc). Lições:

- A v2 guardou bem (ids de imagem ~100 %, cobertura da evidência ≈ H3; MemEye full 0,430 > H3 0,367), mas a recuperação
  ficou fraca (nota de evidência no top-3: MemEye 0,594, Mem-Gallery 0,629).
- Na v3, o reforço por id citado resolveu o EMemBench ("step N": nota do passo no top-3 em 1,000 contra 0,180), mas a
  fusão BM25+RRF aplicada a toda pergunta piorou MemEye (0,500) e Mem-Gallery (0,600), e as linhas-chave compactas,
  com menos espaço, perderam linhas inteiras (MemEye 42,3 % dos episódios sem linha-chave; v2 16,9 %).
- O corte de linhas inteiras vem do teto do bloco: na v2/v3 o laço escolhe a linha mais curta que contém ":" — e os ids
  do MemEye (`BRAND_S1:R1 | CC1:IMG_001`) sempre contêm ":" — então prefixos ainda sem palavras são removidos enquanto
  linhas longas mantêm palavras raras.

## Mudanças (só com `--sleep-version h2v4`)

1. **Linhas-chave e consolidação da v2**: palavras raras por idf, `key_frac = 0,35`, piso de 8 tokens por episódio,
   `PROTO_PROMPT_V2`, agrupamento dentro da sessão, vizinho temporal da mesma sessão na consulta. **Sem dica de resposta
   curta** no Mem-Gallery (prompt de consulta padrão, igual a H3/H2 v1/Fase 1).
2. **Encurtar antes de cortar** (`SleepMemory._cap_block_v4`): se o bloco passa do teto, remove-se a última palavra rara da
   linha mais longa (em tokens; empate → a mais antiga), repetidamente, até todas as linhas serem só o prefixo
   `- [uid | ids] (data) AÇÕES`. Só então, se ainda passar, removem-se linhas inteiras, da última para a primeira.
3. **Reforço de id citado da v3**: `id_boost = 1,0`; ids compostos citados na pergunta; no EMemBench, "step N" → `t=N` /
   `frame_tN`.
4. **BM25 + RRF condicional** (`SleepMemory._bm25_trigger`). Índice lexical igual ao da v3 (linhas-chave + ids de
   proveniência; BM25 k1 = 1,2, b = 0,75; RRF com pesos iguais e k = 60; reforço de id). A fusão só é ligada se a pergunta
   (a) cita um id que pertence a alguma nota, **ou** (b) contém um termo (≥ 3 caracteres, não numérico, fora da lista de
   parada) cujo idf BM25 no índice da tarefa é **≥ 2,0** — o que exige que o termo apareça em pelo menos uma nota
   (termos ausentes não têm idf). Caso contrário, a ordem é a densa da v2 (MiniLM), com a mesma regra top-2 + vizinho.
   Com o idf de Robertson–Spärck Jones usado (`ln(1 + (N − df + 0,5)/(df + 0,5))`), o limiar 2,0 significa, na prática,
   termo presente em no máximo ~10 % das notas da tarefa (ex.: N = 16 notas → df = 1; N = 30 → df ≤ 3; N = 22 → df ≤ 2).
   **O limiar foi fixado antes das execuções, sem olhar respostas de teste, e não será ajustado.**
   Cada predição registra em `context.bm25` se a fusão foi ligada, os ids citados que casaram e os termos raros.

Todos os demais parâmetros são os da v2. Cache de consolidação separado: `data/cache/sleep_h2v4`.

## Reprodutibilidade

`h2v1`, `h2v2` e `h2v3` continuam idênticos byte a byte: `check_reprodutibilidade.py` gera notas, seleções e relatórios
offline das três versões com o código do commit 4a553fc e com o código novo, e os dois JSON são idênticos
(`cmp` sem diferenças). O teste `test_v3_v4_fields_do_not_change_v2_v3` verifica que os campos novos não alteram v2/v3.

## Orçamento (ORCAMENTO.md v2 / PROTOCOLO 4b)

Mesmas chamadas de legenda que H3; chamadas de consolidação ≤ H3; teto de tokens gerados ≤ teto H3 (linhas-chave saem do
`max_new`); memória guardada ≤ ⌊0,6·T_full⌋; `assert budget_ok` em `store()`; mesmo orçamento de consulta (top-3 / 16k).
Critério adicional: redução de memória ≥ 40 % por benchmark.

## Execuções e diagnósticos

`run.sh` (retomável): EMemBench, MemEye e Mem-Gallery, `sleep_rag` e `sleep_full`. `make_results.py` compara v4 com
v3, v2, v1, H3 v2 e Fase 1: placar, nota de evidência no top-3, "step N" do EMemBench, orçamento e redução, fração de
episódios sem linha-chave (v3 MemEye 42,3 %, v2 16,9 %) e quais perguntas ligaram o BM25 (e o acerto com e sem BM25).
