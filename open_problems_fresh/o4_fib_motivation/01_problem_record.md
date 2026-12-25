# O4: Fibonacci 等級模型物理動機 — 點解 F₃/F₄/F₅ ladder?

> **狀態**: 🔴🔴 **核心觀測推導統計上唔成立 (2026-08-17 深夜發現)** — 數學閉合 ✅ + 觀測未證實 ❌
> **致命發現**: `06_fatal_finding.md` — 節點級 BIC constant-mean (33.5) 贏 φ^-d (34.8); ANOVA 層間唔顯著; Spearman 距離相關唔顯著
> **數學閉合仍有效**: λ₂ = φ⁻², ω₂ = φ⁻¹, A₅ 特徵標 χ₃(5A)=φ (群論/圖論事實, 不受影響)

## 問題陳述

SMICA 驗證發現: 節點振幅唔係 uniform (全部 F₅), 而係近似 Fibonacci ladder (F₃/F₄/F₅ by BFS 距離)。6level 模型 χ²=1.31 最佳。但**點解係 Fibonacci? 點解 F₃=2, F₄=3, F₅=5? 點解按 BFS 距離? 點解 3 級?** — 未有物理推導。

## ⚠️ 致命發現 (2026-08-17 深夜, 獨立節點級統計)

**「Fibonacci 等級 = 距離衰減」喺節點級統計上唔成立:**

| 測試 | 結果 | 結論 |
|:-----|:-----|:-----|
| BIC constant-mean vs φ^-d | **33.5 vs 34.8** | constant 贏! 距離模型冇優勢 |
| ANOVA 層間差異 | p=0.071-0.112 | 唔顯著 |
| Spearman 距離相關 | p=0.085-0.158 | 唔顯著 |
| λ₂ 模投影 | 0.08-0.10 (期望 0.129) | 唔顯著 |
| 05_synthesis BIC | 遺漏 constant-mean 模型 | 「continuous 勝出」係錯 |

**問題根源**: 4.17° 平滑 (26° 節點間距 vs 平滑半徑) 製造虛假距離梯度 + 層均擬合掩蓋層內巨大 variance + d=0/d=1 小樣本。

## 核心答案 (數學閉合, 仍然有效)

| 問題 | 答案 | 閉合精度 |
|:-----|:-----|:---------|
| 點解 Fibonacci? | **A₅ 群論內建 φ**: 5-fold 旋轉幾何綁定 φ (cos72°=(φ-1)/2, χ₃(5A)=φ) | 精確 |
| 點解按 BFS 距離? | **A₅ Cayley 圖譜 λ₂ = φ⁻²** → 波主模 ω₂ = √λ₂ = φ⁻¹ | 8e-16 |
| 點解 3 級? | ε³ 截斷 = 2+1 = data+inversion | 結構閉合 |
| 冷斑閉合 | **A = 5ε⁵/8 × T_cmb = 150 μK = F₅**; RMS = ε⁵/8 × T_cmb = 30 μK | 0.1% |
| 冷斑觀測 | -134.2 μK @ SMICA 4.17°, rank 1/60 | 11.8% (振幅) |

**關鍵數值 (獨立重算確認, 見 o4_renew/G01):**
- λ₂ = 0.381966011250 = φ⁻² (偏差 8.33e-16, 多重度 3)
- ω₂ = √λ₂ = 0.618033988750 = φ⁻¹ (偏差 6.66e-16)
- 冷斑 (node 0): -134.2 μK @ SMICA 4.17° 平滑, rank 1/60 (最極端)
- A = 5ε⁵/8 × T_cmb = 150.00 μK = F₅ (RMS = ε⁵/8 × T_cmb = 30.00 μK)

⚠️ 但「呢啲數學結構係咪控制節點觀測溫度」**未有統計支持** (見致命發現)

## 統計判決 (修正後)

**節點級完整 BIC (含 constant-mean):**

| 模型 | χ² | BIC |
|:-----|:---:|:---:|
| **constant-mean (k=1)** | **29.4** | **33.5** ← 最優 |
| φ^-d 自由A (A*=115) | 30.7 | 34.8 |
| φ^-d A=150 固定 | 33.5 | 37.6 |
| 3lv | 51.4 | 63.7 |

→ **節點振幅同 BFS 距離冇統計上顯著關係**

## 五個候選機制判決 (修正後)

