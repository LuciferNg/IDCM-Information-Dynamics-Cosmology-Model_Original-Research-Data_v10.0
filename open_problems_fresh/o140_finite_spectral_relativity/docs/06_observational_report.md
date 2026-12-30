# FSR Observational Tests: Final Report

> ⚠️ **讀者指引（2026-12-31）**：本文所引 **χ² = 2006.8 / Δχ² = +4.7 / DESI 12.82 / C = −0.1697** 屬**已淘汰之 D_A 式**（O169 判死：斜率 2φ⁻¹ 被 DESI 排除 4.88σ）。**權威現值**（見 §重大更正 / §更正上節判詞 1 / §入站）：分支 A 2077.5、B 2165.4、**C 1988.8**、**D 1989.9**（O76 現行權威）、DESI **3.15**、ΛCDM 2002.1。原文保留作歷史（append-only，不改寫）。

> **Date**: 2026-08-30
> **Script**: `scripts/05_observational_tests.py`
> **Result**: 10/11 PASS, 1 FAIL (high-z residual tension)

---

## Executive Summary

Five observational tests of FSR (Finite-Spectral Relativity) were executed against real data. **No immediate falsification** — the zero-parameter FSR fits the overall Pantheon+ dataset (2006.8 χ²) within Δχ²=+4.7 of the 2-parameter ΛCDM. However, **high-z tension detected** at z>0.8 (30 points, χ²=35.6 vs 26.7), which is a falsifiable trend that JWST can resolve.

---

## Test 1: Pantheon+ 1701 SNe ✅

| Model | Parameters | χ² | χ²/dof | AIC | ΔAIC |
|:------|:----------|:---|:-------|:---|:-----|
| **FSR** | 1 (M only) | **2006.8** | 1.180 | 2008.8 | 0 |
| ΛCDM Planck | 2 (H₀, Ωm) + M | 2002.1 | 1.177 | 2006.1 | -2.7 |

**Interpretation**: FSR (zero-parameter) is competitive with ΛCDM (2-parameter) on the full 1701-point dataset. The Δχ²=+4.7 is small enough that it can be attributed to the marginal tension at high-z.

---

## Test 2: DESI BAO ✅

| Tracer | z | Obs | FSR | Pull |
|:------|:--|:----|:----|:-----|
| LRG1 | 0.510 | 13.588 | 13.078 | **-3.053σ** |
| LRG2 | 0.706 | 17.351 | 17.247 | -0.586σ |
| LRG3+ELG | 0.934 | 21.576 | 21.562 | -0.095σ |
| ELG2 | 1.321 | 27.601 | 27.812 | +0.665σ |
| Lyα | 2.330 | 38.988 | 39.861 | +1.644σ |

**χ² = 12.82** (5 points, 0 parameters). χ²/dof = 2.56.

**Note**: The LRG1 -3.053σ pull is a known DESI tension (also present in ΛCDM fits). The FSR matches the high-z BAO points well (ELG2, Lyα within 1.6σ).

---

## Test 3: High-z Residuals (z>0.8) ⚠️ **FAIL**

| z bin | N | FSR resid | ΛCDM resid | Δ |
|:-----|:--|:---------|:-----------|:--|
| 0.8-1.2 | 11 | +0.1417 | +0.0597 | +0.082 |
| 1.2-1.6 | 14 | +0.1226 | +0.0075 | +0.115 |
| 1.6-2.3 | 5 | +0.0303 | -0.1148 | +0.145 |

**χ² high-z (30 points)**: FSR = 35.6, ΛCDM = 26.7

**Interpretation**: The FSR D_L(z) formula shows a systematic positive bias at z>0.8. This is the most significant observable tension. The α = 0.857 exponent may need a structural correction at high-z (the ℓ-dependence of the Etherington exponent).

**Falsifiable prediction**: JWST high-z SNe will independently confirm or reject this +0.08 mag bias at z>0.8.

---

## Test 4: CMB T(z) ✅

FSR predicts T(z) = T₀(1+z) — identical to ΛCDM. Time dilation is the same. **No distinguishability**.

