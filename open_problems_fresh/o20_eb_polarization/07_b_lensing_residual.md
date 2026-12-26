# O20-07 — B lensing 峰：殘留未閉合（🔴）

**狀態**: 🔴 開放（峰位已定；結構公式未得）
**推導次序**: 第 5 步 ｜ **腳本**: `scripts/05_b_lensing.py`、`scripts/09_canonical_state.py` §HH
**現行水位**: `data/09_canonical_state.json`（HH 段，HH1–HH4 PASS；僅「位置值」PASS，非「公式」PASS）

---

## 一、問題

起始 prompt 第 3 步：B lensing 峰（ℓ≈1000）是否落 IDCM 結構位置？可否有結構公式？

## 二、前設（附來源）

| # | 前設 | 來源 |
|:-:|:--|:--|
| PR1 | B lensing 為 **secondary** 效應（E 模被大尺度結構透鏡扭曲），非 primary 聲學振盪 | 文獻（ΛCDM 教科書圖像）|
| PR2 | ℓ_sync = 44；22ℓ_sync = 968、23ℓ_sync = 1012 | O9／O95 |
| PR3 | CAMB lensed BB（`spectra=['total'], CMB_unit='muK'` 第 3 欄）| 本機實測 |
| PR4 | 20 = 正二十面體面數（A₅ 面）、L₄ = 7 | IDCM 幾何常數；`scripts/09` AA2 |

## 三、推導步驟

1. **取 BB 譜**：CAMB lensed BB（D_ℓ μK²，全譜極大 ≈ 0.10 μK² —— 比 EE 低兩個數量級）。
2. **峰檢測**：σ∈{3,5,8,12} 掃描，`distance=30`、`height=0.01` ⟹ 4 個尺度**全部**給同一結果 ⟹ 峰位穩健。
3. **峰位**：ℓ = 887、1145。
4. **mod 44 分解**：887 = 44×20 + 7；1145 = 44×26 + 1。
5. **對照 primary 階梯**：EE 之 n_int 集 = {8,15,22,29,36,43,50}；BB 之 n_int = {20,26} **不屬**該集，亦非 22ℓ_sync=968 或 23ℓ_sync=1012。
6. **間距**：1145 − 887 = 258（= 44×5.86，非 44 整數倍，非 44·L₄/2）。

## 四、數值（現行 canon）

| 峰 | ℓ | n_int = ⌊ℓ/44⌋ | 相位 = ℓ mod 44 | 候選身份（未證）|
|:-:|:--:|:--:|:--:|:--|
| B₁ | **887** | 20 | 7 | 44×20 + L₄（20 = 正二十面體面數）|
| B₂ | **1145** | 26 | 1 | 44×26 + 1（26 身份未定）|

**BB 間距**：258
**不落位置**：968（22ℓ_sync）、1012（23ℓ_sync）—— 主峰差 −8.37% / −12.35%

## 五、驗證

| 項目 | 途徑 | 結果 |
|:--|:--|:--|
| 峰位對平滑尺度穩健 | `scripts/05` σ∈{3,5,8,12} | 4/4 相同（887/1145）✅ |
| mod 44 分解 | `scripts/09` HH2–HH3 | ✅（20·44+7；26·44+1）|
| 非 primary 階梯 | `scripts/09` H4 | ✅（≠968, ≠1012）|
| 結構公式 | — | 🔴 未得 |

## 六、判詞與殘留

- **判詞**：🔴 **開放**。
  - 已確立（🟢）：CAMB lensed BB 有兩個穩健峰 887、1145；兩者 mod 44 分解為 (20, +7) 與 (26, +1)。
  - **未成立**：任何結構**生成式**。B₁ 之「44×20+L₄」中，20 對應 A₅ 正三角形面數屬**候選解釋**；B₂ 之 26 **無**已知結構身份（26 = 2×13 = 2F₇，或 22+B，皆屬凑數，唔可宣稱）。B lensing 係 secondary 效應，其峰位由透鏡核（ℓ 空間卷積）與 primary EE 之譜形共同決定 ⟹ **唔應該**期望與 primary 階梯同形。
  - 因此本項**唔可**寫「B 峰已結構化」；亦**唔可**因 887 ≈ 44×20+7 而宣稱命中（後驗凑數）。
- **升格條件**：需要 (a) 透鏡核之 IDCM 對應（K_Chain 上之卷積算符）或 (b) 由 EE 譜 × 透鏡核獨立計算出 887/1145（非擬合）。兩者皆未做。
- **跨界提示**：透鏡／correlator 域之 owner 見 O83（`o83_correlator_cmb`）；本 O 如需外送，只可經 `problem_register` handoff，**唔在本 O 代推**。
- **殘留**：RE3（B lensing 結構公式）、RE4（幅度）。

## 七、檔案索引

- `open_problems_fresh/o20_eb_polarization/scripts/05_b_lensing.py`
- `open_problems_fresh/o20_eb_polarization/scripts/09_canonical_state.py`
- `open_problems_fresh/o20_eb_polarization/data/b_lensing_peaks.json`（階段快照）
- `open_problems_fresh/o20_eb_polarization/data/09_canonical_state.json`（canon：`bb_peaks`）