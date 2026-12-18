# O232 docs/03 — R6 裁決：高 z 星系恆星齡 vs ΛCDM 天花板（實測）

> 第三輪產物 2026-10-05。附 `scripts/04`（JADES 真數據）、`data/04_jades_age_ceiling.json`。
> 方法 = scripts/03 之判據：ΛCDM 硬天花板 t_age(z) = A_U − lookback(z)，age > t_age(z) ⟹ ΛCDM 違反。

---

## 0. 結論先行（🟡 R6 數據側，偏 ΛCDM）

**高 z 恆星齡未違反 ΛCDM 天花板；而且上包絡隨 z 單調下降 ⟹ 「與 z 無關嘅年齡包絡」（IDCM『無天花板』之可測形式）被數據拒絕。**

1. `de la Vega+2025`（JADES 2,282 星系，Bagpipes 質量加權齡）：**0/2,282** 中位值超過 t_age(z)；z 分箱上包絡 4.55 → 0.52 Gyr 單調下降，形狀**跟住** t_age(z)。
2. 極端案例 JADES-GS-z14-0（z=14.32，v9 自己嘅例子）：文獻質量加權齡 = **15 Myr（Helton+2024）/ 36 Myr（Carniani+2024）**，只有天花板 287 Myr 嘅 5–12%——**遠低於天花板**。

⚠️ 限制：SED 擬合多數有「星形成須喺 Big Bang 之後」prior（違反會被 prior 壓制）；樣本 z<6（+1 個 z=14），選樣效應（亮選星）影響包絡。⇒ R6 不能定案為 🟢「證實 ΛCDM」，但**否定 IDCM 之 z-無關包絡形式**。

---

## 1. 數據（scripts/04；真數據）

**來源**：`bagpipes_umap_jades_2025.txt`（github alex-delavega/umap_jades_2025；de la Vega et al. 2025，JADES 3<z<6 quiescent 搜尋之母樣本）；N = 2,282，z ∈ [0, 11.31]，無 NaN。質量加權齡 mwa_50/16/84。檢驗用 Planck H0=67.4, Ω_m=0.315（mpmath 積分）。

```
違反: mwa_50 > t_age:   0/2,282 (0%)
      mwa_16 > t_age:   0
      mwa_84 > t_age:   5  (84% 上限越線; prior 壓制區)
z-分箱上包絡 (max mwa_50 / t_age(mid)):
  z∈[0,1):  max 4.55 Gyr   (t=8.59)   z∈[1,2): max 4.15 (t=4.26)
  z∈[2,3):  max 1.86       (t=2.61)   z∈[3,4): max 1.50 (t=1.80)
  z∈[4,5):  max 0.78       (t=1.33)   z∈[5,6): max 0.52 (t=1.04)
  ⟹ 單調下降 = True  (4.55→0.52, 跨 5 箱)
最迫近天花板: z=3.45 星系 mwa_50/t = 0.818;  整體 A50/t: 中位 0.091, p95 0.434, max 0.818
```

**判讀**：ΛCDM 形式（包絡隨 z 下降）與數據一致；「IDCM 無天花板 → 包絡與 z 無關（~常數 ≈ 4.5 Gyr at all z）」形式被拒（高 z 箱最大齡 0.52–1.50 ≪ 4.5）。

## 2. 極端案例 GS-z14-0（文獻，只引用）

| 量 | 值 | 出處 |
|:---|:---|:-----|
| z | 14.32 (+0.08/−0.20) | Carniani+2024 (Nature, arXiv 2405.18485) |
| ΛCDM 天花板 t_age(14.32) | **287 Myr** | scripts/04 積分 |
| mass-weighted age | **~15 Myr** (3–43; BAGPIPES) | Helton+2024 (arXiv 2405.18462) |
| mass-weighted age | ~36 Myr (模型) | Carniani+2024 (A&A 2024, aa50944) |
| ⟹ 年齡 = 天花板 5–12%，餘量 88–95% | — | — |

**判讀**：GS-z14-0 證明「300 Myr 後已有亮星系」，但佢嘅**星齡極年輕**，離天花板一大截——**唔構成 ΛCDM 違反**。

## 3. ⚠️ v9 數據完整性 finding #2 🔴

v9 `verify_young_galaxies.py`（line 103）用 `("JADES-GS-z14-0", 14.32, 0.30, …)`：星齡 0.30 Gyr。
文獻質量加權齡 = 0.015–0.036 Gyr ⇒ **v9 個 0.30 高咗 ~10–20 倍**。
v9 據此示範「0.30 vs t_age=0.287 微超天花板」——該示範**基於錯誤數值**，實質上 GS-z14-0 遠低於天花板。
（本 O 只記錄，不修 v9。連同 scripts/03 之 540 vs 466 Myr，共 2 個 v9 數據完整性 finding。）

