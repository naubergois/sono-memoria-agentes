#!/usr/bin/env bash
# Espera o driver do T3 da amostra maior sair (ou AMOSTRA_MAIOR_DONE no log) e então roda run.sh.
# Uso: nohup caffeinate -i bash experiments/2026-12-14_ablacoes/launch.sh >> experiments/2026-12-14_ablacoes/logs/driver.log 2>&1 &
set -u
cd "$(dirname "$0")/../.."
L=experiments/2026-12-13_amostra_maior/logs/driver.log
echo "LAUNCHER pid $$ $(date '+%F %T')"
while pgrep -f "2026-12-13_amostra_maior/run.sh" > /dev/null; do
  if grep -q AMOSTRA_MAIOR_DONE $L && ! pgrep -f "eval/run_" > /dev/null; then break; fi
  echo "WAITING amostra_maior T3 ($(tail -1 $L)) $(date '+%F %T')"
  sleep 600
done
while pgrep -f "eval/run_(emembench|dialog_bench)" > /dev/null; do echo "WAITING inferência ainda ativa $(date '+%F %T')"; sleep 120; done
echo "START ablações $(date '+%F %T')"
bash experiments/2026-12-14_ablacoes/run.sh
