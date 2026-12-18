# O232 docs/02 — R1 裁決：τ 是否「可觀測星齡」硬天花板？

> 第二輪產物，2026-10-05。附 `scripts/02`（外部數據尾端）、`scripts/03`（天花板判據）。
> ⚠️ 本檔**撤銷** docs/01 之「1.6σ / 2.4% 缺口」框架（見 §0、§6）。

---

## 0. 結論先行（🟢 R1 已裁決）

**τ = 1/ω_ring = 13.4701 Gyr 唔係 IDCM 之年齡天花板。** IDCM 明文「**冇年齡上限**」。
docs/01 之「A_★ − τ = 1.6σ 缺口」係 **category error** —— 拿一個「環周長（光年）」同一個「年齡（Gyr）」相減。

---

## 1. 證據（IDCM 內部，只引用，不重推）

| 來源（v9） | 原文 | 含義 |
|:---|:---|:---|
| `kchain_cosmic_web/35_rendering_depth_structural_derivation.md` | 「τ_depth 係 K_Chain 環的 light-crossing time，即係因果視界。**唔係「宇宙年齡」— 而係「環有幾大」**」；「問『個環有幾老？』係 **category error** — 環係幾何結構，13.46 年係周長，唔係年齡」 | τ = 幾何長度 |
| `verify_young_galaxies.py` §「IDCM 嘅不同預測」 | 「高紅移星系 = **距離更遠, 唔係「更年輕」**」；「**冇年齡上限**」；「預測: 喺 z=8-15 會搵到 stellar age 幾 Gyr 嘅星系」 | 無天花板；可證僞方向 = 高 z |
| `sync_bump_analysis/04_rendering_boundary.md` | 「138 億年不是宇宙的年齡，而是**觀察者視口的渲染深度**」；「渲染深度係固定嘅」；z>17 = NaN **絕對資訊截斷**；z=17 對應宇宙齡 ≈ **211 Myr** | 天花板在**早端** |

---

## 2. ★ IDCM 自身兩條互斥讀法（真 finding）

```
(A) doc 35 + verify_young_galaxies:  τ = 環周長「有幾遠」⟹ 冇年齡天花板
(B) doc 04:  渲染深度固定 (13.8); z>17=NaN 絕對截斷 ⟹ 存在「最大可渲染 lookback」⟹ 實質天花板
```
兩者對「有無天花板」給出**唔同答案**。外部 A_★ = 13.73 近 13.47 亦近 13.8 ⇒ **唔能裁決**。
但 doc 04 明言截斷在**早端**（z=17 ↔ 216 Myr）⇒ 讀法 (B) 之下「最老可渲染」= **D − 0.216 Gyr**，唔係 D 本身。

| D 取值 | 最老可渲染 (D − 0.216) | vs A_★ = 13.73 | 判定 |
|:---|:---|:---|:---|
| D = 13.4701（IDCM 結構值） | 13.254 | +0.476 = 2.9σ | 🟡 張力 |
| D = 13.8（doc 04 之 ΛCDM 錨） | 13.584 | +0.146 = 0.9σ | ✅ 相容 |
⇒ **若採讀法 (B)，數據偏好 D = 13.8 而非 IDCM 結構值 13.47**（即 IDCM 需結構推導出 13.8，仍未解決）。

---

## 3. 論文測試對 IDCM **正交**

- 論文判據 = ΛCDM 之宇宙年齡天花板 A_U（+t_f）。IDCM **冇 A_★ 預言**（τ 係周長）⇒ 論文**既不確認也不否證 IDCM**。
- 論文之 13.73 ≈ A_U^CMB − 0.2 係**確認 ΛCDM 天花板**。
- 唯一可分辨 IDCM vs ΛCDM 之方向：**高 z（8–15）星系恆星齡 > t_age(z)**（`scripts/03`；判據表）。

---

## 4. 外部數據（`scripts/02`；Xiang+2024, 320,028 星；NADC DOI 10.12149/101467）