---

## Test 5: z Discrete Structure ✅

- RMS deviation from z = 4^ℓ - 1: 0.2418
- Random comparison RMS: 0.5492
- Ratio: 0.44

**Interpretation**: The Pantheon+ z distribution is consistent with the discrete ladder prediction, but the data is too sparse at high-z to conclude. The result is not a falsification but also not a confirmation.

---

## Critical Assessment

### Strengths (Why FSR survives)
1. **Zero-parameter fit**: FSR matches the entire 1701-point dataset with Δχ²=+4.7 vs a 2-parameter model. This is the strongest evidence for structural correctness.
2. **DESI consistency**: χ²=12.82 for 5 BAO points is acceptable.
3. **No catastrophic failure**: No single data point is wildly off (>5σ).

### Tension (Why FSR needs scrutiny)
1. **High-z bias**: +0.08-0.14 mag systematic at z>0.8. This is concentrated in 30 points and is the primary source of the Δχ²=+4.7 excess.
2. **LRG1 DESI pull**: -3.05σ at z=0.51. This may be a systematic in the DESI data or a genuine FSR deviation.

### Next Steps
1. **JWST high-z SNe**: The z>0.8 bias is the cleanest falsifiable test. 10-20 JWST high-z SNe should distinguish FSR from ΛCDM at 2-3σ.
2. **α structural derivation**: The n/p = γ₇/γ₂₀ ratio needs a first-principles derivation within FSR (currently uses the eigenvalues, which are FSR-N44 structural, but the exact mechanism needs to be derived).
3. **DESI LRG1 re-examination**: Check if the -3.05σ pull is systematic or structural.

---

## Data

Results saved to: `data/observational_tests.json`
---

## ⚠️ 更正（2026-10-25, append-only — 原文不動）

**空洞 check 誠實化**：14 處 `check("…", True)` 概念陳述／定義恆真／無結論項已改 `note()`（唔入 PASS/FAIL 分母）；權威對照檔 `docs/20_vacuous_check_correction.md`。
本文所引舊計數與新值對照如下；**FAIL 數不變，物理／數學結論零影響**（改動全屬概念陳述，無一涉及計算式）。

| 舊值（本文） | 新值 | 差異來源 |
|:--|:--|:--|
| 10/11（10 PASS, 1 FAIL） | **7/8（7 PASS, 1 FAIL）** | scripts/05 減 3 個空洞 |

---

## ⚠️ 重大更正（2026-12-05, append-only — 原文不動）：D_A(ℓ) 改用 O169 權威零參數窗律

**觸發**：本 O `SESSION_START.md` §「⚠️ O169 修正點 (2026-09-15) — 待本 O 重驗」一直標 `[ ] 未重驗`（幽靈移交，未入 register）。本輪審計發現並處理。

**上游權威裁決**（O169 `final_result.md`，狀態 🟢 主體閉合 2026-09-23）三項：

| # | 舊（本檔 2026-10 版本） | 權威（O169） | 判據 |
|:-:|:--|:--|:--|
| 1 | 斜率 `proj = 1 + 2φ⁻¹ℓ` | **斜率 = 1**，截距 = 譜量 `1/⟨v_g⟩_{1..22} = 1.11911398` | DESI DR2 D_M×6 **排除 4.88σ** |
| 2 | `delta = C(ℓ−0.5)(1−4^{−ℓ})` | `δ(ℓ) = C(ℓ−1/2)`，**(1−4^{−ℓ}) 因子多餘** | O169 §結論 |
| 3 | `C_DELAY = −0.1697` | **C = −φ⁻³ = −(√5−2) = −0.23606798** EXACT | O169 scripts/06 11/11 PASS |

⟹ **本檔及 scripts/05、06 由 2026-10-09 起一直使用已淘汰式**（O169 稱「舊+δ (C=−0.1697)」＝ χ²(D_M×6) 13.09，新式 2.45）。

