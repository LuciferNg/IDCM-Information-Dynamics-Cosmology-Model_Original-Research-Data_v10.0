#!/usr/bin/env bash
# P2 階段性 Closeout — L1: 全鏈雙跑 byte-identical
# 每支腳本跑兩次，比較 stdout（排除 side-effect 檔名/時間戳差異）
set -u
BASE="$(cd "$(dirname "$0")/.." && pwd)"
OUT=/tmp/p2_closeout_l1
mkdir -p "$OUT"
export PYTHONDONTWRITEBYTECODE=1
SAME=0; DIFF=0; FAIL=0
DIFFLIST=""
for s in "$BASE"/scripts/*.py; do
  b=$(basename "$s" .py)
  /usr/bin/python3 "$s" > "$OUT/${b}.a" 2>&1; ra=$?
  /usr/bin/python3 "$s" > "$OUT/${b}.b" 2>&1; rb=$?
  if [ $ra -ne 0 ] || [ $rb -ne 0 ]; then
    echo "RC-FAIL($ra/$rb): $b"; FAIL=$((FAIL+1)); continue
  fi
  if diff -q "$OUT/${b}.a" "$OUT/${b}.b" > /dev/null 2>&1; then
    SAME=$((SAME+1))
  else
    DIFF=$((DIFF+1)); DIFFLIST="$DIFFLIST $b"
    echo "STDOUT-DIFF: $b"
    diff "$OUT/${b}.a" "$OUT/${b}.b" | head -4 | sed 's/^/    /'
  fi
done
echo ""
echo "=== L1 RESULT: same=$SAME diff=$DIFF rc-fail=$FAIL total=$((SAME+DIFF+FAIL))"
[ -n "$DIFFLIST" ] && echo "DIFF scripts:$DIFFLIST"