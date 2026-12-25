# O8 — SESSION_START 幽靈交接處理記錄（ghost appendif 審計節）

> **日期: 2026-12-26** (系統日期 HKT)
> **狀態: ✓ 已接納 / 已處理**

---

## 一. 來源（非 register 事件 — 幽靈交接）

`SESSION_START.md` L62-100 段「## ★ 全樹路徑衛生審計註記（2026-10-02，append-only）」
由外部審計（skill `script-chain-reproducibility` 全鏈核對器 `path_hygiene_scan.py`）直接 append 入檔。
- register 無對應 `handed_off` 事件（掃描：`target_pid` 精確含 O8 = **0 條**）
- 該節明文: 「本 O 之 session **有權刪去或改寫本節**——但如果決定保留，請在 GATE / 下輪 round doc 裏明文記下『已接納 / 已處理』」⇒ **保留原文（append-only），本檔明文記「已接納 / 已處理」**。
- 報告：`path_hygiene_audit_20261002/REPORT.md` + `ghost_dispatch.md`

## 二. 移交內容（逐項）

本目錄命中 **23 個 ghost-tree call site**（ghost tree = `/home/wsl/Projects/IDCM/IDCM-v10.0/`，2026-09-08 陳舊副本）：
| 類 | 數 |
|:---|---:|
| (1) 目標仍存在（讀陳舊副本） | 10 |
| (2) 目標已冇但同相對路徑在 repo（改一行） | 13 |
| (3) 內容真失 | 0 |
| **合計** | **23** |

repr 例（`ghost_dispatch.md`）: `o8_scale_radius | 10 | 13 | 0 | 23`
明細（`hygiene_full_tree.json`）: 例 `scripts/01_geometry_scale_search.py:24`、`:164` (write)、`02:134,135` (save) …（23 條）

## 三. 現狀核驗（逐項對現時 repo）

| 原移交 | 現測 (2026-12-26) | 處置 |
|:-------|:-------------------|:-----|
| 23 call sites 讀 ghost tree | `search_files` ghost 路徑 (`/home/wsl/Projects/IDCM/IDCM-v10.0`) 在 `scripts/` + `data/` = **0 命中** | ✅ 已修 (git commit `13de03d5` 路徑腐壞修復 2026-12-05, 195 檔) |
| 需 `__file__` 相對 | 10 個 scripts 全有 `_IDCM_REPO` prelude（`01-08`＋`99`＋`FINAL_AUDIT`） | ✅ 已修 |
| 輸入檔目標 | `main_problems/p4_cmb_cold_spot/data/a5_nodes.txt` **存在** | ✅ 路徑有效 |
| 本 session 新加 script | `scripts/DOC_AUDIT.py`（2026-12-26 前用絕對 repo 路徑、缺 prelude） | ✅ 本輪補 `_IDCM_REPO` prelude；**重跑 60/60 PASS**（新 log: `data/DOC_AUDIT_rerun_20261226.txt`，舊 `data/doc_audit.txt` 保留）；備份 `backup_pre_pathfix_20261226/scripts/DOC_AUDIT.py.bak` |
| 時序判據 | 原 DOC_AUDIT 用 mtime 比較；repo sync 令全部 `.md` mtime 統一 (10-15 23:34) ⟹ mtime 判據失效 | ✅ `★2026-12-26` 改**內容判據**（SESSION_START 無 4.1526/HWHM/去平滑 + 內容日期 2026-08-19），mtime 只報事實不作判據 |

## 四. 一句話

**23/23 call sites 已修（12-05 path-fix）＋ 本輪補 DOC_AUDIT prelude + 重跑 60/60 PASS。已接納 / 已處理。**
節內無回執要求 ⟹ 不發 register handoff；只落 `note --pid O8` 補賬 (GHOST HANDOFF)。

---

*O8 · 2026-12-26 · append-only 記錄（原文 SESSION_START L62-100 未改）*