| # | 機制 | 判決 |
|:-:|:-----|:----:|
| 1 | BFS 距離衰減 A(d)=F₅·φ^(-d) | 🔴 **統計唔成立** (constant 贏) |
| 2 | 干涉級數 (word length) | 🔴 冇獨立支持 |
| 3 | K_Chain γ_n 組合 | 🔴 否定 |
| 4 | 拓撲位錯 k(i) | 🟡 輔助 (唔受影響) |
| 5 | ε³ 截斷 | 🟡 結構上有效 (3=2+1) 但觀測連接未證實 |

## 驗證 (數學部分)

- 最終雙重驗證: **21/21 通過** (`scripts/12_final_verify.py`) — 全部係數學/結構性質
- Vertex-transitive: 60/60 節點 BFS profile 一樣
- 旋轉不變: 20 次隨機旋轉 λ₂ std = 0
- 對照組: 隨機 60 點圖 λ₂ ≈ 0 (λ₂=φ⁻² 係 A₅ 結構性稀有)
- **完整測試 (無 timeout)**: 14/14 PASS (`run_all_full.sh`, v3)
- **⚠️ 無幻覺交叉驗證 20/20 只驗數學宣稱, 冇驗「距離衰減」統計宣稱**

## 推導時序索引 (Derivation Timeline Index)

> 每條: 時序 → script → data 輸出 → 結果。時序由底向上 (最早→最新)。
> 完整核對: o4_renew/G01 (獨立重算) + G02 (文檔核對 39/39)。

| # | 時序 | 步驟 | Script | 輸出 | 結果 |
|:-:|:----:|:------|:-------|:-----|:-----|
| 1 | 08-17 03:46 | BFS 距離層 fit | 01_bfs_fit.py | bfs_fit.txt | ✅ 層分佈 |
| 2 | 08-17 03:55 | 群論字群 (word group) | 02_group_word.py | group_word.txt | ✅ 5 irrep 類 |
| 3 | 08-17 03:56 | K_Chain 關聯 | 03_kchain.py | kchain.txt | ✅ 否定 |
| 4 | 08-17 03:56 | 阻挫計算 | 04_frustration.py | frustration.txt | ✅ 32 |
| 5 | 08-17 03:59 | 綜合分析 (BIC) | 05_synthesis.py | synthesis.txt | ⚠️ 遺漏 constant |
| 6 | 08-17 04:01 | 機制 5 判決 | 06_mechanism5.py | mechanism5.txt | ✅ |
| 7 | 08-17 04:05 | 數學驗證 | 07_verify.py | verification.txt | ✅ 21/21 |
| 8 | 08-17 04:07 | 波衰減 | 08_wave_decay.py | wave_decay.txt | ✅ |
| 9 | 08-17 04:08 | 譜計算 | 09_spectrum.py | spectrum.txt | ✅ |
| 10 | 08-17 04:10 | 譜閉合 λ₂=φ⁻² | 10_spectrum_closure.py | spectrum_closure.txt | ✅ 8e-16 |
| 11 | 08-17 04:27 | vertex-transitive | 11_vertex_transitive.py | vertex_transitive.txt | ✅ 60/60 |
| 12 | 08-17 04:29 | 最終雙重驗證 | 12_final_verify.py | final_verification.txt | ✅ 21/21 |
| 13 | 08-17 10:27 | 開放問題量化 | 13_open_issues.py | open_issues.txt | ✅ |
| 14 | 08-17 12:07 | d=1 層分析 (修正版) | 14_d1_layer.py | d1_layer.txt | ✅ 0.344 |
| 15 | 08-17 12:31 | 無幻覺交叉驗證 | 15_claim_verification.py | claim_verification.txt | ✅ 20/20 數學 |
| 16 | 08-17 13:02 | 衰減率獨立檢查 | 16_decay_rate_check.py | decay_rate_check.txt | 🔴 唔穩定 |
| 17 | 08-17 13:07 | Laplacian 模態檢查 | 17_laplacian_mode_check.py | laplacian_mode_check.txt | 🔴 投影唔顯著 |
| 18 | 08-17 13:25 | 觀測結構掃描 | 18_obs_structure_scan.py | obs_structure_scan.txt | ✅ |
| 19 | 08-17 13:30 | 排除 node 0 控制 | 19_node0_control.py | node0_control.txt | 🔴 單點驅動 |
| 20 | 08-17 13:38 | 跨地圖獨立驗證 | 20_cross_map_structure.py | cross_map_structure.txt | 🔴 SMICA 特定 |
| 21 | 08-17 13:51 | 高緯 ΔE=0 跨地圖 | 21_highlat_deltaE0_cross.py | highlat_deltaE0_cross.txt | ✅ 釐清 |
| 22 | 08-17 12:31 | 完整測試 runner | run_all_full.sh | full_test_results.txt | ✅ 14/14 PASS |
| 23 | 09-09 09:06 | 推導鏈核對 (o4_renew) | G01 | G01_o4_derivation.txt | ✅ 全閉合 |
| 24 | 09-09 09:09 | 文檔核對 (o4_renew) | G02 | G02_o4_docs.txt | ✅ 39/39 |
| 25 | 11-05 00:30 | 路徑參數化 (48 處斷鏈) | H01 | — | ✅ 殘留 0 |
| 26 | 11-05 00:40 | 真 orbit 六項重算 | H02 | H02_true_orbit.json | 🔴 λ₂ 不轉移 |
| 27 | 11-05 01:00 | λ₂ PSLQ (dps=120) | H04 | H04_lambda2_pslq.json | 🟡 λ₅=(5−√17)/2 |
| 28 | 11-05 01:10 | 精確 charpoly | H05 | H05_spectrum_identity.json | ✅ 全譜代數 |
| 29 | 11-05 01:20 | 文檔 append-only 註記 | H06 | 7 個 md | ✅ |
| 30 | 11-05 01:30 | 全 21 支 runner v3 | run_all_v3_full21.sh | full_test_results_v3.txt | 見該檔 |
| 31 | 12-26 | P4 撤回核實 (A5 不變性) | H09 | H09_p4_retraction_verify.json | ✅ 0.000097° vs 21.403570° |
| 32 | 12-26 | 撤回 11-05 審計 (append-only) | H10 | 10 份文檔 | ✅ 待承接 5→0 |
| 33 | 12-26 | 舊方法 handoff 清理 (withdraw O4→O223) | withdraw | — | ✅ O223 待承接 6→5 |
| 34 | 12-26 | orientation-free 對稱群測試 | H11 | H11_orbit_orientation_free.json | ✅ 兩者 |G|=60 (A₅) |
| 35 | 12-26 | 第三層更正 (措辭) | H12 | 10 份文檔 | ✅ 核心不變 |
| 36 | 12-26 | audit-verify v4 全跑 | run_audit_v4.sh | audit_v4_master.txt | ✅ 37 PASS / 0 FAIL |
| 37 | 12-26 | 四件套補齊 | problem_start.md | — | ✅ 新建 |