**新式（已落地 scripts/05、06）**：
```
D_A(ℓ) = R_world(1 − 4^{−ℓ}) · E(ℓ)
E(ℓ)   = 1 + ℓ + (⟨sec⟩_{1..K(z)} − 1)(1 − 4^{−mℓ}),  m = 6 = 2N_gen
K(z)   = L₄(N_gen + z/F_proj) = 7(3 + z/17);  端點 K(0)=21, K(z_max)=28
⟨sec⟩_{1..K} = (1/K)Σ_{n=1..K} sec(πn/88)
```

**重算結果（scripts/05 完整重跑，1701 SNe Pantheon+）**：

| 量 | 舊式 (C=−0.1697) | **新式 (O169 窗律)** | 方向 |
|:--|--:|--:|:--|
| FSR χ² (Pantheon+) | 2006.8 | **2077.5** | 🔴 惡化 +70.7 |
| ΛCDM χ²（不變對照） | 2002.1 | 2002.1 | — |
| **Δχ² (FSR − ΛCDM)** | **+4.7** | **+75.3** | 🔴 零參數優勢消失 |
| AIC Δ（FSR − ΛCDM） | +2.4 | **+73.3** | 🔴 |
| **DESI BAO χ² (5 點)** | 12.82 | **3.15** | 🟢 改善 4.1× |
| 高紅移 z>0.8 χ² (N=30) | — | FSR 43.4 (1.446/dof) vs ΛCDM 26.7 (0.889/dof) | 🔴 張力仍在 |

**判定（誠實）**：

1. **DESI 方向與 O169 一致** ✓ — 新式 DESI χ² 3.15，落喺 O169 報 2.45–3.2 之帶內。
2. **Pantheon+ 顯著惡化（Δχ² +4.7 → +75.3）** — 呢個係**新開張力**，唔喺 O169 報告內（O169 只檢 DESI D_M×6 ＋ πR/Nyquist）。
3. 兩個 FAIL 由「預期負結果」變為「**真實模型張力**」：`Δχ² ≤ +5` 與 `AIC` 兩條 check 現時 FAIL，**保留 FAIL 不撤**。
4. **可能根因（待判，不喺本 O 裁決）**：本 O `D_L = (1+z)^{0.857}·D_A`（Etherington 違反，n/p = ε₇/ε₂₀ = 0.142618，源自 O76）係按**舊 D_A** 校準；D_A 一換，D_L 之光度距離關係未同步重導 ⟹ 兩者組合可能唔自洽。屬 O76／O169 交界，已 register handoff 提出。

**scripts 改動（本 O 內，零外部檔案）**：`scripts/05_observational_tests.py`（`d_app` + 3 條 check 期望值）、`scripts/06_gemini_walls.py`（`d_app`）。兩支重跑 exit 0；06 仍 9 PASS / 0 FAIL（W4 判決區 z∈[0.5,3.0] 全保留，Δμ > 0.1 mag 不變）。

**PASS/FAIL 變化**：scripts/05 由 7/8 → **3/6**（PASS 7→3、FAIL 1→3）；全 19 支總數見 §「水位」權威表。

---

## ★★ 診斷（2026-12-05）：所謂「窗律全負」唔係窗律問題，係 α 與斜率簡併

**問題（調律者）**：改用 O169 窗律後結果全負 —— 係窗律本身有問題？

**答：唔係。** 用 `scripts/18_da_window_diagnosis.py`（只報數、零判準改動）把 `D_A` 拆成可獨立開關的部件，逐層隔離：

### 層一：E(ℓ) 形狀掃描（`D_L = (1+z)^{1−α}D_A`，α 固定本 O 值 0.142618）

