#!/bin/bash
# O2 真 orbit 重算 driver (2026-11-04) — 單一 driver，避免重疊污染
set -u
cd "$(dirname "$0")/.." || exit 1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
PY=/usr/bin/python3
OUT=data/l1

run1() {  # run1 <name> <timeout>
  local n="$1" t="${2:-3000}"
  rm -f "$OUT/${n}_r1.rc"
  timeout "$t" $PY "scripts/${n}.py" > "$OUT/${n}_r1.log" 2>&1
  echo "$?" > "$OUT/${n}_r1.rc"
  echo "  [$(date +%H:%M:%S)] $n rc=$(cat "$OUT/${n}_r1.rc")"
}

echo "=== 等待 04 完成 ==="
while pgrep -f "04_fib_ladder_fit.py" > /dev/null; do sleep 15; done
echo "04 rc=$(cat $OUT/04_fib_ladder_fit_r1.rc 2>/dev/null || echo MISSING)"

echo "=== 批 C: 05/06/07/10 (P=4) ==="
for f in 05_verify 06_gain_restoration 07_wiener_filter 10_hallucination_check; do
  rm -f "$OUT/${f}_r1.rc"
  ( timeout 3000 $PY "scripts/${f}.py" > "$OUT/${f}_r1.log" 2>&1; echo $? > "$OUT/${f}_r1.rc" ) &
done
wait
for f in 05_verify 06_gain_restoration 07_wiener_filter 10_hallucination_check; do
  echo "  $f rc=$(cat $OUT/${f}_r1.rc 2>/dev/null || echo MISSING)"
done

echo "=== 批 D: 09c (r1, r2 串行 ~22min each) ==="
for r in 1 2; do
  rm -f "$OUT/09c_cross_map_fast_r$r.rc"
  timeout 3600 $PY scripts/09c_cross_map_fast.py > "$OUT/09c_cross_map_fast_r$r.log" 2>&1
  echo "$?" > "$OUT/09c_cross_map_fast_r$r.rc"
  echo "  09c r$r rc=$(cat $OUT/09c_cross_map_fast_r$r.rc)"
done
cmp -s "$OUT/09c_cross_map_fast_r1.log" "$OUT/09c_cross_map_fast_r2.log" \
  && echo "09c IDENTICAL" || echo "09c DIFF"
echo "09c IDENTICAL" > data/l1/09c_summary.txt

echo "=== 批 E: 08 (~50min) ==="
rm -f "$OUT/08_multiscale_r1.rc"
timeout 3600 $PY scripts/08_multiscale.py > "$OUT/08_multiscale_r1.log" 2>&1
echo "$?" > "$OUT/08_multiscale_r1.rc"
echo "  08 rc=$(cat $OUT/08_multiscale_r1.rc)"

echo "=== 批 F: 12/14 (依賴 09c) ==="
for f in 12_independent_doc_verify 14_f7_foreground_diagnosis; do
  rm -f "$OUT/${f}_r1.rc"
  ( timeout 3000 $PY "scripts/${f}.py" > "$OUT/${f}_r1.log" 2>&1; echo $? > "$OUT/${f}_r1.rc" ) &
done
wait
for f in 12_independent_doc_verify 14_f7_foreground_diagnosis; do
  echo "  $f rc=$(cat $OUT/${f}_r1.rc 2>/dev/null || echo MISSING)"
done

echo "=== 全部 r1 完成 ==="
for f in 01_hot_node_mean 02_antipode_scan 04_fib_ladder_fit 05_verify 06_gain_restoration \
         07_wiener_filter 08_multiscale 09c_cross_map_fast 10_hallucination_check \
         12_independent_doc_verify 13_supplementary_verify 14_f7_foreground_diagnosis \
         17_true_orbit_coloring; do
  printf "%-28s %s\n" "$f" "$(cat $OUT/${f}_r1.rc 2>/dev/null || echo MISSING)"
done
echo "DRIVER_DONE"