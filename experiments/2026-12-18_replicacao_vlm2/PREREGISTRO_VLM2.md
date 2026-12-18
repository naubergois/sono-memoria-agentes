# Pré-registro — replicação da nova tese com um segundo VLM local leve em 4 bits

Escrito em 18/12/2026 (Fortaleza, UTC-3), **antes de baixar o modelo e antes de qualquer inferência com ele**. A replicação foi aprovada pelo Nauber em 18/12/2026 às 07:58, para acontecer depois da análise das seeds 5–8. Essa análise está no commit aa7d717: a tese foi confirmada nas seeds 5–8, a busca híbrida não foi confirmada e a abstenção ficou inconclusiva. **Nada foi baixado e nada foi lançado.** Script: `run_vlm2.sh` (nesta pasta).

## 1. Objetivo
Verificar se o ganho de FULL sobre a H3 v2 em rag, visto com o Qwen3-VL-4B-Instruct 4 bits (adaptativo nas seeds 1–4 e confirmado nas seeds 5–8 do EMemBench), se repete com um VLM de outra família, nos mesmos benchmarks e splits da amostra maior. A replicação também testa a busca híbrida e a abstenção como secundários.

## 2. Modelo proposto
- **mlx-community/gemma-3-4b-it-4bit** (Gemma 3 4B instruct, 4 bits, group size 64), revisão `93724907d4ed1745d2fe50baadf3b0b01a65abf2`.
- Consultado pela API pública do Hugging Face em 18/12/2026: `gated=false`, `private=false`, sem login. Download total de **3,44 GB** (≈ 3,2 GiB), dos quais `model.safetensors` tem 3,40 GB.
- Compatibilidade: o mlx-vlm instalado é o 0.8.4, que tem o módulo `gemma3`. O `chat_template` do repositório aceita uma mensagem `system` inicial e a coloca no começo do primeiro turno do usuário. Os drivers mandam `system` + `user`, então o formato é aceito.
- Disco: às 19h de 18/12 havia **8,4 GiB livres** (eram ~11 GiB mais cedo). O modelo cabe, com uns 5 GiB de sobra. Os caches novos (legendas, notas) ocupam dezenas de MB, pelo tamanho dos caches atuais do Qwen.
- Destino local previsto: `/Users/naubergois/Projetos/sono-memoria-agentes-vlm2/models/gemma-3-4b-it-4bit`.
- Alternativas vistas, também abertas: `mlx-community/gemma-3-4b-it-qat-4bit` (3,03 GB) e `mlx-community/Qwen2.5-VL-3B-Instruct-4bit` (3,09 GB). A segunda é da mesma família do modelo atual e por isso é menos informativa.

## 3. Troca de modelo e caches (sem editar código)
- `eval/run_dialog_bench.py` e `eval/run_emembench.py` têm `--model`, com padrão `DROOT/models/Qwen3-VL-4B-Instruct-4bit`. **A troca não exige editar código**, e o comportamento do Qwen não muda, porque o padrão continua o mesmo.
- **Cuidado com o cache de legendas:** a chave em `src/sono/memory.py` e `src/sono/summary.py` é `sha1(caminho absoluto da imagem | image_max_side | prompt)` e **não inclui o modelo**. Com `SONO_DATA_ROOT` = projeto principal, o Gemma leria as legendas geradas pelo Qwen. As chaves das notas (`summaries_v2`, `nt_notes`) incluem `model_path`, então seriam geradas de novo, mas a partir das legendas do Qwen.
- **Solução sem editar código:** usar um `SONO_DATA_ROOT` próprio, `/Users/naubergois/Projetos/sono-memoria-agentes-vlm2`, com:
  - `data/raw` → link para `sono-memoria-agentes/data/raw`;
  - `models/all-MiniLM-L6-v2` e `models/siglip2-base-patch16-384` → links para os modelos do projeto principal;
  - `data/cache/` próprio e vazio.
  
  `os.path.abspath` não resolve links, então os caminhos absolutos das imagens passam a ser outros, as chaves de legenda mudam e o Gemma gera as próprias legendas, notas da H3 e notas NT. O cache do Qwen no projeto principal não é lido nem escrito.
