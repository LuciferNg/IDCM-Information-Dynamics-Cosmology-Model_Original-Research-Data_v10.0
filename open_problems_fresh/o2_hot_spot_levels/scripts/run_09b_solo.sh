#!/bin/bash
# O2 09b 單一 driver（唯一 producer of cross_map_validation.txt）
set -u
cd "$(dirname "$0")/.." || exit 1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
rm -f data/l1/09b_save_results_r*.log data/l1/09b_save_results_r*.rc
: > data/cross_map_validation.txt
for r in 1 2; do
  timeout 4200 /usr/bin/python3 scripts/09b_save_results.py > "data/l1/09b_save_results_r${r}.log" 2>&1
  echo "$?" > "data/l1/09b_save_results_r${r}.rc"
done
a=$(cat data/l1/09b_save_results_r1.rc); b=$(cat data/l1/09b_save_results_r2.rc)
if cmp -s data/l1/09b_save_results_r1.log data/l1/09b_save_results_r2.log; then s=IDENTICAL; else s=DIFF; fi
echo "09b rc=${a}/${b} ${s} size=$(stat -c%s data/cross_map_validation.txt)" > data/l1/09b_summary.txt
echo "09B_DRIVER_DONE"