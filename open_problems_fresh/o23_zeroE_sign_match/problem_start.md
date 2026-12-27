# O23 — 問題入口（problem_start）

## 狀態: 🟢 已閉合（verdict = closed）

- PID：v10.0/O23
- 建立：2026-08-17
- 最後同步：2026-12-26（本輪 audit-verify ＋ 推導文檔層補齊）
- 目錄：`open_problems_fresh/o23_zeroE_sign_match/`

## 一、問題陳述（原始）

O3（60 節點溫度統計）衍生問題 **O3-3**：

ΔE=0 節點（12 個，k=2 零能量寫入位元）嘅「冷色/熱色」符號匹配率係 **75%（9/12）**，
非 ΔE=0 節點（48 個）係 **58%（28/48）**。

**此 16.7 個百分點差異有無統計意義？**

### 起始事實表

| 項 | 起始值 | 來源 |
|:--|:--|:--|
| ΔE=0 節點 | {10,12,19,22,23,25,28,32,37,40,45,46}（12 個） | O3（k=2 零能量寫入） |
| ΔE=0 匹配率 | 9/12 = 75% | O3 初步觀察 |
| 非 ΔE=0 匹配率 | 28/48 = 58% | O3 初步觀察 |
| 整體匹配率 | 37/60 = 61.7% | O3 §5（已報 p=0.09） |
| 著色規則 | `color = 1 − (hop mod 2)` | **O3 §5（2026-08-17 已閉合）** |
| 混淆因素 | ΔE=0 mean\|T\| = 19.05 μK vs 其他 36.18 μK | O3 §6 |

### 起始缺口

1. 75% vs 58% 從未做過任何顯著性檢定（Fisher / bootstrap / 置換）。
2. 12 個樣本 vs 48 個樣本 —— 統計功效未知。
3. |T| 較細係否令匹配率虚高（flip 容易）—— 未分層。
4. 高緯度 4 個 ΔE=0 節點（{10,22,25,32}）從未單獨做符號檢定。

## 二、閉合結果對照表

| # | 缺口 | 判詞 | 證據文檔 |
|:--|:--|:--|:--|
| 1 | 75% vs 58% 顯著性 | 🟢 **無差異**（H1 接受）：Fisher two-sided p=0.340；one-sided p=0.236；bootstrap P(≥75%)=0.236 | `03_derivation_statistical_significance.md` |
| 2 | 統計功效 | 🔴 **永久 underpowered**：detect 75% vs 58% 需 ~248 節點；現得 60（ΔE=0 恰 12） | `04_derivation_extended_questions.md` Q7 |
| 3 | \|T\| 混淆 | 🟡 部分支持：ΔE=0 確集中低 \|T\|（7/12 在桶 0–1），但桶 2–3 方向相反；logistic 控制後 β₂=0.93 CI 跨零 | `03_derivation_statistical_significance.md` §3 步驟 5–6 |
| 4 | 高緯 4 ΔE=0 符號 | 🟡 3/4 = 75%，binom p=0.3125；**且 4/4 皆屬 ΔE=0 子集 ⟹ 非獨立檢驗** | `03_derivation_statistical_significance.md` §3 步驟 7 |
| — | 地圖 artifact（前置） | 🟢 **排除**：三地圖（SMICA/NILC/Commander）ΔE=0 匹配率完全相同 75.0%，r>0.995 | `05_derivation_cross_map_verification.md` |
| — | 整體匹配率 61.7% vs 50% | 🟡 方向對、強度不足（p=0.0925） | `04_derivation_extended_questions.md` Q1 |
| — | coloring 身份 | 🟢 `color = 1 − hop mod 2`（**上游 O3 §5**，本 O 重算 60/60） | `06_derivation_coloring_structure.md` |

## 三、驗證與文檔

