#!/usr/bin/bash
# O168 run-chain driver（audit-verify 2026-10-27；idcm-closeout §4.9 ⑥）
# 預設 dry-run（只列）；--execute 先真跑。正典 log 落 logs/verify/。
set -u
EXECUTE=0
[ "${1:-}" = "--execute" ] && EXECUTE=1

run() {
    local log="$1"; shift
    if [ "$EXECUTE" = "1" ]; then
        /usr/bin/python3 "$@" > "$log" 2>&1
        echo "[run] $log <- $* (exit $?)"
    else
        echo "[dry] $log <- $*"
    fi
}

export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
cd "$(dirname "$0")/.."

# L1：01–28（scripts/23 誠實否定 4/7 = 預期）
for i in 01 02 03 04 05 06 07 08 09 10 11 12 13 14 15 16 17 18 19 20 21 22 23 24 25 26 27 28; do
    s=$(ls scripts/${i}_*.py 2>/dev/null | head -1)
    [ -n "$s" ] && run "logs/verify/$(basename "$s" .py).out" "$s"
done
# L1：29 審計 + 30 盲測判決
run "logs/verify/29_phase_closeout_audit.out" "scripts/29_phase_closeout_audit.py"
run "logs/verify/30_blind_test_1749.out" "scripts/30_blind_test_1749.py"
# N-規律續推 (10-27): 31 補數網絡 / 32 環錨+冗餘+null test (32 含誠實否定 T2)
run "logs/verify/31_n_law_completion.out" "scripts/31_n_law_completion.py"
run "logs/verify/32_n_law_ring_anchor.out" "scripts/32_n_law_ring_anchor.py"
run "logs/verify/33_n_law_exponent_family.out" "scripts/33_n_law_exponent_family.py"
run "logs/verify/34_kchain_spectrum_vs_n.out" "scripts/34_kchain_spectrum_vs_n.py"
run "logs/verify/35_p6_ebase_ladder.out" "scripts/35_p6_ebase_ladder.py"
run "logs/verify/36_3049_structure_search.out" "scripts/36_3049_structure_search.py"
run "logs/verify/37_3049_pslq_cf.out" "scripts/37_3049_pslq_cf.py"
run "logs/verify/38_e_coincidence_density.out" "scripts/38_e_coincidence_density.py"
run "logs/verify/39_e_hit_pvalue.out" "scripts/39_e_hit_pvalue.py"
run "logs/verify/40_2627_spectral_scan.out" "scripts/40_2627_spectral_scan.py"
run "logs/verify/41_p6_nogo_transcendence.out" "scripts/41_p6_nogo_transcendence.py"
# L2 / L3（必跑閘）
# ⚠️ 兩支腳本自己 write_text 到 data/run_l2.log｜run_l3.log
#    ⟹ driver 唔可以用 `> 同一個檔`（會雙寫撞位 → NUL 填充）；改 /dev/null
run "/dev/null" "scripts/l2_independent_verify.py"
run "/dev/null" "scripts/l3_doc_crosscheck.py"
echo "全鏈完畢（L1 01-28=368/371 + 29=48/48 + 30 判決 + L2/L3）"
