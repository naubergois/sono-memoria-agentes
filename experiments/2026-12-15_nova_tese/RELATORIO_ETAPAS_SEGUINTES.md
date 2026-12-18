# Relatório das etapas seguintes — nova tese (análise pré-registrada, DESENHO-NOVA-TESE.md §6–§7)

Análise feita em 17/12/2026 à noite (UTC-3) e **atualizada em 18/12/2026 (UTC-3) com a FULLB completa**, **só lendo predições e métricas já gravadas** (sem inferência, sem modelo, sem retomar a sequência). Script: `analise_nt_seguintes.py` → `analise_nt_seguintes.json`. Estatística: a mesma da T1 e da amostra maior (bootstrap pareado com 10 000 repetições, semente 20261212; permutação por inversão de sinais; TOST ±0,05; IC 95 % em dois níveis por episódio/seed/tarefa como sensibilidade; Holm dentro de cada família; classes melhor/pior se p Holm < 0,05, equivalente se IC 95 % ⊂ ±0,05, senão inconclusivo). Critérios do desenho (commit bf1d19a); nada foi mudado depois de ver os números.

## 0. Estado das execuções
| Etapa | Início | Fim | rc |
|---|---|---|---|
| M1H3 | 2026-12-15 22:11:46 | 2026-12-15 23:25:40 | 0 |
| T2 | 2026-12-15 23:25:40 | 2026-12-16 06:16:37 | 0 |
| T3 | 2026-12-16 06:16:37 | 2026-12-16 09:42:04 | 0 |
| T4 | 2026-12-16 09:42:04 | 2026-12-16 22:46:05 | 0 |
| FULLB | 2026-12-16 22:46:05 (retomada 2026-12-17 21:37:29) | 2026-12-18 02:35:21 | 0 |

Horários do `logs/chain.log` e do `logs/fullb.log`, em UTC-3. A FULLB começou em 16/12 às 22:46:05; `memgallery/nt_full_FULL` terminou com rc = 0 às 23:26:13 e `memeye/nt_full_FULL` começou às 23:26:13 e foi interrompida quando o Mac mini foi desligado. A FULLB foi **retomada em 17/12 às 21:37** (`fullb.log`: `skip memgallery/nt_full_FULL`, `start memeye/nt_full_FULL 2026-12-17 21:37:29`) e **terminou em 18/12 às 02:35** (`FULLB_DONE 2026-12-18 02:35:21`), com rc = 0 nas três execuções retomadas.

Execuções previstas pelo `run_nt.sh`:

| Etapa | Previstas | Completas | Parciais | Ausentes |
|---|---|---|---|---|
| M1H3 | 3 | 3 | — | — |
| T2 | 11 | 11 | — | — |
| T3 | 8 | 8 | — | — |
| T4 | 28 | 28 | — | — |
| FULLB | 4 | 4 | — | — |

Inventário de todas as pastas NT: 152 execuções completas (com `metrics.json`) e nenhuma parcial. rc ≠ 0 no `chain.log`: 0. `budget_ok` falso: 0. Redução de memória < 40 %: 0. Execuções com alguma pergunta com contexto > B_q (rag): 0. Falhas de cache da referência H3 (B_q): 0. Custo: US$ 0.

As pastas da T1 (C0, C1, FULL) não aparecem no `chain.log` porque foram rodadas antes, registradas no `driver.log`; isso não é falha. A redução de `M3_unlim` é calculada sem o arquivo, que fica fora de S por desenho (teto do índice).

## 1. Veredito da T1 (mantido)
**A tese (HT) continua APOIADA pelo critério do §7**, como registrado em `RELATORIO_T1.md` (commit 97ac550): (i) FULL melhor que a H3 v2 em EMemBench e Mem-Gallery (Holm < 0,05); (ii) nenhum primário pior; (iii) EMemBench full não pior; (iv) orçamento e contexto ≤ B_q. Esta análise **não reabre** o critério.

| Benchmark (rag) | FULL − H3 v2 | IC 95 % | p Holm (3) | IC dois níveis | Classe |
|---|---|---|---|---|---|
| EMemBench | +0,0394 | [+0,0126; +0,0678] | 0,0189 | [−0,0019; +0,0799] | melhor |
| MemEye | +0,0047 | [−0,0317; +0,0425] | 0,8338 | [−0,0469; +0,0609] | equivalente |
| Mem-Gallery | +0,0545 | [+0,0115; +0,0979] | 0,0276 | [−0,0057; +0,1223] | melhor |

O que a atribuição por mecanismo (abaixo) acrescenta: **nenhum mecanismo satisfaz a leitura de "contribui" do §6 em algum benchmark**. O ganho do sistema completo não se deixa atribuir a um único mecanismo com significância após Holm. O sinal mais consistente é o do M1 (busca híbrida), positivo no isolado e no leave-one-out de MemEye e Mem-Gallery, mas sem passar Holm no leave-one-out. Isso qualifica a interpretação, não o veredito do sistema.

## 2. T2 — mecanismos isolados (rag)
Famílias de Holm: uma por contraste (M1_h3 − H3 v2: 3 testes; M1_leve − C0: 3; M3 − C1: 3; M2 − C0 e M4 − C0: 1 cada, só EMemBench, como declarado no §6).

