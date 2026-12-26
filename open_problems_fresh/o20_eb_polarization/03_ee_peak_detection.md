# O20-03 — 極化峰偵測與中點假設之否證

**狀態**: 🟢 本階段結論已定（中點假設被推翻；EE 獨立階梯成立）
**推導次序**: 第 1–2 步 ｜ **腳本**: `scripts/01_polarization_peaks.py`、`scripts/02_raw_ee_analysis.py`
**現行水位**: `data/09_canonical_state.json`（本檔數字與其逐位相同）

---

## 一、問題

起始 prompt 第 1–2 步：E 峰位在哪？「極化峰 = TT 峰之中點（π/2 相移）」是否成立？Planck PR4 極化數據未完全公開 ⟹ 需 CAMB 模擬 ＋ 已公開 binned 譜。

## 二、前設（附來源）

| # | 前設 | 來源 |
|:-:|:--|:--|
| PR1 | TT 峰位 ℓ_m = 44×(33−C(9−m,2)) + ((m−1)×9 mod 25)，m=1..7 | O9（已閉合）|
| PR2 | CAMB 2.0.1 可用；raw 譜（`raw_cl=True`，第 1 欄 = EE）為聲學峰真位置 | 本機實測；camb-cmb-verification skill |
| PR3 | Planck 2018 binned EE／TE：`planck_ee.txt`／`planck_te.txt`（215／200 bins，第 2 欄 = C_ℓ μK²，D_ℓ = C_ℓ·ℓ(ℓ+1)/2π）| o9 data（唯讀外部）|
| PR4 | SPT-3G D1 bandpowers：`spt3g_tne_bdp.txt` 1392 值 = 6×52 ＋ 9×72 ＋ 6×72；bin 中心由 `spt_tt150_windows.txt` 加權一階矩算 | o9 data |
| PR5 | ACT DR6 sacc：HDU `data:cl_ee`／`data:cl_0e`，`value` = D_ℓ μK² | o9 data |

## 三、推導步驟

1. **CAMB 譜生成**：Planck 2018 fiducial（H0=67.36, Ω_b h²=0.02237, Ω_c h²=0.1200, τ=0.0544, n_s=0.9649, A_s=2.1e−9），ℓ≤2500。
   raw C_ℓ → D_ℓ：`D_ℓ = C_ℓ·ℓ(ℓ+1)/2π × 1e12`（μK²）。
2. **峰檢測**：`gaussian_filter1d(v, σ)` ＋ `find_peaks(distance, height)`；再於**未平滑**譜窗內取極值精化位置。
3. **中點假設**：若極化峰 = π/2 相移，則 ℓ_E(m) = (ℓ_T(m) + ℓ_T(m+1))/2。
4. **中點預測值**（PR1 之 TT 峰）：378.5 / 673.5 / 912.0 / 1067.5 / 1230.5 / 1376.0。
5. **首輪偵測**（scripts/01 原始參數）：raw EE 用 `min_height=10` ⟹ **空集**（見 §六 更正 CR1）。
6. **深入偵測**（scripts/02）：raw EE D_ℓ 全譜極大僅 ≈ 5.95 μK² ⟹ 門檻必須 ≤ O(0.01)；改 σ=2、height=0.01、distance=20 ⟹ raw EE 峰 **穩定於 σ=1…8 全部相同**：140（重離子）＋ 395/688/991/1300/1610/1924/2238（聲學）。

## 四、數值（現行 canon）

| 譜 | 峰位（canon）|
|:--|:--|
| CAMB raw EE（聲學，ℓ>150）| **395 / 688 / 991 / 1300 / 1610 / 1924 / 2238** |
| CAMB raw EE（重離子）| 140 |
| CAMB raw TE（ℓ>200）| 310 / 468 / 596 / 749 / 914 / 1072 / 1220 / 1370 / 1537 / 1692 / 1996 / 2319 |
| CAMB lensed EE | 395 / 688 / 990 / 1299 / 1607 / 1919（透鏡位移 ≤ +0.3%）|
| Planck binned EE | 392 / 698 / 1013 / 1310 / 1682 |
| SPT-3G EE150 | 674.41 / 974.47 / 1324.48 / 1624.48 / 1924.49 / 2224.49 |
| ACT DR6 EE | 998.5（50ℓ bin，僅單峰可解析）|

