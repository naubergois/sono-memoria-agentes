#!/usr/bin/env bash
# Amostra maior (H2 v4 vs H3 v2). Retomável: pula execuções com metrics.json. Fila em camadas (T1 primária, T2 linhas de base, T3 opcional).
# Uso: nohup caffeinate -i bash experiments/2026-12-13_amostra_maior/run.sh > experiments/2026-12-13_amostra_maior/logs/driver.log 2>&1 &
set -u
cd "$(dirname "$0")/../.."
source .venv/bin/activate
E=experiments/2026-12-13_amostra_maior
mkdir -p $E/logs
export TOKENIZERS_PARALLELISM=false HF_HUB_OFFLINE=1
MG4="Academic_Animal_Pet_Research_Life Fashion_Personal_Care_Lifestyle_Shopping Home_Repair_Maintenance_Cleaning Landscape_Travel_Architecture_Nature"
MGX="Home_Health_Lifestyle_Product Education_Career_Research_Lifestyle Dog_Behavior_Research_Academic_Life Global_Travel_Sustainable_Fashion_Design"
H3="--store-ratio 0.6 --chunk-input-tokens 1500 --summ-top-k 3 --summ-token-budget 16000"
V4="$H3 --sleep-version h2v4"
V2="$H3 --sleep-version h2v2"
run() { # $1=pasta do benchmark  $2=nome da execução ; resto = comando
  local d=$1 b=$2; shift 2
  if [ -f $E/$d/$b/metrics.json ]; then echo "skip $d/$b"; return; fi
  echo "start $d/$b $(date '+%F %T')"
  "$@" > $E/logs/${d}_$b.log 2>&1; echo "done $d/$b rc=$? $(date '+%F %T')"
}
EM() { echo python eval/run_emembench.py answer --seed $1 --difficulties -1 50 --baseline $2 --batch-size 1; }
ME() { echo python eval/run_dialog_bench.py --benchmark memeye --baseline $1 --n-per-task ${2:-0} --seed 0; }
MG() { echo python eval/run_dialog_bench.py --benchmark memgallery --baseline $1 --tasks "$2" --n-per-task ${3:-0} --seed 0; }

# ---------------- T1: teste primário (v4 vs H3 v2), rag e full
run memeye sleep_rag $(ME sleep_rag) $V4 --out $E/memeye
run memeye summ_rag  $(ME summ_rag)  $H3 --out $E/memeye
run memgallery sleep_rag $(MG sleep_rag "$MG4") $V4 --out $E/memgallery
run memgallery summ_rag  $(MG summ_rag "$MG4")  $H3 --out $E/memgallery
SONO_PREFILL_STEP_SIZE=512 run memgallery sleep_full $(MG sleep_full "$MG4") $V4 --out $E/memgallery
SONO_PREFILL_STEP_SIZE=512 run memgallery summ_full  $(MG summ_full "$MG4")  $H3 --out $E/memgallery
for S in 2 3 4; do
  run emembench_s$S sleep_rag $(EM $S sleep_rag) $V4 --out $E/emembench_s$S
  run emembench_s$S summ_rag  $(EM $S summ_rag)  $H3 --out $E/emembench_s$S
  run emembench_s$S sleep_full $(EM $S sleep_full) $V4 --out $E/emembench_s$S
  run emembench_s$S summ_full  $(EM $S summ_full)  $H3 --out $E/emembench_s$S
done
run memeye sleep_full $(ME sleep_full) $V4 --out $E/memeye
run memeye summ_full  $(ME summ_full)  $H3 --out $E/memeye
echo T1_DONE $(date '+%F %T')

# ---------------- T2: linhas de base da Fase 1
run memgallery dense_rag $(MG dense_rag "$MG4") --token-budget 32000 --out $E/memgallery
run memeye dense_rag $(ME dense_rag) --token-budget 32000 --out $E/memeye
for S in 2 3 4; do run emembench_s$S dense_rag $(EM $S dense_rag) --out $E/emembench_s$S; done
for S in 2 3 4; do run emembench_s$S full_context $(EM $S full_context) --out $E/emembench_s$S; done
run memeye full_context $(ME full_context 12) --token-budget 32000 --out $E/memeye
run memgallery full_context $(MG full_context "$MG4" 15) --token-budget 32000 --out $E/memgallery
echo T2_DONE $(date '+%F %T')

# ---------------- T3: opcional (H2 v2 rag; 4 tarefas novas do Mem-Gallery)
run memeye sleep_rag_h2v2 $(ME sleep_rag) $V2 --tag _h2v2 --out $E/memeye
run memgallery sleep_rag_h2v2 $(MG sleep_rag "$MG4") $V2 --answer-style short --tag _h2v2 --out $E/memgallery
for S in 2 3 4; do run emembench_s$S sleep_rag_h2v2 $(EM $S sleep_rag) $V2 --tag _h2v2 --out $E/emembench_s$S; done
run memgallery_x sleep_rag $(MG sleep_rag "$MGX") $V4 --out $E/memgallery_x
run memgallery_x summ_rag  $(MG summ_rag "$MGX")  $H3 --out $E/memgallery_x
run memgallery_x dense_rag $(MG dense_rag "$MGX") --token-budget 32000 --out $E/memgallery_x
SONO_PREFILL_STEP_SIZE=512 run memgallery_x sleep_full $(MG sleep_full "$MGX") $V4 --out $E/memgallery_x
SONO_PREFILL_STEP_SIZE=512 run memgallery_x summ_full  $(MG summ_full "$MGX")  $H3 --out $E/memgallery_x
echo T3_DONE $(date '+%F %T')
echo AMOSTRA_MAIOR_DONE $(date '+%F %T')
