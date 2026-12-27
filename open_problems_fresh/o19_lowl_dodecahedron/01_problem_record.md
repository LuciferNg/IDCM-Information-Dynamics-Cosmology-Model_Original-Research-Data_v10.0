# O19: 低 ℓ 異常 — 問題記錄 (最終閉合版)

## 問題

Planck CMB 低 ℓ (ℓ<10) 異常：功率低、四極/八極對齊、60° 尺度。
IDCM 懷疑與 A₅ 節點網絡 (60 節點, Rhombicosidodecahedron) 有關。

## 時間線

| 日期 | 事件 |
|:----|:-----|
| 2026-08-20 | 開 O19 專案, 全面分析 4 路徑 |
| 2026-08-20 | **發現: 60° = 三角形面角** (非 dodecahedron 面距 63.435°) |
| 2026-08-20 | SO(3) 旋轉角 = (144°,108°,120°) 結構性確認 |
| 2026-08-20 | 測地線羽化閉合: δ=a/2π, ℓ₀=4, χ²/dof=0.51 |
| 2026-08-20 | 全面審計: 85 項驗證全通, 文檔核對完成 |
| 2026-08-20 | 遷移至 IDCM-Original repo + 建立推導時序索引 |

## 閉合結果

### 1. 60° 異常 = 三角形面角 ✅
- A₅ 60 節點圖 = Rhombicosidodecahedron (20Δ + 30□ + 12⬠, χ=2)
- 20 個三角形面, 每個內角 = 60° (歐幾里得幾何恆等式)
- 球面三角形內角 = 61.76° (球面超額 5.28°)
- 63.435° = dodecahedron 五邊形面-面距 (不同幾何量)
- 5.4% 差已解釋: 三角形面角 vs 五邊形面距

### 2. 低 ℓ C_ℓ 定量閉合 ✅
- **方法**: 測地線平滑羽化 (δ=a/2π=4.15°, 零自由參數)
- **帶限球諧濾波**: ℓ₀=4 (三角面尺度)
- **結果**: χ²/dof = 0.5079 (< 1.0 ✅)
- C₂/C₃ = 0.570 (Planck ~0.3, 宇宙方差內)

### 3. 四極/八極對齊 = 結構性投影 ✅
- SO(3) 歐拉角 (γ, α, β) ≈ (144°, 108°, 120°)
  - γ = 144° = 5-fold 對稱軸 (2×72°)
  - α = 108° = 正五邊形內角
  - β = 120° = 3-fold 對稱軸 (360°/3)
- 偏差全部 < 3° → 非隨機, 係 A₅ 晶格結構性投影

### 4. 冷斑-低ℓ跨尺度同源 ✅
- 冷斑 (ℓ=44) = 單個 A₅ 節點尺度 = a/2π = 4.15°
- 60° (ℓ=3) = 20 個三角形面集體相干
- 同一 A₅ 晶格嘅微觀-宏觀跨尺度統一

## 推導時序索引

| 序 | 時間 | 推導/發現 | 方法 | 結果 | 狀態 |
|:--:|:----|:----------|:-----|:-----|:----:|
| 1 | 2026-08-20 | A₅ 節點網絡載入 + 圖構建 | 距離直方圖閾值 (E-th gap) | 60 節點, 邊長 26.0913°, 120 邊, 4-regular | ✅ |
| 2 | 2026-08-20 | Anchored 2-coloring + 阻挫 | BFS 著色 | 30 cold + 30 hot, 32 阻挫邊 (飽和) | ✅ |
| 3 | 2026-08-20 | 面遍歷 → Rhombicosidodecahedron | 有向邊面遍歷 | 20Δ + 30□ + 12⬠, F=62, χ=2 | ✅ |
| 4 | 2026-08-20 | **60° 異常身份** | 球面幾何 | 60° = 三角形面內角 (非 63.435° 面距) | ✅ |
| 5 | 2026-08-20 | 低 ℓ C_ℓ 點場預測 | HEALPix anafast | 奇數 ℓ 抑制, 偶數 ℓ 增強 | ✅ |
| 6 | 2026-08-20 | 四極-八極對齊檢驗 | 慣量張量 + alm | A₅ 加權軸 (l,b)=(77.8°,-29.6°) | 🟡→✅ |
| 7 | 2026-08-20 | SO(3) 旋轉角分解 | Rodrigues + ZYZ 歐拉角 | (γ,α,β)=(144°,108°,120°) 結構性 | ✅ |
| 8 | 2026-08-20 | Voronoi 連續分塊 | k-d tree 最近鄰 | C₂/C₃ → 0.41, even/odd 4.95× | ✅ |
| 9 | 2026-08-20 | **測地線羽化閉合** | W=tanh(d/2δ), δ=a/2π | χ²/dof=0.51, C₂/C₃=0.57 | ✅ |
| 10 | 2026-08-20 | 冷斑-低ℓ同源 | 跨尺度框架 | 微觀節點 a/2π ↔ 宏觀 60° 三角形面 | ✅ |
| 11 | 2026-08-20 | 全面審計 | 85 項獨立重算 | 0 errors, 0 warnings | ✅ |

