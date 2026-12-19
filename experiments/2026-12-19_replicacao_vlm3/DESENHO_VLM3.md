# Pré-registro — replicação da nova tese em um 3º VLM local em 4 bits (desempate Qwen3-VL-4B vs. Gemma 3 4B)

Escrito em 19/12/2026 (Fortaleza, UTC-3), **antes de qualquer execução de benchmark com o modelo**. A replicação foi escolhida por Nauber em 19/12/2026 para desempatar a divergência observada entre o VLM 1 (**Qwen3-VL-4B-Instruct 4-bit**, tese confirmada em seeds 1–4 e 5–8) e o VLM 2 (**Gemma 3 4B-it 4-bit**, tese não replicada no EMemBench `rag`; commit `674a603`). Apenas um teste de fumaça técnico (3 prompts sintéticos de 0, 1 e 3 imagens para verificar compatibilidade multi-imagem no `mlx-vlm` 0.8.4) foi executado antes deste pré-registro; **nenhuma pergunta de benchmark foi avaliada**. Script: `run_vlm3.py` (nesta pasta).

## 1. Objetivo
Verificar se o ganho de `FULL` sobre `H3 v2` em modo `rag`, confirmado com **Qwen3-VL-4B-Instruct** mas não replicado com **Gemma 3 4B**, se repete em um **terceiro VLM local de família distinta** (Mistral 3 / Pixtral), nos mesmos benchmarks, splits, orçamentos e regras estatísticas pré-registradas em `PREREGISTRO_VLM2.md`, fornecendo um critério objetivo de desempate entre Qwen3 e Gemma 3.

## 2. Modelo escolhido (3ª família distinta)
- **Repositório Hugging Face:** `mlx-community/Ministral-3-3B-Instruct-2512-4bit`
- **Revisão (commit SHA):** `a962dcb09eee4169c890e544c9eb938f1113fdee`
- **Família e arquitetura:** Mistral AI (`model_type: mistral3`, backbone textual `ministral3`, codificador visual `pixtral`) — família completamente distinta de Qwen (Alibaba) e Gemma (Google).
- **Quantização e tamanho:** 4 bits (`group_size: 64`, `mode: affine`), aberto (`gated=false`, `private=false`), **2,7 GB** em disco.
- **Armazenamento (offload em disco externo):** baixado diretamente em `/Volumes/My Passport/sono-memoria-agentes-offload/sono-memoria-agentes-vlm3/models/Ministral-3-3B-Instruct-2512-4bit`, ligado por symlink APFS em `/Users/naubergois/Projetos/sono-memoria-agentes-vlm3/models/Ministral-3-3B-Instruct-2512-4bit` para preservar o espaço livre do HD interno.
- **Compatibilidade verificada no teste de fumaça (`mlx-vlm 0.8.4`, `MLXVLM` sem editar código):**
  - 0 imagens (texto): `1,19 s`, pico `2,90 GB` RAM.
  - 1 imagem (legenda): `0,86 s`, pico `3,27 GB` RAM.
  - 3 imagens intercaladas com texto (QA episódica): `1,73 s`, pico `3,35 GB` RAM, distinguindo corretamente detalhes visuais de cada episódio.

## 3. Isolamento de caches e diretórios (sem editar código)
- Assim como na replicação VLM 2, a chave do cache de legendas (`src/sono/memory.py`, `src/sono/summary.py`) usa o caminho absoluto da imagem sem incluir o nome do modelo.
- Para garantir isolamento total em relação aos caches do Qwen3 e do Gemma 3 sem modificar código, a rodada usa `SONO_DATA_ROOT=/Users/naubergois/Projetos/sono-memoria-agentes-vlm3` (diretório APFS com symlinks individuais):
  - `data/raw` → `/Volumes/My Passport/sono-memoria-agentes-offload/sono-memoria-agentes/data/raw`
  - `data/cache` → `/Volumes/My Passport/sono-memoria-agentes-offload/sono-memoria-agentes-vlm3/data/cache` (vazio no início)
  - `models/Ministral-3-3B-Instruct-2512-4bit` → `/Volumes/My Passport/sono-memoria-agentes-offload/sono-memoria-agentes-vlm3/models/Ministral-3-3B-Instruct-2512-4bit`
  - `models/all-MiniLM-L6-v2` → `/Volumes/My Passport/sono-memoria-agentes-offload/sono-memoria-agentes/models/all-MiniLM-L6-v2`
  - `models/siglip2-base-patch16-384` → `/Volumes/My Passport/sono-memoria-agentes-offload/sono-memoria-agentes/models/siglip2-base-patch16-384`
