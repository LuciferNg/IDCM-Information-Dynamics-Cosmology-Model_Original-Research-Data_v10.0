# O19 — 低 ℓ 異常 (60° 尺度, A₅ 節點網絡)

## 狀態: 🟡 部分閉合（幾何拓撲層 🟢；C_ℓ 絕對幅度層 🔴）

PID v10.0/O19 ｜ 建立 2026-08-16 ｜ 最後同步 2026-12-26

## 問題陳述

Planck 低 ℓ CMB (ℓ<10) 異常：大尺度功率偏低、四極/八極對齊 (Axis of Evil)、
約 60° 特徵尺度、冷斑 ℓ≈44（上游已閉合）。
IDCM 假設：皆為 A₅ 60 節點網絡（V=60 / E=120 / F=62 / 4-regular，邊長 **26.09°**（a=26.0913°），
斜二十面體 Rhombicosidodecahedron）之拓撲後果。

## 一頁摘要

**已閉合（幾何／拓撲）**：60° = 20 個正三角形面之歐幾里得內角（精確 60.0000°，球面 61.7607°，
超額 5.2820°）；與 dodecahedron 面-面距 **63.435°**（63.4349°）屬**兩個唔同幾何量**
⟹ 所謂「5.4% 殘差」係範疇錯配。A₅ 圖 = Rhombicosidodecahedron，χ=2；30+30 著色，
32 阻挫邊 (=20Δ+12⬠)。奇偶相消機制存在（even/odd = 6.33×，Voronoi raw C₂/C₃=0.282）。
四極-八極對齊之 SO(3) 歐拉角 ≈ (γ=**144°**, α=**108°**, β=**120°**)（實算 145.03°/106.84°/122.74°）。

**未閉合（C_ℓ 絕對幅度）**：羽化參數 ℓ₀=4 係**掃描擬合值**（理論 180/(πδ)=13.80，偏離 71%）；
χ² 判據在 r→0 時飽和（9 項中 4 項 |dev|>0.9）；C₄₄/C₂≈0 係窗強制（w(44)=1.34e−27）⟹ 循環；
Planck σ 加權 χ²/dof = **23.39**（ℓ5 −4.82σ、ℓ7 −5.90σ、ℓ9 −7.13σ、ℓ10 −8.16σ）。

## 判詞對照

| 項 | 判 | 文檔 |
|:--|:--|:--|
| 圖拓撲（V/E/F/χ/著色/阻挫） | 🟢 | `02_derivation_a5_graph_topology.md` |
| 60° = 三角形面內角 | 🟢 | `03_derivation_60deg_triangle_identity.md` |
| 低 ℓ 譜**形態**（奇偶交替） | 🟢 | `04_derivation_cl_pointfield.md` |
| 四極-八極對齊（144°/108°/120°，未做 MC null） | 🟡 | `06_derivation_so3_alignment.md` |
| Voronoi 零參數連續場（C₂/C₃=0.57 級） | 🟢 機制 / 🔴 定量 | `07_derivation_voronoi_partition.md` |
| 測地線羽化 C_ℓ 定量 | 🔴 三項否證 | `08_derivation_geodesic_feathering.md` |
| 冷斑跨尺度同源 | 🟡 | `09_derivation_coldspot_crossscale.md` |
| 殘留攻堅（CL1/CL2/CL4/SO1/CS1–CS3） | 5 🔴 閉 + 1 🟢 定理 + 1 🟡 | `11_derivation_residual_attack.md` |
| 第三輪（SO1/SO2 判死、CL5 no-go） | 2 🔴 判死 + 1 🔴 no-go | `12_derivation_axis_and_class_nogo.md` |
| 第四輪（E1 erratum、CL6、SO3 閘） | 1 🔴 erratum + 1 🔴 no-go + 1 🟢 閉 | `13_derivation_erratum_and_cl6.md` |
| 承接 O21 QA7（脊線 ℓ≤20 模分解） | 位置 🟡／形狀+幅度 🔴 | `14_derivation_qa7_ridge.md` |
| 第五輪（CL7：ε 窗口為空） | 🔴 閉 —— **C_ℓ 路線終結** | `15_derivation_cl7_high_ell.md` |
| 第五輪（QA7-1：脊線機制） | 🟢 閉 —— **脊線 = ℓ∈[61,120]，非 A₅ 非低 ℓ** | `16_derivation_qa7_ridge_mechanism.md` |
| 第六輪（UP1：群精確＋身份重判） | 🟢 閉 —— **A₅ 群 ℚ(√5) 自足；Rh 身份降為「≈」** | `17_derivation_up1_a5_orbit_identity.md` |

