#!/usr/bin/env bash
# Baselines zero — Fase 1. Tudo local (MLX), custo US$ 0. Uma baseline por processo (pico de RAM por baseline).
set -u
cd "$(dirname "$0")/../.."
source .venv/bin/activate
E=experiments/2026-12-11_baselines_zero
mkdir -p $E/logs
export TOKENIZERS_PARALLELISM=false HF_HUB_OFFLINE=1
MG_TASKS="Academic_Animal_Pet_Research_Life Fashion_Personal_Care_Lifestyle_Shopping Home_Repair_Maintenance_Cleaning Landscape_Travel_Architecture_Nature"
for B in full_context dense_rag caption_only; do
  python eval/run_emembench.py answer --seed 1 --difficulties -1 50 --baseline $B --batch-size 1 --out $E/emembench > $E/logs/emembench_$B.log 2>&1
done
for B in full_context dense_rag caption_only; do
  python eval/run_dialog_bench.py --benchmark memeye --baseline $B --n-per-task 4 --seed 0 --token-budget 32000 --out $E/memeye > $E/logs/memeye_$B.log 2>&1
done
for B in full_context dense_rag caption_only; do
  python eval/run_dialog_bench.py --benchmark memgallery --baseline $B --tasks $MG_TASKS --n-per-task 10 --seed 0 --token-budget 32000 --out $E/memgallery > $E/logs/memgallery_$B.log 2>&1
done
python $E/make_results.py > $E/logs/make_results.log 2>&1
echo RUN_SH_DONE
