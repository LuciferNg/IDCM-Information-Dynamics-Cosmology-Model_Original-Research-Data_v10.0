# P4 — cmb_cold_spot（CMB 大冷斑：拓撲干涉節點）

## 狀態: ⚫ **已結案 — 負結果**（2026-11-04；register `P4` verdict = negative）

**假說判詞**：A₅ 60 節點圖像（冷斑 = A₅ 拓撲干涉節點）**否證**。
Planck 11 項大尺度異常命中 **0/11**；A₅ 31 條對稱軸 vs 6 個異常方向全不顯著（最小 44.7%）；
A₅ 群自生成 null 下圖拓撲可變（30/60/90/120 邊，與冷斑同構僅 12/100）；
節點溫度統計 p = 0.475。詳見 `docs/33_cmb_observational_position.md`。

**保留資產**（觀測事實／方法，與假說成敗無關）：冷斑 (209°,−57°)、−134.19 μK、R8=4.17°、
SMICA 處理鏈（8 支 script 可重現）、Planck 全天空 RMS 4.064463×10⁻⁵。

**移交**：後續 CMB 大尺度異常研究已於 **v11 開 M17**
（`../IDCM-v11.0--Reality-Architecture/main_problems/m17_cmb_large_scale_anomalies/`）
—— 由觀測異常清單出發，唔再由 A₅ 群往觀測套。跨版本只作文字引用，唔經 register handoff。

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