| Contraste | Benchmark | n | A | B | Diferença | IC 95 % | IC dois níveis | p (perm.) | p Holm | Classe |
|---|---|---|---|---|---|---|---|---|---|---|
| M1_h3 − H3 v2 | EMemBench | 650 | 0,2455 | 0,2130 | +0,0325 | [+0,0041; +0,0610] | [−0,0138; +0,0781] | 0,0277 | 0,0831 | inconclusivo |
| M1_h3 − H3 v2 | MemEye | 371 | 0,4360 | 0,4070 | +0,0290 | [−0,0007; +0,0586] | [−0,0094; +0,0717] | 0,0601 | 0,0831 | inconclusivo |
| M1_h3 − H3 v2 | Mem-Gallery | 298 | 0,5650 | 0,5178 | +0,0472 | [+0,0052; +0,0909] | [+0,0037; +0,0956] | 0,0320 | 0,0831 | inconclusivo |
| M1_leve − C0 | EMemBench | 650 | 0,2533 | 0,2172 | +0,0361 | [+0,0076; +0,0643] | [−0,0085; +0,0805] | 0,0140 | 0,0420 | melhor |
| M1_leve − C0 | MemEye | 371 | 0,4340 | 0,4137 | +0,0202 | [−0,0108; +0,0519] | [−0,0297; +0,0753] | 0,2273 | 0,3422 | inconclusivo |
| M1_leve − C0 | Mem-Gallery | 298 | 0,5498 | 0,5190 | +0,0308 | [−0,0134; +0,0743] | [−0,0304; +0,0814] | 0,1711 | 0,3422 | inconclusivo |
| M3 − C1 | EMemBench | 650 | 0,2372 | 0,2152 | +0,0220 | [−0,0025; +0,0469] | [−0,0070; +0,0481] | 0,0790 | 0,2370 | equivalente |
| M3 − C1 | MemEye | 371 | 0,3760 | 0,3956 | −0,0195 | [−0,0485; +0,0088] | [−0,0643; +0,0185] | 0,2027 | 0,4054 | equivalente |
| M3 − C1 | Mem-Gallery | 298 | 0,5291 | 0,5469 | −0,0178 | [−0,0471; +0,0097] | [−0,0773; +0,0280] | 0,2326 | 0,4054 | equivalente |
| M2 − C0 | EMemBench | 650 | 0,2227 | 0,2172 | +0,0055 | [−0,0053; +0,0162] | [−0,0068; +0,0186] | 0,4257 | 0,4257 | equivalente |
| M4 − C0 | EMemBench | 650 | 0,2175 | 0,2172 | +0,0003 | [−0,0233; +0,0231] | [−0,0287; +0,0293] | 0,9785 | 0,9785 | equivalente |

Descritivo (p sem Holm, fora das famílias):

| Contraste | Benchmark | Modo | Diferença | IC 95 % | p | Classe (p sem Holm) |
|---|---|---|---|---|---|---|
| M2 − C0 | EMemBench | full | −0,0070 | [−0,0200; +0,0053] | 0,3557 | equivalente |
| M4 − C0 | EMemBench | full | −0,0244 | [−0,0458; −0,0030] | 0,0285 | pior |
| M1_leve − H3 v2 | EMemBench | rag | +0,0403 | [+0,0110; +0,0699] | 0,0092 | melhor |
| M1_leve − H3 v2 | MemEye | rag | +0,0270 | [−0,0061; +0,0613] | 0,1288 | inconclusivo |
| M1_leve − H3 v2 | Mem-Gallery | rag | +0,0321 | [−0,0150; +0,0792] | 0,1875 | inconclusivo |
| M3 − H3 v2 | EMemBench | rag | +0,0242 | [−0,0009; +0,0500] | 0,0662 | inconclusivo |
| M3 − H3 v2 | MemEye | rag | −0,0310 | [−0,0654; +0,0027] | 0,0865 | inconclusivo |
| M3 − H3 v2 | Mem-Gallery | rag | +0,0114 | [−0,0235; +0,0452] | 0,5210 | equivalente |
| M2 − H3 v2 | EMemBench | rag | +0,0097 | [−0,0139; +0,0339] | 0,4492 | equivalente |
| M2 − H3 v2 | EMemBench | full | +0,0054 | [−0,0179; +0,0291] | 0,6719 | equivalente |
| M4 − H3 v2 | EMemBench | rag | +0,0045 | [−0,0194; +0,0294] | 0,7322 | equivalente |
| M4 − H3 v2 | EMemBench | full | −0,0120 | [−0,0336; +0,0090] | 0,2901 | equivalente |

Leitura T2: M1_leve supera C0 na EMemBench (melhor, Holm 0,0420); nos demais benchmarks, e no M1_h3 contra a H3 v2, as diferenças são positivas mas inconclusivas após Holm. M3 contra C1 é equivalente nos três benchmarks (IC ⊂ ±0,05), com sinal negativo em MemEye e Mem-Gallery. M2 e M4 isolados são equivalentes a C0 na EMemBench rag.

## 3. T3 — leave-one-out: FULL − (FULL−Mk) (rag)
Ablações existentes: FULL−M1: EMemBench, MemEye, Mem-Gallery; FULL−M2: EMemBench (MemEye e Mem-Gallery não previstas: M2/M4 só na EMemBench, §6); FULL−M3: EMemBench, MemEye, Mem-Gallery; FULL−M4: EMemBench (MemEye e Mem-Gallery não previstas: M2/M4 só na EMemBench, §6). **Nenhuma ablação prevista falta.**

Famílias de Holm: uma por mecanismo (M1 e M3: 3 testes; M2 e M4: 1). A coluna "Holm todos" é sensibilidade com Holm sobre os 8 testes da T3.

