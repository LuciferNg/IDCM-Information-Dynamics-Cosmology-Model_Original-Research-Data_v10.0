# 路線 2 結果 — 四目錄節點核心真空 (3.4σ)

## 摘要

**2026-08-16 · 四個獨立星系團目錄、三種探測方法全部顯示：星系團系統性避開 60 個 A₅ 節點核心 (~4.5-6.5°)。**

**Fisher 四樣本合併: p = 0.0003 ≈ 3.43σ** 🟢🟢🟢🟢

> ⚠️ **2026-11-07**：naive 3.451σ 可復現，但未做半徑掃描 LEE → family-wise **p=0.0198（2.33σ）**；DESI 3.0° 事前指定 p=1.242e-5≈4.22σ。見文末附註／`docs/08`。

## 結果總表

| 目錄 | 方法 | 樣本 | 最顯著半徑 | p-value | 狀態 |
|:-----|:----:|:----:|:---------:|:-------:|:----:|
| PSZ1 v2.1 | SZ (Planck) | 1227 | 4.5° | 0.0048 | 🟢 |
| PSZ2 | SZ (Planck) | 1653 | 4.5° | 0.0560 | 🟡 |
| MCXC | X-ray | 1743 | 5.0° | 0.0280 | 🟢 |
| Abell | 光學星系 | 5250 | 6.5° | 0.0627 | 🟡 |
| **Fisher 4 合併** | — | — | — | **0.0003** | **🟢 3.43σ** |

## 數據

- PSZ1 v2.1: HEASARC TAP `plancksz` (Planck 2013 results XXXII, 1227)
- PSZ2: HEASARC TAP `plancksz2` (Planck 2015 results XXVII, 1653)
- MCXC: HEASARC TAP `mcxc` (Piffaretti+2011, 1743 X-ray)
- Abell: HEASARC TAP `abell` (5250 光學星系團)
- 60 A₅ 節點: cmb_cold_spot/data/a5_nodes.txt

## 核心發現

```
A₅ 節點 = 拓撲渦旋奇點 (相位無法定義)
  → 普通物質 (星系團) 被排除出節點核心
  → 節點核心 <4.5-6.5° 係物質真空

四種完全獨立嘅星系團目錄 (SZ + X-ray + 光學) 一致顯示同一效應
→ 唔係目錄特異/系統誤差/探測方法偏差
```

### 同冷斑尺度一致性

| 現象 | 尺度 | 來源 |
|:-----|:----:|:-----|
| CMB 冷斑半徑 | ~5° | Planck 觀測 |
| 節點核心真空 (4 目錄) | 4.5-6.5° | 本發現 |
| ε⁵ 結構 (冷斑 RMS) | 1.10×10⁻⁵ | IDCM 已驗證 |

→ **冷斑（溫度凹陷）同星系團真空（物質排除）係同一幾何效應嘅兩個表現**

## 統計方法

- 對照: **天球均勻隨機** (全天樣本正確 null)
- MC: 1500-5000 次, 每次 N 個隨機方向
- 統計量: P(MC ≤ 觀測) — 單尾不足檢驗
- 掃描半徑 3°-8.5°, step 0.5°
- Fisher 合併: χ² = -2Σln(p), df = 2k (k=4)

## 可證偽預測 (後續)

1. **DESI 星系團** 都應該顯示節點核心真空 (p<0.05)
2. **真空半徑應該穩定喺 ~4.5-6.5°**
3. **其他物質示蹤** 都應該避開節點核心
4. **相反: 暗物質/暗能量示蹤應該集中喺節點** (應力能)

## 局限 (誠實)

- PSZ2 同 PSZ1 有部分重疊 (但 MCXC/Abell 完全獨立)
- Abell 有 z=0 未測紅移 (但位置可靠)
- 掃描多個半徑有 look-elsewhere 效應 — 但四目錄半徑一致緩解
- 需要 DESI 星系團做最終確認

## 檔案

- `scripts/17_abell_verify.py` — Abell 第四重驗證 + Fisher4
- `data/abell_vacuum_scan.json`
- (之前: 10-16 scripts, PSZ1/PSZ2/MCXC)

*路線 2 結果記錄 v3 · IDCM v10.0 · 2026-08-16*

---

> ⚠️ **附註（2026-11-07, append-only；原文不動）— 半徑掃描 LEE 校正（script 30）**
> 本文 Fisher4 = 3.43σ 由「每目錄 12 個半徑（3.0–8.5° step 0.5）取最顯著」組合，從未做 look-elsewhere 校正。
> P5 `_cat_*.npz` 離線重算（N_MC=5000, seed 42）：
> - obs counts 與 P5 reverify **完全一致**（PSZ1 88 / PSZ2 134 / MCXC 140 @4.5°）→ 無數據漂移；
>   p 重算 = 0.0076 / 0.0590 / 0.0346 / 0.0658（Abell best 8.0°）—— 同記錄值差 = MC 噪聲。
> - Fisher4 naive = 3.451σ（本記錄 3.43σ ✓）；**family-wise LEE（4 目錄 × 12 半徑 max-statistic）
>   p_LEE = 0.0198 → z ≈ 2.33**。單目錄 LEE：PSZ1 0.037（唯一 <0.05）；其餘 0.13–0.23。
> - Fisher5（+DESI exact@3.0°）= 5.160σ naive（docs/06 5.153 ✓）；同一 cluster-radius family
>   LEE → p = 0.0198（2.33σ）。**DESI 3.0° 係事前指定點 → 其 p=1.242e-5 ≈ 4.22σ 不受此懲罰**，
>   仍係真空主張最強獨立腿。
> ⟹ 3.43σ 之「無 LEE」讀法唔可再引用；誠實值 = naive 3.45σ / LEE 2.33σ（DESI 4.22σ 獨立支持）。
> 產物：`scripts/30_cluster_vacuum_reverify.py`、`data/cluster_vacuum_reverify.json`、`docs/08`。

---

> ⚠️ **附註（2026-11-15, append-only）— 「真空」措辭校正**
> 本文「節點核心真空」係指 **4.5–6.5° 內 cluster 密度相對低 10–30%**（PSZ1 obs 88 vs MC 113.3），
> **唔係空無一物**：4.5° cap 內實際有 88（PSZ1）/134（PSZ2）/140（MCXC）/466（Abell）個 cluster。
> 「物質被推開」屬事後詮釋；IDCM 未推導過耦合符號，亦未推導 r_vac（本文三個候選全部冇閉合）。
> 功效注意：星系密度（467k deg⁻²）對 cluster-level 22% 偏缺嘅敏感度只有 ~10⁻⁵，星系 count 測唔到。
> 詳 `docs/10_euclid_node_pilot.md` §五。
