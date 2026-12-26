# O18 推導 06 — BAO fiducial bias 解構

> ❗ **作廢律聲明（2026-12-26 加，原文不改）**：本檔之零參數預測 H_eff 基於 `E_old = 1+2φ⁻¹ℓ`（已證偽）。BAO 修正因子 κ 之算術與「r_d ∝1/H₀ 假設被否證」之結論**不依賴 E 律** ⟹ 仍有效；但新律下 BAO 層 χ²/dof 由 0.828 升至 **2.368**（回歸，見 `10_derivation_o169_law_recompute.md` NL1）。

## 一、問題

BAO 給出 H(z) 需假設一個聲水平線 fiducial r_d（慣用 ΛCDM 值 ≈ 147.5 Mpc）。若真實宇宙為 IDCM，r_d 應不同 ⟹ BAO 報嘅 H(z) 可能帶系統偏差。問題：BAO 之殘差能否**完全**由 r_d 幾何假定解釋？若施加 r_d 修正，BAO 與純 CC 之殘差會否叠合？

## 二、前設（附來源）

| 前設 | 值／內容 | 來源 |
|:----|:--------|:-----|
| r_d^ΛCDM | 147.5 Mpc | 文獻慣用值（Planck ΛCDM 擬合之聲水平線） |
| H₀^ΛCDM | 67.4 km/s/Mpc | Planck 2018 |
| H₀^IDCM | 72.59 km/s/Mpc | 結構定義 |
| 修正假設 | H_true = H_obs^BAO × (r_d^ΛCDM / r_d^IDCM)，且 r_d 按 H₀ 反比標度 | 本推導之待檢假設（**非**已證結構式） |
| 零參數 H_eff | 見 `05_derivation_dapp_topology.md` §三 S4 | D_app(ℓ) 鏈 |
| 樣本 | BAO 11 點、CC 31 點 | `03_derivation_data_compilation.md` §四 |

## 三、推導步驟（逐式）

**S1 — 建立 H₀ 標度之 r_d。** 若聲水平線 ∝ 1/H₀（同一物理標度隨膨脹率標度），

$$r_d^{\text{IDCM}} = r_d^{\Lambda\text{CDM}}\cdot\frac{H_0^{\Lambda\text{CDM}}}{H_0^{\text{IDCM}}} = 147.5\times\frac{67.4}{72.59} = 136.95412591266015\ \text{Mpc}$$

**S2 — 修正因子。**

$$\kappa = \frac{r_d^{\Lambda\text{CDM}}}{r_d^{\text{IDCM}}} = \frac{72.59}{67.4} = 1.0770029673590504$$

**S3 — 施修正。**

$$H_i^{\text{corr}} = \kappa\,H_i^{\text{BAO}},\qquad \sigma_i^{\text{corr}} = \kappa\,\sigma_i^{\text{BAO}}$$

（σ 同步放大，保持相對誤差 —— 若只放大 H 而固定 σ，會假造精度。）

**S4 — 雙 χ² 對比。** 對同一零參數預測 H_eff(z)：

$$\chi^2_{\text{before}}=\sum_{\text{BAO}}\left(\frac{H_i-H_{\text{eff}}(z_i)}{\sigma_i}\right)^2,\qquad \chi^2_{\text{after}}=\sum_{\text{BAO}}\left(\frac{H_i^{\text{corr}}-H_{\text{eff}}(z_i)}{\sigma_i^{\text{corr}}}\right)^2$$

**S5 — 殘差叠合度。** 比較 before／after 之 BAO 殘差均值與 RMS，並與 CC 殘差（獨立參考層）對照。判準：若修正後 BAO 殘差疊合 CC 殘差（均值同號、RMS 同量級），則原偏離可**完全**歸因幾何假定；若修正令殘差**變差**，則該修正假設被否證。

## 四、數值（現行 canon）

