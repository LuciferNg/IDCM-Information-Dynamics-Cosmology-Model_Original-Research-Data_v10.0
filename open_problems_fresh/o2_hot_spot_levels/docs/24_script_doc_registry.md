# 24 — 腳本／產物／文檔 三向對賬登記表

## 狀態: 自動生成（`scripts/31_registry_check.py`，可重跑 byte-identical）

本檔由磁碟實況生成，唔手寫。任何腳本／產物未被提及，`scripts/31` 會 rc=1。

統計：腳本 **41** 支｜產物 **42** 個｜文檔 **30** 份（不含本檔）

## 一、腳本登記（script → 產物 → 引用文檔）

| 腳本 | 產物 | 引用文檔數 | 引用文檔 |
|:--|:--|:--:|:--|
| `01_hot_node_mean.py` | `all_node_temps_smoothed.txt`, `hot_node_temps.txt` | 3 | `01_problem_record.md`, `SESSION_START.md`, `docs/10_prereg_h5_wall_node.md` |
| `02_antipode_scan.py` | `antipode_scan.txt` | 2 | `01_problem_record.md`, `SESSION_START.md` |
| `03_allsky_hotspots.py` | `allsky_hotspots.txt` | 2 | `01_problem_record.md`, `SESSION_START.md` |
| `04_fib_ladder_fit.py` | `fib_ladder_fit.txt` | 2 | `01_problem_record.md`, `SESSION_START.md` |
| `05_verify.py` | — | 2 | `01_problem_record.md`, `SESSION_START.md` |
| `06_gain_restoration.py` | `gain_restoration.txt` | 1 | `01_problem_record.md` |
| `07_wiener_filter.py` | `wiener_filter.txt` | 1 | `01_problem_record.md` |
| `08_multiscale.py` | `multiscale_scan.txt` | 1 | `01_problem_record.md` |
| `09_cross_map.py` | `cross_map_validation.txt` | 2 | `01_problem_record.md`, `independent_audit_20260909.md` |
| `09b_save_results.py` | `cross_map_validation.txt` | 1 | `01_problem_record.md` |
| `09c_cross_map_fast.py` | `cross_map_validation.txt` | 1 | `01_problem_record.md` |
| `10_hallucination_check.py` | `all_node_temps_smoothed.txt`, `allsky_hotspots.txt`, `antipode_scan.txt`, `cross_map_validation.txt`, `fib_ladder_fit.txt`, `gain_restoration.txt`, `hot_node_temps.txt`, `multiscale_scan.txt`, `wiener_filter.txt` | 1 | `01_problem_record.md` |
| `11_crossdoc_consistency.py` | — | 2 | `01_problem_record.md`, `independent_audit_20260909.md` |
| `12_independent_doc_verify.py` | `cross_map_validation.txt`, `fib_ladder_fit.txt`, `multiscale_scan.txt`, `wiener_filter.txt` | 2 | `01_problem_record.md`, `independent_audit_20260909.md` |
| `13_supplementary_verify.py` | `wiener_filter.txt` | 1 | `01_problem_record.md` |
| `14_f7_foreground_diagnosis.py` | `cross_map_validation.txt` | 1 | `docs/06_f7_foreground_diagnosis.md` |
| `15_f7_radial_profile.py` | — | 1 | `docs/06_f7_foreground_diagnosis.md` |
| `16_audit_verify.py` | `all_node_temps_smoothed.txt`, `audit_results.json`, `audit_results_selftest.json`, `chirality_null.txt`, `doc_drift_guard.json`, `ell_route.txt`, `face_planarity_check.txt`, `frame_joint_null.txt`, `frame_lookelsewhere.txt`, `frame_robustness.txt`, `grf_sigma_ceiling.txt`, `l2_independent_verify.json`, `l3_doc_crosscheck.json`, `ladder_null.txt`, `max3_location.txt`, `o2_crosscheck_vs_p4.txt`, `o2_true_coloring.txt`, `o2_true_coloring_stats.txt`, `o2_true_graph.txt`, `phase_derivation.txt`, `prereg_chirality_spec.txt`, `prereg_frame_joint_spec.txt`, `prereg_h5_spec.txt`, `prereg_h5_test.txt`, `prereg_ladder_spec.txt`, `prereg_ladder_spec_v2.txt`, `prereg_single_scale_spec.txt`, `prereg_single_scale_struct_spec.txt`, `readout_extension.txt`, `single_scale_crossmap.txt`, `single_scale_null.txt`, `single_scale_struct.txt`, `true_orbit_group_sym.txt`, `wmap_independent.txt` | 1 | `01_problem_record.md` |
| `17_true_orbit_coloring.py` | `o2_true_coloring.txt`, `o2_true_coloring_stats.txt`, `o2_true_graph.txt` | 2 | `01_problem_record.md`, `final_result.md` |
| `18_crosscheck_coloring_vs_p4.py` | `o2_crosscheck_vs_p4.txt`, `o2_true_coloring.txt`, `o2_true_graph.txt` | 2 | `01_problem_record.md`, `final_result.md` |
| `19_grf_sigma_ceiling.py` | `all_node_temps_smoothed.txt`, `grf_sigma_ceiling.txt` | 1 | `docs/07_grf_sigma_ceiling.md` |
| `20_readout_extension.py` | `hot_node_temps.txt`, `readout_extension.txt` | 1 | `docs/08_readout_extension_negative.md` |
| `21_phase_derivation.py` | `phase_derivation.txt` | 1 | `docs/09_phase_derivation_nogo.md` |
| `22_prereg_h5_test.py` | `prereg_h5_spec.txt`, `prereg_h5_test.txt` | 2 | `docs/10_prereg_h5_wall_node.md`, `docs/11_prereg_h5_result.md` |
| `23_ell_route.py` | `ell_route.txt` | 1 | `docs/12_ell_route.md` |
| `24_doc_drift_guard.py` | `chirality_null.txt`, `doc_drift_guard.json`, `ell_route.txt`, `face_planarity_check.txt`, `frame_joint_null.txt`, `frame_lookelsewhere.txt`, `frame_robustness.txt`, `grf_sigma_ceiling.txt`, `ladder_null.txt`, `max3_location.txt`, `phase_derivation.txt`, `prereg_chirality_spec.txt`, `prereg_frame_joint_spec.txt`, `prereg_h5_spec.txt`, `prereg_h5_test.txt`, `prereg_ladder_spec_v2.txt`, `prereg_single_scale_spec.txt`, `prereg_single_scale_struct_spec.txt`, `readout_extension.txt`, `single_scale_crossmap.txt`, `single_scale_null.txt`, `single_scale_struct.txt`, `true_orbit_group_sym.txt`, `wmap_independent.txt` | 1 | `01_problem_record.md` |
| `25_frame_lookelsewhere.py` | `frame_lookelsewhere.txt` | 1 | `docs/13_frame_lookelsewhere.md` |
| `26_frame_robustness.py` | `frame_robustness.txt` | 1 | `docs/16_frame_robustness.md` |
| `27_frame_joint_null.py` | `frame_joint_null.txt`, `prereg_frame_joint_spec.txt` | 2 | `docs/15_prereg_frame_joint.md`, `docs/17_prereg_joint_null_result.md` |
| `28_ladder_null.py` | `ladder_null.txt`, `prereg_ladder_spec.txt`, `prereg_ladder_spec_v2.txt` | 2 | `docs/18_prereg_ladder_null.md`, `docs/19_prereg_ladder_result.md` |
| `29_chirality_null.py` | `chirality_null.txt`, `prereg_chirality_spec.txt` | 2 | `docs/20_prereg_chirality_null.md`, `docs/21_prereg_chirality_result.md` |
| `30_single_scale_null.py` | `prereg_single_scale_spec.txt`, `single_scale_null.txt` | 2 | `docs/22_prereg_single_scale.md`, `docs/23_prereg_single_scale_result.md` |
| `31_registry_check.py` | — | 1 | `01_problem_record.md` |
| `32_single_scale_struct.py` | `prereg_single_scale_struct_spec.txt`, `single_scale_struct.txt` | 3 | `01_problem_record.md`, `docs/23_prereg_single_scale_result.md`, `docs/25_prereg_single_scale_struct_result.md` |
| `33_crossmap_single_scale.py` | `single_scale_crossmap.txt` | 1 | `docs/25_prereg_single_scale_struct_result.md` |
| `34_check_face_planarity.py` | `face_planarity_check.txt` | 1 | `docs/26_face_planarity_check.md` |
| `35_wmap_independent.py` | `wmap_independent.txt` | 1 | `docs/27_wmap_independent_test.md` |
| `36_true_orbit_group_sym.py` | `true_orbit_group_sym.txt` | 1 | `docs/28_true_orbit_group_check.md` |
| `37_max3_location_vs_skeleton.py` | `max3_location.txt` | 1 | `docs/29_max3_location_vs_skeleton.md` |
| `l2_independent_verify.py` | `l2_independent_verify.json` | 1 | `01_problem_record.md` |
| `l3_doc_crosscheck.py` | `l2_independent_verify.json`, `l3_doc_crosscheck.json` | 1 | `01_problem_record.md` |

