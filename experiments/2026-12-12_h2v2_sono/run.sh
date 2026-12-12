#!/usr/bin/env bash
# H2 v2 (separação de padrões por sessão + linhas-chave determinísticas + vizinho da mesma sessão), orçamento H3 v2.
# Retomável: pula execuções com metrics.json.
# Uso: nohup caffeinate -i bash experiments/2026-12-12_h2v2_sono/run.sh > experiments/2026-12-12_h2v2_sono/logs/driver.log 2>&1 &
set -u
cd "$(dirname "$0")/../.."
source .venv/bin/activate
E=experiments/2026-12-12_h2v2_sono
mkdir -p $E/logs
export TOKENIZERS_PARALLELISM=false HF_HUB_OFFLINE=1
MG_TASKS="Academic_Animal_Pet_Research_Life Fashion_Personal_Care_Lifestyle_Shopping Home_Repair_Maintenance_Cleaning Landscape_Travel_Architecture_Nature"
B="--store-ratio 0.6 --chunk-input-tokens 1500 --summ-top-k 3 --summ-token-budget 16000 --sleep-version h2v2"
run() { # $1=bench dir  $2=run name ; resto = comando
  local d=$1 b=$2; shift 2
  if [ -f $E/$d/$b/metrics.json ]; then echo "skip $d/$b"; return; fi
  echo "start $d/$b $(date '+%F %T')"
  "$@" > $E/logs/${d}_$b.log 2>&1; echo "done $d/$b rc=$? $(date '+%F %T')"
}
# variante principal: separação por sessão
run emembench sleep_rag python eval/run_emembench.py answer --seed 1 --difficulties -1 50 --baseline sleep_rag --batch-size 1 $B --out $E/emembench
run memeye sleep_rag python eval/run_dialog_bench.py --benchmark memeye --baseline sleep_rag --n-per-task 4 --seed 0 $B --out $E/memeye
run memgallery sleep_rag python eval/run_dialog_bench.py --benchmark memgallery --baseline sleep_rag --tasks $MG_TASKS --n-per-task 10 --seed 0 $B --answer-style short --out $E/memgallery
run emembench sleep_full python eval/run_emembench.py answer --seed 1 --difficulties -1 50 --baseline sleep_full --batch-size 1 $B --out $E/emembench
run memeye sleep_full python eval/run_dialog_bench.py --benchmark memeye --baseline sleep_full --n-per-task 4 --seed 0 $B --out $E/memeye
SONO_PREFILL_STEP_SIZE=512 run memgallery sleep_full python eval/run_dialog_bench.py --benchmark memgallery --baseline sleep_full --tasks $MG_TASKS --n-per-task 10 --seed 0 $B --answer-style short --out $E/memgallery
# ablação pequena: protótipos entre sessões com linhas rotuladas por sessão+data (só rag, MemEye e Mem-Gallery)
run memeye sleep_rag_label python eval/run_dialog_bench.py --benchmark memeye --baseline sleep_rag --n-per-task 4 --seed 0 $B --sleep-separation label --tag _label --out $E/memeye
run memgallery sleep_rag_label python eval/run_dialog_bench.py --benchmark memgallery --baseline sleep_rag --tasks $MG_TASKS --n-per-task 10 --seed 0 $B --sleep-separation label --answer-style short --tag _label --out $E/memgallery
# controle do prompt curto: H2 v2 sem a dica de resposta curta (Mem-Gallery rag), para separar efeito de memória e de prompt
run memgallery sleep_rag_defaultprompt python eval/run_dialog_bench.py --benchmark memgallery --baseline sleep_rag --tasks $MG_TASKS --n-per-task 10 --seed 0 $B --tag _defaultprompt --out $E/memgallery
echo H2V2_DONE $(date '+%F %T')
