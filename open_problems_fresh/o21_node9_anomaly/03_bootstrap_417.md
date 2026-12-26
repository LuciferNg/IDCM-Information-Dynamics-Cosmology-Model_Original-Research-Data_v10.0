# O21 推導一 — 4.17° GRF 極端值 bootstrap

> **推導次序**: 1／5 ｜ **腳本**: `scripts/01_bootstrap_node9.py` ｜ **數據**: `data/bootstrap_results.json`
> 本檔按七段格式：問題 → 前設 → 推導步驟 → 數值 → 驗證 → 判詞與殘留 → 檔案索引

---

## 一、問題

Node 9 喺 SMICA 4.17° 平滑下 T = −106.99 μK，係 60 節點中第 2 冷（rank 3/60 by strict less，第 2 冷 by order statistics）。此極端程度喺**純高斯隨機場**下係否異常？同時佢嘅拓撲身份（hop=1、color=0）有無額外貢獻？

**要答嘅定量問題**：
1. P(T₂ₙₐ ≤ −106.99 μK) = ?
2. P(T₂ₙₐ ≤ −106.99 μK **AND** 該節點 hop=1 **AND** color=0) = ?
3. 條件概率 P(hop=1 ∩ color=0 | T₂ₙₐ ≤ −106.99) 是否高於隨機期望 4/60 = 6.67%？

---

## 二、前設（附來源）

| # | 前設 | 來源 |
|:-:|:---|:---|
| P1 | 60 節點座標（ICRS RA/Dec） | `cmb_cold_spot/data/a5_nodes.txt` |
| P2 | 錨定著色（冷=1/熱=0，BFS parity from node 0） | `cmb_cold_spot/data/anchored_coloring.txt` |
| P3 | SMICA 4.17° 平滑地圖（RING, nside=2048） | `o5_catalog_compare/data/smooth_cache/smica2_smooth4.17.fits` |
| P4 | 觀測溫度 T = −106.99 μK | 由 P3 直接抽值（`hp.remove_dipole` 後） |
| P5 | 圖重建門檻 28°（120 邊） | O3 `scripts/01_node_temps.py` |
| P6 | BFS 由 node 0 起（hop 分佈 1+4+8+11+12+11+8+4+1） | O3 |

**關鍵前設選擇（此步之核心）**：Cℓ 功率譜**唔用** CAMB 理論譜，而係由 SMICA 4.17° 地圖本身 `hp.anafast` 現算。理由：CAMB 理論譜（`CMB_unit='muK'`）算出之期望 σ = 297.7 μK，而 SMICA 地圖實測 σ = 44.3 μK，兩者相差 6.7 倍（CAMB 給 Cℓ 為未平滑、含全 ℓ 範圍；本分析只需匹配已平滑地圖之統計）⟹ 必須用觀測地圖自身功率譜，否則 bootstrap null 分佈尺度錯 6.7 倍，任何 p-value 皆無意義。

---

## 三、推導步驟（逐式）

**步驟 1 — 由地圖現算 Cℓ**

```
m_smica = hp.read_map(smica2_smooth4.17.fits, field=0)  # nside=2048
m_smica = hp.remove_dipole(m_smica)
Cl = hp.anafast(m_smica × 1e6, lmax = 2 × 64 = 128)     # μK²
Cl[0] = Cl[1] = 0                                        # 去 monopole/dipole
```

驗算期望方差：`σ² = Σ_{ℓ≥2} (2ℓ+1)·Cℓ /(4π) = 44.3²` ⟹ 與地圖實測 std 44.3 μK 一致 ✅（若用 CAMB 譜則得 297.7 μK，此為前設 P 之選擇理由）。

**步驟 2 — GRF 生成**

```
∀ i ∈ {1..10000}:
   a_ℓm ~ N(0, Cℓ)                    # hp.synalm, lmax=128
   T_i(θ_j) = Σ_ℓm a_ℓm Y_ℓm(θ_j)     # hp.alm2map, nside=64, 抽 60 節點
```

nside=64（像素 ~0.92°）對 4.17° FWHM 平滑場充分（Nyquist ℓ=191 > lmax 128）。

**步驟 3 — 次序統計**

```
∀ i:  T⁽¹⁾_i ≤ T⁽²⁾_i ≤ ... ≤ T⁽⁶⁰⁾_i（sorted）
      node₂ₙₐ,i = argmin₂ T_i
      T₂ₙₐ,i    = T⁽²⁾_i
```

**步驟 4 — 三條判據**

