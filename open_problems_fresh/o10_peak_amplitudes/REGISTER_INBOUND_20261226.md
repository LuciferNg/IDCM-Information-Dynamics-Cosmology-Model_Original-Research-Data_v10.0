# O10 — Register 入站（發還／回執）裁定（2026-12-26）

> 建立 2026-12-26 02:xx HKT（`date` 核：2026-12-26 01:59 → 02:2x）· 新 dated 檔，舊文檔原文零改動（append-only）
> 入站（`target_pid` 掃描，含子 pid）：**5 條** — `O10` **2 條** ＋ `O10/high-l-tail-transfer` **3 條**
> O10 出向歷史（本輪之前）：**`handed_off` = 0 條**（只有 registered / alias / conclusion）⟹ 從來未回過執
> O10 狀態：`closed` / verdict `closed`（register 2026-08-16 登記，2026-10-24 conclusion）
> 本檔性質：register 入站裁定（導航＋判詞＋機核），**非新推導**
> 機核：`scripts/78_register_inbound_verify.py` → `data/78_register_inbound.json`（13/13 PASS）
> 運行記錄：`data/78_register_inbound.log`、`data/78_rerun_75_76_20261226.txt`

---

## 一. 入站清單（jsonl 全文級，含子 pid）

### 1.1 直接致 `O10`（本輪處理對象）

| # | ts | 來源 | kind | ref | 主旨 |
|:-:|:--|:--|:--|:--|:--|
| 1 | 2026-10-23T19:40:46 | **O83** | handed_off | `open_problems_fresh/o83_correlator_cmb/docs/06_a3_a5_a6_attack.md` | 峰幅度級聯 (4/9, 18/41, 9/49, 3/14, 16/121, 1/7) 經真 Planck PR3 核實係對 **D_ℓ binned 比** 擬合（RMS 1.85%），對 C_ℓ 比差 7.17×（m=2：0.0620 vs 0.4444）。本 O final_result 只寫「Planck 2018 binned 真峰」未明示 D／C ⟹ **建議明示 A_m ≡ D_ℓ 比** |
| 2 | 2026-12-25T20:12:26 | **O2** | handed_off | `open_problems_fresh/o2_hot_spot_levels/docs/14_open_problems.md` | C-06 補發（首次送達）：本 O 質數峰幅度 `A(p_j)=3ε(33/34)Π(F_k/F_{k+1})·exp[−(ℓ/9055)^{3/2}]` 與峰位相位 `ℓ≡±1,±21 (mod 44)`、符號 `(−1)^{j−1}` — **是否只作用於 ℓ-空間模數（無天空定向）？** O2 §N.2 證 C_ℓ 型量對 SO(3) 不變 ⟹ 零方向資訊；若本 O 無 a_ℓm 相位／定向機制，O2 即以定理結束 C-06。明寫「貴 O 現時 closed，只請一次確認，無需重開」 |

### 1.2 致子 pid `O10/high-l-tail-transfer`（見 §四）

| # | ts | 來源 | 主旨 |
|:-:|:--|:--|:--|
| 3 | 2026-10-20T16:29:51 | P3 | 真正缺口交接：IDCM C_ℓ 譜高ℓ尾（ℓ>1409）傳輸函數模型（O48 指明 cmb_cl 課題承接）|
| 4 | 2026-10-21T15:31:00 | O256 | S5 微帶預言已否證（Planck 微帶內 3bin −2.5/−3.2/−4.0%）；殘餘 = 1ℓ 格高分辨譜檢驗 [1452,1476] 局部形態 |
| 5 | 2026-10-23T19:40:46 | O83 | 量化支撐：7峰＋O48 γ=49.5 Lorentz 承載方差不足（ε⁵/8 歸一化峰高偏低 73%、Planck 歸一化偏高 2.7×）|

---

## 二. 裁定 #1（O83）— **接受，已落地**（部分：口徑明示成立；度量因子結構來源不代裁）

**判詞：O83 建議成立，本 O 已落地。** 本 O 全部 A_m 數值確實係 **D_ℓ 比**，而記錄層只寫「Planck 2018 binned 真峰」未明示度量因子。

### 2.1 獨立重算（`scripts/78` §A，唔引 O83 數字作輸入）

Data: `open_problems_fresh/o9_high_ell_peaks/data/planck_tt.txt`（binned，215 bins，第 2 列 = C_ℓ μK²，md5 `00ec0b292f44862cff70d52b50b0f3f2`）
基準 ℓ=221：C_ℓ = 7.448946e−01 μK²，D_ℓ = **5816.4797 μK²**