## 檔案索引（全路徑：`open_problems_fresh/o19_lowl_dodecahedron/`）

**四件套＋索引**：`problem_start.md`、`SESSION_START.md`、`README.md`（本文）、`final_result.md`、
`01_problem_record.md`（append-only 時序＋§索引）、`05_handover.md`（交接）、
`10_audit_verify_20261226.md`（本輪審計裁定）

**推導文檔（13 份）**：`02_derivation_a5_graph_topology.md`、
`03_derivation_60deg_triangle_identity.md`、`04_derivation_cl_pointfield.md`、
`06_derivation_so3_alignment.md`、`07_derivation_voronoi_partition.md`、
`08_derivation_geodesic_feathering.md`、`09_derivation_coldspot_crossscale.md`、
`11_derivation_residual_attack.md`、`12_derivation_axis_and_class_nogo.md`、
`13_derivation_erratum_and_cl6.md`、`14_derivation_qa7_ridge.md`、
`15_derivation_cl7_high_ell.md`、`16_derivation_qa7_ridge_mechanism.md`、
`17_derivation_up1_a5_orbit_identity.md`

**腳本（25 支）**：`scripts/01_a5_node_analysis.py`、`scripts/02_deep_analysis.py`、
`scripts/03_master_closure.py`、`scripts/03_planck_comparison.py`、
`scripts/04_voronoi_closure.py`、`scripts/05_final_closure.py`、
`scripts/06_feathering_closure.py`、`scripts/07_probe_env.py`、
`scripts/08_residual_cl_zeroparam.py`、`scripts/09_residual_so3_null.py`、
`scripts/10_residual_cs_theorems.py`、`scripts/11_axis_canonical_so2.py`、
`scripts/12_residual_cl5_family_scan.py`、`scripts/13_erratum_and_cl6.py`、
`scripts/14_so3_axis_gate.py`、`scripts/15_qa7_ridge_modes.py`、`scripts/99_verify.py`（23/23）、
`scripts/16_cl7_high_ell_detectability.py`、`scripts/17_qa7_low_ell_map.py`、
`scripts/18_qa7_ridge_band_localization.py`、`scripts/19_up1_exact_a5_orbit.py`、
`scripts/20_up1b_symmetry_group.py`
`scripts/99_audit.py`（91 項）、`scripts/99_doc_audit.py`、
`scripts/99_flat_audit.py`（F1–F7＋決定性）

**數據（26 份＋raw 2 份）**：`data/a5_nodes.txt`、`data/results.json`、`data/deep_results.json`、
`data/planck_comparison.json`、`data/rotation_params.json`、`data/alm_matrix.npy`、
`data/cl_spectrum.json`、`data/voronoi_map.npy`、`data/cl_final_voronoi.json`、
`data/cl_final.json`、`data/cl_feathered.json`、`data/map_feathered.npy`、
`data/cl_zeroparam_residual.json`、`data/so3_null_test.json`、`data/cs_theorems.json`、
`data/axis_canonical_so2.json`、`data/cl5_family_scan.json`、`data/erratum_and_cl6.json`、
`data/so3_axis_gate.json`、`data/qa7_ridge_modes.json`、`data/99_flat_audit.json`；
`data/cl7_high_ell_detectability.json`、`data/qa7_low_ell_map.json`、
`data/qa7_ridge_band_localization.json`；`data/up1_exact_a5_orbit.json`、
`data/up1b_symmetry_group.json`；
raw：`data/raw/COM_PowerSpect_CMB-TT-full_R3.01.txt`、
`data/raw/COM_PowerSpect_CMB-base-plikHM-TTTEEE-lowl-lowE-lensing-minimum-theory_R3.01.txt`

**Log**：`logs/<script>.txt`（每支一份）

## 重跑指令

```bash
cd open_problems_fresh/o19_lowl_dodecahedron
for s in scripts/*.py; do /usr/bin/python3 "$s" > "logs/$(basename $s .py).txt" 2>&1; echo "$s rc=$?"; done
/usr/bin/python3 scripts/99_flat_audit.py --rerun
```

## 依賴

上游：`p4_cmb_cold_spot`（冷斑位置＋`data/a5_nodes.txt`）／O95（N_d=44 唯一性, closed）
下游：`p3_cmb_cl`（峰位）；**任何引用本記錄「χ²/dof=0.51 已閉合」之記錄須改述**（本輪已降級）

★ 本 README 唔作狀態權威；狀態以 `final_result.md` 與 register 為準。