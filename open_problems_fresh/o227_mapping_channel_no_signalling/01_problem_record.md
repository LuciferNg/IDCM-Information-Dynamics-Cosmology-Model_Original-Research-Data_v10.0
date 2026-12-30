# O227 — 連接通道：對映表、無信號與糾纏熵（Mapping Channel / No-Signalling）

<!-- registry
pid:     O227
title:   連接通道：對映表、無信號與糾纏熵（Mapping Channel / No-Signalling）
state:   partial
verdict: partial
flags:   -
owner:   O227
created: 2026-09-30
updated: 2026-10-02
prereq:  O222
dir:     open_problems_fresh/o227_mapping_channel_no_signalling/
source:  O222 完整性 closeout 分流（調律者指令 2026-09-30：「開新o，把剩下開題分開幾個o解決，保留o222開放作為最終裁決及整合」）
-->

# O227 — 連接通道：對映表、無信號與糾纏熵（Mapping Channel / No-Signalling）

> **狀態**: 🟡 **部分閉合（R1 一輪；26 條 tag：✅ 19／🟡 1／🔴 6）** —— 🔴 之中 `S4a-orig` 為保留之原形式、`B5c` 為否證並更正之預註冊命題、`P2d` 為憲章繼承
> **建立/更新**: 2026-09-30｜**位置**: `open_problems_fresh/o227_mapping_channel_no_signalling/`
> **前置**: **O222 保留開放作最終裁決及整合**；本 o 承接憲章判決項：**B4 · 無複本⟹無熵、B5 · 隨機性上限**
> **目標權威來源**: `open_problems_fresh/o222_qm_evaluation_semantics/docs/45_no_go_boundary_charter.md`

---

## 一、問題陳述
**判定通道層**：① 對映表 13 格之逐格材料化（每格：已凍結物件 ＋ 可計算結構謂詞 ＋ 量到數字，機械可判）；② **B4**：無獨立複本（`R_indep = 1`）⟹ 無糾纏熵／無 Schmidt 分解之**終局性**，及**替代熵量**（帳本熵／陳舊度律）之判準；③ **B5**：隨機性上限 `log₂60 = 5.9069 bits` ⟹ **隨機性擴張不可能**之充要陳述；④ 無信號之序列（多輪）與多方推廣。

## 二、已確立嘅結構（引用自 O222，逐項附出處）
```
🟢 無信號：邊際 62/62 恰 1/2 ⟹ D ≡ 0；條件 3844/3844；ablation ≡ 0；3700 對 0 違反（V²+D² ≤ 1 恆真但空洞）
🟢 B4：R_indep = 1（G8 決定性強迫）；可及深度 = 1；單副本 ⟹ 熵量空缺
🟢 B5：120 初始態 → **恰 60 個相異行為**（類大小全 2；中心 Z₂ 之 2:1；60 = |I|）⟹ log₂60 = 5.9069 bits
🟢 跨運行全量：7140 對一致率 min = 3577/11532、mean = 59/119、**max = 1**（存在完全相同之相異初始態運行）
🟢 帳本律（替代熵量之素材）：hits = 2N = 124（全 120 態恆定）；override ∈ [52,80]（26 值）
🔴 對映表逐格材料化之完整性；替代熵量之判準；序列/多方無信號
```

## 三、未確立（🔴 開放問題 = 本 o 之判決項）
```
🔴 對映表 13/13 格機械可判（物件/謂詞/數字三件齊備）
🔴 替代熵量：帳本熵／陳舊度可否承擔糾纏熵之角色？（須給可證偽判準，含單調性/次可加性檢驗）
🔴 B4 終局性：任何「第二副本」之不可能性是否可一般證明（非僅決定性論證）
🔴 B5 充要陳述：隨機性上限之精確來源（Z₂ 2:1 是否唯一機制）
🔴 序列（多輪）與多方無信號定理
```

## 四、攻擊路線
```
1. 對映表逐格材料化（低成本）
2. 替代熵量構造 ＋ 判準（中成本）
3. B4/B5 之一般定理（中成本）
4. 序列/多方無信號（中成本）
```

