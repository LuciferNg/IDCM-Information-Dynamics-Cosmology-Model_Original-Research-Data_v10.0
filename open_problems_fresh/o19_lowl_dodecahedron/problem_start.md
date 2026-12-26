# O19 — 問題入口（problem_start）

## 狀態: 🟡 部分閉合（幾何拓撲層 🟢；C_ℓ 絕對幅度層 🔴）

- PID：v10.0/O19
- 建立：2026-08-16
- 最後同步：2026-12-26（本輪 audit-verify ＋ 推導文檔層補齊）
- 目錄：`open_problems_fresh/o19_lowl_dodecahedron/`

## 一、問題陳述（原始）

Planck 低 ℓ CMB 異常（ℓ<10）：大尺度功率偏低、四極/八極對齊（Axis of Evil）、
約 60° 特徵尺度、以及冷斑（ℓ≈44，上游已閉合）。
IDCM 假設：此四項皆為 A₅ 60 節點網絡（V=60 / E=120 / F=62 / 4-regular，
斜二十面體 Rhombicosidodecahedron）之拓撲後果。

### 起始事實表

| 項 | 起始值 | 來源 |
|:--|:--|:--|
| A₅ 節點數 | 60 | 群論 \|A₅\|；= 44 (K_Chain) + 16 (K_Tree) |
| A₅ 邊長 | a = 26.0913° | 上游冷斑記錄 `data/a5_nodes.txt`（60 節點 true 檔） |
| dodecahedron 面-面距角 | 63.4349° | 立體幾何（文獻） |
| Planck 低 ℓ C_ℓ | C₂=168 … C₁₀=900 μK² | arXiv:1807.06209（外部） |

### 起始缺口

1. 60° 異常 vs 63.435° 之 5.4% 差未解釋。
2. 低 ℓ C_ℓ 無零參數定量預測。
3. 四極-八極對齊之軸與 A₅ 軸關係未定。
4. 冷斑與低 ℓ 是否同源未證。

## 二、閉合結果對照表

| # | 缺口 | 判詞 | 證據文檔 |
|:--|:--|:--|:--|
| 1 | 60° vs 63.435° | 🟢 60° = 20Δ 之**三角形面內角**（精確 60.0000°）；63.4349° 係面-面距，屬另一幾何量 ⟹ 5.4% 非殘差 | `03_derivation_60deg_triangle_identity.md` |
| 2 | 低 ℓ C_ℓ 定量 | 🔴 **不閉合**：ℓ₀=4 為掃描擬合參數（距理論 13.80 達 71%）；判據飽和；C₄₄/C₂ 循環；Planck σ 加權 χ²/dof=23.39（奇 ℓ −4.8…−8.2σ） | `08_derivation_geodesic_feathering.md` §六 |
| 3 | 四極-八極對齊 | 🟡 歐拉角 (145.03°, 106.84°, 122.74°) 距多面體角 (144°,108°,120°) <3°，**但未做 MC null test** | `06_derivation_so3_alignment.md` §六 |
| 4 | 冷斑同源 | 🟡 冷斑 ℓ=44=**N_d** 與 a/2π=4.1526° 差 1.49%；但「同源」未證（a/2π 為定義選擇、15 倍比值未導出、A₅ 非中心對稱） | `09_derivation_coldspot_crossscale.md` §六 |
| — | 圖拓撲（前置） | 🟢 V=60/E=120/F=62(20Δ+30□+12⬠)/4-regular/χ=2/30+30/32 阻挫 | `02_derivation_a5_graph_topology.md` |
| — | 低 ℓ 譜**形態**（奇偶交替） | 🟢 奇 ℓ 結構性壓制、偶數增強（機制存在，幅度偏小 1–2 個數量級） | `04_derivation_cl_pointfield.md` |
| — | Voronoi 連續場 | 🟢 零參數 C₂/C₃=0.282、even/odd=9.07（nside 64→512 穩健 Δ<3%） | `07_derivation_voronoi_partition.md` |

## 三、驗證與文檔

- **腳本**：10 支，全 rc=0（`scripts/01_a5_node_analysis.py` … `scripts/99_doc_audit.py`）。計數見 `logs/`。
- **審計**：
  - `scripts/99_verify.py` — 23/23 通過
  - `scripts/99_audit.py` — 0 errors（85 項獨立重算）
  - `scripts/99_doc_audit.py` — 0 errors（四份記錄文檔數值核對）
  - `scripts/99_flat_audit.py` — 推導文檔層 F1–F7 ＋ 全鏈重跑決定性
