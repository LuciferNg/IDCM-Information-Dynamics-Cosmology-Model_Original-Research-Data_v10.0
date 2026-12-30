# O20-13 · 外部數據精度核（RE5）—— 🟡 一致但精度受限

> 建立 2026-12-26（殘留攻堅輪）· 前身：`04_ee_integer_ladder.md`（Planck/SPT 匹配只做「最近峰」粗比）
> 腳本：`scripts/16_external_precision.py` · 產物：`data/16_external_precision.json` · canon：`data/09_canonical_state.json` §M
> 判詞：🟡 —— 兩組觀測皆**與 canon 一致**（無系統偏移），但現有 binned 數據**唔足以**把公式推到 k ≥ 5 之精度級

---

## 一、問題

RE5：canon ℓ_E(k) 係 CAMB raw 之值。觀測（Planck binned EE、SPT-3G EE150x150）在各自解析度下是否一致？

特別查 canon 已記錄之疑點：Planck 5 號峰測 1682 vs 預 1610（+72）。

## 二、前設（附來源）

| 前設 | 來源 |
|:--|:--|
| `planck_ee.txt` 第 2 欄 = C_ℓ（μK²）⟹ D_ℓ = C_ℓ·ℓ(ℓ+1)/2π | 與 `scripts/03`／`04` 同制 |
| Planck binned 覆蓋 ℓ = 32…1988（非均勻 binning，Δℓ 由 5 增至 17） | 本支現讀 |
| SPT-3G EE150x150 = 72 bins，band centre 由 window 響應加權得 | 與 `scripts/04` 同制（`spt_tt150_windows.txt`）|
| bin 半寬 ≠ 峰位誤差 | 判據設計（見 §三修正）|

## 三、判據設計（含一次判據自我更正）

- **EX1** Planck：每個預測位置取最高 bin（未平滑），記錄 dev 與該處 bin 半寬
- **EX2** SPT-3G：每預測位置 ±1 bin 內取最高
- **EX3** 一致性：χ²/dof 判
- **EX4** 1682 疑點：印 ℓ ∈ [1460, 1800] 全部 bin

⚠ **判據更正（記錄在案）**：初版用「最高 bin ÷ bin 半寬」計 χ² ⟹ Planck 得 χ²/dof = **12.98**（看似 3σ 級張力）。
此係**判據錯**：bin 半寬唔係峰位誤差（峰位由多個 bin 共同決定）。改為**加權拋物線擬合**（7 個最近 bin，w = 1/σ_D，峰位誤差由擬合協方差給），並只計 σ_ℓ ≤ 20 之可靠擬合。
兩版數字並列保留，判詞以擬合版為準。

## 四、數值（canon）

**Planck（加權拋物線擬合）**

| k | 預測 | 擬合峰 | σ_ℓ | dev | dev/σ | 可靠 |
|--:|--:|--:|--:|--:|--:|:--:|
| 1 | 395 | 393.0 | 1.68 | −2.0 | −1.20 | ✅ |
| 2 | 688 | 693.5 | 4.22 | +5.5 | +1.29 | ✅ |
| 3 | 991 | — | — | — | — | 7-bin 窗內非凹向下（不可辨）|
| 4 | 1300 | 1302.5 | 5.44 | +2.5 | +0.46 | ✅ |
| 5 | 1610 | 1640.9 | 54.27 | +30.9 | +0.57 | 🔴 σ 過大 |
| 6 | 1924 | — | — | — | — | 不可辨 |
| 7 | 2238 | — | — | — | — | **超出覆蓋**（ℓ_max = 1988）|

- **χ²/dof = 1.11**（僅可靠 3 峰）⟹ 一致
- **整體標度 s = 1.000281 ± 0.00268**（偏 **+0.028%**），逐峰殘差 (σ) = [−1.29, +1.23, +0.36] ⟹ **無系統偏移**

**SPT-3G EE150x150（σ = bin 半寬 25）**

| k | 預測 | SPT 峰 | dev |
|--:|--:|--:|--:|
| 1 | 395 | 424 | +29.4 |
| 2 | 688 | 674 | −13.6 |
| 3 | 991 | 974 | −16.5 |
| 4 | 1300 | 1324 | +24.5 |
| 5 | 1610 | 1624 | +14.5 |
| 6 | 1924 | 1924 | +0.5 |
| 7 | 2238 | 2224 | −13.5 |

- **χ²/dof = 0.53**；**s = 1.000802 ± 0.00654**（偏 +0.080%），殘差 RMS 0.73σ ⟹ 一致

**1682 疑點診斷（EX4）**：ℓ ∈ [1460, 1800] 之 bin 序列顯示 **1614 = 28.65 ± 8.15**、**1682 = 35.68 ± 9.83**（S/N 3.6）—— 兩者皆為該區高點，但 S/N 僅 2–3.6 ⟹ 該區**噪聲主導**，無法定出唯一峰位；「1682 vs 1610」之爭屬**不可解析**，唔係公式錯。

## 五、驗證

- `scripts/16`：EX1 ✅ EX2 ✅ EX3 ✅（改判據後）EX4 ✅
- `scripts/09` §M：MM1（可靠擬合 3 峰）· MM2（χ²/dof = 1.106 ≤ 4）· MM3（s = 1.000281）全 PASS
- `scripts/11` 全鏈兩跑：byte-identical、零漂移

## 六、判詞與殘留

| 項 | 判 |
|:--|:--|
| RE5 外部一致性 | 🟡 **一致**：Planck χ²/dof 1.11、s = 1.00028；SPT χ²/dof 0.53、s = 1.00080 ⟹ **無證據反對** canon 階梯 |
| 精度上限 | Planck 只能測 k = 1, 2, 4；SPT 全 7 峰但解析度 ±25（Δℓ = 50）⟹ **k ≥ 5 未被精確檢驗** |
| 早期「Planck 張力」 | 🔴 **撤回**（χ²/dof 12.98 係判據錯；正確 1.11）|
| 殘留 | **RE13**（🟡）：需 ACT DR6 細 bin 或 SPT-3G D1 全 bandpower（Δℓ ≈ 20-30）或 Planck SMICA 全圖直接峰擬合，方可把 k ≥ 5 推到 ±5 級 |

## 七、對舊檔之 append 更正

- `04_ee_integer_ladder.md`：其 Planck 峰「1682」與「需更精確檢測 🟡」以本文為準：1682 屬不可解析區。
- `08_independent_verification_record.md` §四之 Planck 峰列，補註「峰位誤差由加權擬合給，見 13_external_precision.md」。

## 八、檔案索引（全路徑）

- 腳本：`/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh/o20_eb_polarization/scripts/16_external_precision.py`
- 產物：`…/o20_eb_polarization/data/16_external_precision.json`
- canon：`…/o20_eb_polarization/data/09_canonical_state.json`（planck_weighted_fit）
- 外部數據：`…/open_problems_fresh/o9_high_ell_peaks/data/planck_ee.txt`、`spt3g_tne_bdp.txt`、`spt_tt150_windows.txt`（唯讀）