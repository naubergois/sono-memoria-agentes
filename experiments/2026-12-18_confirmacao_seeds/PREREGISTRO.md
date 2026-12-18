# Pré-registro — rodada confirmatória da nova tese com seeds novas 5–8 do EMemBench

Escrito em 18/12/2026 (Fortaleza, UTC-3), **antes de qualquer inferência nas seeds 5–8** e antes de qualquer sistema ser avaliado nelas. Rodada aprovada pelo Nauber em 17/12/2026 às 23:28. Nada foi lançado. Script: `run_confirm.sh` (nesta pasta). Base: `DESENHO-NOVA-TESE.md` (commit bf1d19a), §7 e §10; resultados adaptativos em `../2026-12-15_nova_tese/RELATORIO_T1.md` e `RELATORIO_ETAPAS_SEGUINTES.md` (commits 97ac550, bbcb1e1, 93b7a51).

## 1. Por que esta rodada
O §10 diz: "Para uma confirmação real do eixo de abstenção, o EMemBench permite **seeds novas (5–8)** com política aleatória semeada, nunca avaliadas; é uma etapa opcional (H3 v2, C1 e FULL, rag e full), a definir se o primário for promissor." A tese e as hipóteses por mecanismo foram formuladas depois de ver resultados nas seeds 1–4 (e em MemEye e Mem-Gallery), então os resultados das seeds 1–4 são adaptativos. As seeds 5–8 são dados novos para o mesmo sistema, sem ajuste.

**Acréscimo declarado:** além de H3 v2, C1 e FULL, a rodada inclui **`M1_h3` em rag**. O §10 não lista `M1_h3`; ele foi incluído porque, ao aprovar a rodada, foi dito ao Nauber que ela testaria H3 v2, M1_h3, C1 e FULL em rag, e H3 v2, C1 e FULL em full. O `M1_h3` serve só para **confirmar a busca híbrida** (M1 sobre as notas originais da H3 v2), que foi o sinal mais consistente da atribuição nas seeds 1–4 sem passar Holm. Ele não entra no critério de confirmação da tese (seção 6).

## 2. Dados
- EMemBench (Crafter), seeds **5, 6, 7 e 8**, dificuldades **−1 e 50**, política aleatória semeada `--policy-seed 0`, 200 passos, mesmo gerador de QA das seeds 1–4 (paráfrase = identidade). Chave da pergunta: (seed, id, dificuldade).
- O driver `eval/run_emembench.py` aceita `--seed` inteiro sem restrição e `--difficulties -1 50` (padrões). Verificado em 18/12/2026 gerando as seeds 5–8 **numa pasta temporária** (`SONO_DATA_ROOT=/tmp/emseed_check`), só com `play` e `gen`, sem VLM; o projeto principal continua só com as seeds 1–4. `play` e `gen` são determinísticos (seed do mapa e da política), então a rodada deve gerar as mesmas perguntas.

| Seed | Passos registrados | DIF_-1 (perguntas / "not answerable") | DIF_50 (perguntas / "not answerable") | Total | "not answerable" |
|---|---|---|---|---|---|
| 5 | 161 | 77 / 15 | 80 / 18 | 157 | 33 |
| 6 | 34 | 76 / 15 | 81 / 15 | 157 | 30 |
| 7 | 200 | 81 / 20 | 83 / 20 | 164 | 40 |
| 8 | 200 | 82 / 16 | 83 / 22 | 165 | 38 |
| **5–8** | | 316 / 66 | 327 / 75 | **643** | **141** |

Referência, seeds 1–4: 650 perguntas, 146 "not answerable". A seed 6 terminou cedo (34 passos, o episódio acabou), como já aconteceu com seeds anteriores (seed 4: 152 passos); ela é mantida, porque a regra é usar as seeds 5–8 como geradas, sem seleção. As contagens de "not answerable" vêm do gabarito e só servem para dimensionar a análise; nenhum sistema foi rodado.