- A `H3 v2` do Ministral 3 3B é gerada antes de `M1_h3`, `C1` e `FULL`. A análise deve confirmar `n_ref_cache_miss = 0` e legendas geradas exclusivamente pelo próprio modelo.

## 4. Dados, sistemas e escopo (idêntico a `PREREGISTRO_VLM2.md`)
- **Benchmarks e splits:**
  - **MemEye:** todas as tarefas, `--n-per-task 0 --seed 0`;
  - **Mem-Gallery:** as 4 tarefas `Academic_Animal_Pet_Research_Life Fashion_Personal_Care_Lifestyle_Shopping Home_Repair_Maintenance_Cleaning Landscape_Travel_Architecture_Nature`;
  - **EMemBench:** seeds **1–4**, dificuldades `-1` e `50`.
- **Sistemas (32 execuções / 32 `metrics.json`):**
  - `rag`: `H3 v2` (`summ_rag`), `M1_h3`, `C1` e `FULL` nos 3 benchmarks (24 execuções);
  - `EMemBench full`: `H3 v2` (`summ_full`) e `FULL` nas seeds 1–4 (8 execuções).
- **Hiperparâmetros idênticos:** `--store-ratio 0.6 --chunk-input-tokens 1500 --summ-top-k 3 --summ-token-budget 16000`, `--batch-size 1` no EMemBench, orçamento $S = \lfloor 0{,}6 \cdot T_{\text{full}} \rfloor$ e $B_q$ contados com o tokenizador do próprio Ministral 3 3B.
- **Saídas:** `experiments/2026-12-19_replicacao_vlm3/{memeye,memgallery,emembench_s1..s4}/`.
- **Ordem sequencial:** `H3` (`summ_rag` nos 3 benchmarks + `summ_full` no EMemBench s1–4) → `RAG` (`M1_h3`, `C1`, `FULL` nos 3 benchmarks) → `FULL` (`FULL` full no EMemBench s1–4).

## 5. Hipóteses pré-registradas
- **HR1 (tese, `rag`):** `FULL` > `H3 v2` do mesmo modelo em `rag`.
- **HR2 (segurança, `full`):** `FULL` não é pior que `H3 v2` do mesmo modelo no EMemBench `full`.
- **HR3 (busca híbrida):** `M1_h3` > `H3 v2` em `rag`.
- **HR4 (atribuição):** `FULL` difere de `C1` em `rag`.
- **HR5 (abstenção, EMemBench):** `FULL` > `C1` nas perguntas `"not answerable"` em `rag`, sem perder nas factuais (não inferioridade, margem `−0,05`).

## 6. Contrastes, famílias G1–G5 e estatística
Mesmo protocolo de `PREREGISTRO_VLM2.md`: bootstrap pareado por pergunta (10 000 repetições, semente `20261212`), teste de permutação por inversão de sinais, TOST com margem `±0,05`, IC em dois níveis (grupo = seed no EMemBench; tarefa nos demais) como análise de sensibilidade, e correção de Holm dentro de cada família. Métricas primárias: acurácia no EMemBench, EM sem viés no MemEye e F1 no Mem-Gallery.

