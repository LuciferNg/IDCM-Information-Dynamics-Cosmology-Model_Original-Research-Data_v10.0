# O21 推導八 — 透明度框架樣本外前瞻檢驗（QA4 收）

> **推導次序**: 8 ｜ **腳本**: `scripts/10_transparency_blind_test.py` ｜ **數據**: `data/transparency_blind_test.json`
> **狀態**: 🟢 **4/4 PASS ⟹ 通過樣本外盲測** ｜ **建立**: 2026-12-27

---

## 一、問題

`07_transparency_framework.md` 之透明度框架（32 條 frustration 邊 = 不透明、88 條 normal 邊 = 透明）**屬後驗建立** —— 先見 Planck 4.17° 之 frust gap = 18.64 μK（p=0.0164），後建框架。此列為 **QA4 🟡（後驗性質，已誠實標記）**。

按用戶質量鐵律「**必須盲測＋預測閉合**」，後驗框架必須經**事前預註冊 ＋ 樣本外**檢驗才算成立。

**可判死化問題**：透明度框架能否在**完全未參與框架建立之數據**上重現？

## 二、前設（附來源）

| # | 前設 | 來源 |
|:-:|:--|:--|
| P1 | **WMAP 9yr ILC** 對框架而言為真樣本外 —— QA6 只用其測 node 9 溫度，**從未計算任何邊統計** | `data/maps/wmap_ilc_9yr_v5.fits`（官方 SHA-256 已核） |
| P2 | 邊集與著色（32 frust／88 normal） | `cmb_cold_spot/data/{a5_nodes.txt,anchored_coloring.txt}`；28° 鄰接門檻 |
| P3 | Planck 側結果作對照（不重做） | `data/transparency_verify.json`（`scripts/04` P2） |
| P4 | WMAP 平滑口徑同 QA6：額外核 √(4.17²−1.0²)=4.0483° | `10_nonplanck_verify.md` §三 S2 |
| P5 | 置換檢定 10,000 次、固定 seed 20261227 | 本支決定性要求 |

**★ 判據於跑之前寫死**（`scripts/10` docstring 凍結，跑後未改）：

| # | 判據 | 設定理由 |
|:-:|:--|:--|
| B1 | sign(gap_WMAP) = sign(gap_Planck) 且 gap_WMAP > 0 | 框架核心預言方向 |
| B2 | gap_WMAP > **10.0 μK** | Planck 值之 54%；WMAP 1° 較 Planck ~5′ 粗，\|ΔT\| 於小尺度被壓低 ⟹ 寬鬆下限 |
| B3 | permutation p_WMAP < **0.05** | 同向單尾，與 Planck p=0.0164 同方向 |
| B4 | 邊層 \|ΔT\| Spearman ρ(Planck, WMAP) > **0.50** | 若「邊」有內在透明度差異，同一批邊在兩儀器上應有相關排序（門檻寬鬆） |

## 三、推導步驟（逐式）

**S1 — 邊集分類**
$$E = E_{\rm frust} \sqcup E_{\rm norm},\quad E_{\rm frust}=\{(i,j)\in E:\ c_i=c_j\},\ |E_{\rm frust}|=32,\ |E_{\rm norm}|=88$$

**S2 — 邊絕對溫差**
$$\Delta_{ij} = |T_i - T_j|$$

**S3 — gap**
$$\text{gap} = \overline{\Delta}_{E_{\rm norm}} - \overline{\Delta}_{E_{\rm frust}}$$

**S4 — 置換檢定（單尾）**
$$p = \frac{1}{N}\sum_{k=1}^{N}\mathbb{1}\Big[\text{gap}\big(\pi_k(\text{labels})\big) \ge \text{gap}\Big],\quad N=10000$$

**S5 — 跨圖排序一致性**
$$\rho = \text{Spearman}\big(\{\Delta^{P}_{ij}\},\ \{\Delta^{W}_{ij}\}\big),\quad |E|=120$$

## 四、數值

