#!/bin/bash
# run_rid_restore.sh — 2026-11-06 RID 回歸：正典 L1 全支 ×2 byte-identical
# 單一 driver 寫單一 log；每支 script 獨立 r1/r2，cmp 判 byte-identical
set -u
cd /home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh/o2_hot_spot_levels || exit 1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
L1=data/l1; mkdir -p $L1
LOG=data/run_rid_restore_driver.log
: > "$LOG"
say(){ echo "[$(date +%H:%M:%S)] $*" | tee -a "$LOG"; }

run(){
  s=$1; r=$2; to=${3:-7200}
  rm -f "$L1/${s}_r$r.log" "$L1/${s}_r$r.rc"
  timeout "$to" /usr/bin/python3 "scripts/${s}.py" > "$L1/${s}_r$r.log" 2>&1
  echo $? > "$L1/${s}_r$r.rc"
  echo "[$(date +%H:%M:%S)] $s r$r rc=$(cat $L1/${s}_r$r.rc) lines=$(wc -l < $L1/${s}_r$r.log)" >> "$LOG"
}

say "=== PHASE 1: 快支 r1+r2 序列（01 02 04 05 06 07 11 12 13 14 03）==="
for s in 01_hot_node_mean 02_antipode_scan 04_fib_ladder_fit 05_verify 06_gain_restoration \
         07_wiener_filter 11_crossdoc_consistency 12_independent_doc_verify 13_supplementary_verify \
         14_f7_foreground_diagnosis 15_f7_radial_profile 03_allsky_hotspots; do
  run "$s" 1 7200
  run "$s" 2 7200
done
say "PHASE 1 done"

say "=== PHASE 2: 重支並行（09c / 10 / 08 各兩跑，3 路並行）==="
( run 09c_cross_map_fast 1 7200; run 09c_cross_map_fast 2 7200 ) &
( run 10_hallucination_check 1 7200; run 10_hallucination_check 2 7200 ) &
( run 08_multiscale 1 7200; run 08_multiscale 2 7200 ) &
wait
say "PHASE 2 done"

say "=== PHASE 3: cmp byte-identical ==="
for s in 01_hot_node_mean 02_antipode_scan 03_allsky_hotspots 04_fib_ladder_fit 05_verify \
         06_gain_restoration 07_wiener_filter 08_multiscale 09c_cross_map_fast 10_hallucination_check \
         11_crossdoc_consistency 12_independent_doc_verify 13_supplementary_verify 14_f7_foreground_diagnosis \
         15_f7_radial_profile; do
  if [ -f "$L1/${s}_r1.log" ] && [ -f "$L1/${s}_r2.log" ]; then
    rc1=$(cat "$L1/${s}_r1.rc" 2>/dev/null); rc2=$(cat "$L1/${s}_r2.rc" 2>/dev/null)
    if cmp -s "$L1/${s}_r1.log" "$L1/${s}_r2.log" && [ "$rc1" = "0" ] && [ "$rc2" = "0" ]; then
      echo "[$(date +%H:%M:%S)] $s rc=$rc1/$rc2 IDENTICAL ✅" >> "$LOG"
    else
      echo "[$(date +%H:%M:%S)] $s rc=$rc1/$rc2 DIFF ❌" >> "$LOG"
    fi
  else
    echo "[$(date +%H:%M:%S)] $s MISSING ❌" >> "$LOG"
  fi
done
say "=== PHASE 4: L2 + L3 + audit ==="
run l2_independent_verify 1 3600
cp -f "$L1/l2_independent_verify_r1.log" data/run_l2_independent_verify.log 2>/dev/null
/usr/bin/python3 scripts/l3_doc_crosscheck.py > data/run_l3_doc_crosscheck.log 2>&1
echo "[$(date +%H:%M:%S)] L3 rc=$? $(tail -1 data/run_l3_doc_crosscheck.log)" >> "$LOG"
for r in 1 2; do
  rm -f "$L1/16_audit_verify_r$r.log" "$L1/16_audit_verify_r$r.rc"
  timeout 900 /usr/bin/python3 scripts/16_audit_verify.py > "$L1/16_audit_verify_r$r.log" 2>&1
  echo $? > "$L1/16_audit_verify_r$r.rc"
  echo "[$(date +%H:%M:%S)] audit r$r rc=$(cat $L1/16_audit_verify_r$r.rc) $(grep -E '^AUDIT' $L1/16_audit_verify_r$r.log)" >> "$LOG"
done
cmp -s "$L1/16_audit_verify_r1.log" "$L1/16_audit_verify_r2.log" && echo "[$(date +%H:%M:%S)] audit IDENTICAL ✅" >> "$LOG" || echo "[$(date +%H:%M:%S)] audit DIFF ❌" >> "$LOG"
timeout 900 /usr/bin/python3 scripts/16_audit_verify.py --selftest > "$L1/16_audit_selftest.log" 2>&1
echo "[$(date +%H:%M:%S)] selftest rc=$? (必須 ≠0) $(grep -cE '^\[FAIL\]' $L1/16_audit_selftest.log) FAIL 注入" >> "$LOG"
say "=== ALL DONE ==="