| ℓ | D_ℓ (μK²) | D 比 | C 比 | 本 O 文檔 A_m | D 比 dev | 文檔值 ÷ C 比 |
|:-:|--:|--:|--:|--:|--:|--:|
| 527 | 2579.2168 | 0.443433 | 7.818588e−02 | 0.4434 | **0.007%** | 5.67× |
| 815 | 2552.7278 | 0.438878 | 3.237739e−02 | 0.4389 | **0.005%** | 13.56× |
| 1121 | 1246.2912 | 0.214269 | 8.358071e−03 | 0.2143 | **0.014%** | 25.64× |
| 1409 | 822.1860 | 0.141355 | 3.490800e−03 | 0.1414 | **0.032%** | 40.51× |

- ✅ **A1** 文檔 4 個 A_m 逐位等於 D_ℓ 比（max dev 0.032%）⟹ 口徑 = **D_ℓ 比**，非 C_ℓ 比
- ✅ **A2** C_ℓ 解讀排除：4/4 目標 ÷ C 比 = 5.67× … 40.51×
- ✅ **A3** 口徑可見性：讀 planck_tt.txt 之 scripts 17 支，**16 支施度量因子 ℓ(ℓ+1)÷2π**；唯一例外 `73_full_verification.py`（見 §三.3）

### 2.2 與 O83 自報數字對賬（口徑級，非矛盾）

| 量 | O83 自報 | 本 O binned 重算 | 判定 |
|:--|--:|--:|:--|
| D_bin 比 (m=2) | 0.4442 | 0.44343 | ✅ 復現（dev 0.173%）|
| C_ℓ 比 (m=2) | 0.0620 | 0.07819 | ⚠ 不可復現（差 26.1%）⟹ 口徑級：O83 用 **full R3.01（2507 點）**＋其 7 峰位置（ℓ=220/537/…），本 O 用 **binned（215 bins）**＋5 真峰位置（ℓ=221/527/815/1121/1409）|
| 因子 (目標 ÷ C 比) | 7.17× | 5.67× | 同上口徑差；**方向一致**（C 解讀被排除）|

⟹ 判：**同向、同結論**；差異全源於位置與數據集口徑，非任何一方算錯。

### 2.3 落地（append-only，原文一字不改）

- `final_result.md` → 新增「§附註（2026-12-26）」：明示 `A_m ≡ D_ℓ 比 ≡ [ℓ_m(ℓ_m+1)·C_{ℓ_m} ÷ 2π] 之比`，基準 ℓ=221（D₁ = 5816.48 μK²）；註明度量因子結構來源未推導（屬 O83 A6 🟡）
- `01_problem_record.md` → 新增「Register 入站裁定（2026-12-26）」節，指向本檔
- ✅ **A4** 機核：`final_result.md` 與 `01_problem_record.md` 現均含 `A_m ≡ D_ℓ`

### 2.4 邊界（本 O 不代裁）

度量因子 **ℓ(ℓ+1)÷2π 之結構來源**（為何級聯作用於 D 而唔係 C）＝ **O83 A6 缺口**，屬 O83 域；本 O 只明示口徑，**不代判其機制**。

---

## 三. 裁定 #2（O2，C-06）— **確認：純 ℓ-空間，零天空定向／零 a_ℓm 相位**

**答（一句）**：**是** —— 本 O 全部量只係 ℓ（multipole index）＋整數質數階 j 之函數；本 O 語料**零** a_ℓm 係數、**零**天空角座標、**零**定向機制。O2 可以 §N.2 定理結束 C-06。

### 3.1 機核（`scripts/78` §B）

- ✅ **B1 方向性 token 全推導語料掃描 = 0 命中**：掃 94 檔（02–07 md ＋ scripts＋data；**排除**記錄層 01_problem_record／final_result／SESSION_START 與本輪裁定檔 —— 佢們必然含 token 字面（答句／禁令），混為一域閘永遠假紅；亦排除本審計腳本自身）。token 集 = {a_ℓm, a_lm, a_{lm}, alm, Y_ℓm, Y_lm, Ylm, 球諧, spherical harmonic, 偶極, dipole, 定向, 天空, 座標, galactic, RA/Dec, Declination, SO(3), 旋轉, n̂, sky}
  - 記錄層／方法論層另有 2 處「方向」一詞，均非天空語義：「候選公式**方向**（已驗證）」`01_problem_record.md:62`、「**方向**:」`SESSION_START.md:36`
