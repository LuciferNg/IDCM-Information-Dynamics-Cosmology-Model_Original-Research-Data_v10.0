# O10 新 Session 啟動文件 — 峰幅度結構公式

> 開新 session 時: 載入下面 skills, 然後將「啟動 prompt」複製做第一條訊息。

---

## 所需 Skills

### 1. `camb-cmb-verification`（核心, 必須）
- CAMB 峰檢測、振幅提取
- 文獻 D_ℓ 高度 (Planck: D₁≈5700, D₂≈2600, D₃≈1400, D₄≈800)

### 2. `theoretical-physics-validation`（輔助）
- 防止數字遊戲 (φ-power 擬合陷阱)

## 前置資料

```
A₂/A₁ = 0.456 (觀測) vs 3ε = 0.4635 (IDCM, 1.6% ✅)
A₃/A₁ = 0.246 (觀測) vs φ⁻⁴ = 0.146 (41% ❌)
A₄/A₁ = 0.140 (觀測) vs φ⁻⁵ = 0.090 (36% ❌)
ε = φ⁻¹/4 = 0.1545
峰幅度 D_ℓ: D₁≈5700, D₂≈2600, D₃≈1400, D₄≈800 μK²
```

## 啟動 Prompt

```
開 O10 峰幅度專案: /home/wsl/Projects/IDCM/IDCM-v10.0/open_problems_fresh/o10_peak_amplitudes/

任務: 搵出 CMB 峰幅度 A_m/A₁ 嘅結構公式

背景: A₂/A₁ = 3ε 已閉合 (1.6%)。A₃/A₁, A₄/A₁ 未閉合
(φ⁻⁴/φ⁻⁵ 偏差 36-41%)。

方向:
1. 精確觀測: Planck binned 數據重新量度 A_m/A₁
2. 指數衰減: ln(A_m/A₁) vs m — 斜率 α 有冇結構意義?
3. 組合: A₃ = 3ε × 結構因子? (例如 ×ε, ×φ⁻², ×κ?)
4. WKB 聲波包絡: 解析近似對比
5. 擴散阻尼: exp(-ℓ²/ℓ_d²) 包絡 — ℓ_d 有冇結構值?

載入 skills: camb-cmb-verification, theoretical-physics-validation

鐵律:
- 禁止數字遊戲 — 任何公式要有物理/結構來源
- 3ε 閉合係基準 — 新公式要包含 3ε 做特例
- 誠實: 如果 A₃/A₄ 真係冇結構公式 → 🟡 記錄
最後: 雙重驗證 + 更新 01_problem_record + README
```

## 常見坑

1. 峰高度提取好脆弱 — 用文獻 binned 值, 唔好自己從 CAMB raw 估
2. A₂=3ε 已閉合 — 新公式唔可以破壞呢個
3. 指數衰減 α 可能係 0.5 (WKB) 或 1 (damping) — 要分辨
4. φ⁻⁴/φ⁻⁵ 失敗唔代表「冇公式」— 可能係組合


---

## ★ 全樹路徑衛生審計註記（2026-10-02，append-only）

> 由 skill `script-chain-reproducibility` 全鏈核對器（`path_hygiene_scan.py`）全樹掃描建立——
> **2026-10-02 首次**。**本節唔改動上方任何內容。**
>
> ⚠️ 本節係**工具層審計**（產物路徑衛生），**唔屬本 O 推導**；亦冇對本 O 任何結論作出判定。
> 完整報告：`path_hygiene_audit_20261002/REPORT.md`

### 〇. 一句話

本目錄命中 **2 個 ghost-tree call site**。

### 一. 命中清單

#### ⚠️ ghost tree 依赖

| # | 檔案:行 | 讀取目標（ghost tree 內）|
|:--|:--|:--|
| 1 | `o10_peak_amplitudes/scripts/75_number_check.py:16` | `open_problems_fresh/o9_high_ell_peaks/data/planck_tt.txt` |
| 2 | `o10_peak_amplitudes/scripts/76_number_check_fixed.py:16` | `open_problems_fresh/o9_high_ell_peaks/data/planck_tt.txt` |

### 二. 處置（別 O 執行；本節只記移交）