- **腳本（16 支）**，全 rc=0：
  `scripts/01_zeroE_sign_analysis.py`、`02_extended_questions.py`、`03_cross_map_push_all.py`、
  `08_ck1_leave_one_out.py`、`09_qa2_joint_null.py`、`10_sa1_power_reexam.py`、`12_sa5_neff_structural.py`、
  `13_qa6_beam_robustness.py`、
  `95_verify_node_set_120.py`、`96_verify_coord_rounding.py`、`97_verify_extraction.py`、
  `98_verify_nilc_diff.py`、
  `98_doc_audit.py`、`99_verify_all.py`、`99_final_crosscheck.py`、`99_flat_audit.py`。
- **審計**（2026-12-26 第二輪後）：
  - `scripts/99_verify_all.py` — **13/13 通過**（首原理獨立重算）
  - `scripts/99_final_crosscheck.py` — **44/44 通過**（文檔↔計算逐項交叉；邊界檢查已改為真靜態掃描）
  - `scripts/98_doc_audit.py` — **97/97 通過**（A–J 十段：文檔溯源＋殘留交差核＋SA5 專核＋QA6 復現）
  - `scripts/99_flat_audit.py` — **F1–F7 結構層**；`--rerun` 加全鏈決定性
- **數據零漂移**：`cross_map_sign_analysis.json` **byte-identical**；
  `zeroE_sign_analysis.json` hash 變但舊 13 鍵值**逐位相同**（純 schema 擴展，見 `07_audit_verify` §二）。
- **register**：v10.0/O23 — `state=closed` / `verdict=closed`；入站 1（O21 回執，已回應）、待承接 0。
- **四件套**：`problem_start.md`（本文）、`SESSION_START.md`、`README.md`、`final_result.md`；
  `01_problem_record.md` 為 append-only 時序索引（19 條，含 doc↔script↔判詞 對照表）。
- **推導文檔（8 份）**：`03`–`06` ＋ 殘留 `08`／`09`／`10`／`12`（root 平排編號）；
  審計文檔 `07_audit_verify_20261226.md`、`11_audit_verify_residual_20261226.md`。

## 四、殘留（2026-12-26 第二輪殘留攻堅後）

| 碼 | 項 | 狀態（現行） |
|:--|:--|:--|
| **CK1** | 留一法影響力（含 node 0） | ✅ **閉合**：\|Δρ\| 中位 0.0142 < 0.02；LOO Fisher 顯著 **0/60**（三圖）；剔除 node 0 匹配率回落 0.62–0.65 pt、ΔE=0 不變、ρ −0.0216 ⟹ **非單點 artifact** |
| **QA2** | 聯合置換虛無 ＋ 多重比較 | 🟡 **閉合但改邊界**：FWER = iid **0.091799**／旋轉 SO(3) **0.053695**／經度-only **0.150785** ⟹ 全部 > 0.05，但**不可**講「完全無信號」，亦未達顯著 |
| **SA1** | 樣本量「永久 underpowered」 | 🟡 **已降級（撤回「永久」）**：Fisher 2×2 功效 **0.1075**，連續統計量 **0.4559–0.5692** ⟹ 係統計量選擇 artifact，非信息論硬界 |
| **SA2** | Logistic β₂ CI 上界 34.7（極寬） | 🟡 由 C8 統一解釋（功效不足所致，非獨立問題） |
| **SA3** | \|T\| 分層桶 2–3 方向反轉（每桶 n ≤ 4） | 🟡 由 C8 統一解釋；且「低 \|T\| 易 match」假設已**否證**（AUC 0.540541，方向相反） |
| **QA1** | 整體 61.7% 之 9.2 pt 優勢無解釋 | 🟡 弱信號方向正確；FWER 0.054–0.151 貼界未達 |
| **QA3** | 功效上限 92% | 🟡 併入 SA1（MDE = 11/12 = 91.67% **正確**） |
| **SA4** | A₅ 全軌道 120 元素可否作合法節點集 | 🔴 **已閉合（結構不可能）**：正典三個節點座標檔（`a5_nodes.txt`／`a5_nodes_rid.txt`／`a5_nodes_true.txt`）**全部 60 行**；hop 全為整數（0–8，Σ=60）、`color = 1 − hop%2` 恰 60/60 ⟹ parity 色只定義於該 60 點。上游 O95：唯一 120 點集係**邊中點環**（距節點 13.05° > 相關長度 2.67°），中點 hop = k+0.5 ⟹ **parity 未定義** ⟹ 不可用。證據 `95_verify_node_set_120.py` |
| **SA5** | n_eff 剛性增益之一般公式 | ✅ **閉合（C12）**：**n_eff = 1+(n−1)·Var₆₀/σ²_sky·ΣCℓ(2ℓ+1)/ΣCℓ(2ℓ+1)wℓ**，wℓ=pᵀPℓp/n。判據 S1 |ΔR| = **0.007912** ≤ 0.05、S3 |Δn_eff| = **0.9844** ≤ 5；S2 未達（0.047898 > 1e−2，21× 抑制）。線性 n_eff **86.1851**／秩 **79.6917**。證據 `12_derivation_residual_sa5_neff.md` |
| **CK2** | `color` 命名極性（冷/熱）之選擇理由 | 🟢 O3 已暗示（node 0 落偶層）；非物理 |
| **XM1** | 三圖同源 ⟹ 共同系統誤差不可排除 | 🟡 **已量化**：緯度控制令 FWER 0.0537 → 0.1508 ⟹ 混淆實質存在；已與 O21 互證 |
| **XM2** | node 48（b=52.71°）近零溫度符號不穩 | 🟢 已溯源，非結構 |
| **XM3** | H5（弱信號 = CMB 大尺度結構） | ✅ **O21 QA6 已結案**（2026-12-27T06:26 回執）：WMAP 9yr ILC（**非 Planck**）5/5 PASS — node9 −114.011 vs −106.992 μK（0.153σ₆₀）、rank 3/60 逐位相同、r(60)=0.9860 ⟹ **Planck 共同系統誤差排除**。★ 本 O 已獨立重算 5 判據全部復現。★ 另：旋轉虛無下 p **更細** ⟹ H5 原設想方向**反轉** |

