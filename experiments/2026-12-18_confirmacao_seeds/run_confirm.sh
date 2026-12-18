#!/usr/bin/env bash
# Rodada confirmatória da nova tese com seeds novas 5–8 do EMemBench (DESENHO-NOVA-TESE.md §10; PREREGISTRO.md nesta pasta).
# Aprovada pelo Nauber em 17/12/2026 23:28. NÃO foi lançada ao ser escrita; só lançar com ordem do dono.
# Mesmo padrão de ../2026-12-15_nova_tese/run_nt.sh: sequencial, nice -n 10, ≤ 2 threads, retomável (pula execução com metrics.json),
# aborta se houver outra inferência, SONO_DATA_ROOT = projeto principal. DRYRUN=1 só lista os comandos (não executa nem checa processos).
# Uso:   bash experiments/2026-12-18_confirmacao_seeds/run_confirm.sh [ALL|GEN|H3|RAG|FULL]
#   GEN : trajetórias e QA das seeds 5–8 (play com política aleatória semeada 0 + gen), sem VLM; pula seed que já tem log e QA
#   H3  : H3 v2 (summ_rag, summ_full) nas seeds 5–8, mesmos parâmetros da amostra maior
#   RAG : M1_h3, C1 e FULL em rag, seeds 5–8
#   FULL: C1 e FULL em full, seeds 5–8
#   ALL : GEN → H3 → RAG → FULL, nessa ordem (padrão)
set -u
STAGE="${1:-ALL}"
case "$STAGE" in ALL|GEN|H3|RAG|FULL) ;; *) echo "uso: $0 [ALL|GEN|H3|RAG|FULL]"; exit 2 ;; esac
cd "$(dirname "$0")/../.."
MAIN=/Users/naubergois/Projetos/sono-memoria-agentes
E=experiments/2026-12-18_confirmacao_seeds
SEEDS="5 6 7 8"
if [ "${DRYRUN:-0}" != 1 ]; then
  source $MAIN/.venv/bin/activate
  mkdir -p $E/logs
fi
for d in data models third_party; do [ -e $d ] || ln -s $MAIN/$d $d; done
export SONO_DATA_ROOT=$MAIN
export TOKENIZERS_PARALLELISM=false HF_HUB_OFFLINE=1
export OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 VECLIB_MAXIMUM_THREADS=2 OPENBLAS_NUM_THREADS=2 NUMEXPR_NUM_THREADS=2 MLX_NUM_THREADS=2 TORCH_NUM_THREADS=2 RAYON_NUM_THREADS=2
if [ "${DRYRUN:-0}" != 1 ] && pgrep -f "eval/run_(emembench|dialog_bench)|run_modelos_unidades_ouro|benchmark-caatinga-cerrado-gfm|mlx_vlm" > /dev/null; then
  echo "ABORT: outra inferência ativa $(date '+%F %T')"; pgrep -fl "eval/run_|run_modelos|benchmark-caatinga|mlx_vlm"; exit 1; fi
H3="--store-ratio 0.6 --chunk-input-tokens 1500 --summ-top-k 3 --summ-token-budget 16000"
RAW=$MAIN/data/raw/emembench

nt_args() {
  case "$1" in
    C1)     echo "--nt-mechs= --nt-notes idx" ;;
    FULL)   echo "--nt-mechs m1,m2,m3,m4 --nt-notes idx" ;;
    M1_h3)  echo "--nt-mechs m1 --nt-notes h3" ;;
    *) echo "sistema desconhecido: $1" >&2; return 1 ;;
  esac
}
run() { # $1=pasta (emembench_sS)  $2=nome da execução  ; resto = comando
  local d=$1 b=$2; shift 2
  if [ "${DRYRUN:-0}" = 1 ]; then echo "[dry] $d/$b :: $*"; return; fi
  if [ -f $E/$d/$b/metrics.json ]; then echo "skip $d/$b"; return; fi
  echo "start $d/$b $(date '+%F %T')"
  nice -n 10 "$@" > $E/logs/${d}_$b.log 2>&1; local rc=$?
  echo "done $d/$b rc=$rc $(date '+%F %T')"
  if [ $rc -ne 0 ] || [ ! -f $E/$d/$b/metrics.json ]; then echo "ABORT: $d/$b falhou (rc=$rc) $(date '+%F %T')"; exit 1; fi
}
gen() { # trajetória + QA; sem VLM
  local S=$1
  if [ "${DRYRUN:-0}" = 1 ]; then
    echo "[dry] gen seed$S :: python eval/run_emembench.py play --seed $S --policy-seed 0 --steps 200   (pulado se $RAW/log/seed$S já existir)"
    echo "[dry] gen seed$S :: python eval/run_emembench.py gen --seed $S --difficulties -1 50"
    return; fi
  if [ -d $RAW/log/seed$S ]; then echo "skip play seed$S (log existe)"; else
    echo "start play seed$S $(date '+%F %T')"; nice -n 10 python eval/run_emembench.py play --seed $S --policy-seed 0 --steps 200 > $E/logs/gen_seed${S}_play.log 2>&1
    rc=$?; echo "done play seed$S rc=$rc $(date '+%F %T')"; [ $rc -eq 0 ] || { echo "ABORT: play seed$S"; exit 1; }; fi
  local run; run=$(ls -td $RAW/log/seed$S/*/ | head -1)
  if [ -f "$RAW/generated_qa/seed$S/$(basename "$run")/DIF_-1/qa.jsonl" ] && [ -f "$RAW/generated_qa/seed$S/$(basename "$run")/DIF_50/qa.jsonl" ]; then
    echo "skip gen seed$S (QA existe)"; else
    echo "start gen seed$S $(date '+%F %T')"; nice -n 10 python eval/run_emembench.py gen --seed $S --difficulties -1 50 > $E/logs/gen_seed${S}_gen.log 2>&1
    rc=$?; echo "done gen seed$S rc=$rc $(date '+%F %T')"; [ $rc -eq 0 ] || { echo "ABORT: gen seed$S"; exit 1; }; fi
}
h3() { for S in $SEEDS; do for m in summ_rag summ_full; do
  run emembench_s$S $m python eval/run_emembench.py answer --seed $S --difficulties -1 50 --baseline $m --batch-size 1 $H3 --out $E/emembench_s$S
done; done; }
nt() { # $1=sistema $2=rag|full
  local sys=$1 mode=$2 a; a=$(nt_args "$sys") || exit 1
  for S in $SEEDS; do
    run emembench_s$S nt_${mode}_$sys python eval/run_emembench.py answer --seed $S --difficulties -1 50 --baseline nt_$mode --batch-size 1 $a --tag _$sys $H3 --out $E/emembench_s$S
  done
}
case "$STAGE" in
  GEN)  for S in $SEEDS; do gen $S; done ;;
  H3)   h3 ;;
  RAG)  for s in M1_h3 C1 FULL; do nt $s rag; done ;;
  FULL) for s in C1 FULL; do nt $s full; done ;;
  ALL)  for S in $SEEDS; do gen $S; done
        h3
        for s in M1_h3 C1 FULL; do nt $s rag; done
        for s in C1 FULL; do nt $s full; done ;;
esac
[ "${DRYRUN:-0}" = 1 ] && echo "[dry] fim ($STAGE)" || echo "CONFIRM_${STAGE}_DONE $(date '+%F %T')"
