# O5 — 全鏈 audit-verify 報告（2026-12-25）

> 範圍：`o5_catalog_compare/` 全部腳本（01–14 + 2 master）、全部文檔、數據引用、register 入向。
> 只讀／只改 O5 目錄（register 回執為 Problem_Register 交付；無其他主題寫入）。
> 對應調律者 2026-12-25 8 項指示。

## 1. 腳本儲存檢查（`/scripts`）— Task 1

- `scripts/` = **01–15（15 個 .py）+ `master_full_rerun.sh` + `master_resume_rerun.sh` = 17 檔** ✓（`__pycache__` 已清）
- 文檔→腳本：所有推導均有腳本在 `scripts/`；**無缺失腳本**。
- 上游（非 O5）腳本引用：`08_a5_group_nodes.py`、`22_smica_smoothed.py`、`26_anchor_control.py` → 實存
  `main_problems/p4_cmb_cold_spot/scripts/`（P4 上游，非缺）。
- SESSION_START「檔案結構」所列 4 個舊名（`02_match_nodes.py` 等）＝ 08-16 起稿名 → 已於 2026-12-25
  同步節標註（非缺檔）。
- **產物 → 文檔 mapping**（全部有記錄）：

| script | 產物 | 文檔 |
|:--|:--|:--|
| 01_fetch_catalogs | `data/literature_catalog.json` | 01_problem_record（目錄候選）|
| 02_smica_catalog | `data/smica_catalog.json` | NN_results |
| 03_match_nodes | `data/match_results.json` | NN_results（35 spots 表）|
| 04_significance | stdout（1000-rot p）| NN_results（p 值表）|
| 05_scale_check | stdout | NN_results（尺度匹配）|
| 06_cross_scale_match | `data/cross_scale_match.json` | NN_results（交叉尺度表）|
| 07_verify | stdout | VERIFIER_RESULT.md |
| 08–11（node9）| stdout | NODE9_ANALYSIS.md |
| 12_file_verify | stdout | VERIFIER_RESULT.md |
| 13_open_issues | stdout | O5_OPEN_ISSUES.md |
| 14_audit_independent | `data/audit_independent_*.log` | AUDIT_20260911.md · 本檔 |
| master_full_rerun.sh / master_resume_rerun.sh | `data/full_rerun_*.log` | FULL_RERUN_LOG.md |

## 2. audit-verify 本輪實跑（2026-12-25）— Task 2

| 項 | 結果 |
|:--|:--|
| `01_fetch_catalogs.py` 重跑 | **exit=0**；`literature_catalog.json` md5 **不變** `b95b203a…` |
| `07_verify.py` | **12/12 PASS** |
| `12_file_verify.py` | **37/37 PASS** |
| `14_audit_independent.py` | **108/108 PASS** ×2（重跑前 `data/audit_independent_20261225.log`；重跑鏈後 `data/audit_independent_20261225_run2.log`；兩次 AUDIT_EXIT=0）|
| 02–13 重跑鏈 | **10/10 exit=0**（`data/audit_rerun_20261225.log`）：03 1s · 04 1s · 05 45s · 06 406s · 08 9s · 09 5s · 10 2s · 11 232s · 13 2s · 02 159s |
| 語法 | `py_compile` 7 檔 OK；`bash -n master_full_rerun.sh` OK |

## 3. 數字漂移／斷鏈 — Task 3

- **關鍵值重算全部一致**（對 NN_results / final_result）：
  coverage 11.4%（11.4075%）、35 spots、mean-nearest 8.60°、hits 8/35、
  文獻 1/2（含子斑 5/6）、SMICA 冷 1/15 熱 2/14、15 冷 + 14 熱、
  p = 0.113 / 0.042 / 0.197 / 0.046 / 0.831 / 0.488 / 0.134 / 0.072、
  1.0°: 冷 [0,9] 熱 [42]；3.0°: 冷 [0] 熱 [53]；5.0°: 冷 [0] 熱 [53,54]、
  node9 series −163.7…−90.3、σ(5.0°)=38.1 μK
