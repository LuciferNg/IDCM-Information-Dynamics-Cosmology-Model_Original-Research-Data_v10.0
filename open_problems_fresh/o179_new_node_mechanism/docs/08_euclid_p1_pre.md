# O179 — docs/08: P1 正式檢驗預註冊 (Euclid DR1, pre-registered)

> **預註冊時間**: 2026-11-16（喺 scripts/11 首次計算**之前**）
> **狀態**: 🔵 預註冊 — 候選/判準凍結
> **前置**: docs/07（覆蓋 2/60 節點, W 預言比 0.673）；探索階段 brightness scan
> (flux 0.1/0.2/0.5/1.0) **已見過結果 → 唔計分, 不作證據**

---

## 1. 檢驗對象

O179 P1 預言: **凝聚位置密度 ∝ W(i)**。DR1-Foundation 覆蓋 2 個 A₅ 節點:
- node 34 (RA 226.75, Dec +74.16): hop=6, frust=0, W=1.0000
- node 58 (RA 93.29, Dec −35.74): hop=3, frust=1, W=1.4857
- **預言密度比 W(34)/W(58) = 0.673**

## 2. 數據 + 樣本 (凍結)

| 項 | 定義 |
|:--|:--|
| 目錄 | Euclid DR1 S3 HATS: `mer_catalogue_wide_survey` (位置/flux/object_id) × `phz_classification_wide` (星系分類) |
| 分類 | `phz_classification == 2`（galaxy；cls 值分佈 2=97%/94%）|
| 幾何 | 0.5° cone around each node; 有效面積 = occupied nside=4096 pixels in cone |
| 光度 cut | **合併 galaxy 樣本 (兩節點合併) 嘅 median `flux_vis_1fwhm_aper`** — 中立、唔偏袒任何一節點 |
| 檢定量 | ρ = density(node34)/density(node58), density = N(galaxy ∧ flux>median) / occupied_area |

**唔用 z cut**（phz_photo_z_wide HATS 喺 released bucket 未見；TAP 太慢）。
**唔用 post-hoc brightness scan**（0.1/0.2/0.5/1.0 已污染，唔計分）。

## 3. 預先宣布決策規則

| 判定 | 條件 |
|:-----|:-----|
| 🟢 PASS（兼容） | \|ρ/0.673 − 1\| ≤ 0.15（15% 內）|
| 🟡 邊緣 | 0.15 < \|ρ/0.673 − 1\| ≤ 0.30 |
| 🔴 FAIL（結構受壓）| \|ρ/0.673 − 1\| > 0.30 |

**額外必要條件**（PASS 先要滿足）:
- (i) 兩節點 galaxy 樣本 N ≥ 100（否則樣本不足 → VOID）
- (ii) occupied area ≥ 0.03 deg²（node58 面積細, 需記錄）
- (iii) join rate（MER object_id 命中 classification）≥ 0.9

## 4. MC null / 系統誤差

- Poisson: σ_N = √N
- Cosmic variance: 0.06 deg² patch 估算 σ_cv ~20-30%（文獻標準）— 如果 |ρ/0.673−1| 喺 30% 內,
  結果同 cosmic variance 一致, **唔可以話結構證實**, 只可以話「冇張力」
- 兩個 area 差 12× — density 估計 variance 唔同; 報告兩者

## 5. 誠實聲明

- 預註冊時間 < scripts/11 首次輸出 (mtime + session 次序可證)
- 已知: node58 面積只 ~0.06 deg² (MER partition), cosmic variance 大
- 已知: 探索階段 brightness scan 已見 flux>0.2 → 0.68 ≈ 0.673; 呢個**唔計分**
- 若 PASS: 只係「2 點兼容」, 唔係 P1 閉合 (需要多節點/樣本外)
- 若 FAIL: P1 結構受壓, 需檢查係 catalog 問題定結構問題
- 唔准事後改 cut / 加 bin / 揀 z 範圍再判 PASS

---

## 6. 結果 (2026-11-16, script 11) — append-only

> §1-5 預註冊原文不變。以下為執行結果。

### 6.1 執行摘要

| 項 | node34 | node58 |
|:--|:--|:--|
| N_MER (cone) | 308,585 | 26,073 |
| N_galaxy (class=2) | 299,977 | 25,082 |
| join_rate | 1.000 | 1.000 |
| occupied area | 0.7307 deg² | 0.0598 deg² |

凍結光度 cut（合併 galaxy 樣本 median，NaN 剔除）= **flux_vis_1fwhm_aper = 0.0955**

### 6.2 結果

| | node34 | node58 |
|:--|:--|:--|
| N (galaxy ∧ flux>0.0955) | 146,713 | 15,698 |
| density | 200,786 deg⁻² | 262,366 deg⁻² |

```
rho = density(34)/density(58) = 0.765
預言 0.673   dev = |0.765/0.673 − 1| = 13.7%
判定: 🟢 PASS (兼容 — 預註冊 15% 容差內)
```

### 6.3 統計誠實解讀

- **Poisson**: σ(ρ) = 0.006 → ρ = 0.765 ± 0.006；vs 預言 0.673 偏差 **14.4σ (Poisson only)**
  — 樣本大所以 Poisson 極細，13.7% 偏差喺 Poisson 下係「顯著」。
- **Cosmic variance**: node58 面積只 **0.0598 deg²**；0.06 deg² patch 嘅大尺度結構 variance
  文獻估算 ~20–30%。13.7% 偏差完全喺 cosmic variance 範圍內 ⟹ **唔可以話結構證實**。
- **方向**: ρ < 1 = node58 密度高過 node34（高 31%）— 同預言方向一致 ✅
- **判定**: 🟢 PASS = 「冇張力 / 兼容」，**唔係 P1 閉合**。需多節點 + 樣本外。

### 6.4 限制 (誠實)

1. 只有 2 個節點 → 1 個數據點，唔可以做 regression / 相關性
2. node58 面積細 (0.06 deg²) → cosmic variance 主導
3. 所有星系（唔係 LRD）— P1 原意係凝聚/LRD；用全部 galaxy 信號 dilute
4. catalog depth 差異（node58 median flux 高 38%）— median cut 部分控制，但 completeness 未完全統一
5. 探索階段 brightness scan (0.1/0.2/0.5/1.0) 已污染；**呢次只計凍結 median cut，唔計 scan**

### 6.5 結論

**P1 (LRD 密度 ∝ W) 2 節點檢驗: 🟢 兼容（ρ=0.765, dev 13.7%, 預註冊內）**。
方向正確、幅度喺 cosmic variance 內。未達閉合 — 等 full DR1 (2027-06) 或多節點樣本外。

Script: `scripts/11_euclid_p1_test.py` · Data: `data/11_euclid_p1_test.json`