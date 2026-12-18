# P1 — p1_bbn（BBN 元素豐度）

## 狀態: 部分閉合（階段性 closeout 2026-11-04；O163 判詞 2026-11-06）

以 IDCM 結構框架解釋輕元素豐度（n/p、Y_p、D/H、³He/H、⁷Li/H、η_B），零自由參數。
結構核心已閉合：n/p = γ₇/γ₂₀、Y_p = 2(n/p)/(1+n/p)、Ω_b = 3/60 = N_gen/60（本體：
rank P_κ = 3；能量對應 1.42% 級近似，3 嘅地位 = 觀測輸入 η_B）、η_B = 6.2116e-10、
⁷Li/H = η_B·2ε(1−ε)、³He/H = φ⁻²·D/H。Ω_m:Ω_Λ = 19:41 係零參數精確預言（0.43%/0.20%）。

主項目保持開放 = 觀測等待：Ω_b h² = 0.0227186 對 Planck baseline 為 +2.32σ，
但同一預言跨通道 −1.07σ 至 +2.72σ（O163 docs/17 判「通道依賴標籤」）；
終極判死前提為 Planck 偏振效率校準，非等待更大望遠鏡。

## 檔案

| 檔案 | 描述 | 狀態 |
|:----|:-----|:----:|
| `01_problem_record.md` | 問題陳述 + 已確立結構 + 狀態追蹤 | 全部閉合 |
| `03_first_results.md` | 首推結果 + O73 判定更正註 | 全部閉合 |
| `04_li7_suppression.md` | ⁷Li 結構抑制 + 2ε 機制（O15 吸收） | 全部閉合 |
| `06_complete_record.md` | 完整研究記錄 + T1-T7 測試總覽 | 全部閉合 |
| `08_omegab_direct.md` | Ω_b 直接推導 + 舊值作廢表 | 全部閉合 |
| `09_summary.md` | BBN 總結報告（O5-1/O5-3 判定後） | 全部閉合 |
| `10_residual_resolution.md` | 殘留問題推導與修正（R1-R6） | 全部閉合 |
| `11_o163_handoff_absorption.md` | O163 docs/17 判詞吸收 + 全鏈重算 | 全部閉合 |
| `final_result.md` | 結論摘要（RESULT_TEMPLATE 格式） | 全部閉合 |
| `SESSION_START.md` | 起手式 + 重驗/審計記錄 | 部分閉合 |
| `scripts/` | 02 η_B 結構鏈、04 ⁷Li 抑制、07 ³He/Ω_b | 全部閉合 |
| `audit/` | L1 重跑、L2 獨立重算、L3 doc-claim 對賬 | 全部閉合 |
| `docs/12_audit_verify.md` | Audit-Verify 記錄（四數） | 全部閉合 |
| `docs/13_o163_omega_b_status.md` | O163 docs/25/28/34 判詞吸收（Ω_b 地位） | 全部閉合 |

## 依賴

O13（n/p = γ₇/γ₂₀、D/H −φ 冪律）、O15（⁷Li 線性 η_B、2ε 管道）、
O163（Ω_b = N_gen/60）、O215/O73（Ω_b 版本裁定、H₀ 結構強制）。

## 註冊

pid `P1`（legacy alias `bbn`；2026-10-20 大寫化合併）