- Se um dia for preferível incluir o modelo na chave de legenda, isso seria uma edição de código. Ela só preservaria o Qwen se mantivesse a chave antiga quando o modelo for o Qwen3-VL-4B. **Não é necessário e não foi feito.**
- A H3 v2 do novo modelo **precisa ser gerada**, porque o cache da H3 é do Qwen. Ela é gerada antes dos sistemas NT, que usam a H3 como referência (B_q, N_h3, G_h3 e as notas de M1_h3). A análise deve conferir `n_ref_cache_miss = 0` e `n_caption_cached` coerente com legendas do próprio modelo.

## 4. Dados e sistemas
- Benchmarks e splits da amostra maior:
  - MemEye: todas as tarefas, `--n-per-task 0 --seed 0`;
  - Mem-Gallery: as 4 tarefas `Academic_Animal_Pet_Research_Life Fashion_Personal_Care_Lifestyle_Shopping Home_Repair_Maintenance_Cleaning Landscape_Travel_Architecture_Nature`;
  - EMemBench: seeds **1–4**, dificuldades −1 e 50.
- Sistemas:
  - rag: H3 v2 (`summ_rag`), M1_h3, C1 e FULL;
  - EMemBench full: H3 v2 (`summ_full`) e FULL, incluídos porque cabem no disco e no tempo.
- Parâmetros iguais aos da nova tese: `--store-ratio 0.6 --chunk-input-tokens 1500 --summ-top-k 3 --summ-token-budget 16000`, `--batch-size 1` no EMemBench, e mecanismos e notas iguais. O orçamento S = ⌊0,6·T_full⌋ e B_q são contados com o tokenizador do novo modelo, como o código já faz.
- São 32 execuções: 10 da H3 v2, 18 em rag (M1_h3, C1, FULL) e 4 de FULL em full no EMemBench.
- Saídas em `experiments/2026-12-18_replicacao_vlm2/{memeye,memgallery,emembench_s1..s4}/`.
- Ordem: H3 v2 rag (MemEye, Mem-Gallery, EMemBench s1–4) → H3 v2 full (EMemBench s1–4) → rag: M1_h3, C1, FULL → full: FULL (EMemBench s1–4).
- Os resultados do Qwen **não** entram nos testes; servem só de comparação descritiva.

## 5. Hipóteses (fixadas antes)
- **HR1 (tese, rag):** FULL tem métrica maior que a H3 v2 do mesmo modelo em rag.
- **HR2 (segurança, full):** FULL não é pior que a H3 v2 do mesmo modelo no EMemBench full.
- **HR3 (busca híbrida):** M1_h3 tem métrica maior que a H3 v2 em rag.
- **HR4 (atribuição):** FULL difere de C1 em rag.
- **HR5 (abstenção, EMemBench):** FULL tem acurácia maior que C1 nas perguntas "not answerable" em rag, sem perder nas factuais (não inferioridade, margem −0,05).

## 6. Contrastes, famílias e estatística
Mesma estatística do §7 e das seeds 5–8: bootstrap pareado por pergunta (10 000 repetições, semente 20261212), permutação por inversão de sinais, TOST ±0,05, IC em dois níveis (grupo = seed no EMemBench, tarefa nos outros) como sensibilidade, e Holm dentro de cada família. Métricas: acurácia no EMemBench, EM sem viés no MemEye e F1 no Mem-Gallery. Classes: melhor/pior se p (Holm, quando houver família) < 0,05; equivalente se IC 95 % ⊂ ±0,05; senão inconclusivo.

| Família | Testes | Papel |
|---|---|---|
| G1 — tese | FULL − H3 v2, rag: EMemBench, MemEye, Mem-Gallery (Holm sobre 3) | primário de replicação |
| G2 — segurança | FULL − H3 v2, EMemBench full (1 teste) | secundário de segurança |
| G3 — busca híbrida | M1_h3 − H3 v2, rag: 3 benchmarks (Holm sobre 3) | secundário |
| G4 — atribuição | FULL − C1, rag: 3 benchmarks (Holm sobre 3) | secundário |
| G5 — abstenção | EMemBench, "not answerable": FULL − C1 rag, FULL − H3 v2 rag, FULL − H3 v2 full (Holm sobre 3) | secundário |
| — | EMemBench, factuais: FULL − C1 rag, FULL − H3 v2 rag, FULL − H3 v2 full; não inferior se limite inferior do IC 90 % > −0,05 | secundário, sem Holm |

