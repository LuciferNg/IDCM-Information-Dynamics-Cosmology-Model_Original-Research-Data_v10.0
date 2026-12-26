# O18 — 問題起始狀態 (problem_start)

**狀態**: 🟡 主判詞存活（新律重算後）｜🔴 R14 已撤回．R15 新開放（本檔為問題入口；時序索引見 `01_problem_record.md`）

**PID**: v10.0/O18 ｜ **建立**: 2026-08-20 ｜ **最後同步**: 2026-12-26 ｜ **⚠ 2026-12-26 伸長律作廢重算**

---

## 一、問題陳述（原始）

H_eff(z) 高 z 極限：IDCM 預測 H_eff(z) ∝ (1+z)^1.0（投影距離幾何），ΛCDM 預測 (1+z)^1.5（膨脹歷史）。呢個係**高 z 分辨預測** —— 現有數據夠唔夠分辨？

（起始 prompt：`SESSION_START.md`「啟動 Prompt」— 收 H(z) 目錄（cosmographic／透鏡時延／BAO）、擬合 log(H) vs log(1+z) 斜率、判 1.0 vs 1.5）

### 起始時嘅已知事實

| 量 | 值 | 來源 |
|:---|:---|:-----|
| H_eff(0.03) | 73.13 km/s/Mpc（0.12% ✅） | O2 推導 |
| H_eff(0.1) | 74.8（預測，未驗） | 起始 session |
| H_eff(0.5) | 90.4（預測，未驗） | 起始 session |
| IDCM 斜率 | (1+z)^1.0 | 投影幾何 |
| ΛCDM 斜率 | (1+z)^1.5 | 膨脹歷史 |

**起始缺口**：① 無 H(z) 編譯集；② 無斜率擬合；③ 未知現有數據能否分辨 1.0 vs 1.5；④ H_eff(0.1)／H_eff(0.5) 之預測值未經任何數據檢定；⑤ 「∝ (1+z)^1.0」係結構推導抑或冪律近似，未分開。

---

## 二、閉合結果（對照起始缺口）

```
ℓ(z) = log₄(1+z)                       （純拓撲映射，0 參數）
D_A(ℓ) = R(1 − 4^{−ℓ})·E(ℓ)             （原式 D_app 即 E_old = 1+2φ⁻¹ℓ）
【現行正典 E】E(ℓ) = 1 + ℓ + (⟨sec⟩_{1..K(z)} − 1)(1 − 4^{−6ℓ})，K(z)=nint(7(3+z/17))
H_eff(z) = c/(dD_A/dz)                 （0 參數）
⟹ 舊律：χ²/dof = 0.651837（E_old，已作廢律）
⟹ 新律：χ²/dof = 0.896377（現行正典，仍 <1 ⟹ 判詞存活）
⟹ 斜率 α_OBS = 0.969 ± 0.039 ：IDCM(1.0) 0.78σ；ΛCDM(1.5) 13.50σ 排除（⚑ 此句只可作描述，非證成）
```

| 起始缺口 | 閉合結果 | 判定 |
|:---|:---|:-----|
| ① 無編譯集 | 47 點（CC 31 ＋ BAO 11 ＋ LENS 5），z ∈ [0.07, 2.33] | 🟢 建立 |
| ② 無斜率擬合 | α_OBS = 0.96923 ± 0.03931（χ²/dof 0.67, dof 45） | 🟢 |
| ③ 能否分辨 1.0 vs 1.5 | ΛCDM 排除 **13.50σ**（p < 1e−4） | 🟢 已分辨 |
| ④ H_eff(0.1)／(0.5) 未驗 | 舊律 74.8067／90.3688（**已作廢**）；新律 **71.2637／91.1277**；H_eff(0)=72.5900 兩律皆 EXACT | 🟡 已重算 |
| ⑤ 結構抑或近似 | H_eff **非幂律**（舊律 α_local 0.281→1.070；新律 0.28→**1.128**）；ℓ→∞ 極限才趨 1.0 | 🟡 已分開 |

**核心閉合（現行正典，`10_derivation_o169_law_recompute.md`）**：新律 `E(ℓ) = 1 + ℓ + (⟨sec⟩_{1..K(z)} − 1)(1 − 4^{−6ℓ})` 下，D_A(ℓ) **零自由參數**直算 47 點 H(z)：χ²/dof = **0.896377**（CC 0.4930／BAO 2.3675／LENS 0.1609）。**此為本 O 唯一具證偽力之結果**。

**⚠ 已撤回**：原「H_eff(0.03) = 73.1273 vs SH0ES 73.04 之 0.12% 閉合」係**舊律假象**（新律 71.3036，SH0ES −2.4%）⟹ R14。2 參數幂律擬合只作交叉診斷，其「與 1.0 在 0.78σ 一致」不可作證成句（見 `09`、`10` §4.4）。

**下游**：無（本 O 為終端檢定，不派生新 O）
**上游**：O2（H_eff(0.03) = 73.13 閉合值；D_app(ℓ) 結構式；N_d = 44；φ⁻¹ 投影常數）

---

## 三、驗證與文檔（最新 2026-12-26）

