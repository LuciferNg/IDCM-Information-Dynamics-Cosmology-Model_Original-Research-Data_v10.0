#!/usr/bin/env bash
# O1 階段性收尾 — 全鏈重跑（唔引用舊輪）
set -u
cd "$(dirname "$0")/.." || exit 1
PY=/usr/bin/python3
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
mkdir -p data/l1

echo "═══ L1: 01-18, 20 各跑 2 次 ═══"
L1OK=0; L1N=0
for f in scripts/[0-9][0-9]_*.py; do
    b=$(basename "$f" .py)
    { [ "$b" = "19_audit_verify" ] || [ "$b" = "11_audit_fix_theta_field" ]; } && continue
    L1N=$((L1N+1))
    $PY "$f" > "data/l1/${b}_r1.out" 2>&1; rc1=$?
    $PY "$f" > "data/l1/${b}_r2.out" 2>&1; rc2=$?
    if [ "$rc1" -eq 0 ] && [ "$rc2" -eq 0 ] && cmp -s "data/l1/${b}_r1.out" "data/l1/${b}_r2.out"; then
        L1OK=$((L1OK+1)); st="IDENTICAL"
    else
        st="FAIL(rc=$rc1/$rc2)"
    fi
    printf '  %-40s %s\n' "$b" "$st"
done
echo "L1: $L1OK/$L1N"

echo "═══ L2 ═══"
$PY scripts/l2_independent_verify.py > data/run_l2_independent_verify.log 2>&1; echo "  rc=$?"
grep -E "IDENTITIES:|derived keys" data/run_l2_independent_verify.log

echo "═══ L3 ═══"
$PY scripts/l3_doc_crosscheck.py > data/run_l3_doc_crosscheck.log 2>&1; echo "  rc=$?"
grep -E "L3 CLAIMS|A8a:|身份層:" data/run_l3_doc_crosscheck.log

echo "═══ audit ═══"
$PY scripts/19_audit_verify.py > data/run_19_audit_verify.log 2>&1; echo "  rc=$?"
grep -E "AUDIT:" data/run_19_audit_verify.log