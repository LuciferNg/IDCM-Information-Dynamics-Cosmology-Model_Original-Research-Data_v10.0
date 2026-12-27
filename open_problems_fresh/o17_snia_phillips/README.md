# O17 — SN Ia 距離階梯第 2 Rung + Maser 第 3 Rung

## 狀態: 部分閉合（2026-12-26）

完整距離階梯嘅 K_Chain 結構推導：第 2 Rung（SN Ia 峰值光度 `M_B` 零點 + Phillips 關係）＋ 第 3 Rung（Maser 幾何偏移），並將 H₀ 校準偏移統一至結構家族。

第 2 Rung 已閉合（`M_B = −19.2724`，觀測 `−19.253±0.027`，0.10%）。第 3 Rung 之 Maser 候選 `φ⁻¹/34 = 73.9095` 原本對 P20 raw `73.9±3.0` 命中 0.01%；2026-12-25 接 O16／O186 上游更正：raw 值未修正 peculiar velocity，PV-corrected 中位 70.8，候選 4/4 較幾何 72.59 更遠，故經驗閉合撤回（代數 `34 = F₉ = N_d − 10` 保留）。三大恆星校準（TRGB／Miras／SH0ES）不受影響。

Phillips 關係原式（`α = εφ⁻¹ = φ⁻²/4`、`β = 2φ`）以 DES-SN5YR 2024 精確值（`α=0.161±0.001`、`β=3.12±0.03`）重判：α **65.5σ 排除**、β **3.87σ 張力**、殘差 claim 失效（`01_derivation.md` §11）。

## 檔案

| 檔案 | 描述 | 狀態 |
|:----|:-----|:-----|
| `problem_start.md` | 問題入口（原始陳述、閉合對照、殘留） | 部分閉合 |
| `SESSION_START.md` | Session 路由入口（先讀 3 份、禁區） | 部分閉合 |
| `01_problem_record.md` | 問題記錄 + 推導時序 + 文檔索引 | 部分閉合 |
| `01_derivation.md` | 第 2 Rung 推導（M_B、Phillips；前設／判詞／檔案索引／§11 重判） | 閉合（M_B）；Phillips 原式排除 |
| `02_maser_closure.md` | 第 3 Rung 推導（Maser、四大校準；含撤回附註） | Maser 撤回；三大校準閉合 |
| `03_o16_handoff_adjudication.md` | O16 入向 handoff 裁定（2026-12-25） | 已處理 |
| `04_audit_verify.md` | 全鏈 audit-verify 記錄（2026-12-26） | 全綠 |
| `final_result.md` | 結論摘要（≤25 行） | 部分閉合 |
| `scripts/01_verify.py` | 第 2 Rung 驗證 | 6/6 |
| `scripts/02_maser_closure.py` | 第 3 Rung + 四大校準驗證 | 5/5 |
| `scripts/03_maser_anchor_audit.py` | Maser 錨點獨立重算 | 7/7 |
| `scripts/05_phillips_modern_audit.py` | Phillips α/β 現代值重判 | 7/7 |
| `scripts/04_audit_verify.py` | 全鏈 audit-verify | 見 `04_audit_verify.md` |

## 依賴

上游：O73（`ω_ring=72.59`, `λ_sync=πR_world/44`）→ O16（Cepheid PL，第 1 Rung）→ **O17**。
相關：O186（TRGB/Miras 校準家族；原 O17 duplicate，2026-10-04 搬移）｜P8（H₀ 張力帳本）。

## 註冊

pid `O17`（v10.0）— `state=partial`, `verdict=partial`（2026-12-25 `progress`）。