### 推導鏈 (驗證後)

```
0,1 → 2 bits → 2+1=3 → ε³ 截斷
→ A₅ 5-fold 幾何綁定 φ: cos72°=(φ-1)/2, cos36°=φ/2
→ ε = φ⁻¹/4 = 0.1545084972
→ A₅ 特徵標: Σdim²=60, χ₃(5A)=φ, χ₃(5B)=1-φ, ⟨χ₃,χ₃⟩=1
→ A₅ Cayley 圖譜: λ₂ = φ⁻² = 0.381966011250 (8.33e-16, 多重度 3)
→ 波主模: ω₂ = √λ₂ = φ⁻¹ = 0.618033988750 (6.66e-16)
→ RMS = ε⁵/8 × T_cmb = 30.00 μK; A = 5ε⁵/8 × T_cmb = 150.00 μK = F₅
→ 冷斑觀測: -134.2 μK @ SMICA 4.17° (rank 1/60, 偏差 11.8%)
→ [斷裂] 每 hop 衰減 φ⁻¹ → A(d) = F₅·φ^(-d) ← BIC constant 33.5 贏 34.8, 觀測唔支持
```

## 檔案

```text
01_problem_record.md      # 本文件 (問題 + 狀態)
03_complete_record.md     # 完整閉合記錄 (數學部分)
04_open_issues.md         # 開放問題盤點
05_full_test_record.md    # 完整測試記錄
06_fatal_finding.md       # ← 致命發現 (最重要)
SESSION_START.md          # session 啟動文件
scripts/01-17             # 17 個分析腳本
run_all_full.sh           # 完整測試 runner
data/*.txt                # 18 個數據輸出
```

---

## ★ 2026-11-05 上游身份審計（append-only）