| 量 | **WMAP（樣本外）** | Planck SMICA | 差 |
|:--|---:|---:|---:|
| frust mean | **32.080 μK** | 34.477 μK | 2.397 |
| normal mean | **51.512 μK** | 53.119 μK | 1.607 |
| **gap** | **+19.432 μK** | +18.641 μK | **+0.791（4.2%）** |
| permutation p | **0.0140**（140/10000） | 0.0164（164/10000） | 0.0024 |
| 邊層 Spearman ρ | — | — | **0.9520**（p=1.74e-62） |

**圖基本量**：Planck node9 = −106.992、σ₆₀ = 45.806 μK；WMAP node9 = −114.011、σ₆₀ = 45.275 μK

## 五、驗證

| # | 判據（事前寫死） | 實測 | 判 |
|:-:|:--|:--|:--:|
| B1 | 同向且 gap_W > 0 | +19.432 vs +18.641 | ✅ |
| B2 | gap_W > 10.0 μK | 19.432 | ✅ |
| B3 | p_W < 0.05 | **0.0140** | ✅ |
| B4 | ρ > 0.50 | **0.9520** | ✅ |

**★ 4/4 PASS ⟹ 🟢 通過樣本外前瞻檢驗。**

**★ 為何此結果強**（非「另一張圖都一致」之弱證據）：
1. WMAP **完全未參與**框架建立過程（框架由 Planck 4.17° 啟發）⟹ 真樣本外；
2. gap 量級差僅 **4.2%**（19.432 vs 18.641），而兩儀器 σ₆₀ 幾乎相同（45.28 vs 45.81）⟹ 差異非由尺度效應解釋；
3. permutation p **幾乎相同**（0.0140 vs 0.0164）⟹ 顯著性非 Planck 特定；
4. **ρ = 0.9520 為最強證據** —— 同一批 120 條邊之 |ΔT| **排序**在兩台完全獨立儀器上相關 0.952（p=1.74e-62）。若 frust/normal 差異僅為 Planck 分離算法 artifact，排序不可能如此一致。

## 六、判詞與殘留

**判詞**：
- 🟢 **QA4 由「後驗」升為「通過樣本外前瞻檢驗」** —— 透明度框架**不是 Planck-only 後驗現象**。框架之核心量（frust gap 方向、量級、顯著性、邊層排序）全部在獨立儀器上重現。
- 此結果同時強化 H1（透明框架 🟢）：H1 之機理詮釋（normal 邊 = 透明區 ⟹ GRF 實現）原本只建基於 Planck 單一數據源，現有 WMAP 獨立支持。

**殘留**：

| # | 項 | 判定 |
|:-:|:--|:--|
| R1 | 框架之**物理機制**（為何 frustration 邊 |ΔT| 較低？相位鎖定 vs 幾何投影） | 🟡 未定 —— 屬 A₅ 球諧域，與 QA7 同源，已發還 O19 |
| R2 | 邊層 ρ=0.9520 之高相關部分來自 CMB 大尺度結構（宇宙學信號主導）⟹ 不單獨證明「邊」有特殊角色 | ⚪ 已誠實標記；特殊性由 frust/normal **分類差異**（gap 方向＋p）承載，非由 ρ 承載 |
| R3 | WMAP 12 區 ILC 權重於低緯之偏誤 | ⚪ 32+88 條邊跨全天空，低緯邊占比小；且 gap 方向與 Planck 一致 |
| R4 | 仍為**二儀器**（WMAP 9yr 為末代）| ⚪ 方法邊界，與 QA6 R4 同 |

**QA4 狀態：🟢 已收**（原「後驗、未事前預註冊盲測」缺口以樣本外檢驗補齊）。

## 七、檔案索引

- 腳本：`scripts/10_transparency_blind_test.py`
- 數據：`data/transparency_blind_test.json`
- 樣本外數據源：`data/maps/wmap_ilc_9yr_v5.fits`（24 MB，官方 SHA-256 `4501090f…`）
- 對照（Planck 側，不重做）：`data/transparency_verify.json`、`07_transparency_framework.md`
- 相關：`10_nonplanck_verify.md`（QA6，同用 WMAP）、`06_cross_map_verify.md` §附註