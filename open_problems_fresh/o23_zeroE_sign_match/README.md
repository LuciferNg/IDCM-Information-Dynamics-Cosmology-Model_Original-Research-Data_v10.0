# O23 — ΔE=0 節點符號匹配率（75% vs 58%）

## 狀態: 🟢 已閉合（verdict = closed）

PID v10.0/O23 ｜ 建立 2026-08-17 ｜ 最後同步 2026-12-26

## 問題陳述

O3 衍生 O3-3：ΔE=0 節點（12 個）符號匹配率 75%（9/12）vs 非 ΔE=0（48 個）58%（28/48）
—— 此 16.7 pt 差異有無統計意義？

## 一頁摘要

**判詞**：無統計顯著差異。Fisher two-sided **p=0.340**（one-sided 0.236）；bootstrap
P(≥75%) **0.236**；logistic 控制 |T| 後 β₂=0.93 **CI [−0.51, 34.7] 跨零**。
75% 完全落喺隨機波動範圍（置換 mean 61.7% ± 12.7%）。

**功效（2026-12-26 第二輪再核）**：Fisher 2×2 在 n=60 下功效僅 **0.1075**；
連續統計量（Spearman ρ 0.4559–0.5692／Welch t 0.4686）達中等 ⟹
「永久 underpowered」係**統計量選擇 artifact**，已撤回（C8）。達 80% 功效：
ρ 檢定 n≈103–137；Fisher 2×2 n≈500（1:4 設計；C7）。

**多重比較（QA2）**：FWER 以 max-z 校正 ＝ i.i.d. **0.0918**／旋轉 SO(3) **0.0537**／
經度-only（緯度固定）**0.1508** ⟹ 全部 > 0.05。★ 旋轉虛無保留 CMB 自身結構，
其 p **反而更細** ⟹ 弱信號**不可**歸因 CMB 自然起伏；但緯度控制令 p 回升 ⟹
**XM1 混淆實質存在**（已量化）。

**留一法（CK1）**：\|Δρ\| 中位 **0.0142 < 0.02**；60 次 LOO 之 Fisher 顯著 **0/60**（三圖）
⟹ 弱信號**非單點 artifact**。剔除 node 0（冷斑中心）匹配率回落 **0.62–0.65 pt**、ΔE=0 不變。

**跨地圖穩健**：SMICA／NILC／Commander 三圖 ΔE=0 匹配率**完全相同 75.0%**，
r > 0.995 ⟹ 非地圖 artifact。NILC 63.3% vs 61.7% 之差異僅源於 node 48（|T|≈1 μK 近零 flip）。

**歸屬更正**：「coloring = BFS parity」係**上游 O3 §5（2026-08-17）已閉合結果**，
O23 只作 60/60 獨立重算，**不宣稱新發現**。⟹ `color` 係圖論標籤非溫度預言，
本 O 之「匹配率」檢定測嘅係「標籤與溫度之巧合程度」，**唔係 IDCM 理論之預言能力**。

## 判詞對照

| 項 | 判 | 文檔 |
|:--|:--|:--|
| ΔE=0 vs 非 ΔE=0 符號匹配 | 🟢 無差異（H1 接受） | `03_derivation_statistical_significance.md` |
| 整體 61.7% vs 50% | 🟡 方向對·強度不足（p=0.0925） | `04_derivation_extended_questions.md` Q1 |
| 冷/熱組差異 | 🟢 零差異（Fisher p=1.000） | `04_derivation_extended_questions.md` Q2 |
| Spearman ρ（pred_sign × T） | 🟡 邊際 0.241（p=0.064） | 同上 Q3 |
| 三地圖一致 | 🟢 非 artifact | `05_derivation_cross_map_verification.md` |
| BFS parity 著色身份 | 🟢 屬 O3；本 O 重算 60/60 | `06_derivation_coloring_structure.md` |
| 高緯 4 ΔE=0 符號 | 🟡 3/4，binom p=0.3125，非獨立檢驗 | `03_derivation_...` §3 步驟 7 |
| 留一法影響力（CK1） | ✅ 非單點 artifact（\|Δρ\| 中位 0.0142；0/60 顯著） | `08_derivation_residual_ck1.md` |
| 三重置換虛無（QA2） | 🟡 FWER 0.0918／0.0537／0.1508（全 > 0.05） | `09_derivation_residual_qa2_null.md` |
| 功效再核（SA1） | 🟡 🔴→🟡；Fisher 0.1075 vs 連續 0.5692 | `10_derivation_residual_sa1_power.md`、`12_derivation_residual_sa5_neff.md` |
| 120 點集可行性（SA4） | 🔴 **閉合**：唯一 120 集係邊中點環，無 parity 標籤 | `10_derivation_...` §11 |
| 後驗「低 \|T\| 易 match」 | 🔴 **否證**（AUC 0.540541，方向相反） | `09_derivation_...` §6 |
| n_eff 結構公式（SA5） | ✅ **閉合**：\|ΔR\| 0.007912、\|Δn_eff\| 0.9844 | `12_derivation_residual_sa5_neff.md` |

