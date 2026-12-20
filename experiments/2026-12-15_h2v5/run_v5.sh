#!/usr/bin/env bash
# H2 v5 (DESENHO-V5.md): rag e full, mesmas amostras da amostra maior. Retomável: pula execuções com metrics.json.
# Regra de carga do Nauber (13/12): nice -n 10, no máximo 2 threads, uma etapa por vez. NÃO lançar antes do fim das ablações.
# Uso (worktree h2v5): nohup caffeinate -i bash experiments/2026-12-15_h2v5/run_v5.sh > experiments/2026-12-15_h2v5/logs/driver.log 2>&1 &
set -u
cd "$(dirname "$0")/../.."
MAIN=/Users/naubergois/Projetos/sono-memoria-agentes
for d in data models third_party; do [ -e $d ] || ln -s $MAIN/$d $d; done
source $MAIN/.venv/bin/activate
E=experiments/2026-12-15_h2v5
mkdir -p $E/logs
export TOKENIZERS_PARALLELISM=false HF_HUB_OFFLINE=1
export OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 VECLIB_MAXIMUM_THREADS=2 OPENBLAS_NUM_THREADS=2 NUMEXPR_NUM_THREADS=2 MLX_NUM_THREADS=2 TORCH_NUM_THREADS=2 RAYON_NUM_THREADS=2
if pgrep -f "eval/run_(emembench|dialog_bench)" > /dev/null; then echo "ABORT: outra inferência ativa $(date '+%F %T')"; exit 1; fi
MG4="Academic_Animal_Pet_Research_Life Fashion_Personal_Care_Lifestyle_Shopping Home_Repair_Maintenance_Cleaning Landscape_Travel_Architecture_Nature"
V5="--store-ratio 0.6 --chunk-input-tokens 1500 --summ-top-k 3 --summ-token-budget 16000 --sleep-version h2v5"
run() { # $1=pasta  $2=nome ; resto = comando (sequencial: uma etapa por vez)
  local d=$1 b=$2; shift 2
  if [ -f $E/$d/$b/metrics.json ]; then echo "skip $d/$b"; return; fi
  echo "start $d/$b $(date '+%F %T')"
  nice -n 10 "$@" > $E/logs/${d}_$b.log 2>&1; echo "done $d/$b rc=$? $(date '+%F %T')"
}
# rag primeiro (constrói as memórias; o full reaproveita o cache de consolidação)
run memeye sleep_rag python eval/run_dialog_bench.py --benchmark memeye --baseline sleep_rag --n-per-task 0 --seed 0 $V5 --out $E/memeye
run memgallery sleep_rag python eval/run_dialog_bench.py --benchmark memgallery --baseline sleep_rag --tasks $MG4 --n-per-task 0 --seed 0 $V5 --out $E/memgallery
for S in 1 2 3 4; do
  run emembench_s$S sleep_rag python eval/run_emembench.py answer --seed $S --difficulties -1 50 --baseline sleep_rag --batch-size 1 $V5 --out $E/emembench_s$S
done
echo RAG_DONE $(date '+%F %T')
for S in 1 2 3 4; do
  run emembench_s$S sleep_full python eval/run_emembench.py answer --seed $S --difficulties -1 50 --baseline sleep_full --batch-size 1 $V5 --out $E/emembench_s$S
done
SONO_PREFILL_STEP_SIZE=512 run memgallery sleep_full python eval/run_dialog_bench.py --benchmark memgallery --baseline sleep_full --tasks $MG4 --n-per-task 0 --seed 0 $V5 --out $E/memgallery
run memeye sleep_full python eval/run_dialog_bench.py --benchmark memeye --baseline sleep_full --n-per-task 0 --seed 0 $V5 --out $E/memeye
echo H2V5_DONE $(date '+%F %T')
