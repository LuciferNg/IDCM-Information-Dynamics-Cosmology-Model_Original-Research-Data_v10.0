# 27 — A2-08 殘留：WMAP 9yr ILC v5（獨立儀器）重測 F₅ 單尺度巧合 ⟹ 🔴 不重現

## 狀態: ✅ 殘留閉合（負結果）· 日期 2026-12-25 · 非預註冊（A2-08 殘留之外部儀器重測）

執行 `scripts/35_wmap_independent.py`（×2 byte-identical、rc 0/0）· 數據 `data/wmap_independent.txt`

---

## 一、動機（docs/14 §G.1 殘留 1）

`docs/25`：`p₅^struct = 1/300 = 0.0033`（SMICA `d₅ = 0.1130%`），但三圖（SMICA / NILC / Commander）
同一天空 ⟹ 不獨立；Commander `d = 1.9518%` 普通 ⟹ 明示「須 SO DR1 / ACT DR6 獨立重測」。
本支加入 **第 4 幅圖：WMAP 9yr ILC v5**（全天空、nside 512、**非 Planck 資料** ⟹ 儀器／噪音獨立）。

## 二、資料身份（G2 閘）

```
來源  https://lambda.gsfc.nasa.gov/data/map/dr5/dfp/ilc/wmap_ilc_9yr_v5.fits
大小  25,174,080 B（存 data/maps/wmap_ilc_9yr_v5.fits；.fits 不上傳，留碟）
規格  npix = 3,145,728（= 12·512²）｜nside 512｜單位 mK（raw std 0.071059 → ×1000 = 71.06 μK）
```

## 三、觀測側（同 docs/22 §二 凍結管線：remove_dipole → smoothing → |b| ≥ 25° 最大像素）

```
尺度      SMICA(μK)   WMAP(μK)   WMAP/SMICA   WMAP 極大(l,b)      SMICA 極大(l,b)
 0.5°     350.15      279.71     0.7988       (158.02,−70.26)     (  0.18,−37.83)
 1.0°     276.47      243.18     0.8796       (157.92,−70.35)     (158.02,−70.26)
 3.0°     150.17      152.11     1.0130       (171.11,−45.88)     (171.10,−45.98)
 5.0°     119.89      122.34     1.0204       (171.90,−45.78)     (171.69,−45.88)
10.0°      83.38       85.86     1.0298       (177.22,−52.42)     (177.39,−53.09)

r(SMICA, WMAP) @3.0°（|b|≥25°）= 0.99256 ｜ 3.0° 極大點角距 = 0.099°
```

- ≤1° 之偏低（0.80–0.88）＝ WMAP 有效波束／ℓ 上限；
- ≥3° 之偏高（1.013–1.030）＝ 低 ℓ 功率差；
- **3.0° 之極大點兩圖同一位置（角距 0.099°）** ⟹ `M(3.0°)` 由真實 CMB 熱特徵主導，非 Planck 噪音峰。

## 四、判準量

```
d₅^min（SMICA，對照）      = 0.1130%（最佳尺度 3.0°）
d₅^min（WMAP，本支 PRIMARY）= 1.4105%（最佳尺度 3.0°）
⟹ WMAP / SMICA 之 d₅ 比 = 12.5×
```

## 五、Null（GRF，cl = SMICA anafast lmax 1023，nside 512，N = 300，seed 基底 20261225 + i）

```
d₅^GRF：mean 5.795%｜SD 4.069%｜min 0.023%｜分位 1/5/50% = 0.224 / 0.524 / 5.293%
**p₅^WMAP  = 47/300 = 0.1567**（d₅ = 1.4105%）
（交叉核）p₅^SMICA（同 ensemble）= 2/300 = 0.0067（docs/25 為 1/300 = 0.0033 ✅ 同量級）
```

★ 每個 realization 用自身種子（20261225 + i）⟹ 次序無關、可並行（6 worker），兩跑仍 byte-identical。

## 六、判定

```
🔴 p₅^WMAP = 0.1567 ≥ 0.05 ⟹ 單尺度巧合 **不重現於獨立儀器**
   ⟹ docs/25 之 🟢 只可視為 Planck（SMICA）儀器／樣本特定，不可作為候選訊號。
   ⟹ O2 **再無任何殘餘數值巧合**。
```

## 七、明示限制

1. WMAP 與 Planck **同一天空** ⟹ 對宇宙方差仍不獨立（r = 0.99256）；只對 Planck 之儀器噪音／波束獨立。
2. Null 之 C_ℓ 取 SMICA（Planck-like）；WMAP 有效波束令 ≤1° 被抑，但本支最佳尺度在 3.0° ⟹ 影響小。
3. `d₅^min` 已含 5 尺度 look-elsewhere；p 解析度 = 1/N = 0.0033。
4. 目標值 `F₅^struct = 5ε⁵/8·T_CMB = 149.9978 μK` 零 CMB 輸入（同 docs/22 §七）。
5. 本支非預註冊（屬殘留攻堅）；只報 p，**不合成 σ**。

## 八、可重現

```bash
/usr/bin/python3 scripts/35_wmap_independent.py     # → data/wmap_independent.txt（×2 ID）
```