## 二、產物登記（data/*.txt|json → 生產腳本 → 引用文檔）

| 產物 | 生產腳本 | 引用文檔 |
|:--|:--|:--|
| `all_node_temps_smoothed.txt` | `01_hot_node_mean.py`, `10_hallucination_check.py`, `16_audit_verify.py`, `19_grf_sigma_ceiling.py` | `01_problem_record.md`, `SESSION_START.md` |
| `allsky_hotspots.txt` | `03_allsky_hotspots.py`, `10_hallucination_check.py` | `01_problem_record.md` |
| `antipode_scan.txt` | `02_antipode_scan.py`, `10_hallucination_check.py` | `01_problem_record.md`, `SESSION_START.md` |
| `audit_results.json` | `16_audit_verify.py` | `01_problem_record.md` |
| `audit_results_selftest.json` | `16_audit_verify.py` | `01_problem_record.md` |
| `chirality_null.txt` | `16_audit_verify.py`, `24_doc_drift_guard.py`, `29_chirality_null.py` | `docs/21_prereg_chirality_result.md` |
| `cross_map_validation.txt` | `09_cross_map.py`, `09b_save_results.py`, `09c_cross_map_fast.py`, `10_hallucination_check.py`, `12_independent_doc_verify.py`, `14_f7_foreground_diagnosis.py` | `01_problem_record.md`, `independent_audit_20260909.md` |
| `doc_drift_guard.json` | `16_audit_verify.py`, `24_doc_drift_guard.py` | `01_problem_record.md` |
| `ell_route.txt` | `16_audit_verify.py`, `23_ell_route.py`, `24_doc_drift_guard.py` | `docs/12_ell_route.md` |
| `face_planarity_check.txt` | `16_audit_verify.py`, `24_doc_drift_guard.py`, `34_check_face_planarity.py` | `01_problem_record.md`, `SESSION_START.md`, `docs/26_face_planarity_check.md` |
| `fib_ladder_fit.txt` | `04_fib_ladder_fit.py`, `10_hallucination_check.py`, `12_independent_doc_verify.py` | `01_problem_record.md` |
| `frame_joint_null.txt` | `16_audit_verify.py`, `24_doc_drift_guard.py`, `27_frame_joint_null.py` | `docs/17_prereg_joint_null_result.md` |
| `frame_lookelsewhere.txt` | `16_audit_verify.py`, `24_doc_drift_guard.py`, `25_frame_lookelsewhere.py` | `docs/13_frame_lookelsewhere.md` |
| `frame_robustness.txt` | `16_audit_verify.py`, `24_doc_drift_guard.py`, `26_frame_robustness.py` | `docs/16_frame_robustness.md` |
| `gain_restoration.txt` | `06_gain_restoration.py`, `10_hallucination_check.py` | `01_problem_record.md` |
| `grf_sigma_ceiling.txt` | `16_audit_verify.py`, `19_grf_sigma_ceiling.py`, `24_doc_drift_guard.py` | `docs/07_grf_sigma_ceiling.md` |
| `hot_node_temps.txt` | `01_hot_node_mean.py`, `10_hallucination_check.py`, `20_readout_extension.py` | `01_problem_record.md`, `SESSION_START.md` |
| `l2_independent_verify.json` | `16_audit_verify.py`, `l2_independent_verify.py`, `l3_doc_crosscheck.py` | `01_problem_record.md` |
| `l3_doc_crosscheck.json` | `16_audit_verify.py`, `l3_doc_crosscheck.py` | `01_problem_record.md` |
| `ladder_null.txt` | `16_audit_verify.py`, `24_doc_drift_guard.py`, `28_ladder_null.py` | `docs/19_prereg_ladder_result.md` |
| `max3_location.txt` | `16_audit_verify.py`, `24_doc_drift_guard.py`, `37_max3_location_vs_skeleton.py` | `docs/29_max3_location_vs_skeleton.md` |
| `multiscale_scan.txt` | `08_multiscale.py`, `10_hallucination_check.py`, `12_independent_doc_verify.py` | `01_problem_record.md`, `independent_audit_20260909.md` |
| `o2_crosscheck_vs_p4.txt` | `16_audit_verify.py`, `18_crosscheck_coloring_vs_p4.py` | `01_problem_record.md` |
| `o2_true_coloring.txt` | `16_audit_verify.py`, `17_true_orbit_coloring.py`, `18_crosscheck_coloring_vs_p4.py` | `01_problem_record.md` |
| `o2_true_coloring_stats.txt` | `16_audit_verify.py`, `17_true_orbit_coloring.py` | `01_problem_record.md` |
| `o2_true_graph.txt` | `16_audit_verify.py`, `17_true_orbit_coloring.py`, `18_crosscheck_coloring_vs_p4.py` | `01_problem_record.md` |
| `phase_derivation.txt` | `16_audit_verify.py`, `21_phase_derivation.py`, `24_doc_drift_guard.py` | `docs/09_phase_derivation_nogo.md` |
| `prereg_chirality_spec.txt` | `16_audit_verify.py`, `24_doc_drift_guard.py`, `29_chirality_null.py` | `docs/20_prereg_chirality_null.md` |
| `prereg_frame_joint_spec.txt` | `16_audit_verify.py`, `24_doc_drift_guard.py`, `27_frame_joint_null.py` | `docs/15_prereg_frame_joint.md` |
| `prereg_h5_spec.txt` | `16_audit_verify.py`, `22_prereg_h5_test.py`, `24_doc_drift_guard.py` | `01_problem_record.md`, `docs/10_prereg_h5_wall_node.md` |
| `prereg_h5_test.txt` | `16_audit_verify.py`, `22_prereg_h5_test.py`, `24_doc_drift_guard.py` | `docs/10_prereg_h5_wall_node.md`, `docs/11_prereg_h5_result.md` |
| `prereg_ladder_spec.txt` | `16_audit_verify.py`, `28_ladder_null.py` | `docs/18_prereg_ladder_null.md` |
| `prereg_ladder_spec_v2.txt` | `16_audit_verify.py`, `24_doc_drift_guard.py`, `28_ladder_null.py` | `01_problem_record.md` |
| `prereg_single_scale_spec.txt` | `16_audit_verify.py`, `24_doc_drift_guard.py`, `30_single_scale_null.py` | `docs/22_prereg_single_scale.md` |
| `prereg_single_scale_struct_spec.txt` | `16_audit_verify.py`, `24_doc_drift_guard.py`, `32_single_scale_struct.py` | `01_problem_record.md` |
| `readout_extension.txt` | `16_audit_verify.py`, `20_readout_extension.py`, `24_doc_drift_guard.py` | `docs/08_readout_extension_negative.md` |
| `single_scale_crossmap.txt` | `16_audit_verify.py`, `24_doc_drift_guard.py`, `33_crossmap_single_scale.py` | `docs/25_prereg_single_scale_struct_result.md` |
| `single_scale_null.txt` | `16_audit_verify.py`, `24_doc_drift_guard.py`, `30_single_scale_null.py` | `docs/23_prereg_single_scale_result.md` |
| `single_scale_struct.txt` | `16_audit_verify.py`, `24_doc_drift_guard.py`, `32_single_scale_struct.py` | `docs/25_prereg_single_scale_struct_result.md` |
| `true_orbit_group_sym.txt` | `16_audit_verify.py`, `24_doc_drift_guard.py`, `36_true_orbit_group_sym.py` | `docs/28_true_orbit_group_check.md` |
| `wiener_filter.txt` | `07_wiener_filter.py`, `10_hallucination_check.py`, `12_independent_doc_verify.py`, `13_supplementary_verify.py` | `01_problem_record.md` |
| `wmap_independent.txt` | `16_audit_verify.py`, `24_doc_drift_guard.py`, `35_wmap_independent.py` | `docs/27_wmap_independent_test.md` |

## 三、判定

```
A. .py 位置：scripts/ 外 0 支
B. 孤兒腳本（無任何 md 提及）：0
C. 無文檔記錄之產物：0
D. 文檔 → 腳本斷鏈：0
⟹ PASS
```

## 四、L1 雙跑與四件套

```
L1：01–16, 19–32（09/09b/17/18 排除）＋ l2_independent_verify 皆 ×2 byte-identical、rc 0/0
四件套：01_problem_record.md（§A–§R）｜SESSION_START.md（現況段 append-only）｜final_result.md（四族判定＋結構值測試）｜README.md（檔案表／依賴／註冊）
```