C1 full não é rodado, então G5 não tem FULL − C1 full. Descritivos: C1 − H3 v2, M1_h3 − C1 e M1_h3 − FULL em rag; resultados do Qwen (seeds 1–4 e 5–8) ao lado.

## 7. Critério de replicação (fixado antes)
**Tese replicada no segundo VLM** se, ao mesmo tempo:
1. G1: FULL − H3 v2 em rag no **EMemBench** > 0 com Holm < 0,05. É o benchmark em que a tese foi confirmada com seeds novas;
2. G1: nenhum dos 3 benchmarks é significativamente pior (diferença negativa com Holm < 0,05);
3. G2: FULL − H3 v2 no EMemBench full não é significativamente pior;
4. `budget_ok` verdadeiro e redução ≥ 40 % em todas as tarefas/dificuldades de FULL e C1; contexto ≤ B_q em todas as perguntas rag de FULL, C1 e M1_h3; no EMemBench full, nenhuma pergunta de FULL com contexto maior que o da H3 v2 full do mesmo modelo (conferência pergunta a pergunta).

**Não replicada** se FULL − H3 v2 em rag no EMemBench for equivalente (IC 95 % ⊂ ±0,05) ou significativamente pior, ou se (2), (3) ou (4) falharem. **Inconclusiva** nos demais casos, por exemplo diferença positiva no EMemBench sem Holm < 0,05 e sem equivalência.

**Replicação forte** (descritiva, adicional): além de replicada, FULL melhor (Holm < 0,05) em pelo menos 2 dos 3 benchmarks de G1, como no critério (i) do §7 com o Qwen.

**Busca híbrida replicada** se G3: M1_h3 − H3 v2 em rag no EMemBench > 0 com Holm < 0,05. Se for equivalente ou significativamente pior, é não replicada; nos demais casos, inconclusiva.

**Abstenção replicada** se G5: FULL − C1 nas "not answerable" em rag > 0 com Holm < 0,05, e FULL não inferior a C1 nas factuais em rag. Se o contraste de NA for equivalente ou significativamente pior, ou se a não inferioridade falhar, é não replicada; nos demais casos, inconclusiva.

Se a execução full do EMemBench não for feita, o item (3) fica sem avaliação e a tese não pode ser declarada replicada; o resultado fica no máximo inconclusivo.

## 8. Execução, tempo e registro
- `run_vlm2.sh`: sequencial, `nice -n 10`, ≤ 2 threads, retomável (pula execução com `metrics.json`), aborta se outra inferência estiver ativa, se o modelo não existir e se uma execução falhar. `DRYRUN=1` só lista os comandos. Etapas: `ALL|H3|RAG|FULL`.
- Estimativa pelos tempos do Qwen (nice, ≤ 2 threads):
  - H3 v2 rag ≈ 109 min, mais ≈ 22 min de legendas de MemEye e Mem-Gallery, que no Qwen já estavam em cache;
  - M1_h3 ≈ 74 min, C1 ≈ 99 min, FULL rag ≈ 61 min;
  - H3 v2 full no EMemBench ≈ 62 min, FULL full ≈ 60 min.
  
  Total ≈ **8,1 h** se o Gemma tiver a mesma velocidade do Qwen, ou **6,1 h** sem o EMemBench full. Como a velocidade do Gemma é desconhecida, a faixa de planejamento é de **8 a 12 h** (até 1,5×), ou de 6 a 9 h só em rag.
- O download do modelo (3,44 GB) e o lançamento dependem de ordem do dono.
- Limites: continua sendo avaliação nos mesmos dados (seeds 1–4, MemEye, Mem-Gallery), então a replicação é entre modelos, não em dados novos. A confirmação em dados novos é a das seeds 5–8 com o Qwen.
