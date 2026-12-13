# Proposta H2 v5 — melhorar o sono (a partir do resultado negativo da v4)

Base: `RELATORIO_ETAPA.md` da rodada 2026-12-13_amostra_maior (Mac, experiments/2026-12-13_amostra_maior).
Veredito v4: H2 v4 (replay priorizado por surpresa) NÃO supera H3 v2 (sumarização de mesmo custo):
3 equivalentes, 3 inconclusivos nos 6 testes primários; agregado full ligeiramente pior (−0,026, p=0,003).
Redução de memória ≥40% cumprida pelos DOIS sistemas — compressão sozinha não diferencia o sono.

## Diagnóstico (de onde vem a perda)
1. **A perda da v4 no modo full vem das perguntas "not answerable"** (−0,123 [−0,199; −0,048] no EMemBench full; factuais 0,000). A consolidação por surpresa descarta justamente a evidência negativa/incerteza que ensina o agente a se abster. Em rag, factuais até melhoram (+0,034).
2. **Replay de itens crus ≈ resumo**: selecionar episódios por surpresa guarda o mesmo tipo de informação que a sumarização guarda. Sem um mecanismo que a sumarização NÃO tenha, não há vantagem.
3. Os dois sistemas perdem pra Fase 1 sem compressão (9–10 de 12 contrastes): o gargalo é fidelidade do que se guarda, não só quantidade.

## H2 v5 — três mudanças (uma por falha diagnosticada)
1. **Replay de erros e incerteza, não só de surpresa** (contra a falha 1):
   priorizar também (a) itens em que a recuperação/resposta falhou ou teve baixa confiança e
   (b) episódios que sustentam abstenção ("não há evidência") — replay dirigido por erro, como o replay hipocampal de experiências relevantes, não só novas.
2. **Rehearsal generativo em vez de seleção crua** (contra a falha 2):
   durante o "sono", gerar pares pergunta-resposta e fatos atômicos a partir dos episódios priorizados
   e guardar ESSE material destilado (além de âncoras verbatim curtas dos fatos raros).
   A sumarização H3 não gera QA de treino — é o mecanismo diferencial testável do sono.
3. **Memória de fidelidade mista** (contra a falha 3):
   orçamento dividido: ~70% destilado (QA/fatos) + ~30% âncoras verbatim de alta surpresa/erro.
   Mesmo teto de tokens da H3 v2 (comparação de custo igual continua válida).

## Avaliação (pré-registrar antes de rodar)
- Mesmos 3 benchmarks e mesmos splits da rodada maior; sistemas: H2 v5 × H3 v2 × Fase 1 × dense_rag × full_context.
- Primário: os mesmos 6 testes (Holm), TOST ±0,05, bootstrap pareado + IC em 2 níveis.
- Secundário NOVO (motivado pelo diagnóstico): acurácia separada em factuais × "not answerable" no EMemBench — a v5 precisa recuperar a perda de abstenção da v4 sem perder o ganho factual do rag.
- Critério de sucesso declarado: H2 v5 melhor que H3 v2 em ≥1 teste primário com Holm < 0,05 E sem perda no agregado full.
- Carga limitada no Mac: nice, ≤2 threads, uma etapa por vez (regra do Nauber, 13/dez/2026).
- Ordem: só rodar DEPOIS que o T3 opcional em curso terminar, pra não disputar a máquina.

## O que NÃO fazer
- Não aumentar orçamento de memória (quebra a comparação de custo igual).
- Não trocar o VLM nesta rodada (manter Qwen3-VL-4B; trocar o modelo confunde a atribuição do efeito).