## 3. Sistemas
| Sistema | Baseline | Notas | Mecanismos | rag | full |
|---|---|---|---|---|---|
| H3 v2 | `summ_rag` / `summ_full` | originais da H3 | nenhum | sim | sim |
| M1_h3 | `nt_rag` `--nt-mechs m1 --nt-notes h3` | originais da H3 | M1 | sim | não |
| C1 | `nt_*` `--nt-mechs= --nt-notes idx` | N_idx | nenhum | sim | sim |
| FULL | `nt_*` `--nt-mechs m1,m2,m3,m4 --nt-notes idx` | N_idx | M1+M2+M3+M4 | sim | sim |

- A H3 v2 **não existe** para as seeds 5–8 e será gerada pelo mesmo código e com os mesmos parâmetros da amostra maior: `answer --seed S --difficulties -1 50 --baseline summ_{rag,full} --batch-size 1 --store-ratio 0.6 --chunk-input-tokens 1500 --summ-top-k 3 --summ-token-budget 16000`, mesmo VLM (Qwen3-VL-4B-Instruct 4 bits), `SONO_DATA_ROOT` = projeto principal. O código da H3 na worktree só difere do da amostra maior pelo `DROOT` dos caminhos de cache e pelos ramos `nt_*`; a lógica de `summ_*` não mudou. A H3 é gerada antes dos sistemas da tese nova.
- Hiperparâmetros, prompts, orçamento (S = ⌊0,6·T_full⌋, contexto ≤ B_q) e mecanismos **iguais** aos da nova tese nas seeds 1–4. Nenhum ajuste depois de ver resultados.
- Saídas em `experiments/2026-12-18_confirmacao_seeds/emembench_s{5,6,7,8}/`.
- Ordem: GEN (play + gen, sem VLM) → H3 v2 rag e full → rag: M1_h3, C1, FULL → full: C1, FULL.

## 4. Hipóteses (fixadas antes de qualquer resultado)
- **HC1 (tese, rag):** FULL tem acurácia maior que a H3 v2 em rag nas seeds 5–8.
- **HC2 (segurança, full):** FULL não é pior que a H3 v2 em full nas seeds 5–8.
- **HC3 (busca híbrida, acréscimo):** M1_h3 tem acurácia maior que a H3 v2 em rag nas seeds 5–8.
- **HC4 (atribuição ao conjunto de mecanismos):** FULL difere de C1 (mesma família de notas N_idx) em rag.
- **HC5 (abstenção):** FULL tem acurácia maior que C1 nas perguntas "not answerable" (rag), sem perder nas factuais (não inferioridade, margem −0,05).

## 5. Contrastes, famílias e estatística
Mesma estatística do §7: bootstrap pareado por pergunta (10 000 repetições, semente 20261212), permutação por inversão de sinais, TOST ±0,05, IC em dois níveis (grupo = seed) como sensibilidade, Holm dentro de cada família. Classes: melhor/pior se p (Holm, quando houver família) < 0,05; equivalente se IC 95 % ⊂ ±0,05; senão inconclusivo. As quatro seeds são agrupadas (pooled) por pergunta, como nas seeds 1–4.

| Família | Testes | Papel |
|---|---|---|
| F1 — tese | FULL − H3 v2, rag (1 teste) | primário confirmatório |
| F2 — segurança | FULL − H3 v2, full (1 teste) | secundário de segurança |
| F3 — busca híbrida | M1_h3 − H3 v2, rag (1 teste) | confirmatório do acréscimo M1_h3 |
| F4 — atribuição | FULL − C1, rag; FULL − C1, full (Holm sobre 2) | secundário |
| F5 — abstenção | "not answerable": FULL − C1 rag, FULL − C1 full, FULL − H3 v2 rag, FULL − H3 v2 full (Holm sobre 4) | secundário |
| — | factuais: FULL − C1 e FULL − H3 v2, rag e full; não inferior se limite inferior do IC 90 % > −0,05 | secundário, sem Holm (não inferioridade) |

