#!/usr/bin/env bash
# Replicação da nova tese com um segundo VLM local leve em 4 bits (mlx-community/gemma-3-4b-it-4bit).
# Pré-registro: PREREGISTRO_VLM2.md (nesta pasta). Replicação aprovada pelo Nauber em 18/12/2026 07:58 para depois da análise das seeds 5–8.
# NÃO foi lançada ao ser escrita e o modelo NÃO foi baixado; só lançar com ordem do dono e depois de baixar o modelo.
# Mesmo padrão de ../2026-12-15_nova_tese/run_nt.sh e ../2026-12-18_confirmacao_seeds/run_confirm.sh:
# sequencial, nice -n 10, ≤ 2 threads, retomável (pula execução com metrics.json), aborta se houver outra inferência e se uma execução falhar.
# DRYRUN=1 só lista os comandos (não executa, não cria pastas, não checa processos nem modelo).
# Uso:   bash experiments/2026-12-18_replicacao_vlm2/run_vlm2.sh [ALL|H3|RAG|FULL]
#   H3  : H3 v2 do novo modelo (summ_rag nos 3 benchmarks; summ_full no EMemBench s1–4), gerada antes dos sistemas NT
#   RAG : M1_h3, C1 e FULL em rag nos 3 benchmarks (EMemBench s1–4)
#   FULL: FULL em full no EMemBench s1–4
#   ALL : H3 → RAG → FULL (padrão)
#
# Isolamento de cache (sem editar código): a chave do cache de legendas (src/sono/memory.py) NÃO inclui o modelo.
# Com SONO_DATA_ROOT = projeto principal, o novo modelo leria as legendas do Qwen. Por isso a rodada usa um DROOT próprio
# (VLM2_ROOT), com data/raw -> dados do projeto principal e models/{all-MiniLM-L6-v2,siglip2-base-patch16-384} -> modelos do
# projeto principal. Os caminhos absolutos das imagens mudam, então as legendas, as notas da H3 (summaries_v2) e as notas NT
# (nt_notes) são geradas pelo novo modelo. As notas já incluem o caminho do modelo na chave; as legendas, não.
set -u
STAGE="${1:-ALL}"
case "$STAGE" in ALL|H3|RAG|FULL) ;; *) echo "uso: $0 [ALL|H3|RAG|FULL]"; exit 2 ;; esac
cd "$(dirname "$0")/../.."
MAIN=/Users/naubergois/Projetos/sono-memoria-agentes
E=experiments/2026-12-18_replicacao_vlm2
VLM2_ROOT="${VLM2_ROOT:-/Users/naubergois/Projetos/sono-memoria-agentes-vlm2}"
MODEL="${MODEL:-$VLM2_ROOT/models/gemma-3-4b-it-4bit}"
MG4="Academic_Animal_Pet_Research_Life Fashion_Personal_Care_Lifestyle_Shopping Home_Repair_Maintenance_Cleaning Landscape_Travel_Architecture_Nature"
H3P="--store-ratio 0.6 --chunk-input-tokens 1500 --summ-top-k 3 --summ-token-budget 16000"

if [ "${DRYRUN:-0}" != 1 ]; then
  source $MAIN/.venv/bin/activate
  mkdir -p $E/logs
  [ -f "$MODEL/config.json" ] || { echo "ABORT: modelo não encontrado em $MODEL (baixar antes, com ordem do dono)"; exit 1; }
  mkdir -p $VLM2_ROOT/data/cache $VLM2_ROOT/models
  [ -e $VLM2_ROOT/data/raw ] || ln -s $MAIN/data/raw $VLM2_ROOT/data/raw
  for m in all-MiniLM-L6-v2 siglip2-base-patch16-384; do [ -e $VLM2_ROOT/models/$m ] || ln -s $MAIN/models/$m $VLM2_ROOT/models/$m; done
  [ -L $VLM2_ROOT/data/raw ] || { echo "ABORT: $VLM2_ROOT/data/raw precisa ser link para os dados do projeto principal"; exit 1; }
