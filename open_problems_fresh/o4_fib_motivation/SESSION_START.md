# O4 新 Session 啟動文件 — Fibonacci 等級物理動機

> 開新 session 時: 載入下面 skills, 然後將「啟動 prompt」複製做第一條訊息。

---

## 所需 Skills（載入順序）

### 1. `polyhedral-graph-analysis`（核心, 必須）
- Fibonacci ladder 重校準 (§7 ⚠️ simulation over-strength warning)
- 6level 模型細節 (χ²=1.31), 同色邊 pitfall
- 群論邊長 (§9), 旋轉不變 (§10)

### 2. `idcm-structural-derivation-workflow`（核心, 必須）
- IDCM 結構推導協議: 0,1 → φ → K_Chain 第一性原理
- 點樣分辨「結構推導」vs「數字遊戲」

### 3. `theoretical-physics-validation`（輔助）
- 驗證物理動機: 第一性原理 vs post-hoc

### 4. `idcm-phi-power-trap`（輔助, 提醒）
- φ-power 擬合陷阱警告 — 防止將數值分解成 φ-power

## 前置資料（session 內需知）

```
已知等級: F₅=150μK (冷斑), F₄=90μK, F₃=60μK
6level χ²=1.31 (最佳), 5level 1.68, 3level 較差
正常邊觀測 53.1μK, 阻挫邊 34.5μK
BFS 距離分佈: 1+4+8+11+12+11+8+4+1 (直徑8)
IDCM 結構: 0,1 → x²+x−1=0 → φ → K_Chain 44-site → K_Tree 33
已用 Fibonacci: F₅(冷斑), F₇=13(Ω_DM/Ω_b=13/2), F₅²=25(峰序列)
φ-power 規則: 結構公式必須由 CY₃(36,98)/K_Chain 譜/Z₃×Z₅ 電荷直接推導
```

## 啟動 Prompt（複製做第一條訊息）

```
開 O4 Fibonacci 等級動機專案: /home/wsl/Projects/IDCM/IDCM-v10.0/open_problems_fresh/o4_fib_motivation/

任務: 由 IDCM 第一性原理推導節點振幅等級嘅物理起源:
節點振幅 = Fibonacci ladder (F₃=60μK, F₄=90μK, F₅=150μK by BFS 距離)
點解係 Fibonacci? 點解按 BFS 距離? 點解 3 級?

候選機制 (全部要驗證):
1. BFS 距離衰減: A(d) = 30×F_{5−d}? 定 A(d) = 30×φ^(−d/2)?
2. 干涉級數: 節點 = m 階干涉 → F_m
3. K_Chain 模式: 振幅由 γ_n 組合 (γ₇=13.8MeV ↔ F₇=13?)
4. 拓撲位錯: 阻挫能量量子化 → 等級
5. ε 截斷: ε³ = 3 代 → 3 級

載入 skills: polyhedral-graph-analysis, idcm-structural-derivation-workflow, idcm-phi-power-trap

鐵律:
- 禁止數字遊戲 (唔可以「似 F₇ 所以係」)
- 必須由 0,1 → φ → K_Chain → CY₃ → 群論直接推導
- φ-power 公式必須有幾何/譜來源
- 推唔到就誠實記錄 🟡 開放, 唔好強推

最後: 雙重驗證 + 更新 01_problem_record + README
```

## 檔案結構

```
o4_fib_motivation/
├── 01_problem_record.md   # 問題 + 候選機制 (已建立)
├── SESSION_START.md       # 本文檔
├── scripts/
│   ├── 01_bfs_fit.py
│   ├── 02_group_word.py
│   ├── 03_kchain.py
│   ├── 04_frustration.py
│   └── 05_verify.py
└── data/
```

## 常見坑 (預先提醒)

1. **φ-power 陷阱**: 任何數值都可以分解成 φ-power — 必須有結構來源先算數
2. **BFS 距離 vs 等級**: 要證明「距離 d ↔ F_{5−d}」有機制, 唔好淨係相關
3. **6level 最佳但唔代表結構**: χ² 低可以係擬合優勢 — 需要獨立預測驗證
4. **同色邊 pitfall**: ladder 模型阻挫邊 |ΔT|=0 但觀測 34.5μK — 要解決
5. 如果 5 個機制全部失敗 → 誠實 🟡, 提議下步 (可能係 O2 熱斑數據幫手)


---

## ★ 全樹路徑衛生審計註記（2026-10-02，append-only）

> 由 skill `script-chain-reproducibility` 全鏈核對器（`path_hygiene_scan.py`）全樹掃描建立——
> **2026-10-02 首次**。**本節唔改動上方任何內容。**
>
> ⚠️ 本節係**工具層審計**（產物路徑衛生），**唔屬本 O 推導**；亦冇對本 O 任何結論作出判定。
> 完整報告：`path_hygiene_audit_20261002/REPORT.md`

### 〇. 一句話

本目錄命中 **16 個 ghost-tree call site**。

### 一. 命中清單

#### ⚠️ ghost tree 依赖

| # | 檔案:行 | 讀取目標（ghost tree 內）|
|:--|:--|:--|
| 1 | `o4_fib_motivation/scripts/01_bfs_fit.py:151` | `open_problems_fresh/o4_fib_motivation/data/bfs_fit.txt` |
| 2 | `o4_fib_motivation/scripts/02_group_word.py:168` | `open_problems_fresh/o4_fib_motivation/data/group_word.txt` |
| 3 | `o4_fib_motivation/scripts/03_kchain.py:104` | `open_problems_fresh/o4_fib_motivation/data/kchain_spectrum.txt` |
| 4 | `o4_fib_motivation/scripts/04_frustration.py:146` | `open_problems_fresh/o4_fib_motivation/data/frustration_energy.txt` |
| 5 | `o4_fib_motivation/scripts/05_synthesis.py:178` | `open_problems_fresh/o4_fib_motivation/data/synthesis.txt` |
| … | （另有 11 處）| |

