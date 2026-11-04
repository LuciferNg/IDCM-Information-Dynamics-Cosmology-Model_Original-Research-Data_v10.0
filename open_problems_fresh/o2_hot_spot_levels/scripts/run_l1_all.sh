#!/bin/bash
# O2 L1 driver: 跑全部 scripts 兩次，記錄 stdout + rc
# 用法: bash scripts/run_l1_all.sh
set -u
cd "$(dirname "$0")/.." || exit 1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export PYTHONDONTWRITEBYTECODE=1
OUT=data/l1
mkdir -p "$OUT"
PY=/usr/bin/python3
FAIL=0
for f in scripts/[0-9][0-9]*_*.py; do
  b=$(basename "$f" .py)
  case "$b" in 11_crossdoc*|12_independent*|13_supplementary*) : ;; esac
  for run in 1 2; do
    log="$OUT/${b}_r${run}.log"
    timeout 900 $PY "$f" > "$log" 2>&1
    rc=$?
    echo "$rc" > "$OUT/${b}_r${run}.rc"
    echo "rc=$rc  $b run$run"
    [ "$rc" -ne 0 ] && FAIL=1
  done
  if cmp -s "$OUT/${b}_r1.log" "$OUT/${b}_r2.log"; then
    echo "  IDENTICAL $b"
  else
    echo "  *** DIFF $b ***"
    FAIL=1
  fi
done
echo "L1_DRIVER_FAIL=$FAIL"