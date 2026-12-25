#!/usr/bin/env bash
# ============================================================
# H08_run_renew_all.sh — o4_renew 全部 scripts 重跑 (audit-verify 2026-11-05)
# ============================================================
# 目的: 驗證 H07 路徑參數化後全部 scripts 可執行
# 覆蓋: A01-A02, B01, C01-C02, D01-D04, E01, F01-F03, G01-G02 (14 支)
#       H02/H04/H05 重算工具另計 (已單獨跑)
# 無 timeout
# ============================================================
set -u
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DATA_DIR="$SCRIPT_DIR/../data"
OUT_FILE="$DATA_DIR/H08_renew_rerun.txt"
PYTHON="/usr/bin/python3"

"$PYTHON" -c "import numpy, healpy, astropy, scipy, mpmath" 2>/dev/null || { echo "ERROR: 缺依賴"; exit 1; }

{
echo "=========================================="
echo "o4_renew 全 scripts 重跑 — $(date)"
echo "Python: $PYTHON"
echo "=========================================="
} | tee "$OUT_FILE"

SCRIPTS=(
  A01_geometry_basics.py
  B01_spectrum_check.py
  C01_map_sampling.py
  C02_frame_audit.py
  D01_stats_full.py
  D02_ladder_verdict.py
  D03_coldspot_position.py
  D04_node0_function.py
  D05_summary.py
  E01_file_verify.py
  F01_derivation_chain_verify.py
  F02_o3_docs_verify.py
  F03_percentile_check.py
  G01_o4_derivation_verify.py
  G02_o4_docs_verify.py
)

PASS=0; FAIL=0; FAILED=()
for s in "${SCRIPTS[@]}"; do
  [ -f "$SCRIPT_DIR/$s" ] || { echo "-- 缺檔: $s" | tee -a "$OUT_FILE"; continue; }
  echo "" | tee -a "$OUT_FILE"
  echo "--- Running $s ---" | tee -a "$OUT_FILE"
  T0=$(date +%s)
  "$PYTHON" "$SCRIPT_DIR/$s" >> "$OUT_FILE" 2>&1
  RC=$?
  T1=$(date +%s)
  if [ "$RC" -eq 0 ]; then
    echo "[PASS] $s ($((T1-T0))s)" | tee -a "$OUT_FILE"
    PASS=$((PASS+1))
  else
    echo "[FAIL] $s ($((T1-T0))s) rc=$RC" | tee -a "$OUT_FILE"
    FAIL=$((FAIL+1)); FAILED+=("$s(rc=$RC)")
  fi
done

{
echo ""
echo "=========================================="
echo "完成: $PASS PASS, $FAIL FAIL — $(date)"
[ ${#FAILED[@]} -gt 0 ] && echo "FAILED: ${FAILED[*]}"
echo "=========================================="
} | tee -a "$OUT_FILE"