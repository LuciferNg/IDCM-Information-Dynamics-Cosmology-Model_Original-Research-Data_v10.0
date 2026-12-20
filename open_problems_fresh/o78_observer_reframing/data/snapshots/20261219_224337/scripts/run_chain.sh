#!/usr/bin/env bash
# O78 全鏈驅動: L1 逐支重跑 → L2 獨立重算 → L3 文檔交叉核 → 最終 audit
# 用法: bash scripts/run_chain.sh
# 產物: data/log_<NN>.txt (L1), data/l2_independent_verify.json, data/l3_doc_crosscheck.json, data/99_final_audit.json
set -u
cd "$(dirname "$0")/.." || exit 1
mkdir -p data

PY=/usr/bin/python3
fails=0

echo "=================================================================="
echo "O78 L0 — 四件套自動快照 (in-record autosave; 防外部回滾)"
echo "=================================================================="
bash scripts/00_snapshot.sh || { echo "  快照失敗 — 中止"; exit 1; }

echo "=================================================================="
echo "O78 L1 — 逐支重跑 (stdout → data/log_NN.txt)"
echo "=================================================================="
for f in scripts/[0-9][0-9]_*.py; do
    b=$(basename "$f" .py)
    stem="${b%%_*}"
    # 審計器(99)只喺最後跑, 不計入 L1
    if [ "$stem" = "99" ]; then continue; fi
    printf '  L1 %-34s ' "$b"
    if $PY "$f" > "data/log_${stem}.txt" 2>&1; then
        echo "OK"
    else
        echo "FAIL (exit $?)"
        fails=$((fails+1))
    fi
done
echo "  L1 失敗支數: $fails"

echo
echo "=================================================================="
echo "O78 L2 — 獨立重算 (exact sympy, 不 import 推導支)"
echo "=================================================================="
if ! $PY scripts/l2_independent_verify.py; then
    echo "  L2 FAIL"; fails=$((fails+1))
fi

echo
echo "=================================================================="
echo "O78 L3 — 文檔交叉核 (期望值只來自 L2)"
echo "=================================================================="
if ! $PY scripts/l3_doc_crosscheck.py; then
    echo "  L3 FAIL"; fails=$((fails+1))
fi

echo
echo "=================================================================="
echo "O78 AUDIT — 最終審計"
echo "=================================================================="
if ! $PY scripts/99_final_audit.py; then
    echo "  AUDIT FAIL"; fails=$((fails+1))
fi

echo
echo "=================================================================="
echo "O78 全鏈結果: 累計失敗階段數 = $fails"
echo "=================================================================="
exit $fails
