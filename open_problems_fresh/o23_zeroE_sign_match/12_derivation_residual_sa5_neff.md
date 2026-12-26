# O23 推導文檔 12 — 殘留 SA5：n_eff 剛性增益之結構公式

> 主腳本：`scripts/12_sa5_neff_structural.py` ｜ Log：`logs/12_sa5_neff_structural.txt`
> 數據：`data/12_sa5_neff_structural.json` ｜ 日期：2026-12-26（第三輪）
> 參數：`N_ROT = 20,000`、`LMAX = 300`、`SEED = 20261226`

---

## 1. 問題陳述（SA5）

`09_derivation_residual_qa2_null.md` §4 量度得：旋轉虛無之 null sd **0.112729** < i.i.d.
**0.130123** ⟹ `n_eff = 1/sd² + 1 = 79.6917 @ n=60`（**1.328×** 信息增益）。

該數當時只係**量度事實**。SA5 問：**有無結構公式**（可預測、非 curve-fit）？

### 凍結判準（先寫死，後算）

```
R-SA5
  S1  R_pred = Σ_ℓ C_ℓ(2ℓ+1)w_ℓ / Σ_ℓ C_ℓ(2ℓ+1)，w_ℓ ≡ pᵀP_ℓp / n
      若 |R_pred − R_meas| ≤ 0.05 ⟹ 閉合（n_eff 有結構公式）
  S2  若 w_ℓ(ℓ ≤ 3) ≈ 0（閾值 1e-2）⟹ 着色對低 ℓ 正交（design 性質）
  S3  若 |n_eff_pred − n_eff_meas| ≤ 5 ⟹ 三路一致
```

---

## 2. 推導（純代數，無擬合）

設着色向量 $p_i\in\{-1,+1\}$（冷 = −1、熱 = +1，與 `09` 之 `PRED` 同），
線性統計量 $X=\frac{1}{n}\sum_i p_i T(n_i)$。
CMB 之球諧展開 $T(n)=\sum_{\ell m}a_{\ell m}Y_{\ell m}(n)$，各向同性下 $\mathbb E|a_{\ell m}|^2=C_\ell$。

**步驟 1（旋轉族之方差）**
$$X(R)=\tfrac1n\sum_i p_i T(Rn_i)=\tfrac1n\sum_{\ell m}a_{\ell m}(R)\,A^{*}_{\ell m},\qquad A_{\ell m}\equiv\sum_i p_i Y_{\ell m}(n_i)$$

