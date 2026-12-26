# O23 推導文檔 05 — Cross-map 驗證（SMICA × NILC × Commander）

> 日期: 2026-08-20（推導）／2026-12-26（文檔化）
> 狀態: ✅ 已閉合 — 三地圖一致，非地圖 artifact
> 腳本: `scripts/03_cross_map_push_all.py`、`scripts/97_verify_extraction.py`、`scripts/98_verify_nilc_diff.py`
> Log: `logs/03_cross_map_push_all.txt`、`logs/97_verify_extraction.txt`、`logs/98_verify_nilc_diff.txt`

---

## 1. 問題陳述

文檔 03／04 嘅所有判詞都建立喺 **單一 SMICA 地圖** 之上。呢個引入一個致命替代解釋
（H4）：**「觀測到的弱信號（或無信號）係 SMICA 特有嘅前景清理殘餘，而非 CMB 本身嘅性質。」**

若換一幅用完全唔同方法清理嘅地圖，匹配率變動 > 統計誤差 ⟹ 原結果係 artifact。

**問題**：61.7%（SMICA）之匹配率、ρ = 0.241、ΔT = −22.3 μK，喺
**NILC**（needlet 獨立成分分離）與 **Commander**（Bayesian Gibbs）之下是否重現？

三幅地圖代表三種互不蘊含嘅清理算法 ⟹ 若結果一致，H4（artifact）可排除。

---

## 2. 前設（附來源）

| 前設 | 值 | 來源 |
|:---|:---|:---|
| 節點座標（60 個, ICRS RA/Dec） | `a5_nodes.txt` | `cmb_cold_spot/data/a5_nodes.txt` |
| SMICA 4.17° 平滑圖 | `smica2_smooth4.17.fits` | `o5_catalog_compare/data/smooth_cache/` |
| NILC 4.17° 平滑圖 | `nilc2_smooth4.17.fits` | 同上 |
| Commander 4.17° 平滑圖 | `commander_smooth4.17.fits` | 同上 |
| nside | 2048（三圖皆同） | 本輪實測 |
| 著色 / ΔE=0 集合 | 同文檔 03 | O3 `data/node_temps.txt` |
| 座標轉換 | ICRS → Galactic（`astropy SkyCoord`） | 本輪實作 |

**起始缺口**：O3 只做過 SMICA 單圖；三地圖交叉驗證從未執行。

---

## 3. 推導步驟（逐式）

### 步驟 1：節點溫度提取（三圖同法）

由 ICRS 轉 Galactic：
```
(l_i, b_i) = SkyCoord(ra_i, dec_i, frame='icrs').galactic
```
取 HEALPix 像素（nside=2048，`nest=False`，即 RING 序）：
```
pix_i = ang2pix(2048, l_i, b_i, lonlat=True)
T_i = map[pix_i] × 1e6        (K → μK)
```
三圖溫度範圍：SMICA [−134.2, +112.0]、NILC [−134.1, +111.4]、Commander [−133.3, +110.7] μK。

### 步驟 2：提取正確性核（`97_verify_extraction.py`）

把平滑圖提取值對 O3 原始 `node_temps.txt`：
```
ΔT_i = T_i^(orig) − T_i^(smoothed)
```
| 統計量 | 值 |
|:--|--:|
| mean ΔT | −0.003 μK |
| std ΔT | 0.075 μK |
| max ΔT | +0.439 μK |
| min ΔT | −0.253 μK |
| RMS ΔT | 0.075 μK |
| Pearson r（orig vs smoothed） | **1.0000** |
| sign agreement | **100.0%** |

**結論**：提取流程與 O3 完全一致（RMS 偏差 0.075 μK，遠低於節點溫度量級 ~40 μK），
符號 100% 相同 ⟹ 下游符號判定不受提取誤差影響。

### 步驟 3：三圖匹配率

匹配定義同文檔 03：
```
matched_i = 1{ (color_i = 1 ∧ T_i < 0) ∨ (color_i = 0 ∧ T_i > 0) }
```

| 地圖 | Overall | ΔE=0 | 非 ΔE=0 | 冷組 | 熱組 | binom p（vs 50%） |
|:--|:--:|:--:|:--:|:--:|:--:|:--:|
| SMICA | 61.7% | 75.0% | 58.3% | 60.0% | 63.3% | 0.0925 |
| **NILC** | **63.3%** | 75.0% | 60.4% | 63.3% | 63.3% | **0.0519** |
| Commander | 61.7% | 75.0% | 58.3% | 60.0% | 63.3% | 0.0925 |

