#!/usr/bin/env bash
# H3 (controle de sumarização de mesmo custo). Retomável: pula execuções que já têm metrics.json.
# Uso: nohup caffeinate -i bash experiments/2026-12-11_h3_sumarizacao/run.sh > experiments/2026-12-11_h3_sumarizacao/logs/driver.log 2>&1 &
set -u
cd "$(dirname "$0")/../.."
source .venv/bin/activate
E=experiments/2026-12-11_h3_sumarizacao
export TOKENIZERS_PARALLELISM=false HF_HUB_OFFLINE=1
MG_TASKS="Academic_Animal_Pet_Research_Life Fashion_Personal_Care_Lifestyle_Shopping Home_Repair_Maintenance_Cleaning Landscape_Travel_Architecture_Nature"
H3="--store-ratio 0.6 --chunk-input-tokens 1500 --summ-top-k 3 --summ-token-budget 16000"
run() { # $1=bench dir  $2=baseline ; resto = comando
  local d=$1 b=$2; shift 2
  if [ -f $E/$d/$b/metrics.json ]; then echo "skip $d/$b"; return; fi
  echo "start $d/$b $(date '+%F %T')"
  "$@" > $E/logs/${d}_$b.log 2>&1; echo "done $d/$b rc=$? $(date '+%F %T')"
}
# 1) variantes com recuperação (fazem a fase offline e enchem o cache de resumos)
run emembench summ_rag python eval/run_emembench.py answer --seed 1 --difficulties -1 50 --baseline summ_rag --batch-size 1 $H3 --out $E/emembench
run memeye summ_rag python eval/run_dialog_bench.py --benchmark memeye --baseline summ_rag --n-per-task 4 --seed 0 $H3 --out $E/memeye
run memgallery summ_rag python eval/run_dialog_bench.py --benchmark memgallery --baseline summ_rag --tasks $MG_TASKS --n-per-task 10 --seed 0 $H3 --out $E/memgallery
# 2) variantes sem recuperação (todos os resumos no contexto, até 16k tokens; reaproveitam o cache offline)
run emembench summ_full python eval/run_emembench.py answer --seed 1 --difficulties -1 50 --baseline summ_full --batch-size 1 $H3 --out $E/emembench
run memeye summ_full python eval/run_dialog_bench.py --benchmark memeye --baseline summ_full --n-per-task 4 --seed 0 $H3 --out $E/memeye
SONO_PREFILL_STEP_SIZE=512 run memgallery summ_full python eval/run_dialog_bench.py --benchmark memgallery --baseline summ_full --tasks $MG_TASKS --n-per-task 10 --seed 0 $H3 --out $E/memgallery
echo H3_DONE $(date '+%F %T')
