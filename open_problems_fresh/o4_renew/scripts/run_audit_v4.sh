#!/usr/bin/env bash
# ============================================================
# run_audit_v4.sh — O4 全鏈 audit-verify 重跑 (2026-12-26 輪)
# ============================================================
# 串行（map-heavy 不可並行 — see references/runner-execution-discipline）
#   ① o4_fib_motivation 01–21  (run_all_v3_full21.sh)
#   ② o4_renew          A01–G02 (H08_run_renew_all.sh)
# 輸出: o4_renew/data/audit_v4_master.txt
# ============================================================
set -u
FRESH="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
OUT="$FRESH/o4_renew/data/audit_v4_master.txt"
{
echo "============================================"
echo "O4 audit-verify v4 全跑 — $(date)"
echo "============================================"
echo ""
echo "### ① o4_fib_motivation 01–21"
bash "$FRESH/o4_fib_motivation/scripts/run_all_v3_full21.sh"
echo ""
echo "### ② o4_renew A01–G02"
bash "$FRESH/o4_renew/scripts/H08_run_renew_all.sh"
echo ""
echo "### ③ 快速科學腳本 (H09/H11 重跑)"
/usr/bin/python3 "$FRESH/o4_renew/scripts/H09_verify_p4_retraction.py" > /dev/null 2>&1 && echo "[PASS] H09" || echo "[FAIL] H09"
/usr/bin/python3 "$FRESH/o4_renew/scripts/H11_orbit_identity_orientation_free.py" > /dev/null 2>&1 && echo "[PASS] H11" || echo "[FAIL] H11"
echo ""
echo "============================================"
echo "v4 完成 — $(date)"
echo "============================================"
} 2>&1 | tee "$OUT"