fi
export SONO_DATA_ROOT=$VLM2_ROOT
export TOKENIZERS_PARALLELISM=false HF_HUB_OFFLINE=1
export OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 VECLIB_MAXIMUM_THREADS=2 OPENBLAS_NUM_THREADS=2 NUMEXPR_NUM_THREADS=2 MLX_NUM_THREADS=2 TORCH_NUM_THREADS=2 RAYON_NUM_THREADS=2
if [ "${DRYRUN:-0}" != 1 ] && pgrep -f "eval/run_(emembench|dialog_bench)|run_modelos_unidades_ouro|benchmark-caatinga-cerrado-gfm|mlx_vlm" > /dev/null; then
  echo "ABORT: outra inferência ativa $(date '+%F %T')"; pgrep -fl "eval/run_|run_modelos|benchmark-caatinga|mlx_vlm"; exit 1; fi

nt_args() {
  case "$1" in
    C1)     echo "--nt-mechs= --nt-notes idx" ;;
    FULL)   echo "--nt-mechs m1,m2,m3,m4 --nt-notes idx" ;;
    M1_h3)  echo "--nt-mechs m1 --nt-notes h3" ;;
    *) echo "sistema desconhecido: $1" >&2; return 1 ;;
  esac
}
run() { # $1=pasta do benchmark  $2=nome da execução  ; resto = comando
  local d=$1 b=$2; shift 2
  if [ "${DRYRUN:-0}" = 1 ]; then echo "[dry] $d/$b :: $*"; return; fi
  if [ -f $E/$d/$b/metrics.json ]; then echo "skip $d/$b"; return; fi
  echo "start $d/$b $(date '+%F %T')"
  nice -n 10 "$@" > $E/logs/${d}_$b.log 2>&1; local rc=$?
  echo "done $d/$b rc=$rc $(date '+%F %T')"
  if [ $rc -ne 0 ] || [ ! -f $E/$d/$b/metrics.json ]; then echo "ABORT: $d/$b falhou (rc=$rc) $(date '+%F %T')"; exit 1; fi
}
me() { run memeye $1 python eval/run_dialog_bench.py --benchmark memeye --baseline $2 $3 $4 --n-per-task 0 --seed 0 $H3P --model "$MODEL" --out $E/memeye; }
mg() { run memgallery $1 python eval/run_dialog_bench.py --benchmark memgallery --baseline $2 $3 $4 --tasks $MG4 --n-per-task 0 --seed 0 $H3P --model "$MODEL" --out $E/memgallery; }
em() { for S in 1 2 3 4; do
  run emembench_s$S $1 python eval/run_emembench.py answer --seed $S --difficulties -1 50 --baseline $2 --batch-size 1 $3 $4 $H3P --model "$MODEL" --out $E/emembench_s$S
done; }
nt() { # $1=sistema $2=rag|full
  local a; a=$(nt_args "$1") || exit 1
  me nt_$2_$1 nt_$2 "$a" "--tag _$1"; mg nt_$2_$1 nt_$2 "$a" "--tag _$1"; em nt_$2_$1 nt_$2 "$a" "--tag _$1"
}
h3() {
  me summ_rag summ_rag "" ""; mg summ_rag summ_rag "" ""; em summ_rag summ_rag "" ""
  em summ_full summ_full "" ""
}
case "$STAGE" in
  H3)   h3 ;;
  RAG)  for s in M1_h3 C1 FULL; do nt $s rag; done ;;
  FULL) a=$(nt_args FULL); em nt_full_FULL nt_full "$a" "--tag _FULL" ;;
  ALL)  h3; for s in M1_h3 C1 FULL; do nt $s rag; done; a=$(nt_args FULL); em nt_full_FULL nt_full "$a" "--tag _FULL" ;;
esac
[ "${DRYRUN:-0}" = 1 ] && echo "[dry] fim ($STAGE)" || echo "VLM2_${STAGE}_DONE $(date '+%F %T')"