**步驟 2（Wigner D 正交性）** 對 $R$ 均勻分佈於 $SO(3)$，
$\mathbb E_R[D^\ell_{mm_1}\overline{D^{\ell'}_{m'm_1'}}]=\delta_{\ell\ell'}\delta_{mm'}\delta_{m_1m_1'}/(2\ell+1)$
⟹ 跨 $\ell$ 交叉項全消 ⟹
$$\mathbb E_R[X^2]=\frac1{n^2}\sum_\ell C_\ell\,S_\ell,\qquad S_\ell\equiv\sum_m|A_{\ell m}|^2$$

**步驟 3（加法律）** $\sum_m Y_{\ell m}(n_i)Y^*_{\ell m}(n_j)=\frac{2\ell+1}{4\pi}P_\ell(n_i\!\cdot\!n_j)$ ⟹
$$S_\ell=\frac{2\ell+1}{4\pi}\,p^\top P_\ell p=\frac{2\ell+1}{4\pi}\,n\,w_\ell,
\qquad \boxed{w_\ell\equiv\frac{p^\top P_\ell p}{n}}$$

**步驟 4（i.i.d. 對照）** 置換 60 個實測值：$\operatorname{Var}_{\rm iid}[X]=\frac{1}{n}\operatorname{Var}_{60}(T)$。

**步驟 5（組合）**
$$R\equiv\frac{\operatorname{Var}_{\rm rot}[X]}{\operatorname{Var}_{\rm iid}[X]}
=\frac{\sigma^2_{\rm sky}}{\operatorname{Var}_{60}(T)}\cdot
\frac{\sum_\ell C_\ell(2\ell+1)w_\ell}{\sum_\ell C_\ell(2\ell+1)}
\;\;\xrightarrow{\;n_{\rm eff}=1+(n-1)/R\;}\;\;
\boxed{n_{\rm eff}=1+(n-1)\frac{\operatorname{Var}_{60}(T)}{\sigma^2_{\rm sky}}\cdot\frac{\sum_\ell C_\ell(2\ell+1)}{\sum_\ell C_\ell(2\ell+1)w_\ell}}$$

**物理內容**：
- **分子** $\sum_\ell C_\ell(2\ell+1)$ ＝ 全天空方差（該圖所能提供之總信息）
- **分母** $\sum_\ell C_\ell(2\ell+1)w_\ell$ ＝ **着色實際「看見」嘅方差**
- $w_\ell<1$ 之處 ⟹ 該 $\ell$ 帶對着色「隱形」⟹ 分母 < 分子 ⟹ $n_{\rm eff}>n$
- 隨機着色下 $\mathbb E[w_\ell]=1\ \forall\ell$ ⟹ $n_{\rm eff}=n$（回到 i.i.d.）。**故增益完全由
  $w_\ell$ 之偏離 1 決定 —— 係結構量，非擬合參數。**

---

## 3. $w_\ell$ 剖面（純幾何，與 CMB 無關）

$w_\ell=p^\top P_\ell p/n$，只由**60 節點幾何 ＋ 着色**決定。

| ℓ | $w_\ell$ | 解讀 |
|--:|--:|:--|
| 0 | **0.000000** | 單極：$\sum_i p_i=0$（冷 30 / 熱 30 完全平衡）⟹ **精確為零** |
| 1 | 0.003537 | 偶極（圖已去偶極） |
| 2 | 0.005649 | 四極 |
| 3 | 0.047898 | 八極 |
| 4 | 0.380716 | |
| 5 | 0.056033 | |
| 6 | 1.762486 | |
| 8 | 5.482163 | |
| 10 | 1.247457 | |
| 20 | 1.321076 | |
| 40 | 0.5 級 | |
| 80 | 1.166396 | |
| 120 | 0.797963 | |
| 180 | 0.640174 | |
| 300 | 0.925920 | |

**歸一化核（強制）**：$\sum_{\ell\ge1}(2\ell+1)w_\ell\big/\sum_{\ell\ge1}(2\ell+1)=1.001673$ ✅
（近似 1 ⟹ $w_\ell$ 之定義與加法律實作正確；若遞迴或歸一化錯，此值會爆。）

**物理界核（腳本內 assert）**：$|p^\top P_\ell p|\le\sum_{ij}|P_\ell(\mu_{ij})|\le n^2=3600$
⟹ $|w_\ell|\le n=60$。

**判據 S2**：$\max_{\ell\le3}|w_\ell|=\mathbf{0.047898}$。
以凍結閾值 $10^{-2}$ 判 ⟹ **🔴 未達**（但相對 $w=1$ 係 **20.9× 抑制** ⟹ 機制方向成立）。
**判據不放寬**；此項如實記為未達。

---

## 4. $C_\ell$（SMICA 4.17° 平滑圖，`anafast` lmax=300）

```
Σ C_ℓ(2ℓ+1)      = 2.462614e−08 K²   ⟹  σ²_sky = 1959.6859 μK²
峰位 ℓ_peak       = 3
累計權重  ℓ≤10    61.94%   ℓ≤20  83.12%   ℓ≤40  97.02%   ℓ≤80  99.98%
```

**4.17° 平滑之效應**：beam $B_\ell=e^{-\ell(\ell+1)\sigma^2/2}$（$\sigma=1.77°$）於 $\ell=80$ 已降至 0.045
⟹ 功率集中於 $\ell\lesssim80$，`LMAX=300` 足夠。

---

## 5. 按 ℓ 帶分解（機制定位）

| ℓ 帶 | 權重佔比 | $\langle w\rangle$ | 對 $R$ 之貢獻 |
|:--|--:|--:|--:|
| [0, 3] | **17.79%** | **0.037810** | **0.006728** |
| [4, 10] | 44.15% | 0.912137 | 0.402675 |
| [11, 30] | 30.00% | 0.805144 | 0.241521 |
| [31, 60] | 7.76% | 1.016960 | 0.078956 |
| [61, 120] | 0.30% | 1.079745 | 0.003223 |
| [121, 300] | 0.00% | 0.946723 | 0.000000 |

**核心機制**：地圖 **17.79%** 之方差落於 $\ell\le3$，而該帶 $\langle w\rangle=0.0378$
（着色幾乎全盲）⟹ 此 17.79% 之方差**對 $X$ 無貢獻** ⟹ $R$ 被壓至 0.73 之譜。

---

## 6. 量度與預測

| 量 | 值 |
|:--|--:|
| $\sigma^2_{\rm sky}$（全天空） | 1959.6859 μK² |
| $\operatorname{Var}_{60}(T)$（60 點樣本） | 2098.2280 μK² |
| 比值 $\sigma^2_{\rm sky}/\operatorname{Var}_{60}$ | **0.933972** |
| $R_{\rm theory}$（對全天空方差） | **0.733103** |
| $R_{\rm theory,sample}=R_{\rm theory}\times0.933972$ | **0.684697** ← 與 MC 同基準 |
| $R_{\rm meas}$（旋轉虛無 20k） | **0.692610** |
| $X_{\rm obs}$ | 11.157194 μK |
| $\operatorname{Var}_{\rm rot}[X]$ | 24.220880（sd 4.921471） |
| $\operatorname{Var}_{\rm iid}[X]$（MC／解析） | 35.802854 / **34.970467** |

**★ 歸一化陷阱（本支自捕）**：MC 之 i.i.d. 對照置換**60 個實測值**，基準為
$\operatorname{Var}_{60}(T)$；而 $\sum_\ell C_\ell(2\ell+1)$ 之基準為**全天空** $\sigma^2_{\rm sky}$。
兩者差 **6.60%** ⟹ 必須乘 $\sigma^2_{\rm sky}/\operatorname{Var}_{60}$ 方可比。
首版誤以此相比，得 $|\Delta R|=0.0566$（假 FAIL）；修正歸一化後 $|\Delta R|=0.007912$。
**此為歸一化修正，非放寬判據**（$R$ 之定義與判準 $0.05$ 皆未動）。

---

## 7. 判詞

| 判據 | 閾值 | 實測 | 判 |
|:--|:--|:--|:--:|
| **S1** $\|R_{\rm theory,sample}-R_{\rm meas}\|$ | ≤ 0.05 | **0.007912** | ✅ |
| **S2** $\max_{\ell\le3}\|w_\ell\|$ | ≈ 0（1e−2） | 0.047898 | 🔴 |
| **S3** $\|n_{\rm eff,theory}-n_{\rm eff,meas}\|$ | ≤ 5 | **0.9844**（87.1695 vs 86.1851） | ✅ |

```
S1 ∧ S3 ⟹ SA5 閉合：n_eff 有結構公式（非 curve-fit）
     n_eff = 1 + (n−1)·Var₆₀/σ²_sky · Σ C_ℓ(2ℓ+1) / Σ C_ℓ(2ℓ+1)w_ℓ
S2 未達 ⟹ 低 ℓ「完全正交」之說法過強；正確講法為「近正交（21× 抑制）」
```

**C12**（本支新增更正）：n_eff 由「量度事實」升格為**結構公式**；並分清
**線性基準**（86.1851）與**秩基準**（79.6917）兩個 n_eff。SA5 ✅ 閉合。

★ **公式係先驗可算**：$w_\ell$ 只依賴節點幾何與着色（與 CMB 無關），$C_\ell$ 依賴圖
⟹ 對任何新圖／新着色，$n_{\rm eff}$ 可**預先算出**，不必跑旋轉虛無。此為 SA5 之實質價值。

---

## 8. 兩個 n_eff 必須分清（重要）

| 統計量 | $R$ | $n_{\rm eff}$ | 來源 |
|:--|--:|--:|:--|
| **線性** $X=p^\top T/n$ | 0.692610 | **86.1851** | 本支（$12$） |
| **秩**（Spearman $\rho$） | 0.750522 | **79.6120**（全精度 79.6917） | `09` §4 |

差異因 $\rho$ 係**秩化**統計量：旋轉虛無下 $T$ 之分佈形狀亦變，秩變換後方差比不同。
本支公式**只宣稱預測線性統計量**（$|Δ|=0.98$ 內）。`09` 之 79.69 為秩基準值，
兩者**不可互換引用**。

**修正 `09` §4／`10` §3 之表述**：原文「n_eff = 79.6917（1.328×）」應讀作
「**秩基準** n_eff = 79.69；**線性基準** n_eff = 86.19」。兩者皆 > 60，結論方向不變。

---

## 9. 過程錯誤（自我記錄）

| # | 錯誤 | 後果 | 修正 |
|:--:|:--|:--|:--|
| 1 | Legendre 遞迴索引對調（用 `mu*Pm2` 與 `(L−1)*Pm1`） | $w_\ell$ 爆炸至 **1e80**、$R_{\rm pred}$ 出負天文數字 | 改 `mu*Pm1`、`(L−1)*Pm2`；加 `clip(μ,−1,1)`；加物理界 assert $\|w_\ell\|\le60$ |
| 2 | 歸一化基準錯配（全天空 vs 60 點樣本） | $|\Delta R|=0.0566$ 假 FAIL | 顯式乘 $\sigma^2_{\rm sky}/\operatorname{Var}_{60}$；分印兩種 $R$ |

★ 兩者皆為**自捕**（腳本內 assert／判詞輸出暴露），非外部指出。

---

## 10. 依賴與交叉

| 項 | 來源 |
|:--|:--|
| 旋轉虛無 sd（秩基準） | `scripts/09_qa2_joint_null.py`、`data/09_qa2_joint_null.json` |
| 着色向量 $p$ | O3 `data/node_temps.txt`（`color = 1 − hop mod 2`） |
| 節點幾何 | `cmb_cold_spot/data/a5_nodes.txt`（精確 ICRS→Galactic；見 C6） |
| $C_\ell$ | `o5_catalog_compare/data/smooth_cache/smica2_smooth4.17.fits` |
| 上游 SA5 原述 | `10_derivation_residual_sa1_power.md` §3、`11_audit_verify_residual_20261226.md` §七 |

---

## 11. 檔案索引

| 類型 | 路徑 |
|:--|:--|
| 主腳本 | `scripts/12_sa5_neff_structural.py` |
| Log | `logs/12_sa5_neff_structural.txt` |
| 數據 | `data/12_sa5_neff_structural.json` |
| 前導 | `scripts/09_qa2_joint_null.py`（旋轉虛無原量度）、`scripts/10_sa1_power_reexam.py`（n_eff 反推） |
| 交叉文檔 | `09_derivation_residual_qa2_null.md` §4、`10_derivation_residual_sa1_power.md` §3、`02_results.md` §九 |