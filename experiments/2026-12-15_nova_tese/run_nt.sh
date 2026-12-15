#!/usr/bin/env bash
# Rodada da nova tese (DESENHO-NOVA-TESE.md §6-§8). NÃO foi lançada ao ser escrita; só lançar com ordem do dono.
# Sequencial (uma etapa por vez), nice -n 10, ≤ 2 threads, retomável (pula execução com metrics.json), aborta se houver outra inferência.
# Uso:   bash experiments/2026-12-15_nova_tese/run_nt.sh <ETAPA>
#   T1    : controles C0, C1 e FULL em rag (MemEye, Mem-Gallery, EMemBench s1-4) + EMemBench full de C1 e FULL   (primário)
#   M1H3  : M1_h3 (notas da H3 v2) em rag nos 3 benchmarks (barato; roda sempre)
#   T2    : isolados M1_leve, M3 (3 benchmarks rag); M2 e M4 (EMemBench rag+full); C0 full EMemBench    [condicional, §6]
#   T3    : leave-one-out FULL-M1, FULL-M3 (3 benchmarks rag); FULL-M2, FULL-M4 (EMemBench rag)       [condicional, §6]
#   T4    : ablações exploratórias dentro de cada mecanismo                                          [condicional, §6]
#   (DRYRUN=1 bash run_nt.sh ETAPA apenas lista os comandos, sem executar nem checar processos)
#   FULLB : MemEye e Mem-Gallery em modo full para FULL e C1 (só se o primário for promissor)
# Em T2/T3/T4 e FULLB: decidir as condicionais do §6 ANTES (se FULL e C1 forem piores/equivalentes à H3 v2 nos 3 benchmarks, T3/T4 não rodam).
# Nenhuma etapa lança a seguinte; o encadeamento é decisão do dono.
set -u
STAGE="${1:-}"
[ -n "$STAGE" ] || { echo "uso: $0 {T1|M1H3|T2|T3|T4|FULLB}"; exit 2; }
cd "$(dirname "$0")/../.."
MAIN=/Users/naubergois/Projetos/sono-memoria-agentes
source $MAIN/.venv/bin/activate
E=experiments/2026-12-15_nova_tese
mkdir -p $E/logs
# código desta worktree; dados, modelos e caches do projeto principal (chaves de cache com o MESMO caminho absoluto das rodadas da H3 v2)
for d in data models third_party; do [ -e $d ] || ln -s $MAIN/$d $d; done
export SONO_DATA_ROOT=$MAIN
export TOKENIZERS_PARALLELISM=false HF_HUB_OFFLINE=1
export OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 VECLIB_MAXIMUM_THREADS=2 OPENBLAS_NUM_THREADS=2 NUMEXPR_NUM_THREADS=2 MLX_NUM_THREADS=2 TORCH_NUM_THREADS=2 RAYON_NUM_THREADS=2
if [ "${DRYRUN:-0}" != 1 ] && pgrep -f "eval/run_(emembench|dialog_bench)|run_modelos_unidades_ouro|benchmark-caatinga-cerrado-gfm|mlx_vlm" > /dev/null; then
  echo "ABORT: outra inferência ativa $(date '+%F %T')"; pgrep -fl "eval/run_|run_modelos|benchmark-caatinga|mlx_vlm"; exit 1; fi
MG4="Academic_Animal_Pet_Research_Life Fashion_Personal_Care_Lifestyle_Shopping Home_Repair_Maintenance_Cleaning Landscape_Travel_Architecture_Nature"
H3="--store-ratio 0.6 --chunk-input-tokens 1500 --summ-top-k 3 --summ-token-budget 16000"

