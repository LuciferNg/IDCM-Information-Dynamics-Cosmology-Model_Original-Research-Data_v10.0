#!/usr/bin/env bash
# O77 — 全鏈 driver (idcm-audit-verify §2.7.13: 新腳本要加 run 行)
# 次序: L1 產物 → L1 決定性 → L2 → L3 → audit
set -u
BASE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$BASE"
PY=/usr/bin/python3
export PYTHONDONTWRITEBYTECODE=1
mkdir -p data

run () {   # run <out> <script>    ★ regex 覆蓋用 `^run\s+\S+\s+(\S+\.py)`
  local out="$1"; shift
  local scr="$1"; shift
  "$PY" "scripts/$scr" > "data/$out" 2>&1
  local rc=$?
  echo "EXIT=$rc  $scr -> data/$out"
  return $rc
}

echo "=== L1 產物 ==="
run 01_occam_verification.out  01_occam_verification.py
run 02_docs_crosscheck.out     02_docs_crosscheck.py
run 03_recanonical.out         03_recanonical_recompute.py
run 08_wq_residual_attack.out  08_wq_residual_attack.py

echo
echo "=== L1 決定性 (兩跑) ==="
run l1_reproducibility.out     04_l1_reproducibility.py

echo
echo "=== L2 獨立重算 ==="
run l2_independent_verify.out  l2_independent_verify.py

echo
echo "=== L3 文檔交叉核對 ==="
run l3_doc_crosscheck.out      l3_doc_crosscheck.py

echo
echo "=== audit A1-A12 ==="
run 06_audit.out               06_audit_verify.py

echo
echo "=== 四件套污染審計 A-G（必須在 06 之後：它比對 06 之輸出）==="
run 09_four_piece_audit.out    09_four_piece_pollution_audit.py

echo
echo "=== 備份對等 + 兩檔完備性/時序/次序 ==="
run 10_backup_parity_audit.out  10_backup_parity_audit.py

echo
echo "=== 四個數 ==="
"$PY" - <<'EOF'
import json, os
D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath("scripts/x"))), "data")
def g(n):
    try: return json.load(open(os.path.join("data", n), encoding="utf-8"))
    except Exception: return None
l1, l2, l3, au = g("l1_reproducibility.json"), g("l2_independent_verify.json"), g("l3_doc_crosscheck.json"), g("06_audit.json")
print(f"  L1  {l1['n_identical'] if l1 else '?'}/{l1['n_scripts'] if l1 else '?'}")
print(f"  L2  {l2['n_derive_keys'] if l2 else '?'} keys, IDENT {l2['n_ident_pass'] if l2 else '?'}/{l2['n_ident'] if l2 else '?'}")
print(f"  L3  {l3['n_pass'] if l3 else '?'}/{l3['n_claims'] if l3 else '?'}")
print(f"  AUD {au['n_pass'] if au else '?'}/{au['n_total'] if au else '?'}")
EOF
