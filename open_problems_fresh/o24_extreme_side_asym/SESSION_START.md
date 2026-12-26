# SESSION_START — O24 極端節點匹配不對稱

> **開始**: 2026-08-17
> **來源**: O3 衍生問題 O3-4

## 任務

檢驗「冷端匹配 8/10 vs 熱端 6/10」嘅不對稱有冇結構意義。

## 交接點 (從 O3)

- 最冷 10 中冷色: 8/10 (期望 5/10)
- 最熱 10 中熱色: 6/10 (期望 5/10)
- 冷斑 (節點 0) 主導冷端 (-134.19 μK)
- 已有: node_temps.txt + 著色

## 第一步

Binomial 檢驗 + 剔除節點 0 敏感性

---

## Handoff 處理記錄

| # | 日期 | 來源 | 類型 | 內容 | 處置 |
|:-:|:---|:---|:---|:---|:---|
| — | 2026-12-26 | problem_register | 入站掃描（ledger 直讀） | ledger 篩 `owner==O24 & pid≠O24` → **0 條**；`status` incoming **0**、待承接 **0** | 無需回執 |
| — | 2026-12-26 | 本目錄文檔 | 幽靈 handoff 掃描 | 全文 grep `移交\|handoff\|處置\|待處理\|待辦\|TODO\|已接納` → **0 命中**（本節 append 前） | 無幽靈交接 |

**幽靈 handoff = 0 之正向證據（三件並報）**：
1. 本檔 append 前原始段 mtime = `2026-08-17 15:58:32`（原始建立時刻，早於本記錄任何一輪寫入 ⟹ 無他人 append）；
2. 原始段塊標題只有「任務 / 交接點 (從 O3) / 第一步」三節，與 O3 交接原文逐字對得上，無外來段；
3. register ledger 無 `owner==O24` 且 `pid≠O24` 之事件（0 條），亦無 `target_pid==O24` 之未回應事件。

## 狀態同步（2026-12-26）

- 四件套補齊：`problem_start.md`／本檔／`README.md`／`final_result.md`（＋ 時序索引 `01_problem_record.md`、推導報告 `02_results.md`）
- register：`state=closed`、`verdict=closed`（原先 `open`/`inferred` 係 backfill 猜測，已按文檔同步）
- 決定性：MC 固定 `seed=20260821`，`scripts/01` 兩跑 stdout 與 data 檔 byte-identical
- 全鏈審計：`scripts/03_audit_verify.py` → **43/43 PASS**（兩跑 JSON + stdout byte-identical）
- commit/push：`73d2cc44`（10 檔, +1077/−22, 越界檔 0）→ `3d8e1065..73d2cc44 master -> master`
  （gate 自報 `OK — 7938 events, chain clean`；本 O register drift 0）