> 觸發: register handoff O1/edge-length (2026-11-04) + P4 (2026-11-04)。
> 獨立重算: `../o4_renew/scripts/H02` (六項) / `H04` (PSLQ) / `H05` (精確 charpoly)。
> 完整影響矩陣: `../o4_renew/04_true_orbit_impact.md`。**本節唔改動上方任何內容。**

### 裁決摘要

`a5_nodes.txt` 非真 A₅ orbit（真檔 `a5_nodes_true.txt`，node0 角距 9.0e-6° ⟹ 冷斑位置不變）。

**🔴 死亡**（建基於非真 Rhombicosidodecahedron）：
- λ₂ = φ⁻² = 0.381966011250 → 真 λ₂ = **0.157764320676**（x⁴−10x³+31x²−30x+4 最小根）
- ω₂ = √λ₂ = φ⁻¹ = 0.618034 → **0.397195569809**
- BFS profile [1,4,8,11,12,11,8,4,1]（直徑 8）→ **[1,3,4,6,8,10,8,10,6,3,1]**（直徑 10）
- 阻挫 32 → **24**；degree 4 / 120 邊 → **degree 3 / 90 邊**
- 26.09° = 最近鄰 → 真 19.4682°×30 才是邊，26.09° 係**第二近鄰**
- 冷斑 |T| rank 1/60 → **3/60**；node0 z −3.134 → **−2.763**
- ΔE=0 壓制 ratio 2.331 (p=0.073) → **0.809 (p=0.394)** 壓制消失

**🟢 存活**：冷斑位置 (209°,−57°)；F₅ = 150 μK = 5ε⁵/8×T_cmb（純 ε = φ⁻¹/4 公式，零 orbit 依賴）；A₅ 特徵標 χ₃(5A)=φ、χ₃(5B)=1−φ、Σdim²=60；圖仍二分。

**★ 真圖譜仍含 φ**（新結構事實，唔喺 λ₂）：φ² = 3.6180339887 與 2−φ = 1.3819660113（x²−5x+5，各 mult 4）。
精確 charpoly：`x·(x−5)¹¹·(x−3)¹⁰·(x²−5x+2)⁵·(x²−5x+3)⁴·(x²−5x+5)⁴·(x⁴−10x³+31x²−30x+4)³`

---

## ★★ 2026-12-26 撤回 2026-11-05 真 orbit 審計（append-only 第二層更正）

> **本節撤回上方「2026-11-05 上游身份審計」全節之裁決。** 原文保留不動（append-only）。
> 依據：register handoff P4 ×3（2026-11-05 02:06 撤回 / 10:24 / 22:30）、O3 回執 ×3（12-05）、
> O137 回執（11-06）；本 O 獨立驗證 `H09_verify_p4_retraction.py`（未引用 P4 數字）。

### 一、獨立核實（H09）

| 點集 | A₅ 不變性偏差 | 判定 |
|:--|--:|:--|
| `a5_nodes.txt`（正典） | **0.000097°** | ✅ A₅ 精確 orbit |
| `a5_nodes_true.txt` | **21.403570°**（鏡像共軛群同值） | ❌ **不是任何 A₅ orbit** |

- 我測 0.000097° / 21.403570° 與 P4 稱 0.0001° / 21.4036° 吻合（獨立路徑：矩陣閉包建 60 元素 A₅ 群）
- `a5_nodes.txt`：degree 4、120 邊、NN 26.091319–26.091382°、spread 0.29%（= chiral 2.6722° 簽名）、與 O137 `a5_nodes_unit.npy` max **8.538e-7°**
- `a5_nodes_true.txt`：NN 19.4682° 單值僅 30 條（degree 1 at NN threshold）；其「90 邊」係 30@19.4682 + 60@26.0914 混合、非等邊

### 二、撤回清單（11-05 裁決全部作廢）