### 二. 處置（別 O 執行；本節只記移交）

```
⚠️ ghost tree 依赖：16 個 call site 讀 `/home/wsl/Projects/IDCM/IDCM-v10.0/`。
   ① 把所需檔搬入本 O `data/`（或記明「唯讀外部輸入」）
   ② `BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))` ＋ 相對路徑
   ③ 風險（已量化）：ghost tree 係 2026-09-08 副本（全樹 288K）。全樹 301 個 call site 分類：
      ① 69 個目標仍存在（讀嘅係**陳舊副本**）；② 231 個目標已失踪但同相對路徑在 repo 存在
      （⟹ **改一行即可，零資料損失**）；③ 1 個 repo 內完全冇。逐 O 對照表 → 同報告目錄 `ghost_dispatch.md`
```

> ⚠️ 依據 `idcm-closeout` §8.1：跨 O 問題**只登記移交，唔准就地修**。本節由**外部審計**寫入，
> 本 O 之 session **有權刪去或改寫本節**（上方內容不受影響）——但如果決定保留，
> 請在 GATE / 下輪 round doc 裏明文記下「已接納 / 已處理」。

---

## ★ 2026-11-05 上游身份審計（append-only）

> 觸發: register handoff O1/edge-length (2026-11-04) + P4 (2026-11-04)。
> 獨立重算: `../o4_renew/scripts/H02` (六項) / `H04` (PSLQ) / `H05` (精確 charpoly)。
> 完整影響矩陣: `../o4_renew/04_true_orbit_impact.md`。**本節唔改動上方任何內容。**

### 前置資料修正（原「BFS 距離分佈: 1+4+8+11+12+11+8+4+1 (直徑8)」作廢）

真 orbit（truncated dodecahedron, degree 3）BFS profile = **[1,3,4,6,8,10,8,10,6,3,1]**（直徑 10）。

### ghost-tree 路徑問題：已處理（2026-11-05）

上方「全樹路徑衛生審計註記」所列 16 個 ghost-tree call site **已全部參數化**：
`../o4_renew/scripts/H01_path_fix.py` 改 20 支 scripts 共 **48 處**（`/tmp/*.fits` 17 處 + 舊鏡像路徑 31 處），殘留 0。
map 以 symlink 接入 `data/maps/`（指向 p14 planck_pr3），`a5_nodes.txt` → `data/a5_nodes.txt`。
新增 `scripts/run_all_v3_full21.sh`（覆蓋 01–21 全部 21 支；舊 v2 只覆蓋 01–14）。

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

---

## ★ 2026-12-26 檔結構更正（append-only）

上方「檔案結構」欄（開 session 時寫）有 2 處錯，實況為：

- `05_verify.py` ❌ 唔存在 → 實際係 **`05_synthesis.py`**（scripts 現共 21 支 py 01–21 + 3 支 sh）
- `run_all_full.sh` 係舊 runner（只覆蓋 01–14）→ 現行 **`run_all_v3_full21.sh`**（01–21）+ **`run_v3b_fixups.sh`**
- scripts 目錄另有 24 個 `.pre-*` 備份檔（路徑/Base 修正前原文），非腳本

---

## ★★★★ 2026-12-26 第四層更新：冷斑振幅口徑分列（ε_ring vs ε_φ）

> 依據 O2 final_result.md（2026-11-06 更正，回應 O171/edge-length handoff）。**本節只補口徑分列，不改原文。**
> 獨立重算（mpmath dps=40，本 O 自算，未引用 O2 數字）：

| 口徑 | ε | A = 5ε⁵/8 × T_cmb | 觀測 −134.19 μK | dev |
|:--|--:|--:|--:|--:|
| **spectral** ε_φ = (√5−1)/8 = 0.1545084972 | = 1/(4φ) | **149.9978 μK**（= F₅ 標度）| — | **11.7802%** |
| **spatial** ε_ring = 13/86 = 0.1511627907 | 13 = F₇, 86 = 88−2 | **134.4459 μK** | ✅ | **0.1907%** |

**結論**：上方各節「A = 5ε⁵/8 × T_cmb = 150.00 μK = F₅，觀測偏差 11.8%」只成立於 **spectral 口徑** —
佢係**Fibonacci 標度身份**（F₅ = 150.2），**唔係冷斑觀測閉合**。冷斑觀測之 spatial 閉合係 ε_ring 口徑，dev **0.19%**。

**影響範圍**：
- 🔴 冷斑振幅之「11.8% 偏差」表述 → 應改讀為「spectral 口徑 vs spatial 觀測之口徑差」，非物理偏差
- ✅ λ₂ = φ⁻²、ω₂ = φ⁻¹、χ₃(5A)=φ、BFS profile、阻挫 32、rank 1/60、z −3.134、ΔE=0 0.526 — **全部不受影響**（同振幅口徑無關）
- ✅ 觀測否證（BIC 33.5 < 34.8 距離衰減唔成立）— 不受影響

**教訓**：振幅閉合必須**先分口徑**（spectral 波數空間 vs spatial 球面場），混用會得出假偏差 11.8% 或假吻合 0.19%。
