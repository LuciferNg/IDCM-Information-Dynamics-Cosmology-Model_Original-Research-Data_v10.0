#!/usr/bin/env bash
# ============================================================
# run_v3b_fixups.sh — v3 四個 FAIL 之補跑 (audit-verify 2026-11-05)
# ============================================================
# v3 結果: 17 PASS / 4 FAIL
#   15_claim_verification    FAIL — BASE 舊鏡像 (已修: os.path.normpath)
#   17_laplacian_mode_check  FAIL rc=137 SIGKILL — 與 H08 並行搶記憶/CPU
#   18_obs_structure_scan    FAIL — BASE 舊鏡像 (已修)
#   19_node0_control         FAIL — BASE 舊鏡像 (patch 時進程已啟動, 跑舊版)
#
# 本 runner 串行重跑 4 支 (避免並行資源衝突), 無 timeout
# 輸出: data/full_test_results_v3b_fixups.txt
# ============================================================
set -u
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DATA_DIR="$SCRIPT_DIR/../data"
OUT_FILE="$DATA_DIR/full_test_results_v3b_fixups.txt"
PYTHON="/usr/bin/python3"

{
echo "=========================================="
echo "O4 v3 四支補跑 (15/17/18/19) — $(date)"
echo "Python: $PYTHON"
echo "=========================================="
} | tee "$OUT_FILE"

SCRIPTS=(15_claim_verification.py 17_laplacian_mode_check.py 18_obs_structure_scan.py 19_node0_control.py)
PASS=0; FAIL=0; FAILED=()
for s in "${SCRIPTS[@]}"; do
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
echo "補跑完成: $PASS PASS, $FAIL FAIL — $(date)"
[ ${#FAILED[@]} -gt 0 ] && echo "FAILED: ${FAILED[*]}"
echo "=========================================="
} | tee -a "$OUT_FILE"