# O17: SN Ia 距離階梯第 2 Rung + Maser 第 3 Rung

## 問題陳述

完整距離階梯嘅 K_Chain 結構推導：第 2 Rung (SN Ia M_B) + 第 3 Rung (Maser 幾何偏移)。

## 核心發現

### ✅ 1. M_B 零點 (0.10%)
- M_B = -2.5·log(λ_sync·κ·N_d) - 12 = -19.272 (0.10% ✅)
- Cepheid 用 γ₁, SN Ia 用 N_d (全鏈耦合)

### ✅ 2. Maser 幾何偏移 (0.01%) — ★2026-12-25 更正：經驗閉合撤回 → 🔴（見文末附註）
- Maser = H₀_idcm × (1 + φ⁻¹/34) = 73.91 (0.01% ✅ — ★只對 raw 73.9 成立；PV-corrected 後失效)
- 34 = F₉ = N_d - 10 = 44 - (φ⁵-φ⁻⁵-1)（代數身份保留）

### ✅ 3. 四大校準統一閉合 (平均 0.01%) — ★2026-12-25：Maser 行撤回（錨點未 PV 修正）；餘三大不變
| 方法 | 偏移公式 | 偏差 |
|:----|:---------|:----:|
| TRGB | -κφ⁻¹ = -φ⁻¹/16 | 0.02% |
| Miras | +κφ⁻¹/4 = +φ⁻¹/64 | 0.01% |
| SH0ES | +φ⁻¹/100 | 0.00% |
| Maser | +φ⁻¹/F₉ = +φ⁻¹/34 | 0.01% ★撤回 |

### 🟡 4. Phillips 關係 — ★2026-12-28 重判：α 🔴 排除（DES 65.5σ）、β 🔴 3.87σ 張力、殘差失效（見 `01_derivation.md` §11）
- α = ε·φ⁻¹ = 0.096, β = 2φ = 3.236（★原判 🟡 作廢）

## 推導時序索引

| 序 | 時間 (HKT) | 檔案 | 內容 / 發現 | 驗證 |
|:-:|:----------|:-----|:------------|:----:|
| 1 | 2026-08-20 13:14 | `01_derivation.md` | SN Ia 第 2 Rung 推導：M_B = −2.5·log(λ_sync·κ·N_d) − 12 = −19.272（0.10% ✅）；Phillips α = εφ⁻¹ ≈ 0.096, β = 2φ = 3.236（🟡 ★2026-12-28 α 排除／β 張力） | — |
| 2 | 2026-08-20 13:14 | `scripts/01_verify.py` | M_B 零點 + Phillips + 距離階梯一體化驗證 | ✅ 6/6 |
| 3 | 2026-08-20 13:16 | `02_maser_closure.md` | Maser 第 3 Rung：φ⁻¹/34 = 1.818%，H₀ = 73.91（0.01% ✅ ★2026-12-25 撤回）；四大校準統一 | — |
| 4 | 2026-08-20 13:17 | `scripts/02_maser_closure.py` | Maser + 四大校準驗證（2026-09-11 修正 F₉ Binet 奇數項符號） | ✅ 5/5 |
| 5 | 2026-08-20 13:24 | `01_problem_record.md` | 本文件：問題記錄合併（2026-09-11 加本索引） | — |
| 6 | 2026-08-20 13:24 | `README.md` | 條目摘要 | — |
| 7 | 2026-12-25 06:14 | `03_o16_handoff_adjudication.md` | O16 上游更正（12-06 入站）：Maser H₀ 錨點 PV-corrected → Maser 經驗閉合撤回 🔴；M_B 不受影響 | ✅ scripts/03 7/7 |
| 8 | 2026-12-26 09:47 | `03_o16_handoff_adjudication.md` | O16 回執確認：獨立重算 4/4 全對（不取我方數字）；符號約定差異註明；無需行動 | ✅ 互證① |
| 9 | 2026-12-26 16:20 | `04_audit_verify.md` | 全鏈 audit-verify：4 支腳本、9 份文檔、數值／判詞／register 全檢 | ✅ scripts/04 |
| 10 | 2026-12-28 03:40 | `01_derivation.md` §11 | Phillips α/β 現代值重判（DES-SN5YR α=0.161±0.001、β=3.12±0.03；Pantheon+ 0.148±0.004、3.09±0.04）：α 🔴 65.5σ 排除；β 🔴 3.87σ 張力；殘差失效；ε=φ⁻¹/4 溯源為 O10 CMB 參數 | ✅ scripts/05 7/7 |

**驗證總計（2026-12-28 現算）：6/6 + 5/5 + 7/7 + 7/7 + 04 全鏈**

## 文檔 ↔ 腳本 ↔ 判詞索引（2026-12-26）

> 文檔編號按**推導次序**；`scripts/NN` 按**寫作時序**；兩者刻意唔綁死，故以此表對照。

| 文檔 | 推導內容 | 腳本 | 判詞 | 驗證 |
|:---|:---|:---|:---|:---:|
| `01_derivation.md` | 第 2 Rung：`M_B`、Phillips | `scripts/01_verify.py` | `M_B` 🟢 0.10%；Phillips 🔴（α 排除 65.5σ、β 3.87σ 張力；§11）| 6/6 |
| 追加 | Phillips α/β 現代值重判 | `scripts/05_phillips_modern_audit.py` | α 🔴 排除、β 🔴 張力、殘差失效 | 7/7 |
| `02_maser_closure.md` | 第 3 Rung：Maser、四大校準 | `scripts/02_maser_closure.py` | Maser 經驗 🔴 撤回；代數 🟡；三大校準 🟢 | 5/5 |
| `03_o16_handoff_adjudication.md` | 上游更正裁定（PV-corrected）| `scripts/03_maser_anchor_audit.py` | 接受更正；Maser 候選退場；`M_B` 不受影響 | 7/7 |
| `04_audit_verify.md` | 全鏈審計記錄 | `scripts/04_audit_verify.py` | 全鏈一致、零漂移 | 見報告 |

## 相關檔案
```
open_problems_fresh/o16_cepheid_pl/
main_problems/p8_h0_tension/
open_problems_fresh/o17_snia_phillips/02_maser_closure.md
open_problems_fresh/o17_snia_phillips/03_o16_handoff_adjudication.md
open_problems_fresh/o17_snia_phillips/scripts/03_maser_anchor_audit.py
```

## 開放問題
- 🟡 Phillips α 精確結構 (二次項)
- 🔴 Maser 經驗錨點（2026-12-25 撤回；見文末附註）

---

## 附註 (2026-12-25) — O16 入向 handoff 裁定：Maser H₀ 錨點上游更正

**入站**：2026-12-06T00:07:02 O16 `handed_off`（ref `o16_cepheid_pl/01_problem_record.md`）；來源 O186 docs/10 + scripts/08（8/8）：raw 73.9±3.0 未 PV 修正；PV-corrected 中位 70.8（69.7–71.6）。

**獨立重算**：`scripts/03_maser_anchor_audit.py`（7/7 PASS，mpmath dps=50）— 幾何 72.59 對 4 PV 值 max|z| = 1.112σ（相容）；候選 73.9095 4/4 較遠（max|z| = 1.619σ），2ΔlnL = +0.32…+1.39。

**判詞**：核心發現 #2 及 #3 之 Maser 行撤回 → 🔴（經驗候選退場）；代數身份 34 = F₉ = N_d − 10 保留；M_B 零點 (0.10%)、Phillips、TRGB/Miras/SH0ES 三大校準不受影響。**狀態**：🟢 已閉合 → 🟡 部分閉合。詳見 `03_o16_handoff_adjudication.md`。