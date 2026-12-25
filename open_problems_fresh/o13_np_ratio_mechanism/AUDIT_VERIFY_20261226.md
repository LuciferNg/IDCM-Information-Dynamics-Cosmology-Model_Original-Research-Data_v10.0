# O13 — Audit-Verify 全鏈 (2026-12-26)

> 建立 2026-12-26（`date` 核：03:24 HKT）· 新 dated 檔；**舊文檔原文零改動**（append-only 紀律）
> 範圍：`scripts/01–05` 清冊、L1 兩跑重現、核心數字 9 項獨立重算、文檔 token 覆蓋、
> 引用完整性、四件套一致、上游 D/H 更正傳播
> 機核：`scripts/04_audit_verify.py`（54/54 PASS）· `scripts/05_doc_numeric_crosscheck.py`（30/30）
> 產物：`data/04_audit_verify.json`、`data/03_downstream_recompute.json`、
> `logs/03_downstream_recompute.log`、`logs/04_audit_verify.log`
> 備份：`~/backups/o13_pre_audit_20261226`（改動前逐檔 copy）
> python：`/usr/bin/python3`、`PYTHONDONTWRITEBYTECODE=1`

---

## 一. 清冊（A）

| 項 | 判定 | 數據 |
|:--|:--:|:--|
| A1 文檔 8 份在場 | ✅ | 01_problem_record / 02_structural_derivation / 03_complete_closure / final_result / README / SESSION_START / problem_start / AUDIT_VERIFY_20261226 |
| A2 scripts 清單 | ✅ | 01–05（5 支，連續無缺） |

## 二. Script 重現（B）

| Script | 結果 | 兩跑 |
|:--|:--:|:--:|
| 01_verify_structural_derivation.py | 14/14 ✅ | byte-identical ✅ |
| 02_complete_verification.py | 20/20 ✅ | byte-identical ✅ |
| 03_downstream_recompute.py | 13/13 ✅ | byte-identical ✅ |
| 04_audit_verify.py | 54/54 ✅ | （本檔） |
| 05_doc_numeric_crosscheck.py | 30/30 ✅ | byte-identical ✅ |

## 三. 數字獨立重算（C，唔 import 任何本目錄 script）

| 項 | 重算值 | 判定 |
|:--|:--|:--:|
| C1 γ₇ = 4sin²(7π/88) | 0.244642 | ✅ |
| C2 γ₂₀ | 1.715370 | ✅ |
| C3 n/p = γ₇/γ₂₀ | 0.142618 | ✅ |
| C4 Y_p = 2r/(1+r) | 0.249633 | ✅ |
| C5 D/H = 2.53e−5×(η_B/6.1e−10)^(−φ) | 2.456846e−5 | ✅ |
| C6 ³He/H = φ⁻²×D/H | 9.384318e−6 | ✅ |
| C7 ³He/D = φ⁻² | 0.381966 | ✅ |
| C8 ⁷Li/H = η_B×2ε(1−ε) | 1.622919e−10 | ✅ |
| C9 ³He/H vs Cooke 2022 上限 | z = 0.842σ，1σ 內 | ✅ |

## 四. 上游更正傳播（D）

| 項 | 判定 | 數據 |
|:--|:--:|:--|
| D1 新 token 覆蓋 6 主文檔 | ✅ | `2.456846` / `9.384` / `6.2116238` / `1.6229` / `0.84σ` |
| D2 舊值保留（append-only） | ✅ | `9.759` 在 01、03 |
| D3 更正塊 | ✅ | 01、03 有 `上游更正傳播` + `已作廢` |
| D4 SESSION_START 快照補正 | ✅ | `狀態快照補正` 在場 |
| D5 時序索引 T9 | ✅ | 01_problem_record 有 T9 |
| D6 上游新路徑 | ✅ | `main_problems/p1_bbn` |

**舊 → 新**：η_B 6.062e−10 → **6.2116238e−10**；D/H 2.555e−5 → **2.456846e−5**；
³He/H 9.759e−6 → **9.384e−6**；⁷Li/H 1.584e−10 → **1.6229e−10**。
**不變**：n/p、Y_p、³He/D = φ⁻²、D/H 指數 −φ。

## 五. 引用完整性（E）

| 項 | 判定 | 數據 |
|:--|:--:|:--|
| E1 docs→scripts 引用存在 | ✅ | missing = [] |
| E2 全部 scripts 被引用 | ✅ | orphans = [] |
| E3 上游 p1_bbn/06_complete_record.md 存在 | ✅ | |
| E4 上游 11_o163_handoff_absorption.md 存在 | ✅ | |
| E5 舊路徑 bbn/06_complete_record.md 已標新址 | ✅ | 4 檔全部有註記 |

## 六. 四件套（F）

| 項 | 判定 |
|:--|:--:|
| F1 README / final_result / problem_start 狀態 🟢 | ✅ |
| F2 01_problem_record 有上游更正塊 | ✅ |
| F3 01_problem_record 原文 3/3 子問題保留 | ✅ |
| F4 final_result 含 BBN 現行判詞 T1–T7 | ✅ |
| F5 README ≤ 60 行 | ✅（44 行） |

## 七. 結論

- **54/54 PASS**：清冊、重現、獨立重算、傳播、引用、四件套全綠。
- 上游 D/H 更正（2.456846e−5）已傳播到 O13 全部文檔；結構核心（n/p = γ₇/γ₂₀、³He/D = φ⁻²、−φ 指數）不變。
- 舊值全數以 append-only 保留並標「已作廢」；更正塊覆蓋原文舊值措辭。
- register：O12 → O13 handoff 已回執（見 `01_problem_record.md` §上游更正傳播）；待承接 0。
