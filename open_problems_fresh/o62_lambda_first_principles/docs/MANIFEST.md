# O62 scripts MANIFEST — 腳本 ↔ 產物 ↔ 文檔 對照

> 自動核對用：`scripts/70_audit_verify.py` A9 閘斷言每支 L1 在本檔出現。
> 生成日期 2026-12-17；分支說明見 `01_problem_record.md`。

## 分組

| 組 | 支數 | 範圍 |
|:---|:----:|:-----|
| L1 正典（期 1–7） | 12 | scripts/01–12（V_Λ 推導核心） |
| L1 正典（開放問題攻堅） | 10 | scripts/13–22 |
| L1 正典（Audit） | 1 | scripts/23 |
| L1 正典（三大目標） | 17 | scripts/24–40 |
| L1 正典（後續四項目） | 15 | scripts/41–55 |
| L1 正典（十期 SR 閉合） | 12 | scripts/56–67 |
| L1 正典（綜合驗證） | 1 | scripts/68 |
| L1 正典（入站 handoff 核實） | 1 | scripts/69 |
| 分層 L2 / L3 / AUDIT | 3 | scripts/l2_independent_verify.py · l3_doc_crosscheck.py · 70_audit_verify.py |

★ `scripts/oneoff/` 不存在 —— 本記錄全部探針已升為正典支（見下表 doc-only 欄）。

## 逐支對照

