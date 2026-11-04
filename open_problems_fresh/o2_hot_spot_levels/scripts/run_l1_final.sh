#!/bin/bash
# O2 最終 L1 driver — 清理後重跑未完成支 (06,08,10,14,15 ×2 + 09→09b)
set -u
cd "$(dirname "$0")/.." || exit 1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export PYTHONDONTWRITEBYTECODE=1
PY=/usr/bin/python3
OUT=data/l1; mkdir -p "$OUT"

one () {
  local n="$1"
  for r in 1 2; do
    timeout 3000 $PY "scripts/${n}.py" > "$OUT/${n}_r${r}.log" 2>&1
    echo "$?" > "$OUT/${n}_r${r}.rc"
  done
  if cmp -s "$OUT/${n}_r1.log" "$OUT/${n}_r2.log"; then
    echo "IDENTICAL $n rc=$(cat "$OUT/${n}_r1.rc")/$(cat "$OUT/${n}_r2.rc")"
  else
    echo "***DIFF*** $n rc=$(cat "$OUT/${n}_r1.rc")/$(cat "$OUT/${n}_r2.rc")"
  fi
}
export -f one; export OUT PY

printf '%s\n' 06_gain_restoration 14_f7_foreground_diagnosis 15_f7_radial_profile 08_multiscale 10_hallucination_check \
  | xargs -P 2 -I{} bash -c 'one {}'

one 09_cross_map
one 09b_save_results
echo "FINAL_L1_DONE"