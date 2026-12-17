#!/usr/bin/env bash
# Etapas seguintes da T1, aprovadas pelo Nauber em 15/12 22:11. Sequencial; para se uma etapa falhar.
set -u
cd "$(dirname "$0")"
for s in M1H3 T2 T3 T4 FULLB; do
  echo "CHAIN start $s $(date '+%F %T')"
  bash run_nt.sh "$s"
  rc=$?
  echo "CHAIN done $s rc=$rc $(date '+%F %T')"
  if [ $rc -ne 0 ]; then echo "CHAIN abort $s rc=$rc $(date '+%F %T')"; exit $rc; fi
done
echo "CHAIN_ALL_DONE $(date '+%F %T')"