## 4. 判決

```
R6 🟡 數據側(偏 ΛCDM):
   ① 0/2,282 中位違反 + GS-z14-0 遠低天花板 ⟹ ΛCDM 天花板在高 z 未被違反
   ② 包絡單調下降 ⟹ IDCM『z-無關包絡/無年齡上限』之可測形式被拒
   ③ 限制: SED prior 壓制違反; z<6 選樣; 數量密度 (number density) 張力另案
```

**對 IDCM 嘅實質意義**：IDCM 並無「星齡」預言（τ 係周長，見 docs/02）——故 ① 唔係 IDCM 之敗績；
但 ② 令 IDCM 若想靠「無天花板」解釋 JWST 高 z 觀測（Labbé 等）失去一個簡單形式——高 z 星系嘅星齡**確實**比低 z 年輕，呢個係 ΛCDM 天花板嘅指紋。
IDCM 若要存活，須以**渲染深度早端截斷（216 Myr, z=17）**自洽解釋「高 z 星系存在但星齡年輕且隨 z 下降」——即 R5 語義問題變成**必須**解決，唔係可選。

## 5. 來源
- 外部：de la Vega+2025（github 目錄）；Helton+2024 (arXiv 2405.18462)；Carniani+2024 (arXiv 2405.18485; A&A 2024 aa50944)。
- IDCM（只引用）：v9 `verify_young_galaxies.py`（GS-z14-0 0.30 Gyr 之錯誤示範）。
- 計算：`scripts/04`（exit 0；全部檢查 PASS 見 logs/04）。
---

## 7. R6 殘留攻堅（append-only；2026-12-05）— age–z 相關與置換檢定

新增三項獨立檢定（`scripts/08_r6_age_z_null.py`；`data/08_r6_age_z_null.json`；**7/7 PASS**）：

- **T1 age–z Spearman**：ρ = **−0.8013**（10^5 置換 p < 1e-5）；控質量 partial ρ = **−0.6992**。IDCM「z-無關年齡」直接檢定：強烈拒絕。
- **T2 上包絡置換**：7 箱最大值 [4.555, 4.152, 1.861, 1.495, 0.783, 0.518, 0.230] 單調下降；z-無關 null 下 p = **8.20e-04**（≈3.3σ）。
- **T3 mwa84 違反者審計**：mwa84 > t_age 只有 **5/2,282（0.22%）**；5 個全部 **mwa50 < t_age**（0.42–0.86 vs 2.86–5.07 Gyr）⟹ 係 prior 壓制下嘅**上誤差尾**，非真超齡；0.22% vs 無截斷預期 16% ⟹ 壓制因子約 73×。

**判詞**：R6 維持 **🟡（數據側偏 ΛCDM，非決定性）**；證據由「單調下降」量化升級為「ρ = −0.80、p < 1e-5、控質量 −0.70、單調 p = 8e-4」。剩餘系統 = z<6 選樣＋SED prior，未達否證級；R1 之「IDCM 無年齡天花板」裁決不變（本檢定係 ΛCDM 側年齡–z 結構，不是 IDCM 預言）。

---

## 8. 索引更正（append-only；2026-12-05）— mwa50 與 mwa16 曾對調

**發現**：`data/raw/dlv.txt` header 為 `... mwa_50(第14欄) mwa_16(第15欄) mwa_84(第16欄) ...`；`scripts/04` 及 `08` 原以 `p[15]` 當 mwa50、`p[14]` 當 mwa16——**50 與 16 對調**。已修 scripts/04、08、`scripts/07` audit C7，並重跑。

**正確 mwa50 值**：7 箱上包絡 = **5.912 / 4.828 / 2.367 / 1.652 / 0.890 / 0.710 / 0.396 Gyr**；0–6 六箱 = **5.91→0.71**。單調下降仍成立；mwa50 > t_age = **0/2,282** 不變；mwa84 違反 5 個全部 mwa50 < t_age 不變；Spearman ρ = **−0.8045**（p<1e-5；控質量 **−0.7053**）；置換 p(monotone) = **7.60e-04**。

**原文 §1、§7 之「4.55→0.52」及「[4.555,...]」係 mwa16 值**——原文保留，本節為更正；結論（R6 🟡、IDCM z-無關被拒）**不變**。

---

## 9. 質量分箱 age–z（append-only；2026-12-05）— 排除 mass downsizing

`scripts/09_r6_mass_binned.py`（`data/09_r6_mass_binned.json`；**6/6 PASS**）：