- 驗證：`scripts/02_audit_verify.py`（A 覆蓋 ＋ B 七段 ＋ C 漂移 ＋ D 決定性 ＋ E handoff ＋ F 零參數）
- **新律重算（現行正典）**：`scripts/03_new_law_recompute.py`（三律並列，**27/27 PASS**）· log `logs/03_new_law_recompute.log` · 產物 `data/03_new_law_recompute.json`
- 原 5 診斷（舊律，歷史）：`scripts/o18_full_closure.py` · `scripts/01_hz_compilation.py` · log `logs/o18_full_closure.log` · `logs/01_hz_compilation.log`
- 產物：`data/o18_full_closure.json` · `data/hz_results.json` · `data/o18_4panel_diagnostic.png` · `data/hz_slope_fit.png`
- 推導文檔（八份，七段結構）：`03_derivation_data_compilation.md` · `04_derivation_slope_fit.md` · `05_derivation_dapp_topology.md`（❗已作廢律）· `06_derivation_bao_fiducial.md`（❗）· `07_derivation_boundary_locks.md`（❗）· `08_derivation_cc_envelope.md`（不受影響）· `09_derivation_powerlaw_summary.md`（❗＋口徑更正）· **`10_derivation_o169_law_recompute.md`（新正典）**
- 結果全文：`final_result.md` · `02_closure_record.md`（＋§更正附註）
- 幽靈 handoff 處理：`SESSION_START.md` §O169 修正點 → §處理狀況
- 四件套：`problem_start.md` · `SESSION_START.md` · `README.md` · `final_result.md`
- register：incoming 0、待承接 **0**（幽靈 handoff 已補登錄 ＋ 回執）

---

## 四、殘留現況（2026-12-26）

| # | 項 | 判定 | 歸屬 |
|:-:|:--|:--|:--|
| R1 | z>1 斜率 α = 0.750 ± 0.191（−1.31σ） | 🟡 小樣本漲落（11 點、誤差 15–30%） | 本 O（待 JWST 級 CC 數據） |
| R2 | ℓ(z) = log₄(1+z) 之「1+z = 4^ℓ」映射屬半公設（由節點數 4^ℓ 推得，未由第一原理導出） | 🟡 結構缺口 | 本 O 記錄（上游 O2 鏈） |
| R3 | 「凹 ⇒ α 下偏」只作定性方向解釋，無定量預測 | 🟡 | 本 O（下一步：ℓ∈[0.5,1.0] 局部幂律展開） |
| R4 | CC ±5% 包絡使落 IDCM 窗比例降至 59.4%（原 95.4%）；>8σ 排除率僅 0.05%（單靠 CC） | 🟡 鑑別力敏感度 | 本 O（13.5σ 來自三層合併，非 CC 單獨） |
| R5 | 只做冪疊包絡，未做同號偏移最壞情況 | 🟡 | 本 O |
| R6 | r_d 結構值未由 IDCM 導出；BAO fiducial 只測過「∝1/H₀」一種標度律 | 🟡 | 本 O 記錄（BAO 專題） |
| R7 | 低 z 三點 H_obs 全部低於 H_pred（−0.26, −0.26, −0.46σ，同號） | 🟡 | 本 O（3 點未達顯著，待查） |
| R8 | `01_hz_compilation.py` 子集 print 標籤誤植（`log₁₀(1+z)` 標成 `z=`）；分辨力分析印「Need ~3 data points」邏輯缺陷 | ⚪ 已附註（不影響判詞） | 本 O（原文不改，append-only） |
| R9 | LENS 層僅 5 點 | 🟡 | 本 O（殘留，統計限制） |
| R10 | H_eff(0) = 72.59 之「精確還原」屬恆等還原（R_H ≡ c/H₀），無獨立信息 | ⚪ 誠實邊界 | 本 O |
| R11 | **幂律摘要統計量張力（雙口徑）**：舊律 α_struct = 0.87861 ± 0.03931（觀測 H 權重）vs α_data = 0.96923 ± 0.03931 ⟹ Δ = **+0.09062 = +2.305σ**（數據較陡）；**新律 α_WIN = 1.05129 ⟹ Δ = −0.08206 = −2.088σ**（數據較平）⟹ **方向依律而變，非穩定物理信號** | 🔴 **新開放** | 本 O（`09_derivation_powerlaw_summary.md` PS1 ＋ `10_derivation_o169_law_recompute.md` NL3） |
| R12 | 「凹凸 ⇒ α 下偏」初稿解釋**已撤回**：舊律實算 z>1 之 α_local = **+1.009**（高於 1.0），方向相反 | 🔴 已撤回（不影響主判詞） | 本 O（`07_derivation_boundary_locks.md` BL3） |
| **R13** | **伸長律作廢重算（幽靈 handoff 2026-09-15）**：47 點零參數 χ²/dof 由 0.651837 → **0.896377**（仍 <1，判詞存活） | 🟡 已重算 | 本 O（`10_derivation_o169_law_recompute.md` 判詞 P2） |
| **R14** | **原「H_eff(0.03) vs SH0ES +0.12% 閉合」係舊律假象，已撤回**；新律 H_eff(0.03) = 71.3036（SH0ES −2.4%） | 🔴 **已撤回** | 本 O 記錄；SH0ES 之 IDCM 解釋屬 O73/h0_tension（**不擅自跨主題處理**） |
| **R15** | **新律下 BAO 層 χ²/dof = 2.368**（舊律 0.828）— 系統性高出 BAO H(z) | 🔴 **新開放** | 本 O（NL1；未判係律問題抑或 BAO fiducial 污染） |
| **R16** | 上游 ⟨sec⟩ 兩讀法並存：mean(1/cos) = 1.131805 vs 1/⟨v_g⟩ = K/Σcos = 1.119114，差 +1.13% | 🟡 上游符號不一致 | O169（本 O 只記錄不裁決） |