**ΔE=0 匹配率三圖完全相同（75.0%）** ⟹ 文檔 03 嘅主判據不受地圖選擇影響。

NILC 略高（38/60 vs 37/60）。差異溯源見步驟 6。

### 步驟 4：Spearman ρ 跨圖穩定性

```
pred_sign_i = −1 (color=1) / +1 (color=0)
ρ_S = Spearman(pred_sign, T)
```

| 地圖 | ρ | p |
|:--|--:|--:|
| SMICA | 0.240596 | 0.064062 |
| NILC | 0.242521 | 0.061899 |
| Commander | 0.240596 | 0.064062 |

**ρ 範圍 = 0.00193**（< 0.002）⟹ 秩相關結構跨清理算法穩定。三者皆 p > 0.05，判詞不變。

### 步驟 5：冷/熱溫度差跨圖

| 地圖 | 冷 mean (μK) | 熱 mean (μK) | ΔT (μK) | Welch t | t-test p |
|:--|--:|--:|--:|--:|--:|
| SMICA | −12.41 | +9.91 | −22.31 | −1.9126 | 0.060742 |
| NILC | −12.51 | +9.62 | −22.13 | −1.9042 | 0.061843 |
| Commander | −12.58 | +9.42 | −22.00 | −1.8746 | 0.065891 |

**ΔT 範圍 = 0.31 μK**（相對值 1.4%）⟹ 冷熱偏移跨清理算法穩定。三者皆 p > 0.05。

### 步驟 6：跨圖溫度一致性與符號一致率

節點級 Pearson 相關：

| 配對 | r | 方法差異 |
|:--|--:|:--|
| SMICA × NILC | **0.999301** | needlet ILC vs needlet 獨立 |
| SMICA × Commander | **0.997497** | needlet ILC vs Bayesian Gibbs |
| NILC × Commander | **0.995081** | needlet 獨立 vs Bayesian Gibbs |

符號一致率：SMICA×NILC **98.3%**、SMICA×Commander **100.0%**、NILC×Commander **98.3%**。

三圖在 4.17° 平滑下近乎同一場（r > 0.995）⟹ 任何差異只能來自近零溫度節點嘅符號翻轉。

### 步驟 7：NILC 差異溯源（`98_verify_nilc_diff.py`）

NILC 38/60 vs SMICA 37/60，差異節點數 = **1**：

| 節點 | 色 | SMICA | NILC | Commander |
|:--:|:--:|--:|--:|--:|
| **48** | 冷 | **+1.306** μK（熱, ❌） | **−0.443** μK（冷, ✅） | +0.800 μK（熱） |

```
NILC 額外匹配 (SMICA miss, NILC hit) = [48]
SMICA 額外匹配 (NILC miss, SMICA hit) = []
```

**溯源結論**：NILC 較高之匹配率 100% 由 node 48 一個節點造成。該節點 |T| ≈ 1 μK
（三圖分別 +1.31 / −0.44 / +0.80），屬**近零溫度符號不穩定**區。
呢個係成分分離算法在信號近零處嘅正常分歧，**唔係新結構**。

推論：NILC 之 binom p = 0.0519（borderline）**不應引用為證據** ——
其「較高匹配率」係單一噪聲節點嘅貢獻，非系統性。

---

## 4. 數值（現行 canon）

| 量 | SMICA | NILC | Commander | 判 |
|:---|:--:|:--:|:--:|:--:|
| 整體匹配率 | 61.667% | 63.333% | 61.667% | 🟢 一致 |
| ΔE=0 匹配率 | 75.000% | 75.000% | 75.000% | 🟢 完全相同 |
| 非 ΔE=0 匹配率 | 58.333% | 60.417% | 58.333% | 🟢 |
| 冷組匹配率 | 60.000% | 63.333% | 60.000% | 🟢 |
| 熱組匹配率 | 63.333% | 63.333% | 63.333% | 🟢 |
| binom p（vs 50%） | 0.092495 | 0.051900 | 0.092495 | 🟡 全 > 0.05 |
| Spearman ρ | 0.240596 | 0.242521 | 0.240596 | 🟡 |
| Spearman p | 0.064062 | 0.061899 | 0.064062 | 🟡 |
| 冷 mean (μK) | −12.41 | −12.51 | −12.58 | 🟢 |
| 熱 mean (μK) | +9.91 | +9.62 | +9.42 | 🟢 |
| ΔT (μK) | −22.31 | −22.13 | −22.00 | 🟢 |
| t-test p | 0.060742 | 0.061843 | 0.065891 | 🟡 |
| 圖對相關 r | — | 0.999301 | 0.997497 | 🟢 |
| 提取 RMS ΔT | 0.075 μK | — | — | 🟢 |
| 提取 sign agreement | 100.0% | — | — | 🟢 |
| node 48 | +1.306 | −0.443 | +0.800 | 🟡 近零不穩 |