| Contraste | Benchmark | n | FULL | FULL−Mk | Diferença | IC 95 % | IC dois níveis | p (perm.) | p Holm | Holm todos | Classe |
|---|---|---|---|---|---|---|---|---|---|---|---|
| FULL − FULL-M1 | EMemBench | 650 | 0,2525 | 0,2514 | +0,0011 | [−0,0233; +0,0259] | [−0,0305; +0,0330] | 0,9328 | 0,9328 | 1,0000 | equivalente |
| FULL − FULL-M1 | MemEye | 371 | 0,4117 | 0,3807 | +0,0310 | [−0,0007; +0,0640] | [−0,0138; +0,0748] | 0,0652 | 0,1304 | 0,4564 | inconclusivo |
| FULL − FULL-M1 | Mem-Gallery | 298 | 0,5723 | 0,5261 | +0,0462 | [+0,0089; +0,0848] | [−0,0186; +0,1218] | 0,0199 | 0,0597 | 0,1592 | inconclusivo |
| FULL − FULL-M2 | EMemBench | 650 | 0,2525 | 0,2611 | −0,0086 | [−0,0228; +0,0046] | [−0,0292; +0,0124] | 0,2834 | 0,2834 | 1,0000 | equivalente |
| FULL − FULL-M3 | EMemBench | 650 | 0,2525 | 0,2523 | +0,0002 | [−0,0237; +0,0232] | [−0,0313; +0,0339] | 0,9920 | 1,0000 | 1,0000 | equivalente |
| FULL − FULL-M3 | MemEye | 371 | 0,4117 | 0,4077 | +0,0040 | [−0,0236; +0,0317] | [−0,0296; +0,0388] | 0,8177 | 1,0000 | 1,0000 | equivalente |
| FULL − FULL-M3 | Mem-Gallery | 298 | 0,5723 | 0,5909 | −0,0186 | [−0,0419; +0,0038] | [−0,0538; +0,0173] | 0,1181 | 0,3543 | 0,7085 | equivalente |
| FULL − FULL-M4 | EMemBench | 650 | 0,2525 | 0,2654 | −0,0129 | [−0,0335; +0,0077] | [−0,0343; +0,0077] | 0,2332 | 0,2332 | 1,0000 | equivalente |

### Leitura por mecanismo (§6)
Regra: contribui se FULL − (FULL−Mk) > 0 com Holm < 0,05 **e** o isolado concorda em sinal; atrapalha se negativo e significativo; dispensável/equivalente se IC 95 % ⊂ ±0,05; senão inconclusivo. Isolado de atribuição: M1_leve − C0, M2 − C0, M3 − C1, M4 − C0 (mesma família de notas).

| Mecanismo | Benchmark | FULL − (FULL−Mk) | IC 95 % | p Holm | Isolado | Dif. isolado | p Holm isolado | Leitura |
|---|---|---|---|---|---|---|---|---|
| M1 | EMemBench | +0,0011 | [−0,0233; +0,0259] | 0,9328 | M1_leve − C0 | +0,0361 | 0,0420 | **dispensável/equivalente** |
| M1 | MemEye | +0,0310 | [−0,0007; +0,0640] | 0,1304 | M1_leve − C0 | +0,0202 | 0,3422 | **inconclusivo** |
| M1 | Mem-Gallery | +0,0462 | [+0,0089; +0,0848] | 0,0597 | M1_leve − C0 | +0,0308 | 0,3422 | **inconclusivo** |
| M2 | EMemBench | −0,0086 | [−0,0228; +0,0046] | 0,2834 | M2 − C0 | +0,0055 | 0,4257 | **dispensável/equivalente** |
| M3 | EMemBench | +0,0002 | [−0,0237; +0,0232] | 1,0000 | M3 − C1 | +0,0220 | 0,2370 | **dispensável/equivalente** |
| M3 | MemEye | +0,0040 | [−0,0236; +0,0317] | 1,0000 | M3 − C1 | −0,0195 | 0,4054 | **dispensável/equivalente** |
| M3 | Mem-Gallery | −0,0186 | [−0,0419; +0,0038] | 0,3543 | M3 − C1 | −0,0178 | 0,4054 | **dispensável/equivalente** |
| M4 | EMemBench | −0,0129 | [−0,0335; +0,0077] | 0,2332 | M4 − C0 | +0,0003 | 0,9785 | **dispensável/equivalente** |

- **M1 (busca híbrida):** dispensável/equivalente na EMemBench pelo leave-one-out (+0,0011, IC ⊂ ±0,05), embora o isolado M1_leve − C0 seja melhor (+0,0361, Holm 0,0420): dentro do FULL, tirar o M1 quase não muda a EMemBench. Em MemEye (+0,0310) e Mem-Gallery (+0,0462) o leave-one-out é positivo e o isolado concorda em sinal, mas o Holm fica em 0,1304 e 0,0597: **inconclusivo**. No Mem-Gallery o IC 95 % do leave-one-out exclui 0 ([+0,0089; +0,0848]), mas o p Holm não passa de 0,05; M1_h3 − H3 v2 ali é +0,0472 (Holm 0,0831). O M1 é o candidato mais plausível a responsável pelo ganho, sem confirmação pelo critério.
- **M2 (registro de cobertura):** dispensável/equivalente na EMemBench (−0,0086, IC ⊂ ±0,05); isolado +0,0055, equivalente.
- **M3 (índice hipocampal):** dispensável/equivalente nos três benchmarks. Na EMemBench o M3 não releu nada (0 de 650 perguntas), então ali a equivalência não testa a releitura. No Mem-Gallery o leave-one-out é negativo (−0,0186), sem significância.
- **M4 (marcas de fonte):** dispensável/equivalente na EMemBench (−0,0129, IC ⊂ ±0,05); isolado +0,0003, equivalente.
- Nenhum mecanismo é classificado como "contribui" ou "atrapalha" em nenhum benchmark.

## 4. T4 — dentro do mecanismo (exploratório, rag)
Contraste: variante − mecanismo isolado completo (M1_leve, M2, M3, M4). Holm dentro de cada mecanismo (família = todas as variantes × benchmarks do mecanismo). Todas as variantes previstas no §6 existem.

