#!/bin/bash
# O2 14/15 重跑 ×2 (路徑修復後)
set -u
cd "$(dirname "$0")/.." || exit 1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export PYTHONDONTWRITEBYTECODE=1
PY=/usr/bin/python3
for f in 14_f7_foreground_diagnosis 15_f7_radial_profile; do
  for r in 1 2; do
    timeout 1500 $PY "scripts/${f}.py" > "data/l1/${f}_r${r}.log" 2>&1
    echo "$?" > "data/l1/${f}_r${r}.rc"
    echo "done $f r$r rc=$(cat data/l1/${f}_r${r}.rc)"
  done
  if cmp -s "data/l1/${f}_r1.log" "data/l1/${f}_r2.log"; then
    echo "IDENTICAL $f"
  else
    echo "***DIFF*** $f"
  fi
done
echo "F7_RERUN_DONE"