```
① P(T₂ₙₐ ≤ −106.99) = #{i : T₂ₙₐ,i ≤ −106.99} / 10000
② P_joint = #{i : T₂ₙₐ,i ≤ −106.99 ∧ hop(node₂ₙₐ,i)=1 ∧ color(node₂ₙₐ,i)=0} / 10000
③ P(hop=1 | T₂ₙₐ ≤ −106.99) = #{i: T₂ₙₐ,i ≤ −106.99 ∧ hop=1} / #{i: T₂ₙₐ,i ≤ −106.99}
   對照隨機期望 = |{hop=1 ∩ color=0}| / 60 = 4/60 = 0.0667
④ z = (T₉ − ⟨T₂ₙₐ⟩) / σ(T₂ₙₐ)
```

---

## 四、數值（現行 canon）

| 量 | 值 |
|:---|:---|
| Cℓ 來源 | SMICA 4.17° 地圖 `hp.anafast`, lmax=128 |
| 期望 σ（Cℓ 反推） | **44.3 μK** ✅ 與地圖實測一致 |
| GRF 實況數 | 10,000（nside=64） |
| ⟨T₂ₙₐ⟩ ± σ(T₂ₙₐ) | **−86.088 ± 14.353 μK** |
| Node 9 觀測 | **−106.9923 μK** |
| **z-score** | **−1.456σ** |
| **P(T₂ₙₐ ≤ −106.99)** | **0.0818 = 818/10000（8.2%）** |
| P(hop=1 \| T₂ₙₐ ≤ −106.99) | 0.0770（63/818 之 45 為 hop=1） ｜ 隨機期望 0.0667 |
| **P_joint**（hop=1 ∩ color=0） | **0.0063 = 63/10000（0.63%）** |
| hop=1 節點集 | {9, 20, 41, 50}（4 個，全 color=0） |
| hop=1 各節點溫度 | 9: −106.99｜20: +35.41｜41: −6.28｜50: +36.19 μK |

**解讀**：P_joint = 0.63% 看似細，但**不可**直接與 6.67% 比較（P_joint 已含 P(T₂ₙₐ ≤ −107) 因子）。正確比較係**條件概率**：7.70% vs 隨機 6.67% ⟹ 拓撲身份對「成為極端第 2 冷」零增益（比值 1.15，噪音級）。

---

## 五、驗證

| 檢查 | 方法 | 結果 |
|:---|:---|:---|
| Cℓ 尺度自洽 | 期望 σ vs 地圖實測 std | 44.3 vs 44.3 ✅ |
| Node 9 溫度 | `06_doc_chain_verify.py` A1 從 RAW 重算 | −106.9923 vs −106.9923 ✅ |
| T₂ₙₐ 分佈 | A2/A3 對 JSON | −86.088/−14.353 ✅ |
| z-score | A4 對 JSON | −1.456 ✅ |
| p 值 | A5/A12 對 JSON（818/10000） | 0.0818 ✅ |
| 條件概率 | A7 對 JSON | 0.0770 ✅ |
| 計數一致性 | A10/A11/A13: count ↔ p 換算 | 818/63 ✅ |
| hop=1 集 | A9: {9,20,41,50} | ✅ |

**首輪踩過的坑（誠實記錄）**：
- 第一次用 CAMB 理論 Cℓ（`CMB_unit='muK'`）⟹ 2nd-coldest 分佈 mean = −211,117,275 μK（荒謬），z = 5.89σ。根因：CAMB 給未平滑譜，σ 比 SMICA 平滑地圖大 6.7 倍。改為「由地圖現算 Cℓ」後 σ = 44.3 μK 與地圖一致，分佈 mean = −86.09 μK 合理。
- 第二次 `hp.anafast(m_smica)` 忘記 ×1e6（地圖單位 K）⟹ Cℓ 為 K²，期望 σ = 0.0 μK，GRF 全零，z = −7.5e6σ。修正為 `anafast(m_smica × 1e6)` 後正常。

---

## 六、判詞與殘留

**判詞**: Node 9 之 −106.99 μK 作為「第 2 冷節點」僅 **−1.46σ（p=8.2%）**，**不顯著**。拓撲身份（hop=1, color=0）之條件概率 7.70% ≈ 隨機 6.67%，**無額外貢獻** ⟹ H2（拓撲結構）🔴 不支持；H1（隨機）🟢 一致。

**殘留**: 無（本步全部判據已閉）。σ 門檻解讀屬主觀，已寫明「1.46σ 非顯著」而唔寫「接近顯著」。

---

## 七、檔案索引

- 腳本：`scripts/01_bootstrap_node9.py`
- 數據：`data/bootstrap_results.json`
- 引用前設：`cmb_cold_spot/data/a5_nodes.txt`、`cmb_cold_spot/data/anchored_coloring.txt`、`o5_catalog_compare/data/smooth_cache/smica2_smooth4.17.fits`
- 核對：`scripts/06_doc_chain_verify.py`（A1–A13）
- 報告：`02_results.md` §1、`final_result.md`、`problem_start.md` §二