| 量 | 值 | 出處 |
|:---|:---|:-----|
| r_d^ΛCDM | 147.5 Mpc | 前設 |
| **r_d^IDCM（H₀ 標度）** | **136.95412591266015 Mpc** | `data/o18_full_closure.json` → `diagnostic_2_BAO_correction.rd_IDCM` |
| 修正因子 κ | 1.0770029673590504 | 同上 `correction_factor` |
| BAO χ² 修正前 | **9.106101232015867**（11 點，0.8278/dof） | 同上 `BAO_chi2_before` |
| BAO χ² 修正後 | **64.44195007055401**（11 點，5.858/dof） | 同上 `BAO_chi2_after` |
| CC χ²（參考） | 21.083482608506117（31 點，0.680/dof） | `diagnostic_1_Dapp.H_eff_chi2_CC` |
| BAO 殘差均值（前） | −0.057670204787308305 σ | `BAO_residual_orig_mean` |
| BAO 殘差 RMS（前） | 0.9098501990595569 σ | `BAO_residual_orig_rms` |
| BAO 殘差均值（後） | +2.178442460375579 σ | `BAO_residual_corr_mean` |
| BAO 殘差 RMS（後） | 2.4204047383285077 σ | `BAO_residual_corr_rms` |
| CC 殘差均值（參考） | +0.21672542213141371 σ | `CC_residual_mean` |
| CC 殘差 RMS（參考） | 0.8246892397805823 σ | `CC_residual_rms` |

**關鍵對比**：

| 層 | χ²/dof | 殘差均值 | 殘差 RMS |
|:--|:------:|:--------:|:--------:|
| BAO 未修正 | **0.8278** | −0.058σ | 0.910σ |
| BAO 修正後 | **5.858** | +2.178σ | 2.420σ |
| CC（獨立參考） | 0.680 | +0.217σ | 0.825σ |

## 五、驗證

| 檢查 | 方法 | 結果 |
|:----|:----|:----:|
| r_d^IDCM 算術 | 147.5×67.4/72.59 | ✅ 136.954126（逐位） |
| κ 算術 | 72.59/67.4 | ✅ 1.0770030 |
| χ² 前 | 獨立重算 11 點 | ✅ 9.106101 |
| χ² 後 | 獨立重算（含 σ 同步放大） | ✅ 64.441950 |
| σ 同步放大已實作 | 讀 `scripts/o18_full_closure.py` 修正段 | ✅ `H_err_bao_corrected = H_err * (RD_LCDM/RD_IDCM)` |
| 可重跑 | rc=0 | ✅ |

**獨立重算**：`/tmp/verify_o18_docs.py` 重建 BAO 子集並重算雙 χ²，與 JSON 逐位相同（Δ=0.000000）。

## 六、判詞與殘留

**判詞**：🟢 **BAO 無需 fiducial 修正**。未修正之 BAO χ²/dof = 0.8278（殘差均值 −0.058σ）已與零參數 IDCM 預測一致；施加 r_d 比例修正**令配合變差 7.1 倍**（χ² 9.1 → 64.4，殘差均值 −0.06σ → +2.18σ）⟹ 「BAO 偏離 = 純幾何假定」假設**被否證**。

**結構解讀**：BAO 與 CC 兩條獨立管線各自與 IDCM 零參數預測一致（χ²/dof 0.83 與 0.68），**交叉污染不存在**。BAO 之 H(z) 提取管線已足够 robust，不需本文假設嘅 r_d 標度律介入。

**殘留**：

| # | 項 | 狀態 | 歸屬 |
|:-:|:--|:----:|:-----|
| BF1 | r_d 之真實結構值未由 IDCM 導出（本檔只**檢定**「H₀ 標度」此一假設，判其不符） | 🟡 | 本 O 記錄；r_d 結構推導屬上游／BAO 專題（非本 O 範圍，未發 handoff：無明確 owner 前只記錄） |
| BF2 | 「r_d ∝ 1/H₀」係唯一試過之標度假設；其他標度律（∝1/H(z_d)、∝∫c_s/H dz）未試 | 🟡 | 本 O：**不可**因一個假設被否證而宣稱「BAO 完全無 fiducial bias」；正確表述為「H₀ 標度修正被否證，其餘標度律未測」 |
| BF3 | DESI 2024 之 r_d fiducial 與 BOSS DR12 未必同一值 | 🟡 | 本 O（殘留；本檔對全部 BAO 點用單一 κ，屬簡化） |

## 七、檔案索引（全路徑）

- 腳本：`scripts/o18_full_closure.py`（§DIAGNOSTIC 2）
- log：`logs/o18_full_closure.log` L19–L33
- 產物：`data/o18_full_closure.json` → `diagnostic_2_BAO_correction`
- 圖：`data/o18_4panel_diagnostic.png`（panel c：BAO 修正前後殘差 ＋ CC 參考）
- 交叉：`05_derivation_dapp_topology.md`（預測源）、`03_derivation_data_compilation.md`（樣本分層）