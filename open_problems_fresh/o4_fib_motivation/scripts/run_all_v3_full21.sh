#!/usr/bin/env bash
# ============================================================
# run_all_v3_full21.sh — O4 完整測試 runner v3 (audit-verify 2026-11-05)
# ============================================================
# 相對舊 runner (v2) 嘅缺口:
#   v2 只覆蓋 01–14 (14 支); 15–21 (7 支) 從未被完整測試 runner 覆蓋
#   → 本 v3 覆蓋全部 21 支
#
# 其他:
#   - /usr/bin/python3 絕對路徑 (確保 numpy/healpy/astropy)
#   - 冇 timeout — 只監控 bug 停機 (精確鐵律)
#   - exit code 即捕 (唔用 $? after echo)
#   - 每支記錄耗時
#
# 輸出: data/full_test_results_v3.txt
# ============================================================

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DATA_DIR="$SCRIPT_DIR/../data"
OUT_FILE="${O4_OUT:-$DATA_DIR/full_test_results_v3.txt}"
PYTHON="/usr/bin/python3"
mkdir -p "$DATA_DIR"

"$PYTHON" -c "import numpy, healpy, astropy, scipy" 2>/dev/null || { echo "ERROR: $PYTHON 缺少 numpy/healpy/astropy/scipy"; exit 1; }

{
echo "=========================================="
echo "O4 完整測試 v3 (全部 21 支, 無 timeout) — $(date)"
echo "Python: $PYTHON"
echo "=========================================="
} | tee "$OUT_FILE"

SCRIPTS=(
  01_bfs_fit.py
  02_group_word.py
  03_kchain.py
  04_frustration.py
  05_synthesis.py
  06_mechanism5.py
  07_verify.py
  08_wave_decay.py
  09_spectrum.py
  10_spectrum_closure.py
  11_vertex_transitive.py
  12_final_verify.py
  13_open_issues.py
  14_d1_layer.py
  15_claim_verification.py
  16_decay_rate_check.py
  17_laplacian_mode_check.py
  18_obs_structure_scan.py
  19_node0_control.py
  20_cross_map_structure.py
  21_highlat_deltaE0_cross.py
)

PASS=0
FAIL=0
FAILED_LIST=()
for script in "${SCRIPTS[@]}"; do
    echo "" | tee -a "$OUT_FILE"
    echo "--- Running $script ---" | tee -a "$OUT_FILE"
    START=$(date +%s)
    "$PYTHON" "$SCRIPT_DIR/$script" >> "$OUT_FILE" 2>&1
    RC=$?
    END=$(date +%s)
    DUR=$((END - START))
    if [ "$RC" -eq 0 ]; then
        echo "[PASS] $script (${DUR}s)" | tee -a "$OUT_FILE"
        PASS=$((PASS + 1))
    else
        echo "[FAIL] $script (${DUR}s) — exit code $RC" | tee -a "$OUT_FILE"
        FAIL=$((FAIL + 1))
        FAILED_LIST+=("$script(rc=$RC)")
    fi
done

{
echo ""
echo "=========================================="
echo "完成: $PASS PASS, $FAIL FAIL — $(date)"
if [ ${#FAILED_LIST[@]} -gt 0 ]; then
    echo "FAILED: ${FAILED_LIST[*]}"
fi
echo "=========================================="
} | tee -a "$OUT_FILE"