| 11-05 所寫之「死亡項」 | 撤回後之正確狀態 |
|:--|:--|
| λ₂ = φ⁻² 死（真 λ₂ = 0.1577643） | ❌ 撤回 — **λ₂ = φ⁻² = 0.381966011250 有效**（8.33e-16，正典 RID）|
| ω₂ = φ⁻¹ 死 | ❌ 撤回 — **ω₂ = φ⁻¹ = 0.618033988750 有效** |
| BFS [1,4,8,11,12,11,8,4,1] 死 | ❌ 撤回 — **原 profile 有效**（正典 degree 4）|
| 阻挫 32 → 24 | ❌ 撤回 — **阻挫 32 有效** |
| 26.09° 係第二近鄰 | ❌ 撤回 — **26.09° 係最近鄰**（spread 0.29%）|
| 冷斑 rank 1/60 → 3/60 | ❌ 撤回 — **rank 1/60 有效** |
| node0 z −3.134 → −2.763 | ❌ 撤回 — **−3.134 有效** |
| ΔE=0 壓制 0.526 → 0.809 | ❌ 撤回 — **0.526 (p=0.0174) 有效** |
| 精確 charpoly x·(x−5)¹¹·(x−3)¹⁰·… | ⚠️ **只對 `a5_nodes_true` 所誘導之圖有效**，非 IDCM 正典圖之譜（不可標為真圖譜）|

### 三、仍然有效（不受撤回影響）

1. **11-05 路徑修復** — `H01_path_fix.py`（48 處）+ `H07_path_fix_renew.py`（16 處）+ `BASE` 變數 5 支 = **64 處 / 29 支**，殘留 0。與 orbit 無關，繼續有效
2. **Runner v3/v3b + H08** — 35/35 PASS（v3 17 + v3b 4 + H08 14）。與 orbit 無關，繼續有效
3. **F₅ = 150 μK = 5ε⁵/8×T_cmb** — 本來就零 orbit 依賴，一直有效
4. **冷斑位置 (209°, −57°)** — 一直有效
5. **A₅ 特徵標 χ₃(5A)=φ、χ₃(5B)=1−φ、Σdim²=60** — 一直有效
6. **06_fatal_finding 之觀測否證（BIC 33.5 < 34.8、單點驅動、SMICA 特定）** — 用 `a5_nodes.txt`（正典）計，**不受影響，繼續有效**；但「三重否證（加上理論 λ₂≠φ⁻²）」一層撤回，回到**雙重否證**
7. `H04/H05` 之 λ₅=(5−√17)/2 等 — 只屬 `a5_nodes_true` 圖，**不可引用為正典結構**

### 四、教訓

- **上游 handoff 唔可以當已確認輸入**：11-04 兩條 handoff（O1 + P4）互相印證、數字自洽，本 O 仍應先做 §0.00 身份閘（A₅ 不變性）才重算。若當時做咗，21.4036° 會即時否決整個分支
- 判據成本極低：**A₅ 不變性 = 建 60 元素群 + 一次最近點距離掃描**（<1 秒）
- 已被撤回之推導不得再引用；本節取代 11-05 全節

---

## ★★★ 2026-12-26 第三層更正：a5_nodes_true 係 A₅ orbit（H11 orientation-free）

> 依據 O1/edge-length 回執（2026-12-25T20:03）。**本節只更正 H09/H10 之措辭，核心結論不變。**
> 獨立驗證：`H11_orbit_identity_orientation_free.py`（求 X 自身 SO(3) 旋轉對稱群 G_X）。

| 點集 | \|G_X\| | 旋轉角逐數分佈 | 判定 |
|:--|--:|:--|:--|
| `a5_nodes.txt` | **60** | 0°×1, 72°×12, 120°×20, 144°×12, 180°×15 | ✅ A₅ orbit（正典 RID）|
| `a5_nodes_true.txt` | **60** | 同上（完全一致）| ✅ **A₅ orbit（另一 orientation）** |

**更正**：
- H09 之 21.403570° = 對「a5_nodes 所屬同一 orientation 群 G」之不變性偏差 ⟹ 只證明「唔係同一個 A₅ orientation 嘅 orbit」，
  **唔係**「不是任何 A₅ orbit」。H10 及各文檔內「❌ 不是任何 A₅ orbit」一律讀作「❌ 唔係正典 orientation」。
- `a5_nodes_true` 係 P4 以冷斑方向作 seed 之**另一 A₅ orbit**（自對稱群同為 60 階 A₅），但**非 IDCM 選圖**。

**不變之核心裁決**（撤回 11-05 審計）：
- 正典 = `a5_nodes.txt` = RID（degree 4 / 120 邊 / NN 26.0913–26.1664° / spread 0.29%）；P4 11-05 02:06 撤回成立
- `a5_nodes_true` 非 IDCM 選圖 ⟹ 11-05 依佢之 λ₂=0.1577643 等數字仍只對該圖有效
- λ₂ = φ⁻² = 0.381966011250（8.33e-16）等原結論**全部復活有效**