## 五、驗證標準
```
✅ 13/13 格機械可判（✅/🟡/🔴）
✅ 替代熵量附可證偽條件；B4/B5 各得二值結論
✅ 零新參數；與 docs/45 §2 B4/B5、docs/43 §二(b) 一致
```

**四道硬測試**（閉合宣稱必過）：① 自由度成本（零參數）② Monte-Carlo null（10⁷ 樣本，5σ）③ 可證偽＋樣本外盲測 ④ 結構剛性（擾動測試）

## 六、O222 交接依據（**只讀，唔喺 O222 寫任何檔**）
- 憲章：`o222_qm_evaluation_semantics/docs/45_no_go_boundary_charter.md`（B1–B6 ＋ §3 正面清單 ＋ §4 唔屬域）
- 證據文檔：`docs/13`（P2d）、`docs/19`（C2G7 七判準）、`docs/35`（QM 六項）、`docs/38`（R24）、`docs/39`（R25 amplitude）、`docs/40`（R26 G1/G8）、`docs/41`（R27）、`docs/42`（R28）、`docs/43`（R29 RT1＋邊界＋P1–P7）、`docs/44`（完整性 closeout）
- 可重跑基礎設施（唯讀）：`o222.../scripts/12_b5_budget.py`（`load_machine()`）、`scripts/07_artifact_integrity.py`、`scripts/32_closeout3_audit.py`；`data/frozen/MANIFEST.json`（349 件）
- register：O222 ↔ 本 o 之 handoff（ref 全部 in-scope）

## 七、紀律（沿用 O222 全套）
合約＋強制先於任何數字｜預註冊先於運算｜全量無優化（零剪枝、精確算術）｜零參數／零擬合（禁後驗湊算子、禁 φ-power fitting）｜「無效才是正確」｜每輪 docs/＋scripts/＋data/＋logs/＋MANIFEST＋register（append-only）｜四道硬測試全過方可宣稱閉合｜**唔准**在其他 O 目錄寫檔（跨 O 只經 register）

---

## 推導時序索引（R1，2026-10-02 04:49:48+0800）

> 規則：**禁回溯污染** —— 本索引只記錄時序與指針，唔改寫任何已閉合之結論。

| # | 工件 | 性質 | sha256／結果 |
|:-:|:--|:--|:--|
| 1 | `docs/01_r1_contract.md` | 合約（先於數字；含 A1／A2 pre-freeze 校正） | `074f505320969514` |
| 2 | `scripts/01_r1_gate.py` | 閘（C1–C8） | GATE: 10/10 PASS -> OPEN |
| 3 | `scripts/02_r1_machine.py` | 機器（import 凍結讀出語義） | `f1dee454b56f4c60`；24/26 PASS |
| 4 | `data/02_r1_results.json` | 機器輸出（26 格） | `9089a1d07ba4dba0` |
| 5 | `data/02_r1_Etensor.json` | 62³ 三方張量（Ｅ 之精確分子） | `8b66e68a21fc3fed` |
| 6 | `scripts/03_r1_audit.py` ＋ `data/03_r1_audit.json` | 審計（由零自寫；唔 import 機器） | 5/5 PASS；K 0/7440 mismatch |
| 7 | `scripts/04_r1_report.py` ＋ `docs/02_r1_results.md` | 報告（自動生成） | — |
| 8 | `MANIFEST.json` | 全件 sha256 ＋ 上游 pins ＋ O222 零寫入證明 | — |

### 逐格判決