| Variante − base | Benchmark | n | Variante | Base | Diferença | IC 95 % | p (perm.) | p Holm | Classe |
|---|---|---|---|---|---|---|---|---|---|
| M1_norerank − M1_leve | EMemBench | 650 | 0,2573 | 0,2533 | +0,0040 | [−0,0179; +0,0256] | 0,7083 | 1,0000 | equivalente |
| M1_norerank − M1_leve | MemEye | 371 | 0,4461 | 0,4340 | +0,0121 | [−0,0142; +0,0391] | 0,4029 | 1,0000 | equivalente |
| M1_norerank − M1_leve | Mem-Gallery | 298 | 0,5547 | 0,5498 | +0,0049 | [−0,0178; +0,0273] | 0,6835 | 1,0000 | equivalente |
| M1_nopass − M1_leve | EMemBench | 650 | 0,2509 | 0,2533 | −0,0024 | [−0,0260; +0,0209] | 0,8409 | 1,0000 | equivalente |
| M1_nopass − M1_leve | MemEye | 371 | 0,4420 | 0,4340 | +0,0081 | [−0,0216; +0,0364] | 0,6191 | 1,0000 | equivalente |
| M1_nopass − M1_leve | Mem-Gallery | 298 | 0,5420 | 0,5498 | −0,0078 | [−0,0377; +0,0214] | 0,6120 | 1,0000 | equivalente |
| M1_gate − M1_leve | EMemBench | 650 | 0,2554 | 0,2533 | +0,0021 | [−0,0140; +0,0185] | 0,8516 | 1,0000 | equivalente |
| M1_gate − M1_leve | MemEye | 371 | 0,4279 | 0,4340 | −0,0061 | [−0,0222; +0,0101] | 0,5220 | 1,0000 | equivalente |
| M1_gate − M1_leve | Mem-Gallery | 298 | 0,5750 | 0,5498 | +0,0252 | [+0,0072; +0,0454] | 0,0080 | 0,1200 | equivalente |
| M1_noid − M1_leve | EMemBench | 650 | 0,2323 | 0,2533 | −0,0210 | [−0,0403; −0,0025] | 0,0276 | 0,3588 | equivalente |
| M1_noid − M1_leve | MemEye | 371 | 0,4340 | 0,4340 | +0,0000 | [+0,0000; +0,0000] | 1,0000 | 1,0000 | equivalente |
| M1_noid − M1_leve | Mem-Gallery | 298 | 0,5498 | 0,5498 | +0,0000 | [+0,0000; +0,0000] | 1,0000 | 1,0000 | equivalente |
| M1_relorder − M1_leve | EMemBench | 650 | 0,2438 | 0,2533 | −0,0094 | [−0,0332; +0,0139] | 0,4390 | 1,0000 | equivalente |
| M1_relorder − M1_leve | MemEye | 371 | 0,4292 | 0,4340 | −0,0047 | [−0,0296; +0,0189] | 0,7474 | 1,0000 | equivalente |
| M1_relorder − M1_leve | Mem-Gallery | 298 | 0,5668 | 0,5498 | +0,0170 | [+0,0036; +0,0319] | 0,0202 | 0,2828 | equivalente |
| M2_static − M2 | EMemBench | 650 | 0,2466 | 0,2227 | +0,0239 | [−0,0019; +0,0492] | 0,0627 | 0,1254 | equivalente |
| M2_placebo − M2 | EMemBench | 650 | 0,2227 | 0,2227 | +0,0000 | [+0,0000; +0,0000] | 1,0000 | 1,0000 | equivalente |
| M3_text − M3 | EMemBench | 650 | 0,2480 | 0,2372 | +0,0108 | [+0,0015; +0,0200] | 0,0389 | 0,3112 | equivalente |
| M3_text − M3 | MemEye | 371 | 0,3747 | 0,3760 | −0,0013 | [−0,0202; +0,0168] | 0,9416 | 1,0000 | equivalente |
| M3_text − M3 | Mem-Gallery | 298 | 0,5340 | 0,5291 | +0,0048 | [−0,0082; +0,0196] | 0,5203 | 1,0000 | equivalente |
| M3_img − M3 | EMemBench | 650 | 0,2372 | 0,2372 | +0,0000 | [+0,0000; +0,0000] | 1,0000 | 1,0000 | equivalente |
| M3_img − M3 | MemEye | 371 | 0,3962 | 0,3760 | +0,0202 | [−0,0007; +0,0418] | 0,0664 | 0,4648 | equivalente |
| M3_img − M3 | Mem-Gallery | 298 | 0,5255 | 0,5291 | −0,0037 | [−0,0271; +0,0198] | 0,7689 | 1,0000 | equivalente |
| M3_unlim − M3 | EMemBench | 650 | 0,2452 | 0,2372 | +0,0080 | [−0,0193; +0,0350] | 0,5572 | 1,0000 | equivalente |
| M3_unlim − M3 | MemEye | 371 | 0,4346 | 0,3760 | +0,0586 | [+0,0296; +0,0896] | 0,0001 | 0,0009 | melhor |
| M3_unlim − M3 | Mem-Gallery | 298 | 0,5497 | 0,5291 | +0,0206 | [−0,0024; +0,0446] | 0,0925 | 0,5549 | equivalente |
| M4_hidden − M4 | EMemBench | 650 | 0,2172 | 0,2175 | −0,0003 | [−0,0231; +0,0233] | 0,9785 | 1,0000 | equivalente |
| M4_shuffle − M4 | EMemBench | 650 | 0,2174 | 0,2175 | −0,0001 | [−0,0216; +0,0217] | 0,9963 | 1,0000 | equivalente |

Descritivo adicional (p sem Holm):

| Contraste | Diferença | IC 95 % | p | Classe (p sem Holm) |
|---|---|---|---|---|
| M2_static − C0 (EMemBench rag) | +0,0293 | [+0,0039; +0,0544] | 0,0217 | melhor |
| M2_placebo − C0 (EMemBench rag) | +0,0055 | [−0,0053; +0,0162] | 0,4257 | equivalente |
| M4_hidden − C0 (EMemBench rag) | +0,0000 | [+0,0000; +0,0000] | 1,0000 | equivalente |
| M4_shuffle − C0 (EMemBench rag) | +0,0002 | [−0,0200; +0,0200] | 0,9786 | equivalente |
| M2_static − M2_placebo (EMemBench rag) | +0,0239 | [−0,0019; +0,0492] | 0,0627 | equivalente |

