#!/bin/bash
# O2 並行 L1 driver (排除 01 由 run_l1_all.sh 處理; 09→09b 串行)
set -u
cd "$(dirname "$0")/.." || exit 1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export PYTHONDONTWRITEBYTECODE=1
OUT=data/l1; mkdir -p "$OUT"
PY=/usr/bin/python3

one () {
  local n="$1"
  for r in 1 2; do
    timeout 1200 $PY "scripts/${n}.py" > "$OUT/${n}_r${r}.log" 2>&1
    echo "$?" > "$OUT/${n}_r${r}.rc"
  done
  if cmp -s "$OUT/${n}_r1.log" "$OUT/${n}_r2.log"; then
    echo "IDENTICAL $n $(cat "$OUT/${n}_r1.rc")/$(cat "$OUT/${n}_r2.rc")"
  else
    echo "***DIFF*** $n $(cat "$OUT/${n}_r1.rc")/$(cat "$OUT/${n}_r2.rc")"
  fi
}
export -f one
export OUT PY

# 並行組 (無寫檔衝突): 02,03,04,05,06,07,08,10,13,14,15
printf '%s\n' 02_antipode_scan 03_allsky_hotspots 04_fib_ladder_fit 05_verify \
  06_gain_restoration 07_wiener_filter 08_multiscale 10_hallucination_check \
  13_supplementary_verify 14_f7_foreground_diagnosis 15_f7_radial_profile \
  | xargs -P 4 -I{} bash -c 'one {}'

# 串行組 (09 → 09b 共用 cross_map_validation.txt)
one 09_cross_map
one 09b_save_results
echo "PARALLEL_DRIVER_DONE"