| tag | 判決 | 核心數字 |
|:--|:--:|:--|
| R0 | ✅ | {"group_order": 120, "inverses": 120, "assoc_violations": 0, "h_injective": true, "half_b": "scripts/03_r1_aud |
| P1a | ✅ | {"orbit_sizes": [12, 20, 30], "type_invariant": true, "permutations": 120, "distinct_lines": 31, "antipodal_pa |
| P1b | ✅ | {"bijective_axes": 62, "of": 62} |
| P1c | 🟡 | {"provenance_law_text": true, "dimensions_available": false, "source": "o210_causal_tensor_algebra/{final_resu |
| P2a | ✅ | {"reproducible_pairs": 3844, "of": 3844, "replay_miss_pattern_matches": true, "lex_pairs": 15, "block_pairs":  |
| P2b | ✅ | {"history_sensitive_settings": 62, "of": 62, "example": ["V00", [-1, 1]]} |
| P2c | ✅ | {"lex": {"pairs": 15, "reads_per_pair": [2, 2, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3], "ledger_growth_per_pair |
| P2d | 🔴 | {"C1_values": ["-1", "-2/3", "-1/3", "-4/15", "-1/5", "-2/15", "-1/15", "0", "1/15", "2/15", "1/5", "4/15", "1 |
| P3a | ✅ | {"memo_hit_pairs": 14, "pushes": 85, "read_attempts": 99, "static_rule_ok": true} |
| P3b | ✅ | {"overrides": 2, "example": {"pair": ["V02", "V00"], "stored": 1, "current_state_would_give": -1}} |
| P3c | 🔴 | {"accessible_depth": 1, "redundancy": 1} |
| P4a | ✅ | {"rank_C1": 61, "rank_C2": 62, "rank_C1rev": 61, "rank1_means": "C = u (x) v factorisable"} |
| P4b | 🔴 | {"own_sweep": {"lex": {"E1_all4": "0", "E2_all4": "0", "argmax_E1": null, "argmax_E2": null, "window_pairs": 1 |
| P4c | ✅ | {"balanced_axes": 62, "of": 62, "column_sums": [0], "conditional_marginal_violations": 0, "of_conditional": 38 |
| B4a | ✅ | {"pair_histogram_mismatches": 0, "of_pairs": 3844, "diagonal_pairs": 62, "four_read_joints_exhibited": 60, "of |
| B4b | ✅ | {"commutator_subgroup_order": 120, "perfect": true, "nontrivial_normal_subgroup_orders": [1, 2, 120], "direct_ |
| B4c | ✅ | {"pairs_with_explicit_separable_decomposition": 3844, "of": 3844, "product_components_per_pair": 120, "S_ent": |
| B4d | 🔴 | {"class_counts_k": [1, 2, 4, 16, 26, 34, 48, 52, 54, 57, 58, 58, 58, 59, 59, 59], "entropy_bits_k": [0.0, 1.0, |
| B4e | ✅ | {"E1_single_state_function_read": true, "E2_pair_local_memo": true, "E3_no_second_randomness_source": true, "r |
| B5a | ✅ | {"rows_with_K_s_equals_K_neg": 120, "of_rows": 120, "distinct_behaviours": 60, "class_sizes": [2], "every_clas |
| B5b | ✅ | {"schedule_negation_equivariant": true, "sign_blind_draws_covered_by_the_theorem": 200, "of_draws": 200, "draw |
| B5c | 🔴 | {"common_stabiliser": [0, 21, 30, 36, 43, 75, 99, 106, 108, 117], "common_stabiliser_order": 10, "elements_are |
| S4a | ✅ | {"read_steps_checked": 99, "unconditional_marginal_violations": 0, "remote_setting_independence_violations": 0 |
| S4a-orig | 🔴 | {"history_classes": 644, "unbalanced": 634, "of_classes": 644} |
| S4b | ✅ | {"three_party_tensor_entries": 238328, "tensor_denominator": 120, "marginal_zero_triples": 3844, "of_triples": |
| S4c | ✅ | {"claim": "no channel for multipartite non-classical correlations", "boundary": "within this protocol every mu |

---

## 2026-12-28 同步記錄（入站＋上游漂移＋四件套）

- 入站 4 條（O222 register 遷移通知／O224 3c 回執＋更正／O220 H1）已處理，詳 `docs/03_r1_sync_20261228.md`。
- 上游 `CH45` 漂移（`7dbdbeaa…` → `523524b1…`，O222 加 §7）→ **1 項 disclosed re-pin**；影響零。
- 四件套補齊（`problem_start.md`、`README.md` 新建）；`scripts/` 補存 05/06/07 ＋ 新 05_r1_verify.py。
- **AG1 歸檔缺口**：探針 1–3 原文不可救（scratch 24h 清除）；結果已在 docs/01 §2 且由 B5a/B5b 重算同物。
- gate 10/10 PASS（含 1 re-pin）；verify 見 `logs/05_r1_verify.out`。

---

## R2（2026-12-28）推導時序索引 — N-c 收窄

| # | 工件 | 結果 |
|:-:|:--|:--|
| 1 | `scripts/08_r2_stabiliser.py` | 7/7 PASS（D1–D6）|
| 2 | `data/08_r2_stab.json`、`logs/08_r2_stab.out` | 記錄 |
| 3 | `docs/04_r2_stabiliser_structure.md` | 判決＋推導 |

---

## R3（2026-12-28）推導時序索引 — 解析度側寫

| # | 工件 | 結果 |
|:-:|:--|:--|
| 1 | `scripts/09_r3_resolution.py` | 4/4 PASS（E1–E4）|
| 2 | `data/09_r3_resolution.json`、`logs/09_r3_resolution.out` | 記錄 |
| 3 | `docs/05_r3_resolution_profile.md` | 判決 |

---

## R4（2026-12-28）推導時序索引 — 設計次序（N-e）＋ R3 更正

| # | 工件 | 結果 |
|:-:|:--|:--|
| 1 | `scripts/10_r4_design_order.py` | 4/4 PASS（F1–F4）|
| 2 | `data/10_r4_design_order.json`、`logs/10_r4_design_order.out` | 記錄 |
| 3 | `docs/06_r4_design_order.md`；`docs/05` 附註更正 | 判決／更正 |

---

## R5（2026-12-28）推導時序索引 — N-f 最小對數（部分）

| # | 工件 | 結果 |
|:-:|:--|:--|
| 1 | `scripts/11_r5_minimality.py` | 4/4 PASS（G1–G4）|
| 2 | `data/11_r5_minimality.json`、`logs/11_r5_minimality.out` | 記錄 |
| 3 | `docs/07_r5_minimality.md` | 判決 |

---

## R6（2026-12-28）推導時序索引 — 隱變量最小性

| # | 工件 | 結果 |
|:-:|:--|:--|
| 1 | `scripts/12_r6_minimal_lambda.py` | 6/6 PASS（I1–I6）|
| 2 | `data/12_r6_minimal_lambda.json`、`logs/12_r6_minimal_lambda.out` | 記錄 |
| 3 | `docs/08_r6_minimal_lambda.md` | 判決 |

---

## R7（2026-12-28）推導時序索引 — 分裂重數奇偶性（N-g 關）

| # | 工件 | 結果 |
|:-:|:--|:--|
| 1 | `scripts/13_r7_split_parity.py` | 5/5 PASS（J1–J5）|
| 2 | `data/13_r7_split_parity.json`、`logs/13_r7_split_parity.out` | 記錄 |
| 3 | `docs/09_r7_split_parity.md` | 判決 |

---

## R8（2026-12-28）推導時序索引 — 無分裂判準（N-h 關）

| # | 工件 | 結果 |
|:-:|:--|:--|
| 1 | `scripts/14_r8_normaliser.py` | 4/4 PASS（K1–K4）|
| 2 | `data/14_r8_normaliser.json`、`logs/14_r8_normaliser.out` | 記錄 |
| 3 | `docs/10_r8_normaliser.md` | 判決 |

---

## R9（2026-12-28）推導時序索引 — (2,8) 之 b 控制

| # | 工件 | 結果 |
|:-:|:--|:--|
| 1 | `scripts/15_r9_b_control.py` | 4/4 PASS（M1–M4）|
| 2 | `data/15_r9_b_control.json`、`logs/15_r9_b_control.out` | 記錄 |
| 3 | `docs/11_r9_b_control.md` | 判決 |

---

## R10（2026-12-28）推導時序索引 — F 判準四否證

| # | 工件 | 結果 |
|:-:|:--|:--|
| 1 | `scripts/16_r10_structure.py` | 6/6 PASS（N1–N6）|
| 2 | `data/16_r10_structure.json`、`logs/16_r10_structure.out` | 記錄 |
| 3 | `docs/12_r10_structure.md` | 判決 |

---

## R12（2026-12-28）推導時序索引 — 4 對/12 讀 達 60

| # | 工件 | 結果 |
|:-:|:--|:--|
| 1 | `scripts/17_r12_minpairs.py` | 5/5 PASS（P1–P5）|
| 2 | `data/17_r12_minpairs.json`、`logs/17_r12_minpairs.out` | 記錄 |
| 3 | `docs/14_r12_minpairs.md` | 判決 |

---

## R13（2026-12-28）推導時序索引 — 可重現性審計

| # | 工件 | 結果 |
|:-:|:--|:--|
| 1 | `scripts/18_r13_repro.py` | 3/3 PASS（Q1–Q3）|
| 2 | `data/18_r13_repro.json`、`logs/18_r13_repro.out` | 記錄 |
| 3 | `docs/15_r13_repro.md` | 判決 |

---

## R14–R15（2026-12-28）推導時序索引 — N-i′ 關；N-b 關

| # | 工件 | 結果 |
|:-:|:--|:--|
| 1 | `scripts/19_r14_F_column.py` | 4/4 PASS（T1–T4）|
| 2 | `scripts/20_r15_pbound.py` | 5/5 PASS（U1–U5）|
| 3 | `docs/16_r14_F_column.md`、`docs/17_r15_pbound.md` | 判決 |

---

## R17（2026-12-28）推導時序索引 — depth-3 搜尋記錄

| # | 工件 | 結果 |
|:-:|:--|:--|
| 1 | `scripts/21_r17_depth3.py` | 3/3 PASS（V1–V3）|
| 2 | `data/21_r17_depth3.json`、`logs/21_r17_depth3.out` | 記錄 |
| 3 | `docs/18_r17_depth3.md` | 判決 |

---

## R18（2026-12-28）推導時序索引 — 快速搜尋記錄

| # | 工件 | 結果 |
|:-:|:--|:--|
| 1 | `scripts/22_r18_fastsearch.py` | 3/3 PASS（X1–X3）|
| 2 | `data/22_r18_fastsearch.json`、`logs/22_r18_fastsearch.out` | 記錄 |
| 3 | `docs/19_r18_fastsearch.md` | 判決 |

---

## R19（2026-12-28）推導時序索引 — 放寬 probe 上限

| # | 工件 | 結果 |
|:-:|:--|:--|
| 1 | `scripts/23_r19_probe_relax.py` | 3/3 PASS（Z1–Z3）|
| 2 | `data/23_r19_probe_relax.json`、`logs/23_r19_probe_relax.out` | 記錄 |
| 3 | `docs/20_r19_probe_relax.md` | 判決 |

---

## R20（2026-12-28）推導時序索引 — 三重覆蓋化歸

| # | 工件 | 結果 |
|:-:|:--|:--|
| 1 | `scripts/24_r20_hitting.py` | 3/3 PASS（W1–W3）|
| 2 | `data/24_r20_hitting.json`、`logs/24_r20_hitting.out` | 記錄 |
| 3 | `docs/21_r20_hitting.md` | 判決（N-f 未決，化歸）|

---

## R21（2026-12-28）推導時序索引 — 欄結構解剖

| # | 工件 | 結果 |
|:-:|:--|:--|
| 1 | `scripts/25_r21_classes.py` | 4/4 PASS（X0–X3）|
| 2 | `data/25_r21_classes.json`、`logs/25_r21_classes.out` | 記錄 |
| 3 | `docs/22_r21_classes.md` | 判決 |

---

## R22（2026-12-28）推導時序索引 — N-f 關（orbit 窮舉）

| # | 工件 | 結果 |
|:-:|:--|:--|
| 1 | `scripts/26_r22_orbit_exhaust.py` | 4/4 PASS（V1–V4）|
| 2 | `data/26_r22_orbit_exhaust.json`、`logs/26_r22_orbit_exhaust.out` | 記錄 |
| 3 | `docs/23_r22_orbit_exhaust.md` | 判決（N-f 關）|

---

## R23（2026-12-28）推導時序索引 — 全鏈 audit-verify（收尾輪）

| # | 工件 | 結果 |
|:-:|:--|:--|
| 1 | `scripts/27_r23_audit_verify.py` | AA1–AA9 全鏈 audit-verify |
| 2 | `data/27_r23_audit_verify.json`、`logs/27_r23_audit_verify.out` | 記錄 |
| 3 | `docs/24_r23_audit_verify.md` | 審計報告（四件套同步）|