### 本輪新增更正（C6–C10）

| 碼 | 項 |
|:--|:--|
| **C6** | `node_temps` 之 l,b 為 2dp 捨入 ⟹ 9/60 節點落相鄰 pixel（0.3′）；max ΔT = 0.438797 μK；**符號 37/60 不變** ⟹ 無害 artifact，canonical = 精確 ICRS→Galactic |
| **C7** | `04` Q7「124/組 ⟹ 248 總」係**平衡設計**數字；實際 1:4 需 n₁≈79 + n₂≈317 ≈ **397**；Fisher 2×2 達 80% 需 **~500** |
| **C8** | SA1「永久 underpowered」🔴 → 🟡（撤回「永久」） |
| **C9** | n_eff（旋轉虛無）= **79.6917** @ n=60 ⟹ **1.328×** 信息增益（A₅ 剛性） |
| **C10** | 後驗假設「低 \|T\| 易 match」以置換虛無**否證**（AUC 0.540541，方向相反） |
| **C11** | 「A₅ 全軌道 120 元素」情境**不可達**（唯一 120 點集係邊中點環，無 hop parity 標籤）⟹ 功效上限鎖死 n=60、ρ ≤ 0.5692；SA4 🔴 閉合 |

> **本 O 之最終邊界（更新）**：coloring 對溫度符號嘅預測能力在 60 節點樣本下
> **FWER 顯著性介於 0.054–0.151，全部未達 0.05**，但亦**不可**宣稱「完全無信號」——
> 在保留 CMB 自身結構之旋轉虛無下 p 反而更細（0.027–0.033 個別 / 0.0537 FWER）。
> 且 coloring 本身係**圖論標籤**（上游 O3 §5），故本 O 測嘅係「標籤與溫度之巧合程度」，
> **不可**讀作「IDCM 溫度預言被否證」—— 理論從未預言節點溫度符號。

詳見 `07_audit_verify_20261226.md` 與 `11_audit_verify_residual_20261226.md`。