Checagens de identidade (descritivo):

| A | B | Benchmark | n | Mesma resposta | Mesma recuperação | Mesma releitura | Mesma linha de evidência |
|---|---|---|---|---|---|---|---|
| M2_placebo | M2 | EMemBench | 650 | 650 | 650 | 650 | 650 |
| M4_hidden | C0 | EMemBench | 650 | 650 | 650 | 650 | 650 |
| M4_hidden | M4 | EMemBench | 650 | 425 | 355 | 650 | 650 |
| M1_noid | M1_leve | EMemBench | 650 | 548 | 408 | 650 | 650 |
| M1_noid | M1_leve | MemEye | 371 | 371 | 371 | 371 | 371 |
| M1_noid | M1_leve | Mem-Gallery | 298 | 298 | 298 | 298 | 298 |
| M3_img | M3 | EMemBench | 650 | 650 | 650 | 650 | 650 |
| M3_img | M3 | MemEye | 371 | 371 | 371 | 100 | 371 |
| M3_img | M3 | Mem-Gallery | 298 | 172 | 298 | 21 | 298 |
| M3_text | M3 | EMemBench | 650 | 622 | 650 | 605 | 650 |
| M3_text | M3 | MemEye | 371 | 371 | 371 | 120 | 371 |
| M3_text | M3 | Mem-Gallery | 298 | 245 | 298 | 126 | 298 |
| M4_shuffle | M4 | EMemBench | 650 | 455 | 425 | 650 | 650 |

Leitura T4 (exploratória):
- **M1:** nenhuma variante difere de M1_leve após Holm. Sem reordenação e sem passagens são equivalentes nos três benchmarks. O gatilho da v4 e a ordem por relevância ficam acima de M1_leve no Mem-Gallery (+0,0252, p = 0,0080, Holm 0,1200; +0,0170, p = 0,0202, Holm 0,2828), classe equivalente. Sem `id_boost` cai na EMemBench (−0,0210, p = 0,0276, Holm 0,3588) e é **idêntico** a M1_leve em MemEye e Mem-Gallery, onde o reforço de id não atua.
- **M2:** o **placebo é idêntico ao M2** (650/650 respostas, recuperações e linhas de evidência iguais), então não serve para separar informação de tamanho. O registro estático da v5 fica acima do M2 (+0,0239, p = 0,0627, Holm 0,1254, equivalente) e acima de C0 (+0,0293, p = 0,0217 sem Holm).
- **M3:** só texto é equivalente ao M3; na EMemBench fica +0,0108 (p = 0,0389, Holm 0,3112). Só imagem é idêntico ao M3 na EMemBench (nada relido). **Arquivo ilimitado** supera o M3 no MemEye (+0,0586, Holm 0,0009): é teto do índice, com arquivo fora de S, e não entra em alegação de custo nem no critério.
- **M4:** marcas só na sonda (invisíveis) dão resultado **idêntico ao C0** (650/650) e marcas embaralhadas são equivalentes ao M4; o M4 isolado não emitiu linha de evidência em nenhuma das 650 perguntas da EMemBench.

## 5. Secundário de abstenção (EMemBench; "not answerable" pelo gabarito, só na análise)
O §7 pede "Holm sobre 4 testes" para FULL, M2 e M4 contra C0/C1, em rag e full, sem enumerar os 4. **Família principal adotada:** FULL − C1 rag, M2 − C0 rag, M4 − C0 rag, FULL − C1 full — cada sistema contra o controle da **mesma família de notas** (M2/M4 usam N_leve → C0; FULL usa N_idx → C1), e a mesma escolha da T1 para o full. Sensibilidades: Holm sobre os 4 contrastes em rag (FULL − C0, FULL − C1, M2 − C0, M4 − C0) e Holm sobre todos os 8 contrastes NA disponíveis.

Níveis de acurácia:

| Sistema | NA rag | Factuais rag | NA full | Factuais full |
|---|---|---|---|---|
| H3 v2 | 0,5616 | 0,1120 | 0,5822 | 0,1055 |
| C0 | 0,5000 | 0,1353 | 0,5137 | 0,1413 |
| C1 | 0,5479 | 0,1188 | 0,6164 | 0,1086 |
| FULL | 0,6233 | 0,1450 | 0,6164 | 0,0976 |
| M2 | 0,5411 | 0,1305 | 0,5000 | 0,1362 |
| M4 | 0,5205 | 0,1298 | 0,5000 | 0,1138 |
| FULL-M2 | 0,6164 | 0,1581 | — | — |
| FULL-M4 | 0,6986 | 0,1399 | — | — |
| M2_static | 0,7192 | 0,1097 | — | — |
| M2_placebo | 0,5411 | 0,1305 | — | — |
| M4_hidden | 0,5000 | 0,1353 | — | — |
| M4_shuffle | 0,5205 | 0,1296 | — | — |
| H2 v5 | 0,6575 | 0,1350 | 0,6575 | 0,0884 |

n: NA = 146, factuais = 504.

