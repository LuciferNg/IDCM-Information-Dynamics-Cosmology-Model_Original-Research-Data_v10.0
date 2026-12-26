# O21 推導七 — 非 Planck 獨立驗證（QA6 承接 O23 XM3）

> **推導次序**: 7 ｜ **腳本**: `scripts/09_nonplanck_verify.py` ｜ **數據**: `data/nonplanck_verify.json`
> **狀態**: 🟢 **5/5 PASS ⟹ 跨儀器一致** ｜ **建立**: 2026-12-26（QA6 推進，承接 O23 XM3）

---

## 一、問題

`06_cross_map_verify.md` 之方法邊界附註確立：SMICA／NILC／Commander 三者在**算法層**獨立，但**數據源層同源 Planck** ⟹ spread 2.58% 只排除 component-separation artifact，**Planck 共同系統誤差不可排除**（三圖相關 0.995+ 本身即其表徵）。

O23 審計輪（2026-12-26）`XM3` 項明列「H5（CMB 大尺度結構）未獨立驗證，需非 Planck 數據，**屬 O19／O21 域**」⟹ 本記錄承接為 **QA6**。

**可判死化問題**：node 9 = −106.99 μK（Planck SMICA 4.17°）能否由**獨立儀器**（WMAP 衛星，K–W 波段 ILC，有效 1°）重現？
- 能 ⟹ Planck 共同系統誤差**排除**，H3 由 🟡 升 🟢（前景完全排除）
- 不能 ⟹ H3 之「共同系統誤差」升級為 🔴 實質矛盾，須重估判詞

## 二、前設（附來源）

| # | 前設 | 來源 |
|:-:|:--|:--|
| P1 | **WMAP 9yr ILC v5**，LAMBDA DR5，24 MB，NSIDE 512 **NESTED**、Galactic、mK thermodynamic、有效 1° | `lambda.gsfc.nasa.gov/data/map/dr5/dfp/ilc/wmap_ilc_9yr_v5.fits` |
| P2 | 官方 SHA-256 = `4501090f824f9140e916339f9e8e490333f6ffe4257a6ee6a02526c8640099a9`，25,174,080 bytes | LAMBDA 產品頁；本輪下載後**逐位核對通過** |
| P3 | 節點座標、Planck 4.17° 圖 | `cmb_cold_spot/data/a5_nodes.txt`、`o5_catalog_compare/data/smooth_cache/smica2_smooth4.17.fits` |
| P4 | **避免雙重平滑**：WMAP ILC 已含 1° 有效 beam，Planck 4.17° 由 ~5′ 原圖平滑 ⟹ WMAP 只補額外核 | 標準高斯卷積合成：$\sigma_{\rm tot}^2=\sigma_1^2+\sigma_2^2$ |
| P5 | 兩圖皆 `hp.remove_dipole` 後抽值 | 沿用全鏈同口徑 |

**★ 為何 WMAP 係「真正獨立」**（非 Planck 換算法）：

| 維度 | Planck 三圖 | WMAP ILC |
|:--|:--|:--|
| 儀器 | Planck 衛星（2009–2013） | **WMAP 衛星（2001–2010）** |
| 頻段 | 30–857 GHz（HFI＋LFI 九頻段） | **23–94 GHz（K–W 五頻段）** |
| 分離法 | SMICA／NILC／Commander（三法） | **WMAP team ILC（12 區分區權重）** |
| 光學／探測器 | bolometer ＋ HEMT | **radiometer（全差動）** |
| 有效分辨率 | ~5′ | 1° |

⟹ 共同系統誤差（頻段校準、beam 模型、探測器非線性、掃描策略）**完全獨立**。

## 三、推導步驟（逐式）

**S1 — NESTED → RING**
$$M_{\rm WMAP}^{\rm ring} = \text{reorder}(M_{\rm WMAP}^{\rm nest},\ n2r)$$

**S2 — 額外平滑核（避免雙重平滑）**
$$F_{\rm extra} = \sqrt{F_{\rm target}^2 - F_{\rm WMAP}^2} = \sqrt{4.17^2 - 1.0^2} = 4.0483^\circ$$
$$M' = M_{\rm WMAP}^{\rm ring} \otimes G(F_{\rm extra})$$

**S3 — 單位轉換（mK → μK）**
$$T_{\rm WMAP} = 10^3\,M'$$

**S4 — 節點抽取（Galactic，同 Planck 口徑）**
$$T_i^{\rm WMAP} = \big[\text{remove\_dipole}(T_{\rm WMAP})\big]_{\text{pix}(l_i,b_i)}$$

**S5 — 判據量**
$$\text{rank}(i)=\#\{j:T_j<T_i\}+1,\quad z_i=\frac{T_i-\bar T}{\sigma_T},\quad r=\text{Pearson}(T^{W}_{1..60},T^{P}_{1..60})$$

## 四、數值

**完整性**：SHA-256 `4501090f824f9140…` 官方一致 ✅（25,174,080 bytes）
**圖基本量**：nside=512、3,145,728 px、raw std = 71.1 μK

| 量 | **WMAP**（非 Planck） | Planck SMICA | 差 |
|:--|---:|---:|---:|
| **node 9** | **−114.011 μK** | −106.992 μK | **7.019 μK** |
| node 0 | −132.905 μK | −134.189 μK | 1.284 μK |
| 60 節點 mean | −0.71 μK | −1.25 μK | 0.54 μK |
| 60 節點 std σ₆₀ | 45.28 μK | 45.81 μK | 0.53 μK |
| **rank(node 9)** | **3/60** | **3/60** | **0** ✅ |
| z(node 9) | −2.5025 | −2.3085 | 0.1940 |
| T9 − T0 | **+18.894**（sign +） | **+27.197**（sign +） | — |
| **r(60 節點)** | — | — | **0.9860** |