---

## 5. 驗證

| 檢查 | 結果 | 檔案 |
|:---|:--|:---|
| 提取 vs O3 原始溫度 | ✅ r=1.0000, RMS ΔT=0.075 μK, sign 100% | `logs/97_verify_extraction.txt` |
| NILC 差異溯源至單一節點 | ✅ node 48（\|T\|≈1 μK） | `logs/98_verify_nilc_diff.txt` |
| 三圖 ΔE=0 匹配率完全相同 | ✅ 75.0% × 3 | `logs/03_cross_map_push_all.txt` |
| ρ 跨圖範圍 < 0.002 | ✅ 0.00193 | 同上 |
| ΔT 跨圖範圍 < 0.5 μK | ✅ 0.31 μK | 同上 |
| 三跑決定性（無隨機成分） | ✅ byte-identical | `logs/03_cross_map_push_all.txt` |
| 數據↔stdout 一致 | ✅ `data/cross_map_sign_analysis.json` 逐值對齊 | `data/cross_map_sign_analysis.json` |

**重跑**：
```bash
cd open_problems_fresh/o23_zeroE_sign_match
/usr/bin/python3 scripts/03_cross_map_push_all.py
/usr/bin/python3 scripts/97_verify_extraction.py
/usr/bin/python3 scripts/98_verify_nilc_diff.py
```

---

## 6. 判詞與殘留

### 假說判定

| 假說 | 判定 | 依據 |
|:--|:--:|:--|
| **H4（弱信號係 SMICA artifact）** | 🔴 **排除** | 三圖 r > 0.995、ΔE=0 匹配率完全相同 75.0%、ρ 範圍 0.0019、ΔT 範圍 0.31 μK |
| H5（弱信號反映 CMB 大尺度結構） | 🟡 推測 | 三圖一致係必要條件，非充分；方向一致但皆 p > 0.05 |

### 結構判詞

**本 O 全部判詞對成分分離算法穩健。** 三種互不蘊含嘅清理方法（needlet ILC / needlet 獨立 /
Bayesian Gibbs）給出同一結論：ΔE=0 匹配率 75.0%、整體 ~62%、ρ ~0.24、ΔT ~−22 μK。

⚠️ **NILC binom p = 0.0519 不可引用為「接近顯著」之證據** —— 差異已溯源至單一近零節點。

### 殘留

| 碼 | 項 | 判 | 歸屬 |
|:-:|:--|:--|:--|
| XM1 | 三圖在 4.17° 平滑下 r>0.995 ⟹ 共同系統誤差無法用此法排除 | 🟡 方法邊界 | 任何 CMB 節點分析之共性限制（四圖以上獨立方法如 SEVEM/SMICA-only 亦同源 Planck） |
| XM2 | node 48（b=52.71°）近零溫度符號不穩 | 🟢 **已溯源，非結構** | 本文檔 §3 步驟 7 |
| XM3 | H5（CMB 大尺度結構）未獨立驗證 | 🟡 需外部（非 Planck）數據 | O19（低 ℓ A₅）、O21（node9）等上游／兄弟主題 |

---

## 7. 檔案索引（全路徑 `open_problems_fresh/o23_zeroE_sign_match/`）

**腳本（3 支）**：
- `scripts/03_cross_map_push_all.py` — 三圖提取＋匹配率＋ρ＋ΔT＋BFS 著色
- `scripts/97_verify_extraction.py` — 提取正確性核（vs O3 原始）
- `scripts/98_verify_nilc_diff.py` — NILC vs SMICA 單節點差異溯源

**數據**：`data/cross_map_sign_analysis.json`
**Log**：`logs/03_cross_map_push_all.txt`、`logs/97_verify_extraction.txt`、`logs/98_verify_nilc_diff.txt`
**上游數據（非本地）**：`cmb_cold_spot/data/a5_nodes.txt`；
`o5_catalog_compare/data/smooth_cache/{smica2,nilc2,commander}_smooth4.17.fits`
**相關文檔**：`03_derivation_statistical_significance.md`、`04_derivation_extended_questions.md`、
`06_derivation_coloring_structure.md`、`02_results.md`、`final_result.md`