#!/bin/bash
# O76 全推導鏈重跑器 (第 7 輪, 2026-12-29)
# 用法: bash scripts/run_all_chain.sh <outdir>
set -u
cd "$(dirname "$0")/../.." || exit 1
OUT="${1:-data/verify4}"
mkdir -p "$OUT"
export PYTHONDONTWRITEBYTECODE=1
fail=0
for f in scripts/[0-9][0-9]_*.py; do
  b=$(basename "$f" .py)
  timeout 900 /usr/bin/python3 "$f" > "$OUT/$b.out" 2>&1
  rc=$?
  tb=$(grep -c "Traceback (most recent call last)" "$OUT/$b.out" 2>/dev/null); tb=${tb:-0}
  p=$(grep -oE "PASS = [0-9]+  FAIL = [0-9]+" "$OUT/$b.out" | tail -1)
  echo "$b rc=$rc tb=$tb $p"
  if [ "$rc" != "0" ] || [ "$tb" != "0" ]; then fail=$((fail+1)); fi
done
echo "=== CHAIN_DONE fail=$fail ==="
