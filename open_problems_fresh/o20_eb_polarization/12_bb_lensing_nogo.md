# O20-12 · B lensing 峰結構（RE3）—— 🔴 no-go（舊式係同義反覆）

> 建立 2026-12-26（殘留攻堅輪）· 前身：`07_b_lensing_residual.md`（記 🔴 未結構化，並載「44n+r」猜式）
> 腳本：`scripts/15_bb_lensing_structure.py` · 產物：`data/15_bb_lensing_structure.json` · canon：`data/09_canonical_state.json` §L
> **判詞：🔴 closed-no-go** —— BB 峰位無階梯語義；舊「887 = 44×20+7、1145 = 44×26+1」係**除法算式**，零資訊

---

## 一、問題

RE3：CAMB lensed BB 峰 887 / 1145 有無結構公式？

## 二、前設（附來源）

| 前設 | 來源 |
|:--|:--|
| 純量擾動下 unlensed BB ≡ 0 ⟹ BB 全由透鏡生成（二階卷積） | 本支現算（見 §四）|
| ℓ_sync = 44、L₄ = 7 | canon §A／§C |
| r（張量標量比）不在本 O 範圍 | `problem_start.md` §四 XX2 |

## 三、判據設計（事前寫死）

- **BB1** 峰穩健性：σ = 3/5/8/10/12/15 六個平滑尺度下皆出現（容差 ±5）
- **BB2** 峰寬：量 FWHM；若 FWHM ≫ 44 ⟹ 峰位本身唔係銳利量
- **BB3** 同義反覆檢定：任何整數 ℓ 有**唯一**分解 ℓ = 44n + r（0 ≤ r < 44）⟹ 要「+r」有內容，必須**獨立預測 r**
- **BB4** 敏感度：omch2 ±5%、ombh2 ±5%、tau ±20% 重算，峰位移動 vs 44
- **BB5** 候選族命中密度（主判據容差 ±5，另報 ±2／±10 robustness）

## 四、數值（canon）

- **unlensed BB：max|D| = 0.000e+00 μK²**（精確零）⟹ BB 100% 由透鏡生成
- lensed BB：max = 0.102 μK²（比 EE 低約 2 個數量級）
- 六個平滑尺度之峰：`σ=3,5 → [887, 1145]`；`σ=8,10,12 → [887, 1144]`；`σ=15 → [888, 1144]`（容差 ±5 下穩健）
- **FWHM**：ℓ≈887 → 385；ℓ≈1145 → 370；**均值 377–378 = 8.6 × ℓ_sync**

| 變體 | BB 峰 | 位移 |
|:--|:--|:--|
| fiducial | [887, 1145] | — |
| omch2 +5% | [882, 1139] | [−5, −6] |
| omch2 −5% | [892, 1151] | [+5, +6] |
| ombh2 +5% | [890, 1149] | [+3, +4] |
| ombh2 −5% | [883, 1141] | [−4, −4] |
| tau ±20% | [887, 1145] | [0, 0] |

⟹ 最大位移 **6**（遠小於 44）⟹ 位置**穩健**，但（配合 FWHM 378）穩健性來自「隆起極寬」，不表示峰位有意義。

**候選族密度（±5 主判據）**：

| 族 | 族大小 | 命中 /2 | 密度 |
|:--|--:|:--:|--:|
| 中點 (ℓ_E(j)+ℓ_E(j+1))/2 | 6 | 1 | 0.0833 |
| ℓ_E(j) ± 77 | 14 | 0 | 0.0000 |
| ℓ_E(j) ± 154 | 14 | 1 | 0.0357 |
| 44n + r（r 固定 7） | 68 | 1 | 0.0074 |
| 44n（純階梯） | 68 | 1 | 0.0074 |

（±10 robustness：上表「44n」與「44n+7」均變 2/2 ⟹ 結論對容差敏感 ⟹ 更證明「+r」無獨立內容）

## 五、驗證

- `scripts/15`：BB1 ✅（峰穩健）· BB2 🔴（FWHM = 378 ≫ 44）· BB3 🔴（同義反覆）· BB4 ✅（位移 ≤ 6）· BB5 🔴（無低密度族 2/2 命中）
- `scripts/09` §L：LL1（unlensed ≡ 0）· LL2（[887, 1145]）· LL3（FWHM 377 > 176）全 PASS
- `scripts/11` 全鏈兩跑：byte-identical、零漂移

## 六、判詞與殘留

| 項 | 判 |
|:--|:--|
| RE3 BB 峰結構 | 🔴 **closed-no-go**：BB 係透鏡卷積二階量，峰寬 8.6×ℓ_sync ⟹ 峰位無階梯語義 |
| 舊式「887 = 44×20 + L₄」「1145 = 44×26 + 1」 | 🔴 **撤回**：任何整數皆唯一分解為 44n + r ⟹ 恆真、零資訊；r = 7、1 無獨立預測 |
| 早期「20 個正三角形面之全域剪切算符」解讀 | 🔴 **撤回**（無機核支撐，且建立在同義反覆式之上）|
| 可否用 BB 檢驗 IDCM？ | ❌ 不可：BB 需透鏡核（correlator 域，屬 O83）；本 O 只可斷言「BB 無 primary 階梯」|
| 殘留 | **RE12**（🟡）：若要結構化 BB，需 O83 之透鏡核 ＋ 高 S/N B 模數據（BICEP/Keck、SPT-3G B 分頻）；已 handoff 通報 O83 |

## 七、對舊檔之 append 更正

- `07_b_lensing_residual.md`：其「44n+r」式與「正三角形面剪切算符」解讀**以本文為準撤回**；原文保留（append-only），於檔尾加註指回本文。
- `02_complete_record.md` 之 BB 段同此。

## 八、檔案索引（全路徑）

- 腳本：`/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh/o20_eb_polarization/scripts/15_bb_lensing_structure.py`
- 產物：`…/o20_eb_polarization/data/15_bb_lensing_structure.json`
- canon：`…/o20_eb_polarization/data/09_canonical_state.json`（bb_unlensed_max / bb_fwhm / bb_peaks）