**高緯 4 ΔE=0 節點正典集**（ΔE=0 ∩ |b|≥20°，來源 O3 `03_red_flag_galactic_plane.md` §建議修正 3）：
`{10, 22, 25, 32}`（b = +60.4° / −30.0° / −62.7° / +34.2°）；匹配 3/4 = 75%，全部屬 ΔE=0 組。

## 檔案索引（全路徑：`open_problems_fresh/o23_zeroE_sign_match/`）

**四件套＋索引**：`problem_start.md`、`SESSION_START.md`、`README.md`（本文）、`final_result.md`、
`01_problem_record.md`（append-only 時序 19 條＋推導文檔索引＋更正記錄 C1–C10）、
`02_results.md`（結果摘要＋驗證確認＋§八 C1–C5＋§九 殘留攻堅）、
`07_audit_verify_20261226.md`（第一輪審計）、`11_audit_verify_residual_20261226.md`（殘留攻堅審計）

**推導文檔（8 份）**：`03_derivation_statistical_significance.md`、
`04_derivation_extended_questions.md`、`05_derivation_cross_map_verification.md`、
`06_derivation_coloring_structure.md`、
`08_derivation_residual_ck1.md`、`09_derivation_residual_qa2_null.md`、
`10_derivation_residual_sa1_power.md`、`12_derivation_residual_sa5_neff.md`

**腳本（16 支）**：`scripts/01_zeroE_sign_analysis.py`、`scripts/02_extended_questions.py`、
`scripts/03_cross_map_push_all.py`、`scripts/08_ck1_leave_one_out.py`、
`scripts/09_qa2_joint_null.py`、`scripts/10_sa1_power_reexam.py`、`scripts/12_sa5_neff_structural.py`、
`scripts/13_qa6_beam_robustness.py`、
`scripts/95_verify_node_set_120.py`、`scripts/96_verify_coord_rounding.py`、
`scripts/97_verify_extraction.py`、
`scripts/98_verify_nilc_diff.py`、`scripts/98_doc_audit.py`（97/97）、
`scripts/99_verify_all.py`（13/13）、`scripts/99_final_crosscheck.py`（44/44）、
`scripts/99_flat_audit.py`（29/29 ＋ `--rerun` 43/43 決定性）

**數據（10 份）**：`data/zeroE_sign_analysis.json`、`data/02_extended_questions.json`、
`data/cross_map_sign_analysis.json`、`data/08_ck1_leave_one_out.json`、
`data/09_qa2_joint_null.json`、`data/10_sa1_power_reexam.json`、
`data/12_sa5_neff_structural.json`、`data/95_verify_node_set_120.json`、`data/96_verify_coord_rounding.json`

**Log**：`logs/<script>.txt`（每支一份；`99_flat_audit_rerun.txt` 為 `--rerun` 版）

**上游數據（非本地）**：O3 `o3_node_temperatures/data/node_temps.txt`（60 節點溫度）；
`cmb_cold_spot/data/a5_nodes.txt`（節點座標）；
`o5_catalog_compare/data/smooth_cache/{smica2,nilc2,commander}_smooth4.17.fits`（三地圖）

## 重跑指令

```bash
cd open_problems_fresh/o23_zeroE_sign_match
for s in scripts/[0-9]*.py; do /usr/bin/python3 "$s" > "logs/$(basename $s .py).txt" 2>&1; echo "$s rc=$?"; done
```

## 依賴

上游：**O3**（`o3_node_temperatures`，節點溫度＋著色；`03_red_flag_galactic_plane.md` 定高緯 4 節點正典）
旁支：`cmb_cold_spot`（節點座標）、`o5_catalog_compare`（三地圖平滑 cache）
下游：無（本 O 為終端查詢型；結論不構成任何他 O 之推導輸入）

★ 本 README 唔作狀態權威；狀態以 `final_result.md` 與 register 為準。