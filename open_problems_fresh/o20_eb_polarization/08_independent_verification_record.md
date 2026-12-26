# O20-08 — 驗證記錄：三層核 ＋ 產物快照語義

**狀態**: 🟢 驗證層完成 ｜ 審計層見 `AUDIT_VERIFY_20261226.md`
**推導次序**: 第 8–9 步 ｜ **腳本**: `scripts/98_independent_verify.py`、`scripts/99_master_verify.py`、`scripts/09_canonical_state.py`、`scripts/10_audit_verify.py`、`scripts/11_chain_rerun.py`

---

## 一、問題

本 O 全部推導數字是否可重現、無漂移、無斷鏈？「階段快照」與「現行 canon」如何區分？

## 二、前設（附來源）

| # | 前設 | 來源 |
|:-:|:--|:--|
| PR1 | 驗證必須有一支**不重用舊代碼**嘅獨立重推 | `scripts/98`（由原始輸入重算）|
| PR2 | 現行水位需單一 canon 檔（唔可以靠階段快照）| `data/09_canonical_state.json` |
| PR3 | 審計層自身**不入**推導鏈重跑迴圈（自指漂移）| 本檔 §四 |
| PR4 | 本 session 禁 git ⟹ 「未提交」以 mtime／改動清單代替 `git status` | 用戶指令（多 agent 並行）|

## 三、推導步驟（三層）

1. **第一層 — 獨立重推**（`scripts/98`）：由原始輸入（CAMB 自行重跑、Planck/SPT 原始檔）以**新寫代碼**重算 F/L 常數、n_int、φ、Δ、ℓ_E，並逐項文檔核對（覆蓋率掃描）。
2. **第二層 — 主驗證**（`scripts/99`）：常數、公式、CAMB/Planck/SPT 峰、TE 成對、BB、文檔 needle（30 條）逐項判定。
3. **第三層 — canon 狀態**（`scripts/09`）：一次過重算全部 canon 數字並落 `data/09_canonical_state.json`（schema 沿用既有產物 `total`/`passed`/`checks`），供下游文檔引用。
4. **審計層**（`scripts/10`）：腳本清冊、doc↔script↔data 雙向覆蓋、文檔數字 vs canon、時序（append-only 前段無回溯污染）。
5. **重跑層**（`scripts/11`）：01–07 ＋ 09 逐支兩跑，比對 stdout 與產物 JSON 之 sha256。

## 四、數值（現行 canon）

| 層 | 腳本 | PASS |
|:--|:--|:--|
| 獨立重推 | `scripts/98_independent_verify.py` | **50/50** |
| 主驗證 | `scripts/99_master_verify.py` | **82/83**（唯一未過＝TE 第 6 對高 ℓ，屬已知 🟡）|
| canon 狀態 | `scripts/09_canonical_state.py` | **54/54** |
| 審計 | `scripts/10_audit_verify.py` | 見 `AUDIT_VERIFY_20261226.md` |
| 全鏈重跑 | `scripts/11_chain_rerun.py` | 見 `AUDIT_VERIFY_20261226.md` §三 |

### 產物快照語義（重要）

本 O 之 `data/*.json` 分兩類，**唔可混用**：

| 類 | 檔 | 語義 | 現行性 |
|:--|:--|:--|:--|
| **canon** | `data/09_canonical_state.json` | 由 `scripts/09` 每次現算，全部數字以原始輸入重推 | 🟢 **現行，文檔唯一引用來源** |
| 階段快照 | `data/polarization_peaks.json`（CR1 修正**前**其 `camb_raw_ee_peaks` 為 `[]`；修正後已重跑 = [140,395,688,991,1300,1610,1924,2238]；修正前版留 `data/_bak_20261226/`）| 階段 1 快照 | ⚪ 歷史（已重生成）|
| 階段快照 | `data/ee_structural_formula.json`（Planck 段 detector 於 2026-12-26 修正，重跑後 `planck_ee.peaks` = [392,698,1013,1310,1682]）| 階段 3 快照 | ⚪ 歷史（已重生成）|
| 階段快照 | `data/polarization_final.json`（`closure_summary.stage = stage4_snapshot`；`phase_formula` 保留階段 4 字面）| 階段 4 快照 | ⚪ 歷史（原字面保留，已加 `stage` 標籤）|
| 階段快照 | `data/phase_analysis.json`（含候選 `44−F_{k+2}`，已否證）| 階段 6 快照 | ⚪ 歷史 |
| 階段快照 | `data/b_lensing_peaks.json` | 階段 5 快照 | ⚪ 歷史 |
| 驗證產物 | `data/master_verify_report.json`、`data/independent_verify_report.json` | 驗證層輸出 | 🟢 每次重跑重生 |

## 五、判詞與殘留

- **判詞**：🟢 三層驗證通過；EE 公式（`04`＋`05`）在獨立重推下逐位相同 ⟹ 零漂移。
- **殘留**：
  - RE5（外部高精度 EE 數據）— 待數據。
  - RE7（Δ_chiral 生成式）— 見 `05` §六。
  - **RE8**（本輪新增）：`data/polarization_peaks.json` 之 `camb_raw_ee_peaks=[]` 屬階段快照殘留；**已於本檔 §四 明示語義**，但檔案本身不改（append-only 產物）。若日後要「單一真水位」，一律讀 `09_canonical_state.json`。

## 六、檔案索引

- `open_problems_fresh/o20_eb_polarization/scripts/98_independent_verify.py`
- `open_problems_fresh/o20_eb_polarization/scripts/99_master_verify.py`
- `open_problems_fresh/o20_eb_polarization/scripts/09_canonical_state.py`
- `open_problems_fresh/o20_eb_polarization/scripts/10_audit_verify.py`
- `open_problems_fresh/o20_eb_polarization/scripts/11_chain_rerun.py`
- `open_problems_fresh/o20_eb_polarization/logs/09_canonical_state.txt`
- `open_problems_fresh/o20_eb_polarization/data/09_canonical_state.json`
- `open_problems_fresh/o20_eb_polarization/data/master_verify_report.json`
- `open_problems_fresh/o20_eb_polarization/data/independent_verify_report.json`
- `open_problems_fresh/o20_eb_polarization/AUDIT_VERIFY_20261226.md`