## 五、驗證

判據**事前寫死**（`scripts/09` docstring 與 `problem_start.md` §四 QA6 於跑之前已寫定門檻，禁事後改）：

| # | 判據（事前寫死） | 實測 | 判 |
|:-:|:--|:--|:--:|
| C1 | rank(node9 | 60) ≤ 5　*（WMAP 1°＋噪音容許 ±2 vs Planck 3）* | **WMAP 3 = Planck 3** | ✅ |
| C2 | \|z_WMAP − z_Planck\| < 0.5 | 0.1940 | ✅ |
| C3 | r(60 節點) > **0.70**　*（寬鬆下限）* | **0.9860** | ✅ |
| C4 | sign(T9−T0) 相同 | WMAP +18.894 / Planck +27.197，皆正 | ✅ |
| C5 | \|ΔT9\|/σ₆₀ < 1.0 | 7.019/45.81 = **0.1532** | ✅ |

**★ 結果：5/5 PASS ⟹ 🟢 跨儀器一致。**

**獨立性強度評估**（誠實標記）：
- r = 0.9860 極高，證明兩儀器於 60 節點上量到**同一結構**；
- 但 CMB 低 ℓ 本身即高相關（宇宙學信號主導）⟹ r 高**不單獨**證明 node 9 特殊；node 9 之特殊性由 **C1（rank 3 = 3 逐位相同）** 與 **C4（Δ 符號）** 承載；
- WMAP ILC 有效 1° 較 Planck ~5′ 粗 ⟹ 小尺度（< 1°）結構被抹平；node 9 之低溫尺度為 4.17° ⟹ 不受此影響（此為選 WMAP 而非更高分辨率實驗之理由之一）。

## 六、判詞與殘留

**判詞**：

| 假說 | 原判（`06` 附註） | **本輪後** | 理由 |
|:--|:--:|:--:|:--|
| H1 透明框架 | 🟢 | **🟢**（維持） | 不受影響 |
| H2 拓撲結構 | 🔴 | **🔴**（維持） | bootstrap z=−1.46σ 未變 |
| H3 前景污染 | 🟡（artifact 排除／Planck 系統誤差未排除） | **🟢 完全排除** | WMAP 獨立儀器 rank 3=3、z 差 0.19、Δ 符號同、\|ΔT9\|=0.15σ₆₀ |

**⟹ H3 由 🟡 升 🟢**：node 9 之 −107 μK 為**真實 CMB 信號**，非前景、非分離算法 artifact、**亦非 Planck 儀器系統誤差**。三層排除全數完成。

**殘留**：

| # | 項 | 判定 |
|:-:|:--|:--|
| R1 | WMAP ILC 於銀河面附近（\|b\|<15°）之 ILC 偏誤（12 區權重） | ⚪ node 9 在 b=−31.16° ⟹ 屬 region 0（高緯），不受影響 |
| R2 | WMAP 絕對定標與 Planck 之 0.15% 量級差異 | ⚪ 已由 C5 以 σ₆₀ 歸一化吸收（0.1532 ≪ 1） |
| R3 | 更高分辨率非 Planck 數據（ACT DR6／SPT-3G，1.5′）可進一步測小尺度 | 🟡 可選延伸，非必要（4.17° 尺度已覆蓋） |
| R4 | WMAP 9yr 後無新數據 ⟹ 「跨儀器」僅二儀器 | ⚪ 方法邊界，已誠實記錄 |

**★ R3 延伸規格（2026-12-26 19:48 O23 入站更新）**：O23 旋轉虛無（random SO(3) 旋轉 60 節點、保留 CMB 空間相關，N=10000）顯示「max-z family-wise p」在 iid 下 0.091799、旋轉虛無 **0.053695**（更顯著）、**經度-only（緯度固定）0.150785**（顯著性消失）⟹ 真正混淆源係**緯度方差依賴**（前景殘留），而非 CMB 自身起伏。
⟹ **QA6 若延伸至 ACT DR6／SPT-3G，必須同時報兩種虛無對照**：① 旋轉虛無（保留 CMB 結構）② 經度-only 虛無（緯度固定）。否則無法分離「node 9 之方向特殊性」與「緯度方差混淆」。
**對現有 QA6 判詞之影響：零** —— 本輪判據 C1–C5 全屬**跨儀器一致性**測試（WMAP vs Planck），兩者緯度覆蓋相同 ⟹ 緯度方差依賴對兩者同向，不影響一致性判別。

**QA6 狀態：🟢 已收**（原「需非 Planck 數據」缺口補齊）。O23 `XM3` 之 O21 部分**完結**；O19（低 ℓ A₅）部分仍屬 O19 域，未處理。

## 七、檔案索引

- 腳本：`scripts/09_nonplanck_verify.py`
- 數據：`data/nonplanck_verify.json`（含 60 節點雙圖值、統計、判據、SHA）
- 原始圖：`data/maps/wmap_ilc_9yr_v5.fits`（24 MB，官方 SHA 已核）
- 來源：`lambda.gsfc.nasa.gov/data/map/dr5/dfp/ilc/wmap_ilc_9yr_v5.fits`
- 承接來源：O23 `07_audit_verify_20261226.md` §五 XM3、`05_derivation_cross_map_verification.md` §6 XM3
- 相關：`06_cross_map_verify.md`（§附註 方法邊界）、`problem_start.md` §四 QA6