**中點假設判定（🔴 推翻）**：

| k | 中點預測 | CAMB raw EE | 最近中點 |
|:-:|:--:|:--:|:--|
| 1 | 378.5 | 395 | +4.4% 🟡 |
| 2 | 673.5 | 688 | +2.2% 🟡 |
| 3 | 912.0 | 991 | +8.7% 🔴 |
| 4 | 1067.5 | 1300 | +21.8% 🔴 |
| 5 | 1230.5 | 1610 | +30.8% 🔴 |
| 6 | 1376.0 | 1924 | +39.8% 🔴 |

⟹ 中點假設只對低 k 偶然接近，**k≥3 系統性偏離且單向** ⟹ 中點（π/2 相移）**不成立**。

## 五、驗證

| 項目 | 途徑 | 結果 |
|:--|:--|:--|
| raw EE 峰對平滑尺度穩健 | scripts/02 σ∈{1,2,3,5,8} | 5 個尺度峰位完全相同 ✅ |
| 重離子峰分離 | ℓ=140（n_int=3）獨立於聲學階梯 | ✅ |
| 中點假設逐 k 偏差 | scripts/01 §2 表 | 6/6 記錄，k≥3 全 🔴 |
| 獨立重推 | `scripts/98_independent_verify.py` §A | CAMB raw EE = 395/688/991/1300/1610/1924/2238（不重用舊碼）✅ |
| canon 一致 | `scripts/09_canonical_state.py` BB1–BB29 | 8 檢全 PASS ✅ |

## 六、判詞與殘留

- **判詞**：🟢 EE 峰位置由 CAMB raw 穩定可測；中點（π/2 相移）假設 **🔴 否證**；EE 走**獨立階梯**（見 `04_ee_integer_ladder.md`）。
- **更正記錄（append-only）**：
  - **CR1** scripts/01 原始 `min_height=10` 高於 raw EE 全譜極大（≈5.95 μK²）⟹ 首輪「raw EE 空集」係**偵測器缺陷**，唔係「raw EE 無峰」。2026-12-26 已修（備份 `scripts/_bak/20261226/01_polarization_peaks.py`），修後輸出 8 峰（含重離子）。
  - **CR2** `data/polarization_peaks.json` 之 `camb_raw_ee_peaks` 於 CR1 修正**前**為 `[]`（空集）；**修正後已重跑**，現值 = [140, 395, 688, 991, 1300, 1610, 1924, 2238]（含重離子 140）。修正前版本留檔 `data/_bak_20261226/polarization_peaks.json`。canon 見 `data/09_canonical_state.json`（append-only 產物語義見 `08_independent_verification_record.md` §四）。
- **殘留**：RE5（Planck/ACT 高 S/N EE 精驗 — bin 離散 Δℓ=5／50ℓ bin 令峰位有 ±2–25ℓ 不確定度）→ 外部數據。

## 七、檔案索引

- `open_problems_fresh/o20_eb_polarization/scripts/01_polarization_peaks.py`
- `open_problems_fresh/o20_eb_polarization/scripts/02_raw_ee_analysis.py`
- `open_problems_fresh/o20_eb_polarization/logs/09_canonical_state.txt`
- `open_problems_fresh/o20_eb_polarization/data/polarization_peaks.json`
- `open_problems_fresh/o20_eb_polarization/data/09_canonical_state.json`
- `open_problems_fresh/o9_high_ell_peaks/data/planck_ee.txt`（唯讀外部輸入）
- `open_problems_fresh/o9_high_ell_peaks/data/spt3g_tne_bdp.txt`（唯讀外部輸入）
- `open_problems_fresh/o9_high_ell_peaks/data/act_dr6_cmb_sacc.fits`（唯讀外部輸入）