# sistema -> "--nt-mechs M --nt-notes N [--nt-flags F]"  (nomes e famílias de notas: DESENHO §6)
nt_args() {
  case "$1" in
    C0)       echo "--nt-mechs= --nt-notes leve" ;;
    C1)       echo "--nt-mechs= --nt-notes idx" ;;
    FULL)     echo "--nt-mechs m1,m2,m3,m4 --nt-notes idx" ;;
    M1_h3)    echo "--nt-mechs m1 --nt-notes h3" ;;
    M1_leve)  echo "--nt-mechs m1 --nt-notes leve" ;;
    M2)       echo "--nt-mechs m2 --nt-notes leve" ;;
    M4)       echo "--nt-mechs m4 --nt-notes leve" ;;
    M3)       echo "--nt-mechs m3 --nt-notes idx" ;;
    FULL-M1)  echo "--nt-mechs m2,m3,m4 --nt-notes idx" ;;
    FULL-M2)  echo "--nt-mechs m1,m3,m4 --nt-notes idx" ;;
    FULL-M3)  echo "--nt-mechs m1,m2,m4 --nt-notes idx" ;;   # sem M3 o arquivo não existe; notas idx continuam (mesma família)
    FULL-M4)  echo "--nt-mechs m1,m2,m3 --nt-notes idx" ;;
    # --- T4 (exploratório)
    M1_norerank)  echo "--nt-mechs m1 --nt-notes leve --nt-flags m1_rerank=0" ;;
    M1_nopass)    echo "--nt-mechs m1 --nt-notes leve --nt-flags m1_passages=0" ;;
    M1_gate)      echo "--nt-mechs m1 --nt-notes leve --nt-flags m1_gate=1" ;;
    M1_noid)      echo "--nt-mechs m1 --nt-notes leve --nt-flags m1_idboost=0" ;;
    M1_relorder)  echo "--nt-mechs m1 --nt-notes leve --nt-flags m1_order=relevance" ;;
    M2_static)    echo "--nt-mechs m2 --nt-notes leve --nt-flags m2_mode=static_v5" ;;
    M2_placebo)   echo "--nt-mechs m2 --nt-notes leve --nt-flags m2_mode=placebo" ;;
    M3_text)      echo "--nt-mechs m3 --nt-notes idx --nt-flags m3_images=0" ;;
    M3_img)       echo "--nt-mechs m3 --nt-notes idx --nt-flags m3_text=0" ;;
    M3_unlim)     echo "--nt-mechs m3 --nt-notes idx --nt-flags m3_unlimited=1" ;;
    M4_hidden)    echo "--nt-mechs m4 --nt-notes leve --nt-flags m4_visible=0" ;;
    M4_shuffle)   echo "--nt-mechs m4 --nt-notes leve --nt-flags m4_shuffle=1" ;;
    *) echo "sistema desconhecido: $1" >&2; return 1 ;;
  esac
}
run() { # $1=pasta do benchmark  $2=nome da execução (nt_rag_SISTEMA)  ; resto = comando (sequencial)
  local d=$1 b=$2; shift 2
  if [ "${DRYRUN:-0}" = 1 ]; then echo "[dry] $d/$b :: $*" | cut -c1-330; return; fi
  if [ -f $E/$d/$b/metrics.json ]; then echo "skip $d/$b"; return; fi
  echo "start $d/$b $(date '+%F %T')"
  nice -n 10 "$@" > $E/logs/${d}_$b.log 2>&1; echo "done $d/$b rc=$? $(date '+%F %T')"
}
# $1=sistema $2=rag|full $3..=benchmarks (me mg em)
go() {
  local sys=$1 mode=$2; shift 2; local a; a=$(nt_args "$sys") || exit 1
  local base=nt_$mode tag=_$sys b
  for b in "$@"; do
    case $b in
      me) run memeye ${base}$tag python eval/run_dialog_bench.py --benchmark memeye --baseline $base $a --tag $tag --n-per-task 0 --seed 0 $H3 --out $E/memeye ;;
      mg) if [ $mode = full ]; then export SONO_PREFILL_STEP_SIZE=512; fi
          run memgallery ${base}$tag python eval/run_dialog_bench.py --benchmark memgallery --baseline $base $a --tag $tag --tasks $MG4 --n-per-task 0 --seed 0 $H3 --out $E/memgallery
          unset SONO_PREFILL_STEP_SIZE ;;
      em) for S in 1 2 3 4; do
            run emembench_s$S ${base}$tag python eval/run_emembench.py answer --seed $S --difficulties -1 50 --baseline $base --batch-size 1 $a --tag $tag $H3 --out $E/emembench_s$S
          done ;;
    esac
  done
}
case "$STAGE" in
  T1)   # C0 e C1 constroem N_leve e N_idx (consolidação); depois FULL; depois o full de EMemBench de C1 e FULL
        for s in C0 C1 FULL; do go $s rag me mg em; done
        echo RAG_DONE $(date '+%F %T')
        for s in C1 FULL; do go $s full em; done
        echo T1_DONE $(date '+%F %T') ;;
  M1H3) go M1_h3 rag me mg em; echo M1H3_DONE $(date '+%F %T') ;;
  T2)   go M1_leve rag me mg em; go M3 rag me mg em
        for s in M2 M4; do go $s rag em; go $s full em; done
        go C0 full em; echo T2_DONE $(date '+%F %T') ;;
  T3)   for s in FULL-M1 FULL-M3; do go $s rag me mg em; done
        for s in FULL-M2 FULL-M4; do go $s rag em; done
        echo T3_DONE $(date '+%F %T') ;;
  T4)   for s in M1_norerank M1_nopass M1_gate M1_noid M1_relorder; do go $s rag me mg em; done
        for s in M2_static M2_placebo M4_hidden M4_shuffle; do go $s rag em; done
        for s in M3_text M3_img M3_unlim; do go $s rag me mg em; done
        echo T4_DONE $(date '+%F %T') ;;
  FULLB) for s in FULL C1; do go $s full mg me; done; echo FULLB_DONE $(date '+%F %T') ;;
  *) echo "etapa desconhecida: $STAGE"; exit 2 ;;
esac