| 腳本 | 標題 | 產物 data | 驗核數 | 文檔節 |
|:-----|:-----|:----------|:------:|:-------|
| `01_kappa_prepotential.py` | O62 一期 01: 真 κ prepotential 掃描 — 搵「穩定點候選」 | `01_kappa_prepotential.json` | PASS | docs/01 §二-三 |
| `02_F_gamma.py` | O62 一期 02: F(γ) 精確閉合 — K_Chain 諧波 prepotential = 真空能 | `02_F_gamma.json` | PASS | docs/01 §一 |
| `03_F_gamma_structure.py` | O62 一期 03: F(γ) 精確結構 + 修正項候選審計 | `03_F_gamma_structure.json` | PASS | docs/01 §3.8 |
| `04_first_principles.py` | O62 一期 04: 第一性原理閉合 — V_Λ = F(γ) + 44 − F₈ − B | `04_first_principles.json` | PASS | docs/01 §二 |
| `05_projection_tstar.py` | O62 一期 05: 投影算子 P̂ → Kähler VEV t* 機制 | `05_projection_tstar.json` | PASS | docs/01 §3.3 |
| `06_rownorm_relation.py` | O62 一期 06: row-norm = f(γ_n) 精確關係 + 統計力學 | `06_rownorm_relation.json` | PASS | docs/01 §3.5-3.6 |
| `07_gvw_tstar.py` | O62 二期 07: GVW 通量鎖定 t* 求解 | `07_gvw_tstar.json` | PASS | docs/01 §3.4 |
| `08_block_decomp.py` | O62 三期 08: F(γ) block 分解 + 閉合形式 | `08_block_decomp.json` | PASS | docs/01 §3.7 |
| `09_dual_chain.py` | O62 三期 09: 對偶鏈 88-site + 真空能 — Σγ_even/odd 結構 | `09_dual_chain.json` | PASS | docs/01 §3.1 |
| `10_final_verification.py` | O62 四期 10: 最終驗證 — 第一性原理閉合 + 統計顯著性 | `10_final_verification.json` | PASS | docs/01 §七b |
| `11_audit_independent.py` | O62 AUDIT 01: 獨立重算 — 從零開始 (唔用任何舊 code) | `—（audit 類·只印 stdout）` | PASS | docs/01 §七b |
| `12_audit_traceability.py` | O62 AUDIT 02: docs traceability 檢查 | `—（audit 類·只印 stdout）` | PASS | docs/01 §七b |
| `13_rem_exact.py` | O62 五期 13: 開放問題 1 — F(γ)−264 精確閉合形式 (高精度) | `13_rem_exact.json` | PASS | docs/01 §7c 問題1 |
| `14_rem_pslq.py` | O62 五期 14: rem 高精度 PSLQ 搜索 | `14_rem_pslq.json` | PASS | docs/01 §7c 問題1 |
| `15_uniform_point.py` | O62 五期 15: rem 結構身份 — 均勻點 + PSLQ | `15_uniform_point.json` | 誠實❌ | docs/01 §7c 問題1 |
| `16_sigma_kappa.py` | O62 五期 16: Σκ 身份 + rem 系統搜索 | `16_sigma_kappa.json` | 誠實❌ | docs/01 §7c 問題1 |
| `17_block_structure.py` | O62 五期 17: κ block 矩陣結構 — 搵 264 嘅來源 | `17_block_structure.json` | PASS | docs/01 §7c 問題1 |
| `18_block_avg.py` | O62 五期 18: Block 平均 F + cytools κ 對照 + rem 精確化 | `18_block_avg.json` | 誠實❌ | docs/01 §7c 問題1 |
| `19_correction_mechanism.py` | O62 六期 19: 開放問題 2 — 19 修正項嘅 D-term/量子機制 | `19_correction_mechanism.json` | PASS | docs/01 §7c 問題2 |
| `20_stability.py` | O62 六期 20: 開放問題 3 — γ VEV 動態穩定性 (Kähler cone + Hessian) | `20_stability.json` | 誠實❌ | docs/01 §7c 問題3 |
| `21_stability_deep.py` | O62 六期 21: γ VEV 穩定性深入 — 修正 + 對照 | `21_stability_deep.json` | 誠實❌ | docs/01 §7c 問題3 |
| `22_o57_relation.py` | O62 六期 22: 開放問題 4 — O57 公式關係閉合 | `22_o57_relation.json` | PASS | docs/01 §7c 問題4 |
| `23_final_audit.py` | O62 七期 23: 最終完整 Audit — 所有開放問題成果核對 | `23_final_audit.json` | PASS | docs/01 §七b |
| `24_sr_ideal.py` | O62 八期 24: 目標一 — SR 理想消去定理 (第一性原理) | `24_sr_ideal.json` | 誠實❌ | docs/02 §一 |
| `25_554_search.py` | O62 八期 25: SR 消去定理深入 — 搵 554 + 有cone但κ=0 結構 | `25_554_search.json` | 誠實❌ | docs/02 §二 |
| `26_co_simplex.py` | O62 八期 26: Co-simplex 消去定理 (正確定義!) | `26_co_simplex.json` | 誠實❌ | docs/02 §一 |
| `27_cosimplex_full.py` | O62 八期 27: Co-simplex 消去定理 — O58 正確定義 (i≤j≤k) | `27_cosimplex_full.json` | PASS | docs/02 §一 |
| `28_toric_kappa.py` | O62 八期 28: Toric 三重相交公式 — 從 cone 體積推導 κ | `28_toric_kappa.json` | 誠實❌ | docs/02 §五 |
| `29_chow_ring.py` | O62 八期 29: Chow Ring 證明 — 554 消去 = SR + linear relations | `29_chow_ring.json` | 誠實❌ | docs/02 §四 |
| `30_cancellation.py` | O62 八期 30: 554 消去最終證明 — star 分解 + 支撐分析 | `30_cancellation.json` | PASS | docs/02 §一 |
| `31_glsm.py` | O62 八期 31: 目標二 — GLSM 真空流形 7+29=36 | `31_glsm.json` | 誠實❌ | docs/03 §一 |
| `32_glsm_deep.py` | O62 八期 32: GLSM 深入 — 7+29=36 結構 | `32_glsm_deep.json` | PASS | docs/03 §一 |
| `33_kahler_cone.py` | O62 八期 33: Kähler cone 分析 — 7+29=36 嘅幾何來源 | `33_kahler_cone.json` | PASS | docs/03 §二 |
| `34_structure.py` | O62 八期 34: 7+29=36 頂點/內部點結構分析 | `34_structure.json` | PASS | docs/03 §四 |
| `35_partition.py` | O62 八期 35: 7+29=36 分割驗證 ★★★ | `35_partition.json` | 誠實❌ | docs/03 §二 |
| `36_partition_final.py` | O62 八期 36: 7+29=36 最終驗證 ★★★ | `36_partition_final.json` | PASS | docs/03 §三 |
| `37_batyrev_45.py` | O62 八期 37: 目標三 — Batyrev 極限 45 + 1D K-Chain | `37_batyrev_45.json` | PASS | docs/04 §一 |
| `38_dual.py` | O62 八期 38: Dual Polytope + 45 精確身份 | `—（facet 需 PALP — known limit 🟡）` | known-limit | docs/04 §五 |
| `39_45_closure.py` | O62 八期 39: 目標三 — 45 = N_d+1 閉合 + Canonical 極限 | `39_45_closure.json` | PASS | docs/04 §二 |
| `40_three_targets_audit.py` | O62 八期 40: 三大目標最終 Audit | `40_three_targets_audit.json` | PASS | docs/04 §三 |
| `41_sr_pairs.py` | O62 九期 41: SR pairs 484 vs 912 定義核對 | `41_sr_pairs.json` | PASS | docs/05 §項目4 |
| `42_sr_deep.py` | O62 九期 42: SR pairs 深入 — 25 anomaly + active 篩選 | `42_sr_deep.json` | PASS | docs/05 §項目4 |
| `43_sr_face.py` | O62 九期 43: SR pairs 最終 — face-based 定義 | `43_sr_face.json` | PASS | docs/05 §項目4 |
| `44_anomaly.py` | O62 九期 44: 25 anomaly — 邊界 edge 假設 | `44_anomaly.json` | PASS | docs/05 §項目4 |
| `45_true_anomaly.py` | O62 九期 45: 真正 anomaly — 有共同 edge 但 sage 列 SR | `45_true_anomaly.json` | PASS | docs/05 §項目4 |
| `46_dual.py` | O62 九期 46: 項目 2 — Dual polytope Δ* + mirror h12=98 驗證 | `46_dual.json` | PASS | docs/05 §項目2 |
| `47_dual_deep.py` | O62 九期 47: Dual 深入 — M:48 N:85 + mirror 驗證 | `47_dual_deep.json` | PASS | docs/05 §項目2 |
| `48_chow.py` | O62 九期 48: 項目 1 — Chow ring 驗證 (cytools intersection) | `48_chow.json` | PASS | docs/05 §項目1 |
| `49_chow_proof.py` | O62 九期 49: 項目 1 — Chow ring 嚴格證明 (線性關係 + SR 消去) | `49_chow_proof.json` | 誠實❌ | docs/05 §項目1 |
| `50_cancellation_final.py` | O62 九期 50: 真正消去機制 — co-simplex 必要條件 (修正) | `50_cancellation_final.json` | PASS | docs/05 §項目1 |
| `51_5020_check.py` | O62 九期 51: 項目 3 — 5020 個 (36,98) polytope 對照 | `—（一次性偵察 probe·已被 52 取代 (doc-only)）` | PASS | docs/05 §項目3 |
| `52_5020.py` | O62 九期 52: all_36_98.poly 完整解析 + 對照 | `52_5020.json` | PASS | docs/05 §項目3 |
| `53_mn.py` | O62 九期 53: 48/85 專屬性 — 6 頂點 vs 其他 + 完整 5020 | `53_mn.json` | PASS | docs/05 §項目3 |
| `54_mn133.py` | O62 九期 54: M+N = 133 鏡像序列驗證 ★★★ | `54_mn133.json` | PASS | docs/05 §項目3 |
| `55_final_audit.py` | O62 九期 55: 最終 Audit — 四項目成果獨立重算 | `55_final_audit.json` | PASS | docs/05 統一 |
| `56_anomaly_edge.py` | O62 十期 56: 25 anomaly 深入 — edge 結構分析 | `56_anomaly_edge.json` | PASS | docs/06 §25 Anomaly |
| `57_point36.py` | O62 十期 57: point 36 身份 + 真正 anomaly 修正 | `57_point36.json` | PASS | docs/06 §25 Anomaly |
| `58_p36_vs_p8.py` | O62 十期 58: point 36 vs point 8 — L₇ divisor 身份 | `58_p36_vs_p8.json` | PASS | docs/06 §25 Anomaly |
| `59_true_anomaly25.py` | O62 十期 59: 真正 25 anomaly — 唔涉 point 36 | `59_true_anomaly25.json` | PASS | docs/06 §25 Anomaly |
| `60_two_same.py` | O62 十期 60: anomaly = 兩同相交零? 驗證 | `60_two_same.json` | 誠實❌ | docs/06 §真正消去 |
| `61_sr_def.py` | O62 十期 61: SR = 冇共同 2D face? 最終定義測試 | `61_sr_def.json` | PASS | docs/06 §SR Ideal |
| `62_div0.py` | O62 十期 62: anomaly 共同 simplex 含 div0? 驗證 | `62_div0.json` | PASS | docs/06 §25 Anomaly |
| `63_star_dist.py` | O62 十期 63: anomaly 真特徵 — star-cone 結構 | `63_star_dist.json` | PASS | docs/06 §25 Anomaly |
| `64_cytools_sr.py` | O62 十期 64: anomaly — cone face 結構最終測試 | `64_cytools_sr.json` | PASS | docs/06 §SR Ideal |
| `65_cytools_full.py` | O62 十期 65: cytools 權威 SR ideal 完整對照 ★★★ | `65_cytools_full.json` | PASS | docs/06 §SR Ideal |
| `66_ternary.py` | O62 十期 66: 34 個 3-ary generators ↔ 554 零 最終閉合 ★★★ | `66_ternary.json` | PASS | docs/06 §SR Ideal |
| `67_sr_closure.py` | O62 十期 67: SR ideal 完整閉合 Audit ★★★ | `67_sr_closure.json` | PASS | docs/06 §SR Ideal |
| `68_final_verify_all.py` | O62 最終綜合驗證 — 獨立重算所有核心發現 (2026-08-24) | `—（最終綜合驗證·只印 stdout）` | PASS | docs/01 §七b |
| `69_handoff_verify.py` | O62 十一期 69: 入站 Handoff 逐條核實 (2026-12-17) | `69_handoff_verify.json` | PASS | 01_problem_record §十一期（HF1-HF6） |
| `70_audit_verify.py` | O62 AUDIT — 全鏈審計器 (idcm-audit-verify 相容) | `—` | PASS | 01_problem_record §審計水位 |
| `71_glsm_dterm.py` | O62 十一期 71: GLSM D-term 場方程 + 自由度凍結計數 | `71_glsm_dterm.json` | 誠實❌(1) | docs/07 §GLSM 維度帳 |
| `72_div0_div8.py` | O62 十一期 72: div0/div8 真正關係 + 8 residual U(1) | `72_div0_div8.json` | PASS | docs/07 §div0/div8 |
| `73_phase11_audit.py` | O62 十一期 73: 綜合 Audit — 目標二完整閉合 (17/17) | `73_phase11_audit.json` | PASS | docs/07 §狀態總結 |
| `74_h11_first_principles.py` | O62 十二期 74: A6 — h11 = 2F₈−B−2 = 2B²+B 第一性原理 (20/20) | `74_h11_first_principles.json` | PASS | docs/08 §主推導鏈 |
| `75_nd_l5_chain.py` | O62 十二期 75: N_d = B·L₅ 同 h11 = N_d−2B 最簡鏈 (20/20) | `75_nd_l5_chain.json` | PASS | docs/08 §交叉驗證 |

