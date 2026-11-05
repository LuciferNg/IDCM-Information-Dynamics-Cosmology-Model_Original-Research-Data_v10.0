#!/bin/bash
# O2 真 orbit 重算 driver #2 (2026-11-04) — 補 r2 + 10/11 全跑
set -u
cd "$(dirname "$0")/.." || exit 1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
PY=/usr/bin/python3
OUT=data/l1

echo "=== 等 driver#1 (批 F 12/14) 完成 ==="
while pgrep -f "run_true_orbit_all.sh" > /dev/null; do sleep 15; done

run() {  # run <name> <round> <timeout>
  local n="$1" r="$2" t="${3:-3000}"
  rm -f "$OUT/${n}_r${r}.rc" "$OUT/${n}_r${r}.log"
  timeout "$t" $PY "scripts/${n}.py" > "$OUT/${n}_r${r}.log" 2>&1
  echo "$?" > "$OUT/${n}_r${r}.rc"
  echo "  [$(date +%H:%M:%S)] $n r$r rc=$(cat "$OUT/${n}_r${r}.rc")"
}

echo "=== 快支 r1/r2 (11, 13) ==="
for r in 1 2; do run 11_crossdoc_consistency $r 1200; done
for r in 1 2; do run 13_supplementary_verify $r 3000; done

echo "=== 08 r2 (~50min) ==="
run 08_multiscale 2 3600

echo "=== 12/14 r2 ==="
for r in 2; do run 12_independent_doc_verify $r 1800; run 14_f7_foreground_diagnosis $r 3000; done

echo "=== 10 r1/r2 (~50min each) ==="
for r in 1 2; do run 10_hallucination_check $r 7200; done

echo "=== 全部 cmp ==="
for f in 01_hot_node_mean 02_antipode_scan 04_fib_ladder_fit 05_verify 06_gain_restoration \
         07_wiener_filter 08_multiscale 09c_cross_map_fast 10_hallucination_check \
         11_crossdoc_consistency 12_independent_doc_verify 13_supplementary_verify \
         14_f7_foreground_diagnosis 17_true_orbit_coloring 18_crosscheck_coloring_vs_p4; do
  a="$OUT/${f}_r1.log"; b="$OUT/${f}_r2.log"
  ra=$(cat "$OUT/${f}_r1.rc" 2>/dev/null || echo M); rb=$(cat "$OUT/${f}_r2.rc" 2>/dev/null || echo M)
  if [ -f "$a" ] && [ -f "$b" ]; then
    if cmp -s "$a" "$b"; then v="IDENTICAL"; else v="DIFF"; fi
  else v="MISSING"; fi
  printf "%-32s r1=%-4s r2=%-4s %s\n" "$f" "$ra" "$rb" "$v"
done
echo "DRIVER2_DONE"