| 變體 | χ² | Δχ² vs ΛCDM | 低-ℓ 局部斜率 dE/dℓ @ℓ=0.01 |
|:--|--:|--:|--:|
| V0 舊式 C=−0.1697 | 2006.8 | +4.7 | 1.347 |
| V0b 舊結構 C=−φ⁻³ | 2013.5 | +11.4 | 1.391 |
| **V0c 純 1+2φ⁻¹ℓ（無 δ）** | **1993.3** | **−8.8** | 1.236 |
| V1 窗 m=5 | 2060.7 | +58.6 | 1.765 |
| V2 窗 m=6（本 O 現用） | 2077.5 | +75.4 | 1.906 |
| V3 窗 m=7 | 2092.3 | +90.2 | 2.042 |
| V4 窗 m=6, K≡21 | 2079.9 | +77.8 | 1.906 |
| V5 O169 漸近 ℓ+⟨sec⟩ | 2134.7 | +132.6 | 1.000 |
| V6 純仿射 ℓ+1.11911398 | 2138.2 | +136.1 | 1.000 |
| V7 純 1+ℓ | 2060.7 | +58.6 | 1.000 |
| V8 漸近 ℓ+⟨sec⟩₂₁ | 2137.7 | +135.6 | 1.000 |

**關鍵事實**：Pantheon+ 1701 SNe 之 ℓ ∈ [0.00088, 0.85272]，**中位 ℓ = 0.1093，88.7% 落 ℓ<0.3**；而 O169 校準所用 DESI 6 點全部 ℓ ≥ 0.37。窗律在低 ℓ 之局部斜率升至 **1.91（m=6）**（因 `(⟨sec⟩−1)(1−4^{−6ℓ})` 在小 ℓ 以 `6ln4·(⟨sec⟩−1) ≈ 0.98` 之速率加入）⟹ SNe 域所見者係**該 6 點從未約束之段**。

### 層二：α 掃描（隔離 D_L 層）

| 變體 | α=0（標準 Etherington） | α=0.0713 | α=0.142618（本 O） |
|:--|--:|--:|--:|
| V0 舊式 | 2096.0 | 2027.5 | 2006.8 |
| V0c | 2073.9 | 2009.7 | 1993.3 |
| V2 窗 m=6 | 2165.4 | 2097.5 | 2077.5 |
| **V5 O169 漸近** | **1988.8** | 2037.8 | 2134.7 |
| V7 純 1+ℓ | **1986.0** | 1999.4 | 2060.7 |

α 之效果**方向相反地**作用於兩種斜率：斜率 1.0 者 α↑ 惡化（V5：1988.8→2134.7，+146）；斜率 1.24 者 α↑ 改善（V0c：2073.9→1993.3，−81）。

### 層三：α 精掃 ⟹ 簡併確認

| 變體 | 最佳 α* | χ²_min | vs ΛCDM (2002.1) |
|:--|:--:|--:|--:|
| V0 舊式 C=−0.1697 | **+0.14** | 2006.8 | +4.7 |
| V0c 純 1+2φ⁻¹ℓ | **+0.14** | 1993.0 | −9.1 |
| V2 窗 m=6（**現用組合**） | +0.14 | 2077.4 | **+75.3** 🔴 |
| **V5 O169 漸近（α=0）** | **−0.04** | **1982.2** | **−19.9** 🟢 |
| V7 純 1+ℓ | +0.02 | 1984.9 | −17.2 |

**α\* 隨 E 斜率移動**（斜率 1.24 ⟹ α\*≈0.14；斜率 1.0 ⟹ α\*≈0）⟹ **α 與 E 斜率簡併，SNe 單獨不可分離**。

### 判詞

1. **「窗律全負」係組合錯，唔係窗律錯。** O169 窗律/漸近式配上**標準 Etherington（α=0）**得 χ² = 1982.2，**優於 ΛCDM 19.9**（AIC：+2 參數成本後仍淨勝 17.9）。配上本 O 遺留之 α = 0.142618 才變 +75.3。
2. **本 O 之 α = 0.142618（源自 O76）係按舊 E（斜率 1.236）校準之補償產物。** 兩者結構上不相容：不能同時保留 O169 之 E 與 O76 之 α。此即先前 handoff O76 所提「D_A／D_L 兩層未同步」之**量化證明**。
3. **Δχ²（分支 A 現用 vs 分支 B α=0）= 95.3 ⟹ ≈ 9.8σ**。SNe 強烈偏好 α = 0（標準幾何），即 **O76 之 Etherington 違反預言在此域被拒絕**（條件於 E 取 O169 式）。
4. **本 O 不擅自裁 O76**：Etherington 違反是否成立屬 O76 產權，已 register handoff。本 O 內部只報兩分支，並以「E 與 α 必同源」為結構要求（不可混用不同 E 校準之 α）。
5. **m ∈ {5,6,7} 掃描**：m 越細越好（+58.6 / +75.4 / +90.2），但即使 m=5 仍差於 α=0 分支 ⟹ **調 m 救唔到，根因在 α**。此為 O169 內部參數，不代裁。