| log M* 箱 | N | z 跨度 | Spearman ρ | 置換 p |
|:--|--:|--:|--:|--:|
| [7.5, 8.5) | 704 | 6.38 | **−0.5681** | < 1e-4 |
| [8.5, 9.5) | 510 | 9.26 | **−0.5478** | < 1e-4 |
| [9.5, 10.5) | 602 | 11.31 | **−0.6855** | < 1e-4 |
| [10.5, 12.0) | 350 | 9.84 | **−0.7586** | < 1e-4 |

**判詞**：四個固定質量箱內 age–z 反相關全部保留（ρ = −0.55 至 −0.76，p < 1e-4）⟹ **唔係 mass downsizing 造成**。R6 仍維持 🟡（z<6 選樣未完全去除），但「mass 解釋」已排除；IDCM z-無關形式進一步受壓。

---

## 10. Selection proxies（append-only；2026-12-05）

`dlv.txt` 冇 survey selection function（M_lim(z)／完備度），故用四個可重現 proxy（`scripts/10_r6_selection_proxies.py`；`data/10_r6_selection_proxies.json`；**6/6 PASS**）：

| Proxy | 結果 |
|:--|:--|
| P1 z-flat 加權 | ρ = **−0.8047** |
| P2 高質量（logM ≥ 10.5，z<6） | N=347，ρ = **−0.7535** |
| P3 逐 z 箱低質量 20% 切 | N=1,822，ρ = **−0.8005** |
| P4 z<6 每箱等 N 重抽樣（122/bin，500 draws） | ρ = **−0.8107 ± 0.0068** |

**判詞**：四個 proxy 全部保留強負相關（與 baseline −0.8045 最大差 0.051）⟹ **選樣 proxy 解釋唔到** age–z 反相關。R6 仍 **🟡**：完整 selection function（M_lim(z)）未在 `dlv.txt` 內，未達決定性；但 mass、z-bin 權重、低質量完備度三個方向都已排除。

---

## 11. 獨立選樣切分（append-only；2026-12-05）

`scripts/11_r6_sample_splits.py`（`data/11_r6_sample_splits.json`；**6/6 PASS**）：

| 切分 | N | z 範圍 | ρ | p |
|:--|--:|:--|--:|--:|
| phot-z | 1,895 | 0.18–11.31 | **−0.7820** | <1e-4 |
| spec-z | 368 | 0.00–6.40 | **−0.8078** | <1e-4 |
| GOODS-S | 1,142 | 0.18–11.31 | **−0.8118** | <1e-4 |
| GOODS-N | 1,140 | 0.00–7.15 | **−0.7958** | <1e-4 |

**判詞**：四個獨立切分全部強負（與 baseline −0.8045 最大差 0.0225）⟹ 唔係單一 z_type 或 field 選樣通道造成。R6 仍 **🟡**；剩餘 = 完整 survey selection function 或第二個獨立高 z 樣本。

---

## 12. UNCOVER DR4 獨立 cross-sample（append-only；2026-12-05）

`scripts/12_r6_uncover_crosssample.py`（`data/12_r6_uncover_crosssample.json`；**6/6 PASS**）
樣本：UNCOVER DR4 SPS catalog（Prospector，74,020 sources，Abell 2744）；選樣 `log10(ssfr100_50)<−10.5`、`mstar_50>8`、`0.5<z_50<8`（排除 cluster core z≈0.308）。

| 量 | 值 |
|:--|--:|
| 選樣 N | **115** |
| Spearman ρ(mwa,z) | **−0.8569** |
| 置換 p | <1e-4 |
| 質量箱 ρ | [8,9) 25, **−0.6346**；[9,10) 10, **−0.7333**；[10,11.5) 80, **−0.9767** |
| 與 JADES −0.8045 差 | **0.0524** |

**判詞**：獨立 survey／獨立 SED fitting 同向（ρ=−0.86），排除「JADES 單一樣本系統」。但 N=115、高質量箱主導（80/115）、UNCOVER 係 lensing cluster field，仍未達決定性；R6 維持 **🟡**。

---

## 13. 樣本重定義更正（append-only；2026-12-05）— R6 舊結論撤回

**發現**：de la Vega+2025 嘅 **2,282 係 UMAP candidate pool**（2,282 個 Bagpipes fits），唔係最終 quiescent 樣本；最終樣本係論文 Table 1 嘅 **44 粒**（3<z<6，sSFR₁₀₀ ≤ 0.2/t_U）。scripts 04/06/08–11 將 2,282 當 quiescent，ρ=−0.80 係 **pool 選樣效應**。

`scripts/13_quiescent_redefinition.py`（`data/13_quiescent_redefinition.json`；**7/7 PASS**）：

| 樣本 | N | ρ(mwa,z) | 置換 p |
|:--|--:|--:|--:|
| **Table 1 quiescent** | **44** | **−0.3363** | **0.0238** |
| Parent pool（舊用） | 2,282 | −0.8045 | <1e-5 |

