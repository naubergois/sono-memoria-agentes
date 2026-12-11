#!/usr/bin/env bash
# H3 v2 (cabeçalhos dentro do teto de 0,6). Retomável: pula execuções que já têm metrics.json.
# Uso: nohup caffeinate -i bash experiments/2026-12-11_h3_sumarizacao/run_v2.sh > experiments/2026-12-11_h3_sumarizacao/logs_v2/driver.log 2>&1 &
set -u
cd "$(dirname "$0")/../.."
source .venv/bin/activate
E=experiments/2026-12-11_h3_sumarizacao
mkdir -p $E/logs_v2
export TOKENIZERS_PARALLELISM=false HF_HUB_OFFLINE=1
H3="--store-ratio 0.6 --chunk-input-tokens 1500 --summ-top-k 3 --summ-token-budget 16000"
run() {
  local d=$1 b=$2; shift 2
  if [ -f $E/$d/$b/metrics.json ]; then echo "skip $d/$b"; return; fi
  echo "start $d/$b $(date '+%F %T')"
  "$@" > $E/logs_v2/${d}_$b.log 2>&1; echo "done $d/$b rc=$? $(date '+%F %T')"
}
run emembench summ_rag python eval/run_emembench.py answer --seed 1 --difficulties -1 50 --baseline summ_rag --batch-size 1 $H3 --out $E/emembench
run memeye summ_rag python eval/run_dialog_bench.py --benchmark memeye --baseline summ_rag --n-per-task 4 --seed 0 $H3 --out $E/memeye
run emembench summ_full python eval/run_emembench.py answer --seed 1 --difficulties -1 50 --baseline summ_full --batch-size 1 $H3 --out $E/emembench
run memeye summ_full python eval/run_dialog_bench.py --benchmark memeye --baseline summ_full --n-per-task 4 --seed 0 $H3 --out $E/memeye
echo H3_V2_DONE $(date '+%F %T')