| Contraste | Modo | n | A | B | Diferença | IC 95 % | IC 90 % | p | p Holm (4) | Holm 4 rag | Holm todas NA |
|---|---|---|---|---|---|---|---|---|---|---|---|
| FULL − C0 | rag | 146 | 0,6233 | 0,5000 | +0,1233 | [+0,0411; +0,2123] | [+0,0479; +0,1986] | 0,0086 | — | 0,0344 | 0,0602 |
| FULL − C1 | rag | 146 | 0,6233 | 0,5479 | +0,0753 | [−0,0068; +0,1575] | [+0,0068; +0,1438] | 0,0937 | 0,2892 | 0,2169 | 0,4685 |
| FULL − C0 | full | 146 | 0,6164 | 0,5137 | +0,1027 | [+0,0411; +0,1712] | [+0,0479; +0,1575] | 0,0046 | — | — | 0,0368 |
| FULL − C1 | full | 146 | 0,6164 | 0,6164 | +0,0000 | [−0,0685; +0,0685] | [−0,0548; +0,0548] | 1,0000 | 1,0000 | — | 1,0000 |
| M2 − C0 | rag | 146 | 0,5411 | 0,5000 | +0,0411 | [+0,0068; +0,0822] | [+0,0137; +0,0753] | 0,0723 | 0,2892 | 0,2169 | 0,4338 |
| M4 − C0 | rag | 146 | 0,5205 | 0,5000 | +0,0205 | [−0,0479; +0,0890] | [−0,0342; +0,0753] | 0,7017 | 1,0000 | 0,7017 | 1,0000 |
| M2 − C0 | full | 146 | 0,5000 | 0,5137 | −0,0137 | [−0,0548; +0,0274] | [−0,0479; +0,0205] | 0,7520 | — | — | 1,0000 |
| M4 − C0 | full | 146 | 0,5000 | 0,5137 | −0,0137 | [−0,0753; +0,0479] | [−0,0685; +0,0411] | 0,8386 | — | — | 1,0000 |
| M2 − C1 | rag | 146 | 0,5411 | 0,5479 | −0,0068 | [−0,0890; +0,0753] | [−0,0753; +0,0616] | 1,0000 | — | — | — |
| M4 − C1 | rag | 146 | 0,5205 | 0,5479 | −0,0274 | [−0,1027; +0,0479] | [−0,0890; +0,0342] | 0,5918 | — | — | — |

Não inferioridade nas factuais (margem −0,05; não inferior se o limite inferior do IC 90 % > −0,05):

| Contraste | Modo | n | Diferença | IC 95 % | IC 90 % | p | Não inferior |
|---|---|---|---|---|---|---|---|
| FULL − C0 | rag | 504 | +0,0097 | [−0,0182; +0,0365] | [−0,0133; +0,0326] | 0,4829 | sim |
| FULL − C1 | rag | 504 | +0,0263 | [−0,0006; +0,0528] | [+0,0037; +0,0488] | 0,0537 | sim |
| FULL − C0 | full | 504 | −0,0436 | [−0,0670; −0,0210] | [−0,0637; −0,0240] | 0,0002 | **não** |
| FULL − C1 | full | 504 | −0,0109 | [−0,0271; +0,0052] | [−0,0249; +0,0030] | 0,2286 | sim |
| M2 − C0 | rag | 504 | −0,0049 | [−0,0146; +0,0040] | [−0,0128; +0,0022] | 0,3789 | sim |
| M4 − C0 | rag | 504 | −0,0056 | [−0,0281; +0,0158] | [−0,0240; +0,0126] | 0,6271 | sim |
| M2 − C0 | full | 504 | −0,0051 | [−0,0161; +0,0060] | [−0,0150; +0,0040] | 0,5026 | sim |
| M4 − C0 | full | 504 | −0,0275 | [−0,0476; −0,0079] | [−0,0444; −0,0108] | 0,0068 | sim |
| M2 − C1 | rag | 504 | +0,0117 | [−0,0146; +0,0381] | [−0,0107; +0,0334] | 0,3979 | sim |
| M4 − C1 | rag | 504 | +0,0110 | [−0,0114; +0,0331] | [−0,0086; +0,0299] | 0,3510 | sim |

Resultado: **nem M2 nem M4 isolados aumentam significativamente a acurácia em "not answerable"** contra C0 (rag: M2 +0,0411, Holm 0,2892; M4 +0,0205, Holm 1,0000; full: M2 −0,0137, M4 −0,0137). FULL − C1 não é significativo em NA (rag +0,0753, Holm 0,2892; full +0,0000). FULL − C0 em NA é positivo em rag (+0,1233) e full (+0,1027), mas C0 é de outra família de notas que a do FULL. Nas factuais, M2 e M4 são não inferiores a C0 em rag e full; **FULL − C0 no full não é não inferior** (−0,0436, IC 90 % inf. −0,0637), de novo entre famílias de notas diferentes; contra C1, FULL é não inferior. Portanto **H-M2/H-M4 não são apoiadas pelos mecanismos isolados**.

Contra a H3 v2 (descritivo):

| Contraste | Modo | Grupo | Diferença | IC 95 % | p |
|---|---|---|---|---|---|
| M2 − H3 v2 | rag | not answerable | −0,0205 | [−0,0890; +0,0479] | 0,7033 |
| M2 − H3 v2 | rag | factual | +0,0184 | [−0,0055; +0,0428] | 0,1357 |
| M2 − H3 v2 | full | not answerable | −0,0822 | [−0,1575; −0,0068] | 0,0590 |
| M2 − H3 v2 | full | factual | +0,0307 | [+0,0110; +0,0513] | 0,0026 |
| M4 − H3 v2 | rag | not answerable | −0,0411 | [−0,1096; +0,0274] | 0,3408 |
| M4 − H3 v2 | rag | factual | +0,0177 | [−0,0059; +0,0409] | 0,1470 |
| M4 − H3 v2 | full | not answerable | −0,0822 | [−0,1575; −0,0068] | 0,0583 |
| M4 − H3 v2 | full | factual | +0,0083 | [−0,0075; +0,0236] | 0,2819 |
| FULL − H3 v2 | rag | not answerable | +0,0616 | [−0,0137; +0,1370] | 0,1739 |
| FULL − H3 v2 | rag | factual | +0,0330 | [+0,0054; +0,0609] | 0,0188 |
| FULL − H3 v2 | full | not answerable | +0,0342 | [−0,0411; +0,1096] | 0,4683 |
| FULL − H3 v2 | full | factual | −0,0078 | [−0,0254; +0,0099] | 0,4379 |