- ✅ **B2 ℓ-only 充分性**：只用 ℓ（＋整數階）復現 4 峰 amplitude — RMS **0.302%**

  | m | ℓ | Π F_k÷F_{k+1} | A 理論 | 觀測 (D_ℓ 比) | dev |
  |:-:|:-:|:-:|--:|--:|--:|
  | 2 | 527 | 1 | 0.443620 | 0.4434 | +0.050% |
  | 3 | 815 | 1 | 0.437907 | 0.4389 | −0.226% |
  | 5 | 1121 | 1÷2 | 0.215358 | 0.2143 | +0.494% |
  | 7 | 1409 | 1÷3 | 0.141036 | 0.1414 | −0.257% |

- ✅ **B3 相位量子化 5/5**（同樣只係 ℓ 之函數）：ℓ mod 44 = 1, 43, 23, 21, 1 ⊂ {±1, ±21}，符號 (−1)^(j−1) 全中
- ✅ **B4 公式輸入集零角變量**：{ℓ, j, ε=φ⁻¹/4, M=33, F_k, ℓ_D=9055} — 無 θ、無 RA/Dec、無方位角

### 3.2 推論（對 O2 之可判死條件）

- 本 O 無任何 a_ℓm 或定向自由度 ⟹ 對 SO(3) 旋轉完全不變 ⟹ 予 O2 之方向資訊 = **0**（與 O2 §N.2 自表「O10 → 0（ℓ-空間）」一致）
- O2 C-06 可依其 §N.2 以**定理**結束；本 O **不需重開**（state/verdict 不變，零數值改動）

### 3.3 自查發現（記錄層 stale，非判詞變動）

1. `01_problem_record.md` 推導時序表 #29 寫「75-76 ｜ 數值核對 ｜ **5/5 + 9/9 通過**」。本輪重跑：**76 → 9/9 + 簡併 PASS**（逐位復現）；**75 → FAIL**（自動峰檢 1% 相對門檻＋升序取前 5 ⟹ 揀到低 ℓ 極大 ℓ=42/72/194/221/239，配錯文檔峰位）。⟹ 75 之「5/5」**不可復現**，屬腳本規格缺陷（其修正版即 `76_number_check_fixed.py`）；判詞不受影響（76 與本輪 78 獨立復現全部數值）。記錄層以附註記明，原文不改。
2. `data/final_number_check.json` 重跑後與重跑前**逐字節相同**（備份 `data/final_number_check.json.bak_20261226`）⟹ 零記錄漂移。

---

## 四. 子 pid `O10/high-l-tail-transfer`（3 條）— 內容已覆蓋、漏發回執

- 該子記錄 **owner = P3**，其產物住 `main_problems/p3_cmb_cl/`（`docs/09_highl_tail_transfer.md`、`docs/10_r13_microband_pr4.md`、`docs/11_r14_lambda_ladder.md`、`docs/12_r15_pr4_calibration.md`、`docs/13_audit_r1r15.md`）—— **唔在本 O 目錄、亦唔在本 session 寫入範圍**。
- 該子記錄 2026-10-20 至 2026-10-22 已有 **9 條 note**（R1–R15 攻堅＋全量審計），但 **`handed_off` 出向 = 0 條** ⟹ 3 條入站帳面永久 pending。
- 逐條對照：
  - #3（P3 交接缺口）→ 已被 R1–R15 全體工作覆蓋（docs/09）
  - #4（O256 微帶）→ R13 直接承接：「1ℓ 格 PR4 HiLLiPoP v4.2 微帶檢驗 [1452,1476]（25 獨立 ℓ 點）」（docs/10）
  - #5（O83 量化支撐）→ 同一傳輸函數課題，屬 docs/09 主線
- **判定**：三條屬「**內容已覆蓋、只發 note 未發 handoff**」型（本方程序缺陷，非對方漏收）。本輪以 `handoff --receipt`（kind=`handoff_receipt`）補回執三封，**零新判詞、零新數字**；`ref` 指本檔，內文寫明內容住 `main_problems/p3_cmb_cl/docs/NN`。
- ⚠ 邊界：本 O **不改** `main_problems/p3_cmb_cl/` 任何檔（跨記錄硬規則）；該子記錄之判詞狀態（open、R1–R15 未閉合項）**照舊**。

---

## 五. 處置（register）

