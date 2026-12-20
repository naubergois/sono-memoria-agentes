# Relatório da etapa — H2 v5 contra H3 v2 (15/12/2026)

Análise pré-registrada na seção 7 do `DESENHO-V5.md` (commits `3e93d9f` e `96dc59b`, escritos antes de qualquer inferência da v5), executada só com predições e métricas salvas (sem modelo, sem inferência, sem custo; `nice`, 2 threads). A rodada terminou em 15/12/2026 às 10:33:30 (Fortaleza): `H2V5_DONE`, 12 de 12 execuções com rc=0 e `metrics.json`. O critério, as famílias, o Holm e as regras de classificação são os do desenho e da amostra maior; nada foi mudado depois de ver os números. Scripts: `analise_v5.py` (cálculos; reaproveita as funções estatísticas de `analise_significancia.py` da amostra maior) e `gerar_tabelas_v5.py`. Números: `analise_v5.json`. Todas as tabelas: `TABELAS.md`.

## Resposta curta
**O critério de sucesso pré-registrado não foi atingido: a H2 v5 não supera a H3 v2 em nenhum teste primário com Holm < 0,05 (o mais próximo é o EMemBench rag, +0,039, p Holm 0,0505), e é pior no Mem-Gallery full (−0,078, p Holm 0,001). A H3 não foi refutada.** A segunda metade do critério (sem perda no agregado full) vale por pouco: o agregado full é negativo (−0,060 padronizado) com p Holm 0,061.

## 1. Verificações
- 12 de 12 `metrics.json` presentes; `H2V5_DONE` no `driver.log`; contagens: EMemBench 650, MemEye 371, Mem-Gallery 298, em rag e full (seeds 1–4 todas na pasta da v5); pareamento 100 % com H3 v2 e v4.
- Custo registrado: US$ 0 em todas as execuções.
- **Orçamento** (`budget_ok` verdadeiro em todas as memórias; teto ⌊0,6·T_full⌋ respeitado em todas): redução 41,7 % (EMemBench), 42,3 % (MemEye), 42,7 % (Mem-Gallery); chamadas de consolidação 62/62, 214/236, 88/88 (≤ teto da H3); tokens gerados com âncoras e registro 14 922 ≤ 15 393, 55 525 ≤ 57 606, 51 852 ≤ 52 837; mesmas chamadas de legenda da H3 (738 / 438 / 189).
- **O replay agora roda:** 20, 53 e 27 chamadas de replay (a v4 tinha 0); protótipos 42, 161 e 61. A fração de âncoras realizada ficou entre 0,304 e 0,346 (o desenho §8 já avisa que pode passar de 0,30; o `assert` verifica o teto). Registro de cobertura: 98, 1 713 e 800 tokens no total.
- Ressalva herdada: a H3 v2 do Mem-Gallery foi regerada e coincide em só 17–18 de 40 predições antigas (causa não confirmada).

## 2. Testes primários, v5 − H3 v2 (Holm sobre 6)
| Benchmark | Modo | v5 | v4 | H3 v2 | Diferença [IC 95 %] | p Holm | TOST ±0,05 (p) | Decisão |
|---|---|---|---|---|---|---|---|---|
| EMemBench | rag | 0,252 | 0,221 | 0,213 | +0,039 [+0,009; +0,069] | 0,0505 | 0,239 | inconclusivo |
| EMemBench | full | 0,216 | 0,185 | 0,213 | +0,004 [−0,026; +0,033] | 0,833 | 0,001 | equivalente |
| MemEye | rag | 0,385 | 0,410 | 0,407 | −0,022 [−0,060; +0,018] | 0,795 | 0,078 | inconclusivo |
| MemEye | full | 0,420 | 0,422 | 0,440 | −0,020 [−0,053; +0,014] | 0,795 | 0,037 | inconclusivo |
| Mem-Gallery | rag | 0,459 | 0,542 | 0,518 | −0,059 [−0,112; −0,007] | 0,114 | 0,629 | inconclusivo |
| Mem-Gallery | full | 0,498 | 0,541 | 0,576 | −0,078 [−0,119; −0,036] | 0,001 | 0,903 | **pior** |
- Placar: 0 melhores, 1 pior, 1 equivalente, 4 inconclusivos. MemEye estrito: rag −0,008, full −0,030 (não significativos).
- IC em dois níveis (4 a 8 grupos): o EMemBench rag inclui zero ([−0,003; +0,089]); o Mem-Gallery full continua excluindo zero ([−0,126; −0,026]).
- A DMD observada (0,042–0,075) dá a sensibilidade desta amostra: efeitos de 0,04 ficam na fronteira.

## 3. Agregado e critério de sucesso
| Contraste | Modo | Média padronizada [IC 95 %] | p Holm (2 modos) | Meta RE [IC 95 %] |
|---|---|---|---|---|
| v5 − H3 v2 | rag | +0,006 [−0,049; +0,060] | 0,832 | −0,011 [−0,068; +0,047] |
| v5 − H3 v2 | full | −0,060 [−0,113; −0,007] | 0,061 | −0,029 [−0,073; +0,015] |
- Por benchmark em full: +0,004 / −0,020 / −0,078 (EMemBench / MemEye / Mem-Gallery); IC em dois níveis do agregado full [−0,126; +0,006].
- **Critério:** (i) ≥ 1 primário "melhor" com Holm < 0,05: **não** (EMemBench rag é 0,0505; o critério não tem tolerância). (ii) perda no agregado full significativa após Holm: **não** (p 0,061), mas o sinal é negativo e a perda do Mem-Gallery é significativa isoladamente. **Sucesso = não.**

