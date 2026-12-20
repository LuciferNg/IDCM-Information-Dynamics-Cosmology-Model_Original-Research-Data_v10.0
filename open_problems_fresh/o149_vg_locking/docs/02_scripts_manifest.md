# O149 腳本清冊（scripts manifest）

**生成日期**：2026-12-15（收尾輪）
**狀態**：18 支正典支（01–16、18、99）＋ 1 支審計器（17）

## 清冊

| # | 腳本 | 產物 | 對應文檔節 | log ✅ | 狀態 |
|:--|:--|:--|:--|--:|:--|
| 01 | `scripts/01_vg_spectrum.py` | `data/01_vg_spectrum.json` | docs/01 §三（定理 1）、§四（定理 2） | 21 | ✅ |
| 02 | `scripts/02_prior_locking.py` | `data/02_prior_locking.json` | docs/01 §六 6.1（R0–R5） | 0（結構輸出） | ✅ |
| 03 | `scripts/03_locking_discovery.py` | `data/03_locking_discovery.json` | docs/01 §六 6.3 | 3 | ✅ |
| 04 | `scripts/04_ladder_lock.py` | `data/04_ladder_lock.json` | docs/01 §六 6.1 | 12 | ✅ |
| 05 | `scripts/05_family_structure.py` | `data/05_family_structure.json` | docs/01 §七 | 10 | ✅ |
| 06 | `scripts/06_final_structure.py` | `data/06_final_structure.json` | docs/01 §七 | 5 | ✅ |
| 07 | `scripts/07_blind_test.py` | `data/07_blind_test.json` | docs/01 §九（盲測） | 20 | ✅ |
| 08 | `scripts/08_stat_audit.py` | `data/08_stat_audit.json` | docs/01 §十四 | 3 | ✅ |
| 09 | `scripts/09_posterior_audit.py` | `data/09_posterior_audit.json` | docs/01 §十五 | 9 | ✅ |
| 10 | `scripts/10_ladder_geometry.py` | `data/10_ladder_geometry.json` | docs/01 §十六 | 10 | ✅ |
| 11 | `scripts/11_independence_audit.py` | `data/11_independence_audit.json` | docs/01 §十七 | 3 | ✅ |
| 12 | `scripts/12_m_origin.py` | `data/12_m_origin.json` | docs/01 §十八 | 11 | ✅ |
| 13 | `scripts/13_precision_vtd.py` | `data/13_precision_vtd.json` | docs/01 §十九 | 2 | ✅ |
| 14 | `scripts/14_ladder_bounds.py` | `data/14_ladder_bounds.json` | docs/01 §二十 | 4 | ✅ |
| 15 | `scripts/15_ladder_length.py` | `data/15_ladder_length.json` | docs/01 §二十一 | 1 | ✅ |
| 16 | `scripts/16_mid_sector_audit.py` | `data/16_mid_sector_audit.json` | docs/01 §二十二 | 12 | ✅ |
| 99 | `scripts/99_independent_verifier.py` | **【doc-only】** | docs/01 §十三（25/25 PASS） | 72 | ✅ |
| 17 | `scripts/17_audit_verify.py` | `data/17_audit_verify.json` | docs/03 審計報告 | — | ✅ |
| 18 | `scripts/18_o137_handoff.py` | `data/18_o137_handoff.json` | docs/01 §二十三（O137 handoff） | 7 | ✅ |

## 逐支 log

每支正典腳本自寫 `data/log_<NN>.txt`（canonical stdout）。log 內 `✅` 數 = 該支 PASS 數；`❌` 多用於**結構判定結果**（出譜／無解／候選排除），非腳本錯誤。全 17 支 `grep Traceback` = 0。

## 缺口誠實聲明

1. **`99_independent_verifier.py` 無 json 產物**：該支為獨立驗證器（mpmath 60 dps + product-to-sum），設計上只印 stdout 25 條 check。**不補寫 json —— 事後補寫屬回溯污染**。其判詞由 `data/log_99.txt` 承載（72 個 ✅，25/25 PASS）。
2. **本記錄 `scripts/` 內無 `oneoff/`、無 `probes/` 目錄**：本對話全程未使用 `idcm_ckpt` 探針；所有分析分支已直接升為正典支 `scripts/01`–`scripts/16`。
3. **`02_prior_locking.py` log 無 `✅`**：該支輸出 R0–R5 規則族之數值表，屬結構枚舉而非逐項 check；其結果已落 `data/02_prior_locking.json` 並由 docs/01 §六 引用。
4. **runtime 產物**：本記錄無大型 FITS／npy；全部產物 < 10 KB，已入碟。

## 產物命名規則

`data/<NN>_<stem>.json` 之 stem 與 `scripts/<NN>_<stem>.py` basename 逐字相同（可機核）。log 命名固定 `data/log_<NN>.txt`。