- `14_audit_independent` 108 checks 覆蓋全部文檔引述值（溫度／排名／距離／p）。
- Markdown links：5/5 存在。文檔引用缺檔：**0**（base-name → `data/`；外部 P4 腳本存在；其餘為歷史提及）。
- ⟹ **無漂移、無斷鏈**；無須重算任何下游推導。

## 4. Register（發還／回執）— Task 4–6

- `status --pid O5`：incoming **6**（4 handed_off + 2 handoff_receipt）· **待承接 0**（6 條全部 [已回應]）。
- 已發 4 條 `handoff_receipt`（18:26）：O1/edge-length、P4×2、O4。
  其後 #5（O4 18:23）、#6（O1/edge-length 20:03）為 `handoff_receipt` 終端 → 已收訖、不回執。
- 裁定全文：`REGISTER_INBOUND_20261225.md`。
- Handoff 內容影響檢查：O5 零引用 δ3/軸/19.4682；60 點位置 = RID 正典 ⟹ **零影響**、無下游需重算；
  無新 handoff 需發。

## 5. 四件套同步 — Task 7

- `problem_start.md`（新立 2026-12-25）· `SESSION_START.md`（加 12-25 同步節）·
  `README.md`（加 13/14 + 12-25 節）· `final_result.md`（加 12-25 更新）· `01_problem_record.md` 附錄 D。
- 本輪其他記錄：`REGISTER_INBOUND_20261225.md` · `PATH_HYGIENE_HANDOFF_20261225.md` ·
  `data/README_input.md` · `data/audit_rerun_20261225.log` · `data/audit_independent_20261225.log` · 本檔。

## 6. 殘留／新開放問題 — Task 8

- **O5 自身：0 項**（`O5_OPEN_ISSUES.md`：🟡 0 / 🔴 0；延伸 O27/O28/O29/O52 全有結果；O52 closed）。
- **外部賬目觀察（非 O5 範圍、未改）**：register 中 O27/O28 state=open（conclusion 已登錄 2026-10-24）；
  O29 無 conclusion event；O52 closed。屬其主題收案事項，交其主題處理。
- 上游最新：P4 docs/34（RID 更正）· O1 `24_rid_three_axes.py`（RID 值）→ O5 已核對，無影響。
- 新開放問題：**無**。

## 7. 推導文檔層補齊（同輪新增）

- **診斷**：O5 原為「摘要式記錄」——只有 `01_problem_record.md` + 結果式 `NN_results.md` / `NODE9_ANALYSIS.md`，
  flat 編號由 01 直接跳至無（無 02–09），`docs/` 不存在 ⟹ 判別句「讀者能否由呢幾份檔重跑一次推導？」答唔到。
- **處置**（依 `idcm-o-series-management` §推導文檔層）：按 **flat 慣例**補出 8 份 S 步文檔（02–09），
  **舊檔零改動**（唔搬檔、唔回溯改寫），每份含：來源腳本／性質／下游、S 步逐步式、核表、判詞。
- **支撐腳本**：S1–S8 既有 scripts 01–14 全對應（見 `01_problem_record.md` 附錄 E 索引表）。
- **新增核對器**：`scripts/15_derivation_doc_check.py` — **83/83 PASS**
  （A 存在 >800 chars／B needle 逐項／C 獨立重算（含 1000 旋轉 null 重現）／D 撤回語境／E 溯源零孤兒）。
- **四件套已寫回**：`01_problem_record.md` 附錄 E · `README.md` 推導文檔層節 · `final_result.md` 指引 ·
  `problem_start.md` 指引 · `SESSION_START.md` 腳本數 01..15。
- 無新增推導、無數字改動：全部內容由既有已驗證輸出濃縮而成。
