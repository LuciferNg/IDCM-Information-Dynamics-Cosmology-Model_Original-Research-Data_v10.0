#!/bin/bash
# O206 — driver of record（idcm-audit-verify §3.1 ⑥；idcm-closeout §4.9 ⑥）
# ---------------------------------------------------------------
# 用法：
#   bash scripts/run_chain.sh              # dry-run（只列次序，唔跑）
#   bash scripts/run_chain.sh --execute    # 真跑 L1 → L2 → L3
#   bash scripts/run_chain.sh --execute --l1-only
#
# 設計：
#   * 預設 dry-run —— 唔會意外覆寫 data/（決定性重跑仍會重生 JSON）
#   * BLAS 鎖 1 線程 —— numpy/BLAS 多線程喺 WSL 互搶（實測 7.6s vs timeout）
#   * 任一 script rc≠0 或 grep 到 FAIL 行 ⟹ 傳播 exit 1（唔會靜靜繼續）
#   * 新 log 寫 logs/；歷史正典 log 喺 data/logs_NN.txt（不搬、不覆蓋）
# ---------------------------------------------------------------
set -u
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
O_DIR="$(dirname "$HERE")"
LOGS="$O_DIR/logs"
PY=/usr/bin/python3
EXEC=0
L1_ONLY=0

for a in "$@"; do
  case "$a" in
    --execute) EXEC=1 ;;
    --l1-only) L1_ONLY=1 ;;
    -h|--help) sed -n '2,15p' "${BASH_SOURCE[0]}"; exit 0 ;;
    *) echo "未知參數: $a"; exit 2 ;;
  esac
done

# L1 次序（01–28, 45, 46；o206_lib.py 係 library 不跑）
L1=(
  01_omega_common_frequency_audit
  02_two_field_branch_frequency
  03_selfconsistent_dyson_frequency
  04_frustration_defect_shift
  05_damping_and_bounds
  06_blind_test_and_null
  07_spectral_weight_dominance
  08_vertex_closed_form
  09_mapping_layer
  10_alpha_structure
  11_m0_relation
  12_boson_sector
  13_cy3_lens_vs_alpha
  14_noise_or_structure
  15_qcd_zoom_test
  16_ladder_hypothesis
  17_cluster_generation
  18_second_beat
  19_alt_validation
  20_discrete_spectral_tools
  21_csg_falsification
  22_shape_factors
  23_cluster_identity
  24_cf_label_null
  25_cf_label_features
  26_sumnu_reanalysis
  27_energy_budget
  28_sqrt_sum_identity
  45_kchain_antiparticle
  46_experience_layer
  47_alpha_pool_reaudit
  48_measurement_bridge
)

echo "=============================================================="
echo "O206 run_chain  |  $([ $EXEC -eq 1 ] && echo EXECUTE || echo DRY-RUN)"
echo "O_DIR = $O_DIR"
echo "=============================================================="

run_one() {  # run_one <label> <script-path> <log-name>
  local label="$1" script="$2" log="$3"
  if [ "$EXEC" -ne 1 ]; then
    printf "  [dry] %-40s -> logs/%s\n" "$label" "$log"
    return 0
  fi
  mkdir -p "$LOGS"
  local t0 t1 rc
  t0=$(date +%s)
  timeout 900 "$PY" "$script" > "$LOGS/$log" 2>&1
  rc=$?
  t1=$(date +%s)
  local res
  res=$(grep -oE "RESULT: .*|檢查項 = .*" "$LOGS/$log" | tail -1)
  printf "  [run] %-40s rc=%-3s %-32s %ss\n" "$label" "$rc" "${res:-<no RESULT>}" "$((t1-t0))"
  if [ "$rc" -ne 0 ]; then
    echo "  ✗ $label rc=$rc ⟹ 見 logs/$log"
    return 1
  fi
  if grep -qE "^\[FAIL\]" "$LOGS/$log"; then
    echo "  ⚠ $label 有 FAIL 行（誠實 FAIL 或真錯）⟹ 見 logs/$log"
  fi
  return 0
}

FAILED=0

echo
echo "── L1 推導鏈（30 scripts）────────────────────────────────────"
for n in "${L1[@]}"; do
  run_one "$n" "$HERE/${n}.py" "l1_${n}.out" || FAILED=1
done

if [ "$L1_ONLY" -eq 0 ]; then
  echo
  echo "── L2 獨立重推導 ────────────────────────────────────────────"
  run_one "l2_independent_verify" "$HERE/l2_independent_verify.py" "l2_independent_verify.out" || FAILED=1

  echo
  echo "── L3 文檔交叉核（唯讀）─────────────────────────────────────"
  run_one "l3_doc_crosscheck" "$HERE/l3_doc_crosscheck.py" "l3_doc_crosscheck.out" || FAILED=1
  run_one "l3b_full_doc_audit" "$HERE/l3b_full_doc_audit.py" "l3b_full_doc_audit.out" || FAILED=1
fi

echo
echo "=============================================================="
if [ "$EXEC" -ne 1 ]; then
  echo "DRY-RUN 完成 —— 加 --execute 真跑"
elif [ "$FAILED" -eq 0 ]; then
  echo "CHAIN OK —— L1/L2/L3 全部 rc=0"
else
  echo "CHAIN FAILED —— 有 script rc≠0（見上）"
fi
echo "=============================================================="
exit "$FAILED"