- Quiescent 上包絡（Δz=0.5）= [1.652, 1.171, 0.794, **0.831**, **0.173**, **0.710**] Gyr ⟹ **非單調**。
- 質量箱：logM [8,9.5) 13 粒 **ρ=+0.137**；[9.5,10.5) 15 粒 −0.350；[10.5,12) 16 粒 −0.444。
- **mwa50 > t_age = 0/44**；max age/t_age = 0.878。

**判詞（撤回）**：舊 R6 嘅「數據側偏 ΛCDM、IDCM z-無關被拒」**撤回**。正確係：quiescent 44 只顯示**弱負相關（p=0.024，非決定性）**、包絡非單調、零超齡；冇決定性數據側訊號。R6 維持 🟡，但理由改為「**無決定性**」而唔係「偏 ΛCDM」。scripts 04/06/08–11 之 2,282 數字只描述 pool，不是 quiescent 結論；原文保留，本節為更正。

---

## 14. 三項後續（append-only；2026-12-05）— magnification／M_lim／CEERS

### ① UNCOVER lensing magnification
UNCOVER SPS README 明言 lensing demagnification 係 **on-the-fly**（基於 v2.0 lens maps），catalog 內有 `mu_num_50`。驗證：有效率 **100%**、中位 **1.300**。因此質量已係 intrinsic；再除獨立 magnification catalog 會**雙重修正**，故唔做。JADES 唔在 lensing cluster，無需修正。

### ② M_lim(z)／完備度
JADES 選樣係六個 NIRCam 波段 **29 AB mag** cut（paper §II.3），catalog 冇獨立 M_lim(z) 表；最終 quiescent 44 已係該 selection 下嘅樣本。完整 Pozzetti 式 M_lim(z) 需要 43,926 個 parent photometric sources（唔在 `dlv.txt`），本 O 唔虛構。

### ③ CEERS 第三個獨立 field
`scripts/14_ceers_crosssample.py`（`data/14_ceers_crosssample.json`；**7/7 PASS**）
CEERS W24 Bagpipes catalog（Zenodo 13166668；10,323 rows；z>3）：quiescent（0.2/t_U、3<z<6、m>8）**N=22**，ρ=**−0.3461**（p=**0.1186**）；質量箱 −0.440（13）／−0.095（8）。

| Field（3<z<6 quiescent） | N | ρ | p |
|:--|--:|--:|--:|
| JADES Table 1 | 44 | −0.3363 | 0.0238 |
| CEERS | 22 | −0.3461 | 0.1186 |
| **差** | | **0.0098** | |

### ④ UNCOVER 正確判據（更正 §12）
同一 0.2/t_U 判據、0.5<z<8：**N=136，ρ=−0.8961**（§12 嘅 N=115 係固定 −10.5 近似）。UNCOVER 強負主要來自 z 0.5–8 嘅低 z 老星系；**3<z<6 嘅 JADES／CEERS 都只係弱負（−0.34）**。

**判詞**：三個 field 在 3<z<6 quiescent 一致地**弱負、非決定性**；magnification 已內建、M_lim 無官方表。R6 維持 🟡（無決定性）；舊「偏 ΛCDM」已撤回（§13）。

---

## 15. 高 z 收口（append-only；2026-12-05）— UNCOVER 分層＋Fisher meta

`scripts/15_r6_highz_meta.py`（`data/15_r6_highz_meta.json`；**7/7 PASS**）

### UNCOVER 分層（同一 0.2/t_U、m>8）
| z 範圍 | N | ρ |
|:--|--:|--:|
| 0.5–3 | **130** | **−0.8837** |
| 3–6 | **6** | **+0.0857** |
| 0.5–8 | 136 | −0.8961 |

⟹ UNCOVER 的強負**完全來自 0.5<z<3**；3<z<6 只有 6 粒，無統計力。

### 高 z（3<z<6）Fisher meta
| Field | N | ρ |
|:--|--:|--:|
| JADES Table 1 | 44 | −0.3363 |
| CEERS | 22 | −0.3461 |
| **Pooled** | 66 | **−0.3394** |

Pooled：Z=**−2.738**、p=**0.00619**（≈2.7σ）；異質性 Q=0.0016、p=0.968（同質）。

**判詞（R6 收口）**：3<z<6 quiescent 嘅 age–z 相關一致地**弱負（ρ≈−0.34，2.7σ）**，同質；**唔係**舊值 −0.80，亦**未達 5σ 決定性**。UNCOVER 的 −0.90 係低 z 現象，唔可以用嚟支持高 z 結論。R6 最終 = **🟡 弱負、非決定性**；IDCM「z-無關」形式既未被確認、也未被決定性否證。舊「偏 ΛCDM」撤回（§13）。
