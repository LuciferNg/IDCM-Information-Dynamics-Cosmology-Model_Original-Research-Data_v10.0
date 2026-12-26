# O18 推導 03 — H(z) 數據集編譯

## 一、問題

要分辨 IDCM 預測 H(z) ∝ (1+z)^1.0 與 ΛCDM 高 z 極限 (1+z)^1.5，需一個多方法、跨紅移、可追溯嘅 H(z) 觀測集。問題：現有公開數據如何組裝成單一無偏樣本，且各點誤差口徑一致？

## 二、前設（附來源）

| 前設 | 值／內容 | 來源 |
|:----|:--------|:-----|
| IDCM H₀ | 72.59 km/s/Mpc | 結構定義（`final_result.md` §依賴 O2） |
| IDCM H_eff(0.03) | 73.13 km/s/Mpc（0.12% 閉合） | O2 閉合值 |
| ΛCDM 高 z 漸近斜率 | α = 1.5 | 標準 FLRW：H² = H₀²[Ω_m(1+z)³+Ω_Λ]，z≫1 ⟹ (1+z)^{3/2} |
| CC 方法宇宙學無關 | H(z) = −(1+z)⁻¹ dz/dt | Moresco+2016（arXiv:1601.01701）§2 方法定義 |
| c | 299792.458 km/s | CODATA／IAU 定義常數 |

## 三、推導步驟（逐式）

**S1 — 樣本分層。** 按量度方法分三層，各層物理假設不同，不可混加權而不分層報告：

- CC（Cosmic Chronometer）31 點：唯一**宇宙學模型無關**層（直接用 dz/dt）
- BAO 11 點：依賴 fiducial cosmology 轉換（見 `06_derivation_bao_fiducial.md`）
- LENS（強透鏡時延）5 點：依賴透鏡質量模型

**S2 — 逐點編譯。** 47 個 (z, H, σ_H, method, ref) 五元組，寫入 `scripts/01_hz_compilation.py` 模組層常量 `hz_data`（單一來源，兩支腳本共用同一清單語義）。紅移覆蓋 z ∈ [0.07, 2.33]。

**S3 — 誤差口徑統一。** 全部 σ_H 取文獻**總誤差**（統計 ⊕ 系統），非僅統計；此為保守選擇（見 `08_derivation_cc_envelope.md` 另加 ±5% 包絡測試）。

**S4 — 誤差傳播入 log 空間。** 加權擬合用 log 空間誤差：

$$\sigma_{\log H} = \frac{\sigma_H}{H \ln 10}$$

此步保證 χ² 在 log 空間定義，與斜率 α 嘅抽樣分佈一致（冪律 H ∝ (1+z)^α 在 log 空間線性）。

## 四、數值（現行 canon）

| 量 | 值 | 出處 |
|:---|:---|:-----|
| 總點數 | 47 | `logs/01_hz_compilation.log` L5 |
| 紅移範圍 | 0.070 – 2.330 | 同上 L6 |
| CC 點數 | 31 | `logs/o18_full_closure.log` L12 |
| BAO 點數 | 11 | 同上 L13 |
| LENS 點數 | 5 | 同上 L14 |

**分佈（來源分類）**：Zhang+2014 (4)、Simon+2005 (9)、Moresco+2012a (8)、Moresco+2016 (5)、Moresco+2015 (2)、Stern+2010 (2)、Ratsimbazafy+2017 (1)、BOSS DR12 (3)、eBOSS DR16 (2)、DESI 2024 (6)、H0LICOW (3)、TDCOSMO (2)。

## 五、驗證

| 檢查 | 方法 | 結果 |
|:----|:----|:----:|
| 點數守恒 | 31 + 11 + 5 = 47 | ✅ |
| 紅移範圍 | min 0.07, max 2.33 | ✅ |
| 誤差正定 | 全部 σ_H > 0 | ✅ |
| 可重跑 | `scripts/01_hz_compilation.py` rc=0 | ✅ |
| 兩支腳本數據一致 | `01_hz_compilation.py` 與 `o18_full_closure.py` 同清單 | ✅（同 47 點、同值） |

**獨立重算**：`/tmp/verify_o18_docs.py` 重建同一 47 點清單，χ²(47) = 30.636321845148068，與 `data/o18_full_closure.json` 逐位相同。

## 六、判詞與殘留

**判詞**：🟢 數據集編譯完成，47 點、三層分明、誤差口徑統一。

**殘留**：

| # | 項 | 狀態 | 歸屬 |
|:-:|:--|:----:|:-----|
| DC1 | BAO H(z) 值之 fiducial 轉換未在源頭拆解 | 🟡 | 本 O（`06_derivation_bao_fiducial.md` 已測，判「無需修正」） |
| DC2 | 三層之間存在重複紅移點（z≈0.51 出現 BOSS DR12 與 DESI 2024 各一點） | ⚪ 已接受 | 本 O（不屬同源重複；兩者為不同巡天、獨立測量，保留） |
| DC3 | LENS 層僅 5 點，統計權重低 | 🟡 | 本 O（殘留，見 `07_derivation_boundary_locks.md`） |

## 七、檔案索引（全路徑）

- 腳本：`scripts/01_hz_compilation.py`（數據清單 ＋ 斜率擬合）
- 腳本：`scripts/o18_full_closure.py`（同一清單，5 重診斷）
- log：`logs/01_hz_compilation.log`
- log：`logs/o18_full_closure.log`
- 產物：`data/hz_results.json`、`data/o18_full_closure.json`
- 上游：O2（H_eff(0.03) = 73.13）