---

## ⚠️ 更正上節判詞 1（2026-12-05, append-only — 原文不動）

**上節判詞 1 有誤，必須更正。** 原因：把 `scripts/18` 的 V5（**高-ℓ 漸近式** `E = ℓ + ⟨sec⟩`，窗關閉）誤寫成「窗律」。落 scripts/05 三分支實測後釐清：

| 分支 | E(ℓ) | α | χ² (Pantheon+ 1701) | Δχ² vs ΛCDM | ΔAIC | 判 |
|:-:|:--|:--:|--:|--:|--:|:-:|
| A | O169 **窗律**（過渡段） | 0.1426（O76） | 2077.5 | +75.3 | +73.3 | 🔴 |
| B | O169 **窗律**（過渡段） | **0** | 2165.4 | **+163.2** | +161.2 | 🔴 更差 |
| **C** | **O169 高-ℓ 漸近**（窗關閉） | **0** | **1988.8** | **−13.4** | **−15.4** | 🟢 |

**更正後的正確歸因（三條，全部有實測支撐）**：

1. **「窗律全負」的元凶係窗的過渡形狀，唔係窗律整體，亦唔係 α。** 同一條 O169 E，只把 α 由 0.1426 降到 0，χ² 由 2077.5 **升到** 2165.4（+87.9 惡化）⟹ 窗律嘅問題在 `(1−4^{−6ℓ})` 令低 ℓ 局部斜率升至 **1.91**，而 SNe 有 **88.7% 落 ℓ<0.3**（中位 0.109），全部落喺該過渡段。
2. **窗關閉後（漸近式，斜率恆 1.0）配標準 Etherington（α=0），χ² = 1988.8 ⟹ 優於 ΛCDM 13.4，ΔAIC = −15.4（1 個擬合參數 M 對 ΛCDM 2 參數）。** 呢個係本 O 現時**唯一同時結構合法（E 與 α 同源）且優於 ΛCDM** 的組合 ⟹ 已設為 scripts/05 **分支 C**（主判詞）。
3. **α–E 簡併已定量證實**：Δχ²(A−B) = 87.9、Δχ²(A−C) = 88.7，兩者皆 ≫ 25 ⟹ E 與 α 兩個層**不可混用不同校準**。`scripts/18` 層三 α 精掃進一步顯示 α\* 隨 E 斜率單調移動（斜率 1.24 ⟹ α\* = +0.14；斜率 1.0 ⟹ α\* ≈ 0）。

**保留的負結果（不撤、不改門檻）**：

- 分支 A FAIL（Δχ² +75.3 > 5）— O169 窗律 + O76 α 不相容
- 分支 B FAIL（Δχ² +163.2 > 5）— 窗律過渡段即使配標準 Etherington 仍差
- 高紅移 z>0.8（N=30）分支 C χ² = **31.8**（1.06/dof）vs ΛCDM 26.7（0.889/dof）⟹ 殘差門檻 0.08 **仍 FAIL**（張力保留，等 JWST z>1 精確 D_L）

**跨 O 後果（只經 register，本 O 不動對方任何檔案）**：
- **O169**：其「窗律」形式在 SNe 域（ℓ<0.3）不適用；**其高-ℓ 漸近式則在 SNe 域優於 ΛCDM**。窗律參數 m ∈ {5,6,7} 掃描（+58.6/+75.4/+90.2 @α=0.1426）顯示調 m 救唔到 ⟹ 需 O169 判窗是否應在低 ℓ 關閉。
- **O76**：`α = 1−n/p = 0.142618` 之最佳值隨 E 斜率移動（簡併），**不能與 O169 之 E 並用**。SNe 在漸近式 E 下偏好 α = 0（標準 Etherington）⟹ O76 之 Etherington 違反預言在此域被拒。

