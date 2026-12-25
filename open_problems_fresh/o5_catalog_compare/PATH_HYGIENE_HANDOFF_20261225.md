# O5 — 舊方法移交處理（SESSION_START 路徑衛生審計 2026-10-02）

> 建立 2026-12-25 · 新 dated 檔（append-only；不改 SESSION_START / 01_problem_record 正文）
> 觸發：調律者問「SESSION_START.md / problem_record.md 有冇用舊方法嘅 handoff 未處理」

## 一、檢查結果（兩個檔）

| 檔 | 舊方法 handoff？ | 內容 |
|:--|:--|:--|
| `01_problem_record.md` | **無** | 「後續」3 項皆已閉合（node9 → NODE9_ANALYSIS；F₆/F₇ → O5 結果表；潛伏冷斑 → O52；見 `O5_OPEN_ISSUES.md` 狀態總覽 0 項未開始）；附錄 A/B/C 為索引／發現表／register 指針 |
| `SESSION_START.md` | **有 1 個** | `## ★ 全樹路徑衛生審計註記（2026-10-02，append-only）` → `### 二. 處置（別 O 執行；本節只記移交）`：1 個 READ hit + 4 個 ghost-tree call site；**之前無任何「已接納／已處理」記錄 → 未處理**（本檔今處理）|

## 二、移交項逐條現狀＋處置（2026-12-25）

| # | 移交項（原節） | 2026-12-25 實測 | 處置 |
|:-:|:--|:--|:--|
| 1 | 🟡 READ：`master_full_rerun.sh:46` 讀 `/tmp/smica2_smooth` | 該行只係 echo 文字；但另 7 個 script 真讀 `/tmp/{smica2,nilc,commander}.fits`（02/05/06/08/09/11/14）＋ `/tmp/*.fits` 已失（WSL 重啟清 /tmp，確認不存在）| 改 `RAW_DIR` = `_IDCM_REPO + '/main_problems/p14_global_routing_table/data/planck_pr3'`（唯讀外部輸入，md5 見 `data/README_input.md`）；echo 文字更新；executable `/tmp` 引用 → **0** |
| 2 | ⚠️ ghost-tree 4 call sites（`01_fetch_catalogs.py:21,:81`、`02_smica_catalog.py:30,:158` 讀 `/home/wsl/Projects/IDCM/IDCM-v10.0/`）| 已於 2026-12-05 path-fix（`_IDCM_REPO` prelude）；但 02 遺留 `BASE_DIR` 未定義 NameError（第 55 行）| 確認已修；補修 `CACHE5` → `OUTDIR/smooth_cache/smica2_smooth5.0.fits` |
| 3 | LITERAL 桶（全樹 161 處；O5 份額 `/tmp/smica*.fits`…）| O5 scripts executable `/tmp` literal = **0**（只餘註解文字）| 已清 |
| 4 | 建議：搬入 `data/`／改相對路徑／README_input | raw 圖 5.2 GB（唔複製）；改用 repo 內唯讀外部輸入（p14；兩份副本 md5 相同）| 寫 `data/README_input.md`（來源、md5、大小、重獲取）|

- **改前備份**：`backup_pre_pathfix_20261225/scripts/`（16 檔，cp -a）。
- **改動檔**：`02/05/06/08/09/11/14`（路徑常數）＋ `master_full_rerun.sh`（echo 文字）。邏輯／數值零改動。

## 三、驗證

- `py_compile` 7 檔 OK；`bash -n master_full_rerun.sh` OK
- smoke：`RAW_DIR/{smica2,nilc,commander}.fits` exists、nside 2048 / npix 50,331,648；`CACHE5` exists
- `14_audit_independent.py` 重跑（新路徑）→ `data/audit_independent_20261225.log`：
  **FINAL: 108 passed, 0 failed（AUDIT_EXIT=0）**；H6 三圖（SMICA/NILC/Commander rank 3/60）OK、H7 spread 2.6% OK
- `07_verify.py` = 12/12 PASS（2026-12-25 早前重跑，未受影響）

## 四、明文：已接納 / 已處理

> `SESSION_START.md` 2026-10-02 路徑衛生審計移交節：**已接納 + 已處理**（2026-12-25，本檔為憑）。
> 保留原節原文（append-only），不刪不改。
