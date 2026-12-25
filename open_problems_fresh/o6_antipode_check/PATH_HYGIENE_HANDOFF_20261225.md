# O6 — 舊方法移交處理（SESSION_START 路徑衛生審計 2026-10-02）

> 建立 2026-12-25 · 新 dated 檔（append-only；不改 SESSION_START / 01_problem_record 正文）
> 觸發：調律者問「SESSION_START.md / problem_record.md 有冇用舊方法嘅 handoff 未處理」

## 一、檢查結果（兩個檔）

| 檔 | 舊方法 handoff？ | 內容 |
|:--|:--|:--|
| `01_problem_record.md` | **無** | 冇其他 session 直接 append 嘅移交節。內容 = O6 自身推導記錄 + §八（2026-09-11 審計輪，本 O 自加）+ §九（2026-12-25 P4 入站裁定，本 O 自加）。「剩餘開放問題 🟡」列 O22/O26 — 兩者皆已各自開立並閉合（O22：ρ=-0.3001, p=0.1071, H1 接受；O26：20 問題閉合），非其他 session 寫入之 append-only 移交 |
| `SESSION_START.md` | **有 1 個** | `## ★ 全樹路徑衛生審計註記（2026-10-02，append-only）` → `### 二. 處置（別 O 執行；本節只記移交）`：**17 個 ghost-tree call site**（(1) 目標仍存在 7 ＋ (2) 改一行 10；WRITE 10 / READ 7）；**之前無任何「已接納／已處理」記錄 → 未處理**（本檔今處理）|

## 二、移交項逐條現狀＋處置（2026-12-25）

| # | 移交項（原節） | 2026-12-25 實測 | 處置 |
|:-:|:--|:--|:--|
| 1 | ghost-tree 17 call sites（scripts/01-05 各 3：`makedirs` WRITE + `a5_nodes.txt` READ + data 輸出 WRITE；06-07 `a5_nodes.txt` READ） | 2026-12-05 path-fix（commit `13de03d5`，195 檔）已為 7 個 script（01-07）加 `_IDCM_REPO` prelude（repo root from `__file__`）；2026-12-25 grep：scripts/ data/ **0 hits**（只餘 SESSION_START 原文兩行文字，非 call site） | 確認已修，不需補 |
| 2 | 建議 ①：所需檔搬入 `data/` 或記明「唯讀外部輸入」 | O6 外部唯讀輸入：`cmb_cold_spot/data/a5_nodes.txt`（repo 內，md5 `2dcffb473cd34fa2eac54ff12f64dbe4`）；`o5_catalog_compare/data/smooth_cache`（審計輪同源代理）；`o26_node57_region/data/smica_iqu_2048.fits`（僅 J 節再生證用）；`/tmp/cache_o3`（已失，WSL 重啟清） | 已記為唯讀外部輸入（不複製） |
| 3 | 建議 ②：`BASE = .../__file__` 相對路徑 | 01-07 已於 2026-12-05 改；**08 / 09（09-11、12-25 新增；原寫絕對 repo 路徑，非 ghost）→ 2026-12-25 補加同一 `_IDCM_REPO` prelude** | 補加 prelude（邏輯零改動） |
| 4 | 週邊：LITERAL `/tmp/cache_o3`（EPHEMERAL bucket） | 01-07 `CACHE="/tmp/cache_o3"`（WSL 重啟後已清）；審計輪路徑：08 用 `o5_catalog_compare/data/smooth_cache` ＋ `data/audit_cache/SMICA_4.17_regen.fits` | 記錄（非本移交 17 call site 範圍）|

## 三、驗證（2026-12-25 實跑）

- ghost path grep（scripts/ ＋ data/）：**0 hits**
- 09 個 script 全部有 `_IDCM_REPO` prelude（01-07 原有 + 08/09 今補）
- 重跑 `scripts/09_p4_handoff_verify.py`（新 prelude）：**19/19 PASS**
- 重跑 `scripts/08_audit_independent.py`（新 prelude）：**97/97 PASS** → `data/s08_audit_rerun_20261225.txt`
- 08/09 改前版本在 git HEAD（`8bbf6347`）有備份

## 四、明文：已接納 / 已處理

> `SESSION_START.md` 2026-10-02 路徑衛生審計移交節：**已接納 + 已處理**（2026-12-25，本檔為憑）。
> 保留原節原文（append-only），不刪不改。

## 五、register 補賬（2026-12-25 20:47）

- `note --pid O6`（GHOST HANDOFF 補賬）已落：來源＝全樹路徑衛生審計（無 pid）、首次入庫 commit `4ef17ee8`、處置摘要；同輪一條更正筆誤（「審計佐記」→「審計註記」）。
- **唔發 register `handoff` 回執**：節內無要求回執、來源無 pid（文檔式幽靈交接）。
- 裁定：本項屬「審計節」型幽靈交接 — 判「未處理」之唯一判據＝該 O 目錄 grep 唔到「已接納／已處理」（2026-12-25 前 0 命中）。
