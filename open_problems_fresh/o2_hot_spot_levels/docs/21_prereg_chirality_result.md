# 21 — 預註冊結果：手性對照之跨宇宙 null ⟹ **p_chi = 0.255（手性線索死亡）**

## 狀態: 🔴 **`docs/16` 之手性線索不成立** —— 32.9 pp 之對照差，GRF 天空有 25.5% 機會達到或超過

日期 2026-11-06 · 預註冊 `docs/20`（`spec_sha256 = 2b6b3d0ed6a4bdfa…`，commit 先於執行）
執行 `scripts/29_chirality_null.py`（N = 200, seed = 20261110，兩跑 byte-identical）· 數據 `data/chirality_null.txt`

---

## 一、執行閘

```
G1 spec hash：now ≡ frozen ✅
G2 重現閘：pct_orig = 95.8%（docs/16 值 96.1）｜pct_mirror = 62.9%（63.2）
           ⟹ 兩格皆在 ±0.5 pp 內 ✅（微小差異來自本支用 nside 512 管線，docs/16 用 nside 2048）
T_chi^obs = +32.9 pp
```

## 二、結果

```
T_chi^GRF（200 個 GRF 天空）：mean +1.1 pp｜SD 41.1｜min −98.5｜max +89.7
                              分位 50/90/95/99% = +2.2 / +54.7 / +69.5 / +82.3
**p_chi = 51/200 = 0.255**
```

## 三、依凍結判決規則（`docs/20 §三`）

| 門檻 | 判詞 |
|:--|:--|
| `p_chi ≥ 0.05` | 🔴 **手性對照差可平凡由 GRF 產生 ⟹ 線索不得引用為機制證據** ← **本輪命中** |
| `0.01 ≤ p < 0.05` | 🟡 弱相容 |
| `p_chi < 0.01` | 🟢 異常，可作預註冊假設 |

**判：🔴。** 32.9 pp 看似大，但 GRF 天空之 `T_chi` SD 高達 41.1 pp（因 mirror 與 orig 兩個百分位各自都有 ±28 pp 之抖動），
四分一天空都能給出同等對照差 ⟹ `docs/16` 之「原手性 0.04 vs 鏡像 0.40」**係統計噪音**。

## 四、三族全部收束（O2 完整判定表）

| 族 | 主張 | 全域 null 後 | 出處 |
|:--|:--|:--|:--|
| 位置族 | F₅/F₆/F₇ 位置（GLS 6.25σ）| 🔴 歸零（譜預言旋轉不變 + 逐點掃描）| `docs/12`、§M/§N、O171 |
| 節點族 | `S_V` = +20.59 μK | 🔴 GRF × frame：p = 0.360 | `docs/17` |
| 手性對照（節點族之延伸線索）| 原手性 96.1% vs 鏡像 63.2% | 🔴 p_chi = 0.255 | 本檔 |
| 振幅族 | Fib ladder 配對 | ⏳ 進行中（`docs/18` 預註冊，`scripts/28`）| — |

## 五、明示限制（`docs/20 §五`）

1. FWHM 固定 5.0°；2. 錨點固定冷斑方向（不測錨點特殊性）；3. `C_ℓ` 為觀測譜；4. mirror 係對照組非競爭模型；5. p 解析度 0.005。

## 六、可重現

```bash
/usr/bin/python3 scripts/29_chirality_null.py    # → data/chirality_null.txt
# G1/G2 任一失敗 rc=1；seed 20261110 固定 ⟹ 兩跑 byte-identical
```