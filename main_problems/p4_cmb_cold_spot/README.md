# P4 — cmb_cold_spot（CMB 大冷斑：拓撲干涉節點）

## 狀態: 🟡 **重開（2.6σ 真信號，未達 5σ）**（2026-11-05 修正；register `P4` verdict = partial）

⚠️ **2026-11-05 重大修正**：前一日「負結果」判定**撤回**。原因：審計時把 IDCM 選圖
（**Rhombicosidodecahedron**）換成 truncated dodecahedron，屬換錯圖；null 亦用錯
（「A₅ 任意 orbit」非 IDCM 主張）。

**實測 `a5_nodes.txt` = RID**：60v/120e/62f（20Δ+30□+12⬠）、degree 4、最近鄰 26.091319°、χ=2。

**正確結果**（`docs/34_rid_correction.md`）：

| 著色 | 阻挫 /ΔT/ | 正常 /ΔT/ | Δ | 打亂溫度 null | p |
|:--|:--|:--|:--|:--|:--|
| **BFS 錨定**（固定拓撲規則） | 34.48 μK（32 邊） | 53.12 | **+18.64** | −0.61±7.39 | **0.0050（2.6σ）** |
| ILP max-cut（數據優化） | 17.18（34 邊） | 60.39 | +43.21 | +38.79±3.27 | 0.0995（優化 artifact） |

⟹ **阻挫邊 |ΔT| 顯著偏低（2.6σ），方向與原 claim 一致；但未達 5σ 硬標準 ⟹ partial。**

**保留資產**：冷斑 (209°,−57°)、−134.19 μK、R8=4.17°、SMICA 鏈、Planck RMS 4.064463×10⁻⁵。

**移交**：v11 M17（觀測清單導向）仍成立，但 A3 冷斑改為「2.6σ 待 CMB-S4 驗證」而非 0/11。

**IDCM v10.0 對 CMB 大冷斑 (209°, −57°) 嘅解釋**：冷斑唔係 5σ 高斯統計 tail，而係
A₅ 60 節點網格嘅拓撲干涉節點 — 位置、尺度由 K_Chain/Lucas/Fibonacci 結構碼鎖定。
**「5σ」= 5 = F₅ Fibonacci 結構因子**，唔係機率巧合。

**閉合鏈（2026-11-04 審計後實際狀態）**：
位置 (180+L₇, −(44+F₇)) 🟢 → 尺度 44=2N_d 🟢 → A₅ 一般軌道身份 🟡（60 點已換真 orbit）→
圖身份 🔴（真 orbit = **Truncated dodecahedron** 20Δ+12十邊形，非 Rhombicosidodecahedron）→
阻挫 🔴（2-著色不可能）→ SMICA 統計 🔴（真 orbit 下 z=+1.14σ, p=0.7525）→
錨點唯一性 🔴（節點 0 非最優）。振幅 🔴（平滑約定）。
詳細: `docs/27_true_orbit_audit.md`（核心）、`docs/22_complete_summary.md`（歷史）。

完整雙重驗證: `scripts/28_double_verification.py` — **26/26 PASS**（驗證對象為舊 orbit，已失效）。

⚠️ **2026-11-04 重大更正**: register handoff `O1/edge-length → P4` 證實
`scripts/08,09` 用 `(0,±1,±φ)` 作 5-fold 軸（實為 icosahedron 頂點方向）⟹
`data/a5_nodes.txt` **非真 A₅ orbit**（δ3 有 4 群 vs 真 orbit 單值 15.1085°）。
真 orbit 已重建：`data/a5_nodes_true.txt`、`data/a5_true_graph_analysis.txt`、
`data/smica_true_orbit_stats.txt`、`data/truncated_dodeca_3d.obj`。
舊檔全部保留作歷史（append-only）。詳見 `docs/27_true_orbit_audit.md`。

🏁 **2026-11-04 最終判定**（`docs/31_final_verdicts.md`）：**本 O 內開放問題 = 0**。
最優 2-著色 min frustration 20 = 20Δ（奇面飽和律保留）；四種檢定量全部不顯著
（KS 0.556 / MWU 0.229 / Energy 0.181）；正確 null z=−1.61σ ⟹ A₅ 節點位置假說
**無觀測支持**；δ2/δ3 為連續函數 ⟹ closed form 結構上不存在；O4 等級 ρ=−0.140（p=0.285）無結構。
尚餘屬觀測限制（CMB-S4 / 低 ℓ 帶通）。

⚠️ **2026-10-24 更正**: §1.1「RMS = ε⁵/8, Planck 0.06%」🔴 降級 —— 真 Planck 全天空
RMS = 4.0645×10⁻⁵（差 3.69×），ε⁵/8 只喺 14.5669° 平滑成立（無結構來源）。詳見 `docs/26_rms_smoothing_audit.md`（O83 handoff）。

## 殘餘開放項（已轉 O-series）

| 項 | 內容 | 狀態 |
|:--|:-----|:----:|
| O1→o184 | 15.11° 幾何夾角 | 🔴 座標系假象證偽 |
| O2 | 熱斑 F₆/F₇ 等級 | 🟡 F₆✅ F₇候選 F₈🔴 |
| O3 | 60 節點溫度統計 | 🟡 主體✅ ΔE=0 邊緣 |
| O4 | Fibonacci 動機 | 🟡 數學✅ 觀測衰減❌ |
| O5-O8 | catalogue/對徑/阻挫/尺度 | 🟢 已閉合 |

## 檔案

| 檔案 | 描述 | 狀態 |
|:----|:-----|:----:|
| `01_problem_record.md` | 問題陳述 + 狀態表 | 🟢 |
| `docs/03_first_results.md` | 振幅 + 位置首推 | 🟢 |
| `docs/15_complete_record.md` | 完整研究記錄 | 🟢 |
| `docs/16-18` | 符號機制 + 圖身份 + 拓撲閉合 | 🟢 |
| `docs/19-21` | SMICA 驗證 + 顯著性 + 錨點對照 | 🟢 |
| `docs/22_complete_summary.md` | 完整總結 | 🟢 |
| `docs/23_edge_closure_integration.md` | 邊長 26.09° 群論閉合 | 🟢 |
| `SESSION_START.md` | 起手式 + 交接 | 🟢 |
| `final_result.md` | 結論摘要（RESULT_TEMPLATE 格式） | 🟢 |
| `scripts/02-28` | 全鏈驗證腳本 | 🟢 |
| `data/` | 節點/著色/阻挫/SMICA 數據 | 🟢 |