```
raw: N(> τ)     = 22,661 (7.08%)      N(> 13.8) = 19,108 (5.97%)
     N(> 14)    = 17,122 (5.35%)      N(> 15)   =  9,842 (3.08%)
     age max = 20.00（YY 網格硬邊；僅 3 星恰 20.0）⟹ 無硬截斷
尾端污染: σ_A 隨齡升 (13.47–14: 1.41; 14–15: 1.62; 15–16: 1.86)
穩健高齡: A − kσ_A > τ  →  k=1: 9,264 (2.89%)  k=2: 3,558 (1.11%)  k=3: 1,564 (0.49%)
類論文切割 (FEH<−0.6 ∧ α/Fe>0.15 ∧ d<5kpc): N = 44,222
    其中目錄齡 > τ 者 = 12,958 (29.3%)；A − 3σ > τ 者 = 745 (1.7%)
```
**判讀**：數據層面上 τ **亦非天花板**（切割樣本 29% 超 τ）；但尾端 σ_A ≥ 1.4 ⇒ **噪聲主導**，
不能作 IDCM「無天花板」之正面證據。論文之 13.73 係**清洗後（MCMC latent）**值，與目錄 raw 值不可直接比。

---

## 5. 附帶 finding（v9 內部數據不自洽 🔴）

- `scripts/03`：v9 `verify_young_galaxies.py` docstring 宣稱 `t_age(10) = 540 Myr`；
  以**佢自身**（H0=70, Ω_m=0.3）算得 **466 Myr**（Planck 67.4/0.315 得 472 Myr）
  ⇒ **v9 docstring 與其自身 code 不一致（~14%）**。
- 本 O **不修改 v9 檔**（只記錄）；交 v9 數據完整性附註 / register note。

---

## 6. 判決與後續

```
R1 🟢 裁決: τ ≠ 年齡天花板（IDCM 明文『冇年齡上限』）；docs/01 之 1.6σ 框架**撤銷**（附註更正）
R2 ⚫ 消失: 無 0.26 Gyr 缺口可填（因無缺口）
       條件性: 若採讀法 (B)，數據偏好 D=13.8（最老可渲染 13.58, 0.9σ）而非 13.47（13.25, 2.9σ）
R5 🆕 IDCM 渲染深度係「早端截斷 (216 Myr)」抑或「晚端 (D)」？→ 需 O51/O213 澄清語義（跨 O，只限 register）
R6 🆕 高 z (8–15) 恆星齡判據（scripts/03 t_age(z) 表）→ 交觀測攻堅（JWST NIRSpec + Prospector/Bagpipes）
```

## 7. 來源
- 外部：arXiv:2607.00764v1（Banik+2026）；Xiang, Rix & Liu 2024 星表（NADC DOI 10.12149/101467；`data/raw/`，.gitignore 覆蓋）。
- IDCM（只引用）：v9 `35_rendering_depth…`、`sync_bump_analysis/04_rendering_boundary.md`、`verify_young_galaxies.py`。
- 計算：`scripts/02`（3/3）、`scripts/03`（2/4；2 個誠實 FAIL 之一為約定誤、一為 v9 不一致之 finding）。
---

## 8. 附註更正（append-only；2026-12-05 audit-verify）

1. **scripts/03 水位更正**：§7 原文「`scripts/03`（2/4；2 個誠實 FAIL…）」係 **pre-patch 狀態**（原文保留）。現行 code 之 C2-c 已改為「v9 docstring 540 Myr vs 自身 code 466 Myr = 不一致 finding」斷言；重跑現行 code = **3/4 PASS**（1 個約定誤 FAIL 仍誠實保留）。正典 `logs/03_ceiling_criterion.out` 已於 2026-10-05 closeout 更新為 3/4；本節為 O232 全鏈 audit（2026-12-05）之直接核實（scripts 01–06 重跑 6/6 stdout byte-identical）。
2. **數據檔具名**：本 doc §4 之數據 = `data/02_stellar_age_tail.json`（Xiang+2024 N=320,028）；§5/§7 之判據表 = `data/03_ceiling_criterion.json`（t_age(z) 表）。原文只寫 `scripts/02`／`scripts/03`，補上 JSON 產物名以符 data↔doc 追溯。
3. **R5 狀態更新**：O213 已於 2026-10-05 20:56 裁定（`o213_world_dynamics/docs/13_handoff_adjudications.md` §4）：z=17 早端截斷唔成立為宇宙齡；216 Myr = ΛCDM t_age(17) 換算（非 IDCM 結構量）；τ+t_f 讀法無結構地位。原文「需 O51/O213 澄清語義」原樣保留；現狀見 `01_problem_record.md` §十五。
