#!/usr/bin/env bash
# O137 推導鏈 driver of record
# 用法:
#   ./scripts/run_chain.sh              # dry-run（只印將跑邊啲）
#   ./scripts/run_chain.sh --execute    # 真跑（L1 全鏈 → L2 → L3 → audit）
#   ./scripts/run_chain.sh --execute --l1-only
#
# 硬規則（idcm-audit-verify §3.1⑥）：WSL 多線程 BLAS 互搶 → 一律鎖單線程。
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
set -uo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PY=/usr/bin/python3
cd "$ROOT"

EXEC=0; L1ONLY=0
for a in "$@"; do
  case "$a" in
    --execute) EXEC=1 ;;
    --l1-only) L1ONLY=1 ;;
    *) echo "unknown arg: $a"; exit 2 ;;
  esac
done

run() {                      # run <log> <script> [args...]
  local log="$1"; shift
  local scr="$1"; shift
  if [ "$EXEC" -eq 0 ]; then
    echo "[dry-run] $PY scripts/$scr $* > logs/$log"
    return 0
  fi
  echo "── $scr ──"
  if [ "$#" -eq 0 ]; then
    "$PY" "scripts/$scr" > "logs/$log" 2>&1
  else
    "$PY" "scripts/$scr" "$@" > "logs/$log" 2>&1
  fi
  local rc=$?
  local tail_line; tail_line=$(tail -n 1 "logs/$log")
  echo "   rc=$rc  |  $tail_line"
  return $rc
}

FAILED=0
echo "═══ L1 全鏈重跑（scripts/[0-9]*.py）═══"
if [ "$EXEC" -eq 0 ]; then
  echo "[dry-run] $PY scripts/run_l1_all.py   (逐支 → logs/L1/)"
else
  "$PY" scripts/run_l1_all.py > logs/L1_run.log 2>&1 || FAILED=1
  tail -n 3 logs/L1_run.log
fi

if [ "$L1ONLY" -eq 1 ]; then
  echo "═══ L1-only：跳過 L2/L3/audit ═══"; exit $FAILED
fi

echo "═══ L2 獨立重算 ═══"
run l2_output.txt l2_independent_verify.py || FAILED=1
echo "═══ L3 文檔 claim 交叉核對 ═══"
run l3_output.txt l3_doc_claim_crosscheck.py || FAILED=1
echo "═══ audit 六項核對 + 斷鏈 ═══"
run chain_audit.txt audit_chain_checks.py || FAILED=1

echo
if [ "$FAILED" -eq 0 ]; then echo "CHAIN OK"; else echo "CHAIN FAILED"; fi
exit $FAILED