| Família | Testes | Papel |
|---|---|---|
| **G1 — tese** | `FULL − H3 v2`, `rag`: EMemBench, MemEye, Mem-Gallery (Holm sobre 3) | primário de replicação |
| **G2 — segurança** | `FULL − H3 v2`, EMemBench `full` (1 teste) | secundário de segurança |
| **G3 — busca híbrida** | `M1_h3 − H3 v2`, `rag`: 3 benchmarks (Holm sobre 3) | secundário |
| **G4 — atribuição** | `FULL − C1`, `rag`: 3 benchmarks (Holm sobre 3) | secundário |
| **G5 — abstenção** | EMemBench, `"not answerable"`: `FULL − C1 rag`, `FULL − H3 v2 rag`, `FULL − H3 v2 full` (Holm sobre 3) | secundário |
| — (não inferioridade) | EMemBench, factuais: `FULL − C1 rag`, `FULL − H3 v2 rag`, `FULL − H3 v2 full`; não inferior se limite inferior do IC 90 % > `−0,05` | secundário, sem Holm |

## 7. Critério de replicação no VLM 3 e regra de desempate (Qwen3 vs. Gemma 3)

### 7.1 Veredito no VLM 3 (idêntico a `PREREGISTRO_VLM2.md`)
**Tese replicada no 3º VLM** se, simultaneamente:
1. G1: `FULL − H3 v2` em `rag` no **EMemBench** > 0 com `p_Holm < 0,05`;
2. G1: nenhum dos 3 benchmarks é significativamente pior (diferença negativa com `p_Holm < 0,05`);
3. G2: `FULL − H3 v2` no EMemBench `full` não é significativamente pior (`p < 0,05` negativo);
4. `budget_ok = True` e redução ≥ 40 % em todas as tarefas/dificuldades de `FULL` e `C1`; contexto ≤ `B_q` em todas as perguntas `rag` de `FULL`, `C1` e `M1_h3`; no EMemBench `full`, nenhuma pergunta de `FULL` com contexto maior que `H3 v2 full` do mesmo modelo.

**Não replicada no 3º VLM** se `FULL − H3 v2` em `rag` no EMemBench for equivalente (IC 95 % ⊂ `±0,05`) ou significativamente pior, ou se (2), (3) ou (4) falharem. **Inconclusiva** nos demais casos.

### 7.2 Regra de desempate entre Qwen3-VL-4B e Gemma 3 4B (fixada antes)
- **Desempate pró-tese (2 de 3 famílias confirmam):** se o VLM 3 for declarado **Replicado** pelos critérios acima, a tese passa a contar com replicação em 2 de 3 famílias de VLMs (Qwen3 e Mistral 3), indicando que a falha no Gemma 3 4B é dependente de modelo/família e não uma ausência geral do efeito.
- **Desempate contra a generalização cross-family (2 de 3 famílias não replicam):** se o VLM 3 for declarado **Não replicado**, o efeito observado no Qwen3-VL-4B não generaliza para duas famílias independentes (Gemma 3 e Mistral 3), restringindo o achado ao Qwen3-VL-4B (efeito específico de modelo).
- **Desempate inconclusivo:** se o VLM 3 resultar **Inconclusivo**, a divergência permanece aberta e deverá ser reportada como evidência mista/dependente de modelo.

## 8. Execução e estimativa de tempo
- Runner: `experiments/2026-12-19_replicacao_vlm3/run_vlm3.py` (sequencial, `nice -n 10`, máx. 2 threads, retomável por `metrics.json`, sentinela `VLM3_ALL_DONE`).
- Referência real da VLM 2 (Gemma 3 4B): **7,06 h** (423,3 min) nas 32 execuções.
- Como o Ministral 3 3B (2,7 GB) é ~22 % menor que o Gemma 3 4B (3,44 GB) e respondeu em 0,86–1,73 s no teste de fumaça, a estimativa de duração total é de **5,5 a 7,5 horas** (faixa de planejamento: 5–9 h).