## 4. Secundário: factuais × "not answerable" (EMemBench, descritivo, sem correção)
| Modo | Grupo | v5 | H3 v2 | v5 − H3 v2 [IC 95 %] | v5 − v4 [IC 95 %] |
|---|---|---|---|---|---|
| rag | factuais (n = 504) | 0,135 | 0,112 | +0,023 [−0,006; +0,052] | −0,011 [−0,042; +0,019] |
| rag | not answerable (n = 146) | 0,658 | 0,562 | +0,096 [+0,007; +0,178] | **+0,178 [+0,089; +0,260]** |
| full | factuais | 0,088 | 0,106 | −0,017 [−0,043; +0,009] | −0,017 [−0,041; +0,008] |
| full | not answerable | 0,658 | 0,582 | +0,075 [−0,014; +0,171] | **+0,199 [+0,116; +0,281]** |
- **O objetivo do desenho foi cumprido neste ponto:** a v5 recupera a abstenção que a v4 perdia (v4 − H3 em not answerable: −0,082 no rag e −0,123 no full) e passa da H3 (+0,096 no rag, nominalmente significativo). **Mas** a acurácia em factuais não melhora (o ganho factual da v4 no rag, +0,034, desaparece) e no full cai um pouco. Ou seja, o ganho do EMemBench rag vem da abstenção, não do conteúdo recuperado.
- Cuidado: a abstenção aumentada pode ser tendência a abster, que ajuda nas 146 perguntas sem resposta e custa nas factuais. A acurácia factual em full (0,088) é a menor de todas as comparações.

## 5. Descritivos
- **v5 − v4** (Holm sobre 6, descritivo): EMemBench rag +0,031 e full +0,032 (inconclusivos, p Holm 0,18 e 0,10); MemEye rag −0,024 e full −0,001; **Mem-Gallery rag −0,083 (pior, p Holm 0,006)** e full −0,042 (inconclusivo).
- **v5 − Fase 1** (Holm sobre 12): 7 de 12 contrastes significativamente negativos. Não significativos: EMemBench rag contra dense_rag (−0,006) e contra full_context (p 0,059), EMemBench full contra dense_rag (p 0,080) e dois do Mem-Gallery com full_context (n = 60). A v5 continua abaixo do RAG denso no MemEye (−0,142 rag, −0,107 full) e no Mem-Gallery (−0,159, −0,120).
- **Por episódio (EMemBench rag, v5 − H3):** +0,103 (seed 1), +0,019, +0,012, +0,023: o ganho é dominado pela seed 1, a mesma que motivou a ampliação da v4; nas seeds 2–4 é pequeno. Em full: +0,012, +0,006, +0,006, −0,010.
- **Por tarefa (rag, sem correção):** o Mem-Gallery perde em 4 de 4 cenários (Home_Repair −0,116, Landscape −0,077); o MemEye perde em 6 de 8 tarefas e ganha em Outdoor_Navigation (+0,071) e Personal_Health (+0,015).

## 6. Veredito pelos critérios do desenho
- **A H2 v5 não atinge o critério de sucesso.** Nenhum primário a favor com Holm < 0,05; um primário contra (Mem-Gallery full); agregado full negativo, no limite da significância.
- **O diagnóstico do desenho se confirmou em parte:** a perda de abstenção da v4 foi recuperada (replay dirigido por erro, registro de cobertura e P/R negativos). Mas a hipótese de que o rehearsal generativo e as âncoras criam uma vantagem de conteúdo sobre a sumarização não se sustenta: factuais sem ganho e Mem-Gallery pior que a v4 e que a H3.
- **H3 (controle de falsificação) não foi refutada** de novo: a sumarização de custo igual não é superada em nenhum dos 6 testes (a diferença v5 − H3 é negativa em 4 de 6) e há um "pior" para a v5. A leitura "compressão sozinha não diferencia o sono" da v4 continua valendo para a v5.
- A v5 reduz memória dentro do orçamento exato (≥ 41,7 %), como a H3.

## 7. Limitações e anomalias
- Nenhuma falha de execução desta rodada. O primeiro lançamento (03:26) caiu em segundos por links ausentes de `models` e `data` na worktree; nenhum resultado foi gerado, os logs ficaram em `logs/falha_lancamento_0326` e o relançamento às 03:27 deu as 12 execuções válidas. Nenhum custo, nenhuma credencial pedida.
- O p Holm do EMemBench rag (0,0505) está a 0,0005 do limiar. O resultado é reportado como pré-registrado ("não atingido"), sem arredondar a favor. Os ICs em dois níveis (4 episódios) incluem zero.
- Um VLM só (Qwen3-VL-4B 4 bits), EMemBench com política aleatória semeada, `full_context` em subconjunto, H3 do Mem-Gallery regerada, perguntas do mesmo grupo dependentes (os ICs em dois níveis são sensibilidade).
- A seed 1 do EMemBench da v5 foi gerada nesta rodada; a H3 v2 e a v4 da seed 1 vêm das rodadas anteriores, como na amostra maior.

## 8. Arquivos
`RELATORIO_ETAPA.md`, `TABELAS.md`, `analise_v5.json`, `analise_v5.py`, `gerar_tabelas_v5.py`, `run_v5.sh`, predições e métricas em `emembench_s1..4/`, `memeye/`, `memgallery/`, logs em `logs/`.