## 分層驗證鏈

| 層 | 檔 | 內容 | 水位 |
|:--:|:---|:-----|:-----|
| L1 | `scripts/[0-9][0-9]_*.py` | 75 支分析/解算 | 雙跑 identical（7 支 cytools 非確定性豁免） |
| L2 | `scripts/l2_independent_verify.py` | 獨立重推導（禁 import L1·禁讀 docs） | 28/28 IDENT, 91 keys |
| L3 | `scripts/l3_doc_crosscheck.py` | 唯讀 doc 審計（期望值只由 L2） | 36/36 claims, 8/9 docs（MANIFEST 為索引檔無 claim） |
| AUDIT | `scripts/70_audit_verify.py` | 12 道閘全鏈審計 | 見 audit_results.json |

## 已知限制（誠實聲明）

1. `38_dual.py` — facet 計算需 PALP/CYTools 完整 facet API，現時 `ValueError: zero-size array`；`docs/04 §五` 已記 🟡。M/N=48/85 及 mirror 驗證由 `46/47` 補足（cytools polar_polytope）。
2. **誠實 ❌ 腳本 14 支**（15/16/18/20/21/24/25/26/28/29/31/35/49/60）：exit 1 係**正確行為**，記錄被否證嘅假設。詳見各腳本 docstring。
3. `51_5020_check.py` — 一次性偵察 probe，無 JSON，已被 `52_5020.py` 取代；保留作時序證據（append-only 不刪）。
4. `data/*.npy` 大檔不入記錄；`P_fixed_v2.npy` 於 `main_problems/p15_early_derivations/data/`（scripts/05,06 已修路徑指此）。
