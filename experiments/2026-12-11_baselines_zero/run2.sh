#!/usr/bin/env bash
# Continuação de run.sh (EMemBench full_context e dense_rag já concluídos com N=161).
# caption_only no EMemBench: tentativa completa abortada (~28 s/pergunta, 22k tokens de prompt, Mac com swap);
# refeito como subconjunto semeado N=40 por dificuldade e rodado por último.
set -u
cd "$(dirname "$0")/../.."
source .venv/bin/activate
E=experiments/2026-12-11_baselines_zero
export TOKENIZERS_PARALLELISM=false HF_HUB_OFFLINE=1
MG_TASKS="Academic_Animal_Pet_Research_Life Fashion_Personal_Care_Lifestyle_Shopping Home_Repair_Maintenance_Cleaning Landscape_Travel_Architecture_Nature"
for B in full_context dense_rag caption_only; do
  python eval/run_dialog_bench.py --benchmark memeye --baseline $B --n-per-task 4 --seed 0 --token-budget 32000 --out $E/memeye > $E/logs/memeye_$B.log 2>&1
done
for B in full_context dense_rag caption_only; do
  python eval/run_dialog_bench.py --benchmark memgallery --baseline $B --tasks $MG_TASKS --n-per-task 10 --seed 0 --token-budget 32000 --out $E/memgallery > $E/logs/memgallery_$B.log 2>&1
done
python eval/run_emembench.py answer --seed 1 --difficulties -1 50 --baseline caption_only --batch-size 1 --n-per-dif 40 --sample-seed 0 --out $E/emembench > $E/logs/emembench_caption_only.log 2>&1
echo RUN2_DONE