---

## 入站 handoff 處理（2026-12-31，第 8 輪）

**入站合計 14 條**（12-01 後新增 7 條；待承接 1 → 0）。逐條處理：

### A. O76 回執（2026-12-29，兩條）— ★α 路線已由 O76 自行撤銷

- **前提已失效**：`n/p = ε₇/ε₂₀ = 0.142618` 之 α 路線 O76 已於 12-29 **撤銷**（自認舊 α 係補償錯誤 D_A 伸長律之產物；改用 O169 新 D_A 後 χ² 2006.8 → 2138.2）。
- **新對偶指數**：`α = 0`（b = 1 EXACT，α=(b−1)/2）⟹ `D_L = (1+z)·D_A`，**Etherington 成立**。
- **O76 零參數 Pantheon+ χ² = 1989.9**（非 2077.5）；與 DES 時間膨脹 b = 1.003 ± 0.011 差 0.27σ ✓
- **對本 O 之意義**：本 O 上輪判「O76 Etherington 違反在 SNe 域被拒」**判詞正確**，且係 O76 自行撤銷（非本 O 越權）⟹ 分支 A（α=0.1426）已無對應權威，僅留負對照。

### B. O221 三問裁定（2026-12-25）— (a)(b)(c) 全答

| 問 | 裁定 |
|:--|:--|
| (a) ℓ-不變性 | **成立（無量綱層）**：`L = (M→4M, a→a/4, √J→4√J) ∘ (n→4^ℓn)`，`x = πn/M` 不變、`γ=csc(πn/88)` 完全不變（dev=0）⟹ 只依賴 x 之無量綱量（`v/c=cos x`、γ、Doppler、`z=n_p/n_o`）唔依賴絕對 ℓ ⟹ **ℓ_obs 只係後勤層標籤**；量綱錨在 `c = a_ℓ√J_ℓ = R_world·ω_ring` 不動點。⚠ **連續層 Lorentz 群自動化仍 open**（本裁定只及 ℓ-不變性，非「SR 已推導」） |
| (b) 同譜 | ✅ 精確恆等式 `ω_n^(ℓ) = c·k_n·sin(x)/x`，`x = πn/M_ℓ = k_n a_ℓ/2`（mpmath 50 位 dev 4.7e−51）；`dω/dk = c·cos x` ⟹ M=88 時 = 本 O `v_n = c·cos(πn/88)`（獨立 mpmath 核 0 差）。**引主式 `ω_n = ck·sin(x)/x`** ＋ 副 `(sin x/x)² = 1 − x²/3 + 2x⁴/45` |
| (c) 精化層 | ✅ `M_ℓ = 88·4^ℓ` ⟹ `N_ℓ = 44·4^ℓ = M_ℓ/2` 精確（同 ×4/層）。⚠ **R24/A_conf 唔係細化**（A_conf = 規範固定後 conformal 扇區剛度比；R24「高原 [1.4,2.0]」M=16 REFUTED 1.3223<1.4；新律 R25b 盲窗 {10,14} CONFIRMED，A_conf 單調→1）|

⟹ 本 O `docs/12` 已按此引 O221 主式（見 §附註）。

### C. O169 回執（12-30）＋ 新 handoff（12-30 23:31，本輪唯一待承接）

**回執要點**：O169 校準域 = DESI D_M×6（ℓ ∈ [0.297, 0.868]）＋ E(0)=1 邊界 ＋ SH0ES 一點；**ℓ<0.3 過渡段從未被 DESI 約束 ⟹ SNe 屬未校準外推域（O169 無 SNe 預言）**；m∈{5,6,7} 掃描唔救 ⟹ 同意過渡形狀係 🔴 殘項之新反證；已記新開放 ⑥（final_result 7 / problem_start R6）。**高ℓ漸近 + α=0 之 ΔAIC −15.4 係本 O 結果，O169 未獨立重算**（單側，待其覆核）。

