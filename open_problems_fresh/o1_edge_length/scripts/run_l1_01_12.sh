#!/bin/bash
# O1 L1 補跑: 01-12 ×2 → data/l1/*_r1.out / *_r2.out
set -u
cd "$(dirname "$0")/.." || exit 1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export PYTHONDONTWRITEBYTECODE=1
OUT=data/l1
mkdir -p "$OUT"
PY=/usr/bin/python3
FAIL=0
for n in 01_edge_measure 02_formula_search 03_seed_dependence 04_rotation_test 05_exact_formula 06_group_theory 07_edge_formula_verify 08_verify_closure 09_delta_formula 10_delta_group_word 11_audit_fix_theta_field 12_audit_independent; do
  for run in 1 2; do
    timeout 600 $PY "scripts/${n}.py" > "$OUT/${n}_r${run}.out" 2>&1
    rc=$?
    echo "rc=$rc $n r$run"
    [ "$rc" -ne 0 ] && FAIL=1
  done
  if cmp -s "$OUT/${n}_r1.out" "$OUT/${n}_r2.out"; then
    echo "  IDENTICAL $n"
  else
    echo "  *** DIFF $n ***"; FAIL=1
  fi
done
echo "O1_L1_FAIL=$FAIL"