- **數據零漂移**：重跑前後 `data/*` sha256 逐檔相同。
- **register**：v10.0/O19 state=partial（verdict=partial），入站 0。
- **四件套**：`problem_start.md`（本文）、`SESSION_START.md`、`README.md`、`final_result.md`；
  `01_problem_record.md` 為 append-only 時序索引（含 doc↔script 對照表）。
- **推導文檔**：02 / 03 / 04 / 06 / 07 / 08 / 09 / 11 / 12 / 13（10 份，root 平排編號）；
  `05_handover.md` 為交接文件（佔編號 05，非推導文檔）；`10_audit_verify_20261226.md` 為審計裁定。

## 四、殘留（第四輪攻關後：3 項）

| 碼 | 項 | 狀態 |
|:--|:--|:--|
| **CL7** | 把 ε = 1/45 之 A₅ 調製推到 **ℓ ≳ 100** 作可證偽檢驗（含 ℓ≈180/a = 6.9 峰之相位） | 🔴 **最大** |
| **UP1** | 節點座標只 4 位小數 ⟹ 需代數精確座標（已 handoff → P4） | 🟡 上游域 |
| VN1 | Voronoi 硬邊界 Gibbs | 🟢 已處理 |

### 第四輪（erratum ＋ CL6 ＋ SO3 閘）

| 碼 | 原問題 | 終判 |
|:--|:--|:--|
| **E1** | 觀測數據權威性／單位 | 🔴 **erratum 已立**：內嵌值與權威 R3.01 最大差 **1.811×**；且全程將 **D_ℓ** 當 **C_ℓ** ⟹ 全部 χ² superseded |
| **CL6** | 低 ℓ 譜形須尺度無關機制 | 🔴 **閉（no-go ＋ 正面結論）**：觀測譜 = 尺度無關（M0 χ²/dof=**0.492**，0 形狀參數）；A₅ ±1 模板 **5.09**（差 10.3×）；IDCM ε=1/45 相容（**0.537**）但幅度 9.6% ≪ 宇宙方差 ⟹ 低 ℓ 不可證偽 |
| **SO3** | 軸良態性須事前證明 | 🟢 **閉（閘已立並示範）**：G1/G2/G3；canon 慣量軸 G1+G2 全 FAIL、ℓ=2 帶限軸 PASS |

**ℓ=2 虧缺（正確約定）** = 0.222×ΛCDM = **−2.38σ**；其餘 ℓ=3..10 全部 **|σ| ≤ 1.01**
⟹ 「低 ℓ 異常」實際只剩**單一低四極**，奇偶交替無統計顯著性。

### 已判死／已閉（第一至四輪累計 12 項）

| 碼 | 終判 |
|:--|:--|
| CL1 | 🔴 閉（no-go）：ℓ₀ 176 點掃描 χ² 全域最小（判詞不依賴具體數據） |
| CL2 | 🔴 閉：判據口徑廢除，改用非對稱誤差 χ² |
| CL4 | 🔴 閉（no-go，機制更正）：模板峰在 ℓ_a = 180/a = 6.899 |
| CL5 | 🔴 閉（no-go）：4 個可測 sub-structure 族全不可解釋譜形 |
| CL6 | 🔴 閉（見上） |
| CS1 | 🔴 閉（no-go）：a/2π = 180/N_d 差 1.507%；Niven ⟹ 對任何 N 不可能 |
| CS2 | 🔴 閉（no-go）：同 CS1 |
| CS3 | 🟢 閉（定理）：det(−I)=−1 ⟹ −I ∉ SO(3) ⟹ A₅ 軌道必非中心對稱 |
| SO1 | 🔴 判死：canon 軸病態；良態軸下 0.05σ |
| SO2 | 🔴 判死：`I_w` 因 tr=Σw=0 ⟹ λ 近簡併 |
| SO3 | 🟢 閉（閘） |
| E1 | 🔴 erratum 已立 |

詳見 `11_derivation_residual_attack.md`、`12_derivation_axis_and_class_nogo.md`、
`13_derivation_erratum_and_cl6.md`；台帳全文見
`10_audit_verify_20261226.md` §七＋§十＋§十一＋§十二。