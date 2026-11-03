#!/usr/bin/env bash
# O120 run_chain.sh — F7 修復：全鏈驅動器（帶 exit gate）
# 用法： bash scripts/run_chain.sh          # 全鏈
#        bash scripts/run_chain.sh 04 06    # 只跑指定號
set -uo pipefail
cd "$(dirname "$0")/.." || exit 1
export PYTHONDONTWRITEBYTECODE=1
PY=/usr/bin/python3
mkdir -p logs

CHAIN=(01_verify_all 02_audit_independent 03_doc_crosscheck 04_u_d_rederivation 06_f8_rebuild_o136 07_f3_density_unify 08_ud_tiebreak)
if [ $# -gt 0 ]; then
  SEL=("$@"); RUN=()
  for a in "${SEL[@]}"; do
    for c in "${CHAIN[@]}"; do case "$c" in "$a"*) RUN+=("$c");; esac; done
  done
else
  RUN=("${CHAIN[@]}")
fi

FAILED=()
KNOWN=()
printf '%s\n' "════ O120 chain: ${#RUN[@]} scripts ════"
for s in "${RUN[@]}"; do
  f="scripts/$s.py"
  [ -f "$f" ] || { echo "❌ 缺 $f"; FAILED+=("$s(missing)"); continue; }
  t0=$(date +%s)
  printf '▶ %-26s' "$s"
  $PY "$f" > "logs/$s.out" 2>&1
  rc=$?
  t1=$(date +%s)
  h=$(sha256sum "logs/$s.out" | cut -c1-12)
  if [ $rc -eq 0 ]; then
    printf ' ✅ exit=0  %3ss  log=%s…\n' "$((t1-t0))" "$h"
  elif $PY scripts/_known_fail_check.py "logs/$s.out" scripts/known_fail.txt >/dev/null 2>&1; then
    printf ' 🟡 exit=%d 已知失敗 (F2)  %3ss  log=%s…\n' "$rc" "$((t1-t0))" "$h"
    KNOWN+=("$s(known)")
  else
    printf ' ❌ exit=%d  %3ss  log=%s…\n' "$rc" "$((t1-t0))" "$h"
    $PY scripts/_known_fail_check.py "logs/$s.out" scripts/known_fail.txt | sed 's/^/     /'
    FAILED+=("$s(exit=$rc)")
  fi
done

printf '%s\n' "════ 結果 ════"
if [ ${#FAILED[@]} -eq 0 ]; then
  echo "✅ 全鏈通過（${#RUN[@]}/${#RUN[@]}；已知失敗 ${#KNOWN[@]} 個：${KNOWN[*]:-無}）"
  exit 0
else
  echo "🔴 ${#FAILED[@]} 個新失敗: ${FAILED[*]}"
  exit 1
fi