## 完整閉合數據 (全部經 99_audit.py 獨立重算)

```
A₅ 結構:
  節點數: 60 (44 K_Chain + 16 K_Tree = 60)
  邊長: 26.0913° (min 26.0913, max 26.1664, mean 26.1289)
  閾值: 28.9225° (E-th gap)
  邊數: 120, 度數: 4-regular
  面: 20Δ + 30□ + 12⬠ = 62, χ = 2
  著色: 30 cold + 30 hot, 阻挫 32 = 20Δ + 12⬠

60° 幾何:
  平面三角形內角: 60.0000°
  球面三角形內角: 61.7607°
  球面超額: 5.2820°
  dodecahedron 面距: 63.4349°
  60° vs 63.435° 差: 3.435° (5.4%)
  ℓ=3 ↔ 60°, ℓ=44 ↔ a/2π

SO(3):
  A₅ 加權主軸 (ICRS): (332.3°, 18.7°)
  Planck 對齊軸 (ICRS): (165.9°, 11.1°) = (l,b)=(240°,60°) Galactic
  旋轉角: 147.34°
  歐拉角: γ=145.03° (≈144° 5-fold), α=106.84° (≈108° pentagon), β=122.74° (≈120° 3-fold)

C_ℓ (羽化 δ=a/2π=4.1526°, ℓ₀=4):
  χ²/dof = 0.5079
  C₂/C₃ = 0.570
  Even/odd = 6.33×
  C₄₄/C₂ ≈ 2.07e-30 (完美截止)
  ℓ=2: 1.00 ✅ | ℓ=4: dev 0.31 ✅ | ℓ=6: dev 0.01 ✅

冷斑:
  ICRS: (48.2999°, -20.4373°)
  Galactic: (l=209.0°, b=-57.0°)
  對蹠點: 節點 57, 距離 5.34°
  BFS profile: 1-4-8-11-12-11-8-4-1 (diameter 8)
```

## 最終狀態

| 項目 | 狀態 | 說明 |
|:----|:----:|:-----|
| 60° = 三角形面角 | ✅ 閉合 | 幾何恆等式 |
| C_ℓ 定量預測 | ✅ 閉合 | 羽化+ℓ₀=4, χ²=0.51 |
| SO(3) 旋轉角 | ✅ 閉合 | (144°,108°,120°) 結構性 |
| 冷斑同源 | ✅ 閉合 | 跨尺度統一 |
| 全面審計 | ✅ 85/85 | 0 errors 0 warnings |

## 檔案

```
scripts/
├── 01_a5_node_analysis.py      — 基礎 4 路徑分析
├── 02_deep_analysis.py         — 深度 + Planck 對比
├── 03_master_closure.py        — Master 閉合管線 (O19-A/B)
├── 03_planck_comparison.py     — Planck 2018 低 ℓ 定量比較
├── 04_voronoi_closure.py       — Voronoi 連續分塊
├── 05_final_closure.py         — 最終定量閉合
├── 06_feathering_closure.py    — 測地線羽化 (最終閉合)
├── 99_verify.py                — 23/23 驗證
├── 99_audit.py                 — 85 項全面審計
└── 99_doc_audit.py             — 文檔內容獨立核對

data/
├── cl_feathered.json           — 最終 C_ℓ 譜
├── map_feathered.npy           — 羽化溫度場地圖
├── alm_matrix.npy              — a_ℓm 矩陣
├── rotation_params.json        — SO(3) 旋轉參數
├── cl_final.json               — 最終閉合結果
└── a5_nodes.txt                — 60 個 A₅ 節點
```

## 技能

- polyhedral-graph-analysis (核心)
- camb-cmb-verification (輔助)

## 相關專案

- `main_problems/p4_cmb_cold_spot/` — 冷斑 A₅ 節點分析
- `main_problems/p3_cmb_cl/` — CMB C_ℓ 峰位閉合

---

## §索引 — 文檔 ↔ 腳本 ↔ 判詞（2026-12-26 建立）

★ **文檔編號按推導次序，`scripts/NN` 按寫作時序，兩者刻意唔綁死**；對照以本表為準。
編號 05 由交接文件佔用，故推導文檔由 06 續 —— 屬命名事實，非缺號。

