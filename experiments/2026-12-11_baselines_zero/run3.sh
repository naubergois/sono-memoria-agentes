#!/usr/bin/env bash
# Versão retomável de run2.sh: pula execuções que já têm metrics.json. Use: caffeinate -i bash run3.sh
set -u
cd "$(dirname "$0")/../.."
source .venv/bin/activate
E=experiments/2026-12-11_baselines_zero
export TOKENIZERS_PARALLELISM=false HF_HUB_OFFLINE=1
MG_TASKS="Academic_Animal_Pet_Research_Life Fashion_Personal_Care_Lifestyle_Shopping Home_Repair_Maintenance_Cleaning Landscape_Travel_Architecture_Nature"
run() { # $1=bench dir  $2=baseline  ; resto = comando
  local d=$1 b=$2; shift 2
  if [ -f $E/$d/$b/metrics.json ]; then echo "skip $d/$b"; return; fi
  "$@" > $E/logs/${d}_$b.log 2>&1; echo "done $d/$b rc=$?"
}
for B in full_context dense_rag caption_only; do
  run memeye $B python eval/run_dialog_bench.py --benchmark memeye --baseline $B --n-per-task 4 --seed 0 --token-budget 32000 --out $E/memeye
done
for B in full_context dense_rag caption_only; do
  run memgallery $B python eval/run_dialog_bench.py --benchmark memgallery --baseline $B --tasks $MG_TASKS --n-per-task 10 --seed 0 --token-budget 32000 --out $E/memgallery
done
run emembench caption_only python eval/run_emembench.py answer --seed 1 --difficulties -1 50 --baseline caption_only --batch-size 1 --n-per-dif 40 --sample-seed 0 --out $E/emembench
echo RUN3_DONE