## 6. Imposto de reserva: C0 − H3 v2 e C1 − H3 v2 (descritivo)
| Contraste | Benchmark | Modo | Diferença | IC 95 % | IC dois níveis | p | Classe (p sem Holm) |
|---|---|---|---|---|---|---|---|
| C0 − H3 v2 | EMemBench | rag | +0,0042 | [−0,0200; +0,0288] | [−0,0364; +0,0470] | 0,7547 | equivalente |
| C0 − H3 v2 | EMemBench | full | +0,0124 | [−0,0111; +0,0352] | [−0,0230; +0,0484] | 0,3032 | equivalente |
| C0 − H3 v2 | MemEye | rag | +0,0067 | [−0,0229; +0,0364] | [−0,0527; +0,0534] | 0,6918 | equivalente |
| C0 − H3 v2 | Mem-Gallery | rag | +0,0013 | [−0,0312; +0,0344] | [−0,0401; +0,0425] | 0,9350 | equivalente |
| C1 − H3 v2 | EMemBench | rag | +0,0022 | [−0,0236; +0,0281] | [−0,0328; +0,0384] | 0,8981 | equivalente |
| C1 − H3 v2 | EMemBench | full | +0,0101 | [−0,0108; +0,0309] | [−0,0189; +0,0416] | 0,3620 | equivalente |
| C1 − H3 v2 | MemEye | rag | −0,0115 | [−0,0445; +0,0222] | [−0,0676; +0,0447] | 0,5393 | equivalente |
| C1 − H3 v2 | Mem-Gallery | rag | +0,0292 | [−0,0021; +0,0613] | [−0,0191; +0,0749] | 0,0750 | inconclusivo |

Encolher as notas para as reservas não custou acurácia de forma detectável. C1 no Mem-Gallery rag fica acima da H3 v2 sem significância, o que continua sendo uma ressalva para atribuir o ganho do FULL no Mem-Gallery aos mecanismos (na T1, FULL − C1 no Mem-Gallery rag foi +0,0254, p = 0,18).

## 7. FULLB completa (modo full de MemEye e Mem-Gallery, FULL e C1)
**A FULLB está completa.** Foi retomada em 17/12 às 21:37 e terminou em 18/12 às 02:35 (UTC-3), com rc = 0. As quatro execuções têm `metrics.json`: `memgallery/nt_full_FULL` (n = 298), `memeye/nt_full_FULL` (n = 371), `memgallery/nt_full_C1` (n = 298) e `memeye/nt_full_C1` (n = 371). A execução parcial de `memeye/nt_full_FULL` foi refeita pela retomada; as 37 predições parciais antigas não foram usadas.

**Papel no desenho.** O critério de sucesso do §7 usa só o primário em rag (`FULL − H3 v2`, família de 3) e o secundário de segurança no EMemBench full (família de 1): "(i) `FULL` é melhor que a H3 v2 em ≥ 1 benchmark do primário com p Holm < 0,05; (ii) nenhum benchmark do primário é significativamente pior (Holm); (iii) EMemBench full não é significativamente pior que a H3 v2 (Holm); (iv) `budget_ok` e `contexto ≤ B_q`…". O modo full de MemEye e Mem-Gallery só aparece no plano de execução (§8.5: "full de MemEye e Mem-Gallery (FULL e C1) se o primário for promissor") e não tem família de testes nem papel no critério. Portanto **o modo full de MemEye e Mem-Gallery não reabre o critério do §7**; entra aqui como análise secundária/descritiva. Estatística igual à das demais seções. Como não há família declarada, a classe usa o p sem ajuste; Holm sobre os 2 benchmarks de cada contraste é só sensibilidade.

Níveis no modo full:

| Benchmark | n | FULL | C1 | H3 v2 | H2 v4 | H2 v5 | FULL rag | C1 rag | H3 v2 rag |
|---|---|---|---|---|---|---|---|---|---|
| MemEye (EM sem viés) | 371 | 0,4164 | 0,4191 | 0,4400 | 0,4218 | 0,4205 | 0,4117 | 0,3956 | 0,4070 |
| Mem-Gallery (F1) | 298 | 0,5963 | 0,5985 | 0,5761 | 0,5405 | 0,4984 | 0,5723 | 0,5469 | 0,5178 |

Comparações pedidas (FULL contra H3 v2 e contra C1):

| Contraste | Benchmark | n | A | B | Diferença | IC 95 % | IC dois níveis | p (perm.) | Holm 2 (sensib.) | p TOST ±0,05 | Classe |
|---|---|---|---|---|---|---|---|---|---|---|---|
| FULL − H3 v2 | MemEye full | 371 | 0,4164 | 0,4400 | −0,0236 | [−0,0505; +0,0034] | [−0,0633; +0,0165] | 0,1014 | 0,2028 | 0,0286 | inconclusivo |
| FULL − H3 v2 | Mem-Gallery full | 298 | 0,5963 | 0,5761 | +0,0202 | [−0,0083; +0,0487] | [−0,0094; +0,0490] | 0,1682 | 0,2028 | 0,0198 | equivalente |
| FULL − C1 | MemEye full | 371 | 0,4164 | 0,4191 | −0,0027 | [−0,0162; +0,0101] | [−0,0265; +0,0190] | 0,7625 | 1,0000 | 0,0000 | equivalente |
| FULL − C1 | Mem-Gallery full | 298 | 0,5963 | 0,5985 | −0,0021 | [−0,0201; +0,0159] | [−0,0211; +0,0152] | 0,8184 | 1,0000 | 0,0000 | equivalente |

Descritivo (p sem Holm):