Descritivo, fora das famílias: M1_h3 − C1 e M1_h3 − FULL em rag; C1 − H3 v2 em rag e full (imposto de reserva); níveis por seed; resultado agregado das seeds 1–4 ao lado, sem juntar no teste.

## 6. Critério de confirmação (fixado antes de qualquer resultado)
**Tese confirmada nas seeds 5–8** se, ao mesmo tempo:
1. F1: FULL − H3 v2 em rag > 0 com p < 0,05;
2. F1: FULL não é pior que a H3 v2 em rag (não ocorre diferença negativa com p < 0,05) — redundante com (1) se (1) vale, mantido por simetria com o §7 (ii);
3. F2: FULL − H3 v2 em full não é significativamente pior (não ocorre diferença negativa com p < 0,05);
4. `budget_ok` verdadeiro e redução de memória ≥ 40 % em todas as tarefas/dificuldades de FULL e C1; contexto ≤ B_q em todas as perguntas rag de FULL, C1 e M1_h3; no full, nenhuma pergunta com contexto maior que o da H3 v2 full (conferência pergunta a pergunta, como na T1).

**Tese não confirmada** se FULL − H3 v2 em rag for equivalente (IC 95 % ⊂ ±0,05) ou significativamente pior, ou se (3) ou (4) falharem. **Inconclusiva** nos demais casos (por exemplo, diferença positiva sem p < 0,05 e IC fora de ±0,05).

**Busca híbrida confirmada** (separado da tese) se F3: M1_h3 − H3 v2 em rag > 0 com p < 0,05.

**Abstenção confirmada** (secundário) se, em F5, FULL − C1 nas "not answerable" em rag for > 0 com Holm < 0,05, e FULL for não inferior a C1 nas factuais em rag (margem −0,05).

## 7. Separação do resultado adaptativo (seeds 1–4)
- O critério da seção 6 usa **somente** as seeds 5–8. As seeds 1–4 não entram nos testes confirmatórios, nem agrupadas com as 5–8.
- Resultado adaptativo já visto (seeds 1–4, EMemBench): FULL − H3 v2 rag +0,0394 [+0,0126; +0,0678], Holm 0,0189 (melhor); FULL − H3 v2 full +0,0016 [−0,0200; +0,0232], p 0,8900 (equivalente); M1_h3 − H3 v2 rag +0,0325 [+0,0041; +0,0610], Holm 0,0831 (inconclusivo); FULL − C1 rag +0,0373, p 0,0085. Servem só de comparação descritiva.
- Uma análise agrupada 1–8, se feita, é descritiva e não substitui a confirmação.
- Se a tese não for confirmada, o veredito da T1 nas seeds 1–4 continua registrado como resultado adaptativo, e o texto deve dizer que a confirmação em dados novos falhou ou ficou inconclusiva.

## 8. Execução e registro
- `run_confirm.sh`: sequencial, `nice -n 10`, ≤ 2 threads, retomável (pula execução com `metrics.json`), aborta se outra inferência estiver ativa e se uma execução falhar. `DRYRUN=1` só lista os comandos.
- Estimativa (pelos tempos das seeds 1–4, nice e ≤ 2 threads): H3 v2 rag ≈ 11–12 min e full ≈ 15–18 min por seed; M1_h3 rag ≈ 10 min, C1 rag ≈ 11 min, FULL rag ≈ 9 min, C1 full ≈ 14–15 min, FULL full ≈ 14–16 min por seed. Total ≈ **6 h** (GEN leva segundos). Nas seeds 5–8 as legendas e as notas ainda não estão em cache; a H3 v2 gera esse cache, e por isso vem antes.
- A análise será feita só depois de todas as execuções terminarem, com um script que reaplica as funções estatísticas da amostra maior, sem mudar nada deste pré-registro.
- Limites: um só VLM; seeds novas só existem para o EMemBench; as perguntas "not answerable" são ~22 % do total.
