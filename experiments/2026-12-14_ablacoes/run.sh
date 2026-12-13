#!/usr/bin/env bash
# Ablações da H2 v4 (modo rag, mesmas amostras da amostra maior). Retomável: pula execuções com metrics.json.
# Normalmente chamado por launch.sh, que espera o T3 da amostra maior terminar.
set -u
cd "$(dirname "$0")/../.."
source .venv/bin/activate
E=experiments/2026-12-14_ablacoes
mkdir -p $E/logs
export TOKENIZERS_PARALLELISM=false HF_HUB_OFFLINE=1
# regra de carga do Nauber (13/12): nice, no máximo 2 threads, uma etapa por vez (run() é sequencial)
export OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 VECLIB_MAXIMUM_THREADS=2 OPENBLAS_NUM_THREADS=2 NUMEXPR_NUM_THREADS=2 MLX_NUM_THREADS=2 TORCH_NUM_THREADS=2 RAYON_NUM_THREADS=2
MG4="Academic_Animal_Pet_Research_Life Fashion_Personal_Care_Lifestyle_Shopping Home_Repair_Maintenance_Cleaning Landscape_Travel_Architecture_Nature"
V4="--store-ratio 0.6 --chunk-input-tokens 1500 --summ-top-k 3 --summ-token-budget 16000 --sleep-version h2v4"
run() { # $1=pasta  $2=nome da execução ; resto = comando
  local d=$1 b=$2; shift 2
  if [ -f $E/$d/$b/metrics.json ]; then echo "skip $d/$b"; return; fi
  echo "start $d/$b $(date '+%F %T')"
  nice -n 10 "$@" > $E/logs/${d}_$b.log 2>&1; echo "done $d/$b rc=$? $(date '+%F %T')"
}
abl() { # $1=ablação  $2=sufixo da pasta  $3.. = flags extras (ex.: --sleep-seed 1)
  local a=$1 t=$2; shift 2
  run memeye sleep_rag_$t python eval/run_dialog_bench.py --benchmark memeye --baseline sleep_rag --n-per-task 0 --seed 0 $V4 --sleep-ablation $a "$@" --tag _$t --out $E/memeye
  run memgallery sleep_rag_$t python eval/run_dialog_bench.py --benchmark memgallery --baseline sleep_rag --tasks $MG4 --n-per-task 0 --seed 0 $V4 --sleep-ablation $a "$@" --tag _$t --out $E/memgallery
  for S in 1 2 3 4; do
    run emembench_s$S sleep_rag_$t python eval/run_emembench.py answer --seed $S --difficulties -1 50 --baseline sleep_rag --batch-size 1 $V4 --sleep-ablation $a "$@" --tag _$t --out $E/emembench_s$S
  done
}
# F1 (tese do replay): replay forçado por prioridade e aleatório (3 sementes)
abl replay_prio replay_prio
abl replay_rand replay_rand_s0 --sleep-seed 0
abl replay_rand replay_rand_s1 --sleep-seed 1
abl replay_rand replay_rand_s2 --sleep-seed 2
echo F1_DONE $(date '+%F %T')
# F2 (H1): separação de padrões desligada
abl sep_off sep_off
echo F2_DONE $(date '+%F %T')
# F3 (retirar um componente): primeiro os que só mudam a consulta ou reaproveitam o cache
for A in no_graph no_bm25 no_prune no_prio no_proto no_keylines no_capv4; do abl $A $A; done
echo F3_DONE $(date '+%F %T')
echo ABLACOES_DONE $(date '+%F %T')