| Contraste | Benchmark | n | Diferença | IC 95 % | IC dois níveis | p | Classe (p sem Holm) |
|---|---|---|---|---|---|---|---|
| FULL − H2 v4 | MemEye full | 371 | −0,0054 | [−0,0337; +0,0236] | [−0,0498; +0,0350] | 0,7452 | equivalente |
| FULL − H2 v5 | MemEye full | 371 | −0,0040 | [−0,0364; +0,0283] | [−0,0459; +0,0412] | 0,8446 | equivalente |
| FULL − H2 v4 | Mem-Gallery full | 298 | +0,0558 | [+0,0242; +0,0883] | [−0,0006; +0,1068] | 0,0007 | melhor |
| FULL − H2 v5 | Mem-Gallery full | 298 | +0,0979 | [+0,0575; +0,1378] | [+0,0437; +0,1464] | 0,0001 | melhor |
| C1 − H3 v2 (imposto de reserva) | MemEye full | 371 | −0,0209 | [−0,0465; +0,0047] | [−0,0527; +0,0105] | 0,1172 | equivalente |
| C1 − H3 v2 (imposto de reserva) | Mem-Gallery full | 298 | +0,0224 | [−0,0053; +0,0496] | [−0,0067; +0,0514] | 0,1155 | equivalente |

Para referência, o secundário de segurança da T1 (EMemBench full): FULL − H3 v2 = +0,0016 [−0,0200; +0,0232], p = 0,8900, equivalente.

Orçamento, redução e contexto das execuções da FULLB:

| Execução | n | budget_ok | Tokens guardados / T_full | Redução | Contexto médio | Contexto > H3 v2 full | Notas descartadas | Releituras M3 | Perguntas com evidência M2/M4 | rc |
|---|---|---|---|---|---|---|---|---|---|---|
| memeye/nt_full_FULL | 371 | sim | 64 219 / 108 924 | 41,0 % | 7 223 | 0/371 | 0 | 0 | 25 | 0 |
| memeye/nt_full_C1 | 371 | sim | 47 760 / 108 924 | 56,2 % | 6 980 | 0/371 | 0 | 0 | 0 | 0 |
| memgallery/nt_full_FULL | 298 | sim | 52 323 / 92 050 | 43,2 % | 9 943 | 0/298 | 0 | 0 | 45 | 0 |
| memgallery/nt_full_C1 | 298 | sim | 38 142 / 92 050 | 58,6 % | 9 553 | 0/298 | 0 | 0 | 0 | 0 |

No modo full o código não calcula B_q (`ctx_le_Bq = null`); como na T1, o contexto foi conferido pergunta a pergunta contra o contexto da H3 v2 full: nenhuma pergunta com contexto maior que o da H3 (H3 v2 full: média 8 426 no MemEye e 12 238 no Mem-Gallery; a H3 descarta unidades em 76/371 perguntas do MemEye full). A memória é a mesma do rag (cache): redução e `budget_ok` coincidem com os da T1. Falhas de cache da referência H3: 0. Custo: US$ 0. No modo full não há releitura do M3 (0 perguntas); o FULL full usa notas N_idx com M1, M2 e M4.

**O modo full muda alguma conclusão?**
- **Veredito da T1: mantido.** A tese continua **apoiada** pelo critério do §7. Esse critério não inclui o modo full de MemEye e Mem-Gallery, e nenhuma regra pré-registrada faz esse modo alterar o veredito. Mesmo lido como checagem de segurança, o modo full não mostra piora significativa: FULL − H3 v2 é −0,0236 no MemEye full (p = 0,1014, inconclusivo, IC 95 % cruza −0,05) e +0,0202 no Mem-Gallery full (p = 0,1682, equivalente). O sinal negativo no MemEye full fica registrado como ressalva descritiva.
- **Atribuição: não muda a leitura por mecanismo do §6**, que é definida sobre T2/T3 em rag. O modo full acrescenta que, em MemEye e Mem-Gallery full, FULL e C1 (mesma família de notas N_idx, sem mecanismos) são equivalentes (−0,0027 e −0,0021, IC ⊂ ±0,05). Ou seja, nesse modo os mecanismos do FULL não acrescentam nada detectável sobre o controle; no Mem-Gallery full o FULL fica acima da H3 v2 sem significância, e o C1 também (+0,0224, p = 0,1155). Isso é coerente com a ressalva já feita no rag do Mem-Gallery (FULL − C1 = +0,0254, p = 0,18) e não atribui o ganho a um mecanismo.

## 8. Ressalvas
- **M3 não releu nada na EMemBench** (0 de 650 perguntas em M3, FULL e FULL−M1), pela causa já descrita na T1 (ponteiros × unidades arquivadas).
- **M3 guardou imagens em 17 de 193 unidades arquivadas no MemEye e 0 de 154 no Mem-Gallery.**
- **Ponteiros por sobreposição lexical:** 711/1 467 linhas no MemEye, 896/1 578 no Mem-Gallery, 26/572 na EMemBench (notas N_idx).
- **Marcas M4 removidas por orçamento:** 272/572 (EMemBench), 765/1 467 (MemEye), 909/1 578 (Mem-Gallery) no FULL.
- **Registro M2 nunca completo** (0 tarefas), então "no record of" nunca foi emitido; o placebo do M2 saiu idêntico ao M2.
- **Hipóteses adaptativas:** a tese e as hipóteses por mecanismo foram formuladas depois de ver resultados nestes mesmos benchmarks.
- **Um só VLM** (Qwen3-VL-4B 4 bits); a causa da H3 do Mem-Gallery regerada segue sem explicação, por isso a atribuição usa C0/C1.
- Os IC em dois níveis dos ganhos da T1 incluem 0 (ver §1).

## 9. O que ficou de fora
- Nada da FULLB: o modo full de MemEye e Mem-Gallery está completo para FULL e C1 (ver §7).
- M2 e M4 (isolados, leave-one-out e variantes) em MemEye e Mem-Gallery: não previstos pelo §6.

## Arquivos
`analise_nt_seguintes.py`, `analise_nt_seguintes.json`, `RELATORIO_ETAPAS_SEGUINTES.md`, `run_rest.sh`. Os resultados das execuções continuam não rastreados, como no commit da análise da T1 (97ac550), que incluiu só script, json e relatório. A atualização da FULLB também inclui só script, json e relatório.