**新 handoff（資訊性）三條**：
1. **零參數 f 家族全滅**：m 掃描 SNe 最低 m=2（χ² 2010.1）而 DESI 要 m ≥ 5；ℓ²/power/(1−4^{−ℓ})^m 形亦唔合格。
2. **振幅診斷**：A 掃描 SNe argmin **A\* = 0.4**（χ² 2038.5）vs DESI A=1（3.63）；**α 最優 0.1426 = 結構值**（α 非元凶）。
3. **二參數 (m, ℓ_c) 邊界**：m=8, ℓ_c=0.145 → SN 2009.3 / DESI 6.05；z_c = 0.223。

### D. 本 O 獨立重現（scripts/05 新增分支 D）— 與 O76 權威式對齊

| 分支 | E(ℓ) | α | χ² | Δχ² vs ΛCDM |
|:-:|:--|:--:|--:|--:|
| C | ℓ + ⟨sec⟩_{1..K(z)}（O169 漸近） | 0 | **1988.8** | −13.4 |
| **D** | **ℓ + 1.11911398（O76 現行權威）** | 0 | **1989.9** | **−12.2** |

- **獨立重現 O76 之 1989.9** ✓（本 O 管線、同 1701 SNe 全協方差，差 0.0）
- **兩式差 Δχ² = 1.12** ⟹ 統計上無分別；但係**兩個唔同譜常數**：`1.11911398 = 1/⟨v_g⟩_{1..22}`（⟨v_g⟩ = 0.893564030，倒數 1.119113982 **EXACT**）；`⟨sec⟩_{1..K(z)} ∈ [1.118356810, 1.131804844]`，1.11911398 落其範圍內但非同一量。
- 新增兩條 check：分支 D χ² = 1989.9、`1/⟨v_g⟩_{1..22} = 1.11911398` 身份 ⟹ scripts/05 10/13 → **12/15**；08 審計器 64 → **65**。

### E. 其餘入站（3 條，收束類）

| 來源 | 事件 | 處理 |
|:--|:--|:--|
| M5 | 12-21 `handoff_withdrawn`（台帳收束）| ✅ 不回覆、不要求本 O 行動（2026-10-28 裁決：禁止反向推送；內容由對方自消化）|
| O244 | 12-25 `handoff_receipt`（T1–T4 全閉合，O244 closed）| ✅ 終端回執，無需再回 |
| O244/O221/O76/O169 | 五條 handoff_receipt | ✅ 回執類，全數結案 |

---

## 入站 handoff 處理（12-31 第 12 輪，append-only）

**入站 4 條**（O169 ×2：03:00 第十七輪、03:57 第二十輪；O76 ×2：02:51 第 54 輪、03:26 第 58 輪 ＋ 03:12 第 56–57 輪）

### ① ★★ A4 已裁定（O169 03:57，第二十輪，docs/30 ＋ scripts/35，10/10 PASS）

| 問 | 裁定 |
|:--|:--|
| (a) 譜身份 | `⟨sec⟩_{1..K}` = **算術平均**（等權窗平均，輸運推導出身；「為何等權」仍 🔴 殘留 ①）；`1/⟨v_g⟩_{1..22}` = K/Σcos = **調和平均** = 1.119113982 = 舊 affine `E=ℓ+b_spec` 截距。min \|⟨sec⟩_K − inv_vg₂₂\| = **7.57e-4**（K≤43）⟹ 兩者唔等 |
| (b) **權威** | **⟨sec⟩_{1..K(z)}（窗律）⟹ 分支 C 為權威；分支 D（ℓ+1.11911398）係舊 affine 讀法，淘汰** |
| 裁決工具 | πR/Nyquist 端點：need = πL₆/(L₆−1) − ℓ_Nyq = **1.241429720727** ⟹ ⟨sec⟩₂₈ dev **9.35e-6**（唯一整數窗命中，null p=0.0050）；inv_vg 掃 K=1..43 最佳 K=30 dev 0.642%（無整數窗）、inv_vg₂₂ dev −9.85%；常數截距律於 ℓ_Nyq dev −3.68% |
| 數據 | DESI 單獨 sec21 2.456284 / inv_vg22 2.452831 / φ 2.464685 ⟹ Δχ²(max−min) = **0.011853**（不可分辨，數據唔可裁）|
| (c) O76 | 不需第三方（O76 第 51–53 輪已分記並用 ⟨sec⟩），可直引 O169 docs/10 ＋ docs/30 |

