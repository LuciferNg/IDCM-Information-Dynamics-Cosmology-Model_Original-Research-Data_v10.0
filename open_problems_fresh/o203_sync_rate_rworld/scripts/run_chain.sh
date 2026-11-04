#!/usr/bin/env bash
# O203 chain driver: L1 -> L2 -> L3 -> audit
# Usage: ./scripts/run_chain.sh          (dry-run: print plan)
#        ./scripts/run_chain.sh --run    (execute; any FAIL propagates exit 1)
set -u
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1

HERE="$(cd "$(dirname "$0")/.." && pwd)"
cd "$HERE"
DRY=1
[ "${1:-}" = "--run" ] && DRY=0

# run <out-log> <script>
run() {
  local out="data/run_$1.log" scr="$2"
  echo "run $out scripts/$scr"
  if [ "$DRY" = "0" ]; then
    /usr/bin/python3 "scripts/$scr" > "$out" 2>&1
    local rc=$?
    if grep -qE '^[[:space:]]*\[FAIL\]' "$out"; then echo "  FAIL detected in $scr"; return 1; fi
    if ! grep -qE '^(RESULT|AUDIT RESULT):' "$out"; then echo "  no summary line in $scr"; return 1; fi
    echo "  rc=$rc"
    return $rc
  fi
}

echo "=== L1 producers ==="
run 01_s1_candidates                      01_s1_candidates.py
run 02_s2_twodim_pslq                     02_s2_twodim_pslq.py
run 03_s3_lagrangian_sync                 03_s3_lagrangian_sync.py
run 04_s4_writing_manifest                04_s4_writing_manifest.py
run 05_s5_tring_role                      05_s5_tring_role.py
run 06_s6_assembly_law                    06_s6_assembly_law.py
run 09_promotion_mechanisms               09_promotion_mechanisms.py
run 10_promotion_verdict                  10_promotion_verdict.py
run 12_mode_splitting_channel             12_mode_splitting_channel.py

echo "=== OA attacks (docs/16 OA1-OA4) ==="
run 16_oa1_measure_selection              16_oa1_measure_selection.py
run 17_oa3_sign_gauge                     17_oa3_sign_gauge.py
run 18_oa4_operator_g                     18_oa4_operator_g.py
run 19_oa2_planck_doublet                 19_oa2_planck_doublet.py

echo "=== L2 independent re-derivation ==="
run 11_crosscheck_promotion               11_crosscheck_promotion.py
run 13_closeout_audit                     13_closeout_audit.py
run 14_allN_identity_audit                14_allN_identity_audit.py

echo "=== L3 doc crosscheck ==="
run 07_doc_crosscheck                     07_doc_crosscheck.py
run 08_audit_extended                     08_audit_extended.py

echo "=== AUDIT ==="
run 15_audit_verify                       15_audit_verify.py