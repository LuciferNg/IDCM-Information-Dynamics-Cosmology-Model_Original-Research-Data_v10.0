#!/usr/bin/env bash
# L1→L2→L3→audit driver（通用模板；idcm-audit-verify §3.1 ⑥）
# ---------------------------------------------------------------------------
# 用法：
#   bash scripts/run_chain.sh                # dry-run：只印將執行嘅命令
#   bash scripts/run_chain.sh --run          # 真跑全部
#   bash scripts/run_chain.sh --run 05       # 只跑到編號 05（含）為止
#
# 次序規則（自動）：
#   ① 數字命名腳本 `NN_*.py`（排除名稱含 audit 者），按號碼排序 = L1
#   ② `l2_*.py` = 獨立重推導
#   ③ `l3_*.py` = 文檔交叉核
#   ④ 名稱含 audit 者 = 全審計（放最後，因為佢會重跑全部）
# 任一 FAIL>0 或 exit≠0 ⟹ 整體 exit 1（唔可以靜靜過）。
set -uo pipefail
cd "$(dirname "$0")/.." || exit 1
PY=/usr/bin/python3
RUN="/usr/bin/python3"
export PYTHONDONTWRITEBYTECODE=1

MODE="${1:-dry}"
STOP="${2:-}"

mapfile -t L1 < <(ls scripts/[0-9][0-9]_*.py 2>/dev/null | grep -v audit | sort)
mapfile -t L2 < <(ls scripts/l2_*.py 2>/dev/null | sort)
mapfile -t L3 < <(ls scripts/l3_*.py 2>/dev/null | sort)
mapfile -t AU < <(ls scripts/*audit*.py 2>/dev/null | sort)
CHAIN=("${L1[@]}" "${L2[@]}" "${L3[@]}" "${AU[@]}")

fail=0
for s in "${CHAIN[@]}"; do
  base=$(basename "$s" .py)
  log="data/run_${base}.log"
  if [ "$MODE" = "--run" ]; then
    "$RUN" "$s" > "$log" 2>&1
    rc=$?
    p=$(grep -c '^\[PASS\]' "$log" || true)
    f=$(grep -c '^\[FAIL\]' "$log" || true)
    printf '%-40s exit=%d  PASS=%s  FAIL=%s\n' "$base" "$rc" "$p" "$f"
    { [ "$rc" -ne 0 ] || [ "${f:-0}" -ne 0 ]; } && fail=1
  else
    printf '[dry] %s %s > %s\n' "$RUN" "$s" "$log"
  fi
  [ -n "$STOP" ] && [[ "$base" == "$STOP"* ]] && break
done

if [ "$MODE" != "--run" ]; then
  echo
  echo "（dry-run：未執行。加 --run 真跑。）"
fi
exit "$fail"
