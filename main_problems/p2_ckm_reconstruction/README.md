# P2 — p2_ckm_reconstruction（CKM 夸克混合矩陣）

## 狀態: 🟢 已閉合（2026-09-09 P1–P7 全 ✅ / 2026-11-07 全鏈 audit-verify 完成）

從 88-site 對偶鏈譜（γ_k = 4sin²(kπ/176)）與樹扇區（T̂ 轉移矩陣, K_tree = 33）
零自由參數重建夸克/中微子混合：CKM 9/9 元素 <1%（δ_CKM = 66.399960° 1e-9）、
PMNS 閉合集（θ₁₂ 0.04% / θ₂₃@55 0.003% / θ₁₃ 0.56% / δ = 230° EXACT, J_CP 0.49%）、
P7 tanβ = N_gen³+B/L₅ = 301/11（0.004%）+ H_Higgs 直和身份閉合。

殘留：θ₂₃@55 已升級 **🟢 結構層閉合**（55 = N(2N_gen,L₄) = 2B·L₄−1 = F₁₀ 恆等式導出，全塔唯一結構解 (6,7) — docs/12）；m_t/m_b 已 **Handoff O64**；餘 1 個 🟡 = home=(a+1)(b+1)−1 算子起源（**已 Handoff O155**，docs/14）。

## 檔案

| 檔案 | 描述 | 狀態 |
|:----|:-----|:----:|
| `00_Master_Theorem.md` | T1–T13 定理鏈 + 誠實邊界 | 閉合 |
| `01_problem_record.md` | 問題陳述 + 推導時序索引 rows 1–49 | 閉合 |
| `SESSION_START.md` | 起手式 + 全鏈 audit 記錄 | 閉合 |
| `final_result.md` | 結論摘要（RESULT_TEMPLATE） | 閉合 |
| `docs/01–08` | 推導歷史（08-14 → 09-07，含失敗分支記錄） | 歷史 |
| `docs/09_pmns_wfield_flavor_20260907.md` | 主推導 §16–28（PMNS W-field + P7 幾何生成） | 閉合 |
| `docs/10_h_higgs_identity_20260909.md` | H_Higgs 直和物理身份（T13） | 閉合 |
| `docs/11_p2_audit_verify_20261107.md` | 全鏈 audit-verify（70 腳本重跑 + 零漂移） | 閉合 |
| `docs/12–14` | 殘留攻堅：55-home 恆等式 / θ₂₃ 結構分解 / CRT 檢驗 | 閉合 |
| `docs/15_stage_closeout_20261107.md` | **階段性 Closeout（四數 + verdict partial）** | 閉合 |
| `docs/16_closeout_audit_r2_20261108.md` | **Closeout 後第二輪 audit-verify（8 項全鏈）** | 閉合 |
| `scripts/` | 計算腳本（70 檔，全部可重跑 exit=0） | 閉合 |
| `data/` | 數據（59 檔，含上游 d_tensor_positive.npy） | 閉合 |
| `_backup_pathfix_20261107_155526/` | 2026-11-07 路徑修正前腳本備份 | 備份 |

## 依賴

O34（88-site 奇偶分解）→ O35（拍頻→質量）→ O53（CY₃ 36,98）→
O142（T̂ 矩陣元）→ O149（拍頻/群速度）→ O155/O156（閉環交接）→ P2 → O136（夸克質量譜）

## 註冊

pid `P2`（legacy alias `ckm_reconstruction`；2026-10-20 大寫化合併）

## 重現

```bash
cd main_problems/p2_ckm_reconstruction && export PYTHONDONTWRITEBYTECODE=1
/usr/bin/python3 scripts/63_audit_independent.py   # 96/96
/usr/bin/python3 scripts/69_audit_round2.py        # 66/66
/usr/bin/python3 scripts/70_h_higgs_identity.py    # 10/10
```