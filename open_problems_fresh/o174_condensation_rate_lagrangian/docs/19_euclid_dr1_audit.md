# O174 docs/19 — Euclid DR1-Foundation 對 O174 阻塞項判定 (實查 TAP)

> **日期**: 2026-11-14 · **數據**: Euclid DR1-Foundation (2026-11-12 發佈), ESA TAP 實查
> **狀態**: 🔴 **O174 阻塞項基本不變** — Euclid 冇 BH 質量/CMB/SHE; D17 僅完成代理測試
> **編號說明**: docs/18 已由 sibling 更正附錄 (docs/16 座標 bug) 佔用; 本檔順延 docs/19

## 1. DR1-Foundation 實查產品 (ESA TAP `eas.esac.esa.int`, schema `dr1`)

| 項 | 實查值 |
|:---|:---|
| Tables | 133 (schema `dr1`) |
| `phz_photo_z_wide` | **847,313,811 rows** (photo-z PDF z∈[0,6]) |
| `phz_physical_parameters_wide` | 847,313,811 rows; `phz_pp_median_stellarmass` max logM* = **12.59** |
| `phz_qso_physical_parameters_wide` | 63 cols — **只有 flux/SED/z, 冇 BH 質量** |
| `phz_qso_prob` (classification) | **全部 0.0** (847M) — wide photometric catalogue 未做 QSO 分類 |
| `phz_classification` | 0: 521K · 1: 24.6M · 2: 817.8M · 3: 3.87M · −1: 487K |
| SHE / LE3 (剪切/聚類/高級產品) | ❌ 唔喺 Foundation (完整 DR1 mid-2027) |

## 2. O174 阻塞項逐項判定

| 阻塞項 | 需要 | Euclid 有? | 判定 |
|:---|:---|:---|:---|
| **D6-F1** 種子 vs 增長判別 | z=5-6 BHMF 樣本 + 選擇函數 | ❌ 冇 BH 質量; wide 主要 z<2.5 | 🔴 仍阻塞 |
| **D6-F2** Eddington 增長核 | 完整 BHMF 高端 + 質量依賴增長 | ❌ 冇 BH 質量 | 🔴 仍阻塞 |
| **D6-F3** 11/45 轉正 | CMB 全 88 格 + Commander/SEVEM | ❌ CMB 唔關 Euclid | 🔴 已由 O182 判: 11/45 降巧合 (高斯空想 + 88 格唔命中), 非系統差問題 |
| **D7** 中心模觀測 | BHMF 斷裂 1e7-1e8 | ❌ 冇 BH 質量 | 🔴 仍阻塞 |
| **D17** P1 z<2 反彈 | 低 z mass-complete **LRD 後代 (BH 質量)** | ⚠️ 有 847M 星系 stellar mass, 冇 BH 質量 | 🟡 **代理測試完成, P1 判定仍阻塞** |
| **D5-bias** halo bias | 聚類/剪切 | ❌ SHE 唔喺 Foundation | 🔴 仍阻塞 |

**硬約束實證**: `phz_qso_physical_parameters_wide` 63 欄全為 flux/SED/z; `phz_qso_prob` 全 0 —
Euclid DR1-Foundation **冇任何 BH 質量目錄**。O174 嘅 D6/D7 全部依賴 BH 質量 → 唔解得。

## 3. D17 代理測試 (scripts/23, 200k 真實樣本)

**數據**: TAP 下載 200,000 星系 (z<2.5, 9.5<logM*<12) → `data/euclid_dr1_sample.json`

**結果** (comoving volume 修正: 1900 deg², H₀=67.4, Ω_m=0.315):

| logM* 閾值 | 斜率 b (ln Ψ vs ln(1+z)) |
|:---|:---|
| >9.5 | −1.807 |
| >10.0 | −2.106 |
| >10.5 | **−2.333** (R² 0.947, 9 bins) |
| >11.0 | −3.065 |

- **E1 FAIL** (有意義): b = −2.333 唔命中 P1 預言 −1.00 ± 0.2 (6.67σ 偏差)
- **E2 PASS**: 冇反彈 (斜率全負) — P1 嘅「z<2 冇反彈」定性預言相容
- **E3 PASS**: 質量依賴演化 = downsizing 方向 (高質量端演化更快), 標準 ΛCDM 特徵

**誠實限制** (唔可以宣布 D17 閉合):
1. 星系 **stellar mass ≠ BH 質量** — 代理, 唔係 P1 判定
2. Euclid wide 係**光度限制** (非 O173 P1′ mass-complete)
3. TOP 200k 非嚴格隨機 (patch 順序 bias 可能)
4. Photo-z 誤差 ~0.05(1+z) 污染 z bin

## 4. 裁決

```
O174 阻塞: 5/6 仍 🔴 (數據級硬約束已用 TAP 實證)
D17: 代理測試完成 (冇反彈 ✓, 斜率 −2.33 非 P1) — P1 判定仍等 BH 質量樣本
→ Euclid DR1-Foundation 對 O174 嘅釋放度 = 0% (D6/D7/D5 全依賴 BH 質量或 CMB/SHE)
```

**真正需要** (O174 剩餘):
- z=5-6 BHMF: JWST (Kocevski+25 後續 / UNCOVER / RUBIES / CEERS) — 唔係 Euclid
- 11/45: CMB 全 88 格 (O182) — 唔係 Euclid
- 低 z P1: mass-complete 後代 + BH 質量 (IFU/動力學) — 唔係 Euclid
- 完整 DR1 (mid-2027) 加 SHE/LE3 → 屆時再評 (聚類/bias 先可能解)

## 5. 剩餘

- 🔴 D6-F1/F2 (JWST 高 z BHMF)
- 🔴 D6-F3 (O182 CMB 88 格)
- 🔴 D7 (BHMF 斷裂)
- 🟡 D17 (P1 判定: mass-complete + BH 質量)
- 🔴 D5-bias (完整 DR1 mid-2027 SHE)