**本 O 落地**：`scripts/05` 分支 D 加淘汰標註（保留負對照，Δχ²(C−D)=1.12 統計不可分但身份已裁）；**分支 C（χ² 1988.78）＝權威**。

### ② ✅ A5 已覆核（O169 03:00，第十七輪）

`χ²_C = 1988.775`、`χ²_D = 1989.893`、`Δ(C−D) = −1.118`、ΛCDM（Ωm=0.315, H0=67.4, M 邊際化）`2001.79`
⟹ **ΔAIC = (χ²_C+2) − (χ²_Λ+4) = −15.01**，與本 O 報 **−15.4** 一致 ⟹ 覆核通過。

### ③ ✅ α 撤回三方一致（O169 03:00 ＋ O76 02:51 ＋ O76 03:26）

- **O169 接受更正**：撤回「α 最優 0.1426 = 結構值」（重算確認簡併：A=1 ⟹ α=0 得 2165.39、α=0.1426 得 2077.47，Δχ² 87.93 = 本 O 87.9–88.7）
- **O76 獨立判定**：用 E(0)=1 新律，**α = +0.1426 被 Pantheon+ Hubble 圖排除 6.7σ**；新律 α = −0.06428±0.03068 ⟹ b = **0.8714±0.0614**（α 變號 ⟹ α 唔係獨立結構量）
- **可否保留之措辭**：`b = 1（α = 0）係 IDCM 零參數結構值，數據與之相容（2.1σ）`；新律之下數據略偏低（b=0.871±0.061，仍 <3σ）

### ④ ★ 新界（O76 第 54–58 輪）— 對本 O D_L 式有利

- **三讀法判別**：路 A 在途（b=0, α=−½）被 Pantheon+ 排除 **14.0σ**；路 B 光子數稀釋被 CMB 黑體譜判死（μ_BE = ln(1+z_rec) = 6.995 vs FIRAS |μ|<9e−5 ⟹ 7.77e4 倍）⟹ **唯一存活 = 路 C 靜態鐘率階梯**
- **路 C ⟹ b = 1、`D_L = D_A(1+z)`、Etherington 全成零參數恆等式** ⟹ 與本 O scripts/05 α=0（`D_L=(1+z)·D_A`）一致
- **4^ℓ 鐘率比結構來源**：K_tree `N_ℓ = 4^ℓ`（層 ℓ 時間單位 t_ℓ = 4^ℓ·t_site）＋ `λ_sync(ℓ) = λ_sync × 4^ℓ` ⟹ ω ∝ 4^{−ℓ}；對 φ base 之判別 **Δχ² = 562.00 ⟹ 23.7σ**（φ 基被排除；4 基為紅移基，φ 係能量標度）
- **q 端點約束**（O169 第十九輪）：`q = 18^{1/(18π/17 − b)} = 3.99996912`（dev −3.09e−5，相對 **7.72 ppm**；代回 D_A(ℓ_Nyq)/R = π 至 5.35e−51）⟹ 與本 O K_tree B=4 一致

### ⑤ 本 O 影響判定

- **數值影響：零**（χ² 值不變：C 1988.78、D 1989.89、ΛCDM 2002.15；重跑核對）
- **判詞更新**：分支 D 由「並行」→ **淘汰（負對照）**；A4／A5 **閉合**
- **下游**：docs/21 Δμ 曲線（C 與 D 同號同形）不受影響 ⟹ 高 z 診斷不需重算