| # | 方向 | 事件 |
|:-:|:--|:--|
| 1 | `O10` → **O83** | `handoff --receipt`（A_m ≡ D_ℓ 口徑已明示；D 比 dev ≤ 0.032%；C 差屬口徑級）|
| 2 | `O10` → **O2** | `handoff --receipt`（C-06 答：純 ℓ-空間，零天空定向／零 a_ℓm；O2 可以定理結束）|
| 3–5 | `O10/high-l-tail-transfer` → **P3 / O256 / O83** | `handoff --receipt`（內容已覆蓋、補回執；零新判詞）|
| 6 | `O10` → 自己 | `note`（本輪裁定 ＋ **GHOST HANDOFF 補賬**：SESSION_START 2026-10-02 路徑衛生審計註記，見 §六）|

- `ref` 一律 = `open_problems_fresh/o10_peak_amplitudes/REGISTER_INBOUND_20261226.md`
- 用 `--receipt` 之理由：O10 已 `closed`，且 O2 明寫「無需重開」⟹ receipt 既標 `[已回應]`、又**唔會**在對方帳上多開一條待承接

---

## 六. 舊式 append handoff（無 register 事件）— SESSION_START 2026-10-02 路徑衛生審計註記

**判定：已接納 / 已處理**（原句要求「在 GATE／下輪 round doc 裏明文記下」）

| 原移交項 | 現測（`scripts/78` §C，2026-12-26） | 處置 |
|:--|:--|:--|
| ⚠ ghost-tree 依赖 `scripts/75_number_check.py:16` → 讀 `open_problems_fresh/o9_high_ell_peaks/data/planck_tt.txt`（經 `/home/wsl/Projects/IDCM/IDCM-v10.0/`）| scripts 77 支（排除本審計腳本）**ghost 路徑 0 命中**；75 已有 `path-fix 2026-12-05` 橫幅 ＋ `_IDCM_REPO` prelude（由 `__file__` 上溯找哨兵），資料改為 repo-relative | ✅ 已修未記 → 本節補記 |
| ⚠ ghost-tree 依赖 `scripts/76_number_check_fixed.py:16`（同上）| 同上，76 亦已有 prelude ＋ banner | ✅ 已修未記 → 本節補記 |
| ① 把所需檔搬入本 O `data/`（**或記明「唯讀外部輸入」**）| 採第二選項：`o9_high_ell_peaks/data/planck_tt.txt` md5 `00ec0b292f44862cff70d52b50b0f3f2`、13115 B、215 bins —— **唯讀外部輸入，不複製** | ✅ 已記明（本節 ＋ `data/78_register_inbound.json` 之 `input_file.policy`）|
| ② `BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))` ＋ 相對路徑 | 75/76 用 `_IDCM_REPO` prelude（等價且更穩：上溯找 `open_problems_fresh` ＋ `main_problems` 哨兵）；02 等舊支用 `__file__` 相對 | ✅ 已修 |
| ③ 風險量化（ghost tree = 2026-09-08 副本；全樹 301 call site 分類）| 本 O 已無 ghost 依賴 ⟹ 風險歸零；ghost tree 本體 2026-12-17 已物理刪除 | ✅ 已解除 |

**殘留觀察（不改判詞）**：`scripts/77_doc_deep_check.py:16` 用**絕對** repo 路徑（`/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/…`）—— 非 ghost（唔屬本次移交項），但同屬「路徑不可移植」族；本輪只記不修。

---

## 七. 自查（延誤 ＋ 根因）

| 入站 | 延誤 | 根因 |
|:--|:--|:--|
| O83 → O10（2026-10-23）| **64 日** | O10 出向 `handed_off` 歷史 = **0 條**（從來未回執）；期間無 session 接手；只有 `conclusion`（2026-10-24）而無回執 ⟹ **本方程序缺陷，非對方問題** |
| O2 → O10（2026-12-25）| 1 日 | — |
| P3 / O256 / O83 → 子 pid | 67 / 66 / 64 日 | 子記錄只發 `note`（掛自己 pid）而未發 `handed_off` ⟹ 對方帳上永遠 pending（同型程序缺陷）|

- 判詞狀態：**不變**（`closed` / `closed`）；零數值改動；文件層只有兩處 append-only 附註（`final_result.md`、`01_problem_record.md`）＋ `SESSION_START.md` 末節 ＋ 本檔
- 覆蓋自檢：`status --pid O10` 與 `status --pid O10/high-l-tail-transfer` 之「待承接」須歸 0（見 register 回執後核）