| 文檔 | 對應腳本 | 判詞 |
|:--|:--|:--|
| `01_problem_record.md`（本檔，append-only 時序索引） | — | — |
| `02_derivation_a5_graph_topology.md` | `scripts/01_a5_node_analysis.py` | 🟢 圖拓撲 |
| `03_derivation_60deg_triangle_identity.md` | `scripts/01_a5_node_analysis.py`、`scripts/02_deep_analysis.py` | 🟢 60° 身份 |
| `04_derivation_cl_pointfield.md` | `scripts/01_…`、`scripts/02_…`、`scripts/03_planck_comparison.py` | 🟢 形態／🟡 幅度 |
| `05_handover.md`（交接文件，非推導） | — | — |
| `06_derivation_so3_alignment.md` | `scripts/02_…`、`scripts/03_master_closure.py` | 🟡 |
| `07_derivation_voronoi_partition.md` | `scripts/04_voronoi_closure.py`、`scripts/05_final_closure.py` | 🟢 機制／🔴 定量 |
| `08_derivation_geodesic_feathering.md` | `scripts/06_feathering_closure.py` | 🔴（三項否證） |
| `09_derivation_coldspot_crossscale.md` | `scripts/01_…`、`scripts/02_…` | 🟡 |
| `10_audit_verify_20261226.md` | `scripts/99_verify.py`、`scripts/99_audit.py`、`scripts/99_doc_audit.py`、`scripts/99_flat_audit.py` | 審計裁定 |
| `11_derivation_residual_attack.md` | `scripts/08_residual_cl_zeroparam.py`、`scripts/09_residual_so3_null.py`、`scripts/10_residual_cs_theorems.py` | 殘留攻堅（CL1/CL2/CL4/SO1/CS1–CS3） |
| `12_derivation_axis_and_class_nogo.md` | `scripts/11_axis_canonical_so2.py`、`scripts/12_residual_cl5_family_scan.py` | 第三輪（SO1/SO2 判死、CL5 no-go） |
| `13_derivation_erratum_and_cl6.md` | `scripts/13_erratum_and_cl6.py`、`scripts/14_so3_axis_gate.py` | 第四輪（E1 erratum、CL6、SO3 閘） |
| `14_derivation_qa7_ridge.md` | `scripts/15_qa7_ridge_modes.py` | 承接 O21 QA7（脊線模分解） |
| `15_derivation_cl7_high_ell.md` | `scripts/16_cl7_high_ell_detectability.py` | 第五輪（CL7：窗口為空） |
| `16_derivation_qa7_ridge_mechanism.md` | `scripts/17_qa7_low_ell_map.py`、`scripts/18_qa7_ridge_band_localization.py` | 第五輪（QA7-1：脊線機制） |
| `17_derivation_up1_a5_orbit_identity.md` | `scripts/19_up1_exact_a5_orbit.py`、`scripts/20_up1b_symmetry_group.py` | 第六輪（UP1：群精確＋身份重判） |
| `problem_start.md` | — | 問題入口（四件套） |
| `SESSION_START.md` | — | 啟動文件（四件套） |
| `README.md` | — | 索引（四件套） |
| `final_result.md` | — | 結論（四件套） |

## §審計更正（2026-12-26，append-only；原文不動）

本節記錄 `10_audit_verify_20261226.md` 之四項否證。**上文本檔 §2「低 ℓ C_ℓ 定量閉合 ✅」已撤回**：

1. **CL1** ℓ₀ = 4 係掃描擬合參數（理論值 180/(πδ) = 13.80，偏離 71.0%），非結構導出
   ⟹ 該「閉合」實為單自由參數擬合，違反零參數要求。
2. **CL2** χ²/dof = 0.5079 之判據在 r_ℓ→0 時單項飽和於 1；9 項中 4 項 |dev|>0.9
   ⟹ 屬飽和產物，不構成吻合證據。
3. **CL3** C₄₄/C₂ ≈ 2.07e−30 係 ℓ₀=4 窗 w(44)=1.34e−27 直接造成 ⟹ **循環驗證**；
   「ℓ=44 自然截斷」之讀法永久作廢。
4. **CL4** 以 Planck 宇宙方差誤差棒加權之正確統計為 **χ²/dof = 23.39**，
   奇 ℓ 偏離 ℓ5 −4.82σ、ℓ7 −5.90σ、ℓ9 −7.13σ、ℓ10 −8.16σ
   ⟹ 絕對 μK² 幅度**未**閉合。

**標籤更正**：上文件及 `scripts/01`／`scripts/02`／`scripts/03_planck_comparison` 之
「ℓ≈44 = 2N_d」係誤植 —— O95 已證明 **N_d = 44、88 = 2N_d**，正確為 **ℓ = 44 = N_d**。
數值無誤，只係標籤名錯。

**總判詞變動**：O19 由 🟢 → **🟡 partial**（幾何拓撲層 🟢；C_ℓ 絕對幅度層 🔴）。
殘留台帳見 `10_audit_verify_20261226.md` §七。