```
⚠️ ghost tree 依赖：2 個 call site 讀 `/home/wsl/Projects/IDCM/IDCM-v10.0/`。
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

## ★ 對上方「審計註記」之處理狀況（2026-12-26，append-only；本節即該節所要求之明文記錄）

**判定：本節已接納 / 已處理**（保留原文，唔刪唔改 —— 見上一節允許「自行刪改」，本 O 選擇**保留＋處理**）

| 原移交項 | 現測（`scripts/78_register_inbound_verify.py` §C，2026-12-26 實跑） | 處置 |
|:--|:--|:--|
| ⚠ ghost-tree 依赖 ① `scripts/75_number_check.py:16` | 全 scripts **77 支（已排除本審計腳本自身）ghost 路徑 0 命中**；75 有 `path-fix 2026-12-05` 橫幅 ＋ `_IDCM_REPO` prelude（`__file__` 上溯找 `open_problems_fresh`＋`main_problems` 哨兵）| ✅ **已修未記** → 本節補記 |
| ⚠ ghost-tree 依赖 ② `scripts/76_number_check_fixed.py:16` | 同上，76 亦已有 prelude ＋ 橫幅 | ✅ **已修未記** → 本節補記 |
| 處置 ①「把所需檔搬入本 O `data/`」**或**「記明唯讀外部輸入」 | 採後者：`o9_high_ell_peaks/data/planck_tt.txt`（binned 215 bins，13115 B，md5 `00ec0b292f44862cff70d52b50b0f3f2`）＝ **唯讀外部輸入**，**不複製**入本 O `data/` | ✅ 已記明（本節 ＋ `data/78_register_inbound.json` → `input_file.policy`）|
| 處置 ② `BASE = dirname(dirname(abspath(__file__)))` ＋ 相對路徑 | 75/76 用等價且更穩之 `_IDCM_REPO` prelude；`scripts/02_planck_binned_peaks.py` 等舊支用 `__file__` 相對 | ✅ 已修 |
| 處置 ③ 風險量化（ghost tree = 2026-09-08 副本；全樹 301 call site）| 本 O 已零 ghost 依賴 ⟹ 本 O 側風險歸零；ghost tree 本體 2026-12-17 已物理刪除 | ✅ 已解除 |

**重跑實證**（`data/78_rerun_75_76_20261226.txt`，cwd = 本 O 目錄）
- `scripts/76_number_check_fixed.py` → **9/9 PASS**（D₁–D₅ dev ≤ 0.02%；A(527/815/1121/1409) dev ≤ 0.03%；峰2=峰3 簡併 1.03%）；`data/final_number_check.json` 與重跑前**逐字節相同**（備份 `…json.bak_20261226`）⟹ 零漂移
- `scripts/75_number_check.py` → **FAIL**（自動峰檢 1% 相對門檻 ＋ 升序取前 5 ⟹ 揀到低 ℓ 極大 42/72/194/221/239，與文檔峰位配錯）⟹ **腳本規格缺陷、非路徑問題亦非數值問題**；其修正版即 76。記錄層 stale 已在 `01_problem_record.md` 新節附註記明（原文不改）

**殘留觀察（不改判詞、本輪不修）**：`scripts/77_doc_deep_check.py:16` 用**絕對** repo 路徑 —— 非 ghost（唔屬本移交項），但屬同族「路徑不可移植」

**register 帳面**：同輪已發 `handoff --receipt` 5 封（O83、O2 各 1；子 pid `O10/high-l-tail-transfer` 予 P3／O256／O83 各 1）＋ 自身 `note` 1 條（含本節 GHOST HANDOFF 補賬）；完整裁定見 `REGISTER_INBOUND_20261226.md`

---

## ★ 全鏈 audit-verify ＋ register 再掃（2026-12-26，append-only）

**報告**：`AUDIT_VERIFY_20261226.md` ｜ 機核 `scripts/79_audit_verify.py`（清冊＋數字復現）、`scripts/80_chain_rerun.py`（推導鏈兩跑）

```
清冊    scripts 01–80 連續無缺；80/80 可 parse ＋ 有 docstring；data 15 檔全部有 producer；文檔引用斷鏈 0
數字    B1–B10 全 PASS：D_ℓ 5 峰 dev ≤ 0.023% ｜ A_m 比 ≤ 0.032% ｜ RMS 0.302% ｜ 相位 5/5 ｜ P₂ 三實驗 ｜ ℓ_D 9055 ｜ P₁ ISW −4.826%
全鏈    推導鏈 01–77 × 2 跑 → identical 77/77 ｜ rc=0 73/77 ｜ rc≠0 4 支全屬已知作廢（16/22/27/51）｜ 未預期 FAIL 0 ｜ 產物漂移 0
四件套  01_problem_record.md ｜ SESSION_START.md ｜ README.md（本輪新建）｜ final_result.md ｜ ＋ problem_start.md（本輪新建）
```

- **register 再掃（02:10 之後）**：無新入站。`O10` 待承接 **0**、`O10/high-l-tail-transfer` 待承接 **0**（本輪未再發 handoff）
- **上下游狀態（v10，2026-12-23～26 掃）**：
  - **O262** `closed / negative`（12-23）：高ℓ尾三路全封 ⟹ v10 內唯一相容核 = `δ_{ℓ,ℓ'}`；峰寬由 O48 γ=P/6 ⟹ **高ℓ尾缺口重定位 → O83 A6 ＋ O256**
  - **P17 → O83**（12-23）：L2 傳輸層判負，**請求 O83 承接 A6 度量因子 ℓ(ℓ+1)÷2π 結構來源**（＝本 O 之 R1）
  - **O9**（12-26 02:23）自跑 audit-verify 20/20 ＋ 8 verifier 398/398；其 `04_cascade_mother_function.md` 已引本 O `REGISTER_INBOUND_20261226.md` §2.1 之 **A_m ≡ D_ℓ 同判**（下游同向，零分歧）
  - **O2** C-06：本 O 02:09 已回 receipt（純 ℓ-空間、零定向）⟹ 待 O2 自身收案
  - **O48**（質數峰）／**O148**（P₂ = 3εφ⁻²，dev 0.023% ≪ 本 O 0.3–0.6% RMS）皆建於本 O 數值，**本輪零數值改動 ⟹ 零重算需求**
- 判詞不變（`closed` / `closed`）；殘留與新開放問題 10 項見 `01_problem_record.md` §殘留與新開放問題（2026-12-26）

---

## ★ 殘留攻堅 R2 ＋ R6（2026-12-26 第三輪，append-only）

**報告** `08_residual_R2_R6.md` ｜ 機核 `scripts/81_lD_identification.py`（**8/8 PASS**）、`scripts/82_prime_pair_rule.py`（**7/7 PASS**）

```
R2 ℓ_D 結構化 → 🔴 不可判（數據不足 18×，唔係「未解」）
   1σ：1 參數 [7225,12550] ｜ 2 參數 [5850,39975] ｜ 形狀 [7000,13900]（三模型一致寬 ≳7000）
   分辨 9055 vs 8976（距 79）需逐峰相對精度 ≤ 0.107%；現時獨立部分 1.44–1.90%
   阻尼形式 p ∈ {1, 3/2, 2} 之 χ²_min = 0.116 / 0.035 / 0.121 ⟹ Δχ² 0.086 ≪ 1 ⟹ 唔可鑑別
   ★ 副產物新證據：最佳整體因子 f = 0.44963 vs 3ε×33/34 = 0.44989（−0.058%）
R6 m=11,13 → 🔴 不可判（規則層缺陷）
   N 雙義（815→18/19、1121→25/26）；「N = 質數對和」零信息量（Goldbach／N−2 質數）；
   N=18/26/32 各 2/3/2 個分解；05 §1.5 表跳過 m=5（N=25）
   幅度 Π 可延伸 Π(11)=1/5、Π(13)=1/8（缺 ℓ 輸入 ⟹ 位置屬 O9/P3 域）
```

- **register**：`note`（判定）＋ **`handoff` → `O10/high-l-tail-transfer`**（ℓ_D 出路①：高ℓ尾全譜形狀擬合，附量化門檻）
- 本輪零判詞變動、零數值改動；殘留表 R2／R6 已更新
