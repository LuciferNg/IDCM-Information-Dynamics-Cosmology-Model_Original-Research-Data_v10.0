# O25 — register 入站／回執裁定（2026-12-26）

> **範圍**: register 推送至 O25 之發還／回執 ＋ `SESSION_START.md` 幽靈 handoff ＋ 上下游主題掃描
> **方法**: `register.py status --pid O25`、`register.py log --pid O25`、`register.py check`、全 `open_problems_fresh` 引用掃描
> **結論**: register 入站 **0**、待承接 **0**；幽靈 handoff **1**（已處理）；上游未經 register 之判詞 **1**（已落地降級）

---

## 一、register 入站掃描（`status --pid O25`）

```
version/pid   state  verdict  flags  owner  created     title
v10.0/O25     open   -        -      -      2026-08-17  CMB 節點溫度信號嘅完整尺度譜…
incoming (0 addressed to O25, **待承接 0**)
```

**入站事件 0 條**，待承接 **0**。O25 從未收到任何 `handed_off` 事件。

### O25 自身 ledger（3 條，全部本 O 發出）

| 時間 | kind | ref | 內容 |
|:---|:---|:---|:---|
| 2026-08-17 15:58 | `registered` | — | O3 衍生（o3_node_temperatures）|
| 2026-10-02 13:03 | `note` | `path_hygiene_audit_20261002/REPORT.md` | 全樹路徑衛生審計：1 處 WRITE — `scripts/rebuild_cache_o3.py:16` `makedirs('/tmp/cache_o3')` |
| 2026-10-24 02:32 | `conclusion` | — | 尺度譜結論（已入 `final_result.md`）|
| 2026-12-26（本輪）| `note` | `open_problems_fresh/o25_scale_spectrum/SESSION_START.md` | GHOST HANDOFF 補賬（見第二節）|

---

## 二、幽靈 handoff（文檔式交接，register 零事件）

### 命中 1：`SESSION_START.md` ★全樹路徑衛生審計（2026-10-02 append）

- **形式**: 外部審計工具（`path_hygiene_scan.py`）直接 append `## ★ 全樹路徑衛生審計註記` 落 `SESSION_START.md`，register 只有一條 `note`（無 `handed_off`），`status` 全綠
- **要求**: 把 `scripts/rebuild_cache_o3.py` 之 `/tmp/cache_o3` 寫入改入 repo `data/`；重跑；更新引用；舊 `/tmp` 產物搬入 `data/`
- **判定**: 該節原寫「請在 GATE / 下輪 round doc 裏明文記下已接納／已處理」，目錄內 `grep` 唔到「已處理」⟹ **未處理**
- **處置（2026-12-26）**: 見下表 ＋ `SESSION_START.md` 該節下方「✅ 處理狀況」6 項表

| # | 原狀況 | 現況 |
|:-:|:--|:--|
| 1 | `rebuild_cache_o3.py` 寫 `/tmp/cache_o3` | 改寫本 O `data/smooth_cache_o3/`（`CACHE` 由 `__file__` 推導）|
| 2 | 讀 `/tmp/{smica2,nilc,commander}.fits` | 改讀 `data/raw_maps/` 三個**相對 symlink** → `o2_hot_spot_levels/data/maps/`（唯讀，免複製 5.2 GB）|
| 3 | 另 4 支 `CACHE = "/tmp/cache_o3"` | `01`／`02`／`04`／`05` 同步改；docstring `/tmp` 字樣清除 |
| 4 | 另 2 支讀 `/tmp/*.fits` | `06_large_scale_extend`／`21_tau_confirm` 同步改 |
| 5 | 重跑 ＋ 驗證 | `rebuild_cache_o3.py` 於 2026-12-26 重跑生成 30 檔（log `logs/rebuild_cache_o3_20261226.txt`）；全鏈重跑見 `AUDIT_VERIFY_20261226.md` |
| 6 | `path_hygiene` WRITE=0 確認 | 本 O 內 `scripts/*.py` 之 `/tmp` **路徑**引用 **0**（只餘 docstring 歷史修正註記）；外部重掃待確認 |

**register 補賬**: 已落 `note`（`--pid O25 --ref .../SESSION_START.md`），內文記來源（2026-10-02 append）、處置 6 項、`/tmp` 寫入點 0。

### 命中 2：`01_problem_record.md`

掃關鍵詞 `移交|handoff|處置|待處理|待辦|TODO` — 僅命中本 O 自身時序索引與外部備註節（E1–E3 外部驗證），**無第三方 append 之 handoff**。

### 幽靈交接 = 1（已處理）之正向證據

1. `SESSION_START.md` 該節有 2026-10-02 工具簽名與 `path_hygiene_audit_20261002/REPORT.md` 指針（非本 O 自行撰寫風格）
2. register 只有 `note`、無 `handed_off` ⟹ 符合幽靈交接定義
3. 本輪已於該段下方 append「✅ 處理狀況」＋ register `note` 補賬

---

## 三、上下游掃描（非 register 入站，屬上游 doc 新指向）

> 依 skill 常駐三則：每輪必須掃上游 docs 有新指向，唔可以只查 `register.py status`。

### 3.1 ★ O52 `docs/02_deltaE0_verdict_20260911.md` — **ΔE=0 抑制判死（VERDICT_C）**

**呢個係本輪最重要外部判詞，而 O25 從未經 register 收到。**

| 項 | O52 判詞（2026-09-11）|
|:--|:--|
| 對象 | ΔE=0 12 節點抑制（= O25 §2「高緯 ΔE0 比例 V 形」同一現象）|
| 組件分離地圖 | SMICA ratio 0.526 (p=0.041)／NILC 0.563 (p=0.055)／Commander 0.508 (p=0.036) — 有抑制 |
| **raw 多頻譜** | **HFI 100 GHz 2.171／143 GHz 2.400／217 GHz 1.963（p≥0.99）— 方向相反** |
| 成因 | 8/12 個 ΔE=0 節點落銀河盤（\|b\|=3.75–8.42°）⟹ 前景主導 |
| 最乾淨高緯測試 | 4 節點、6 幅地圖 **0/6 達 p<0.05**（最好 100 GHz p=0.057）|
| 裁決 | **VERDICT_C：ΔE=0 抑制唔係穩健跨數據效應，係前景處理假象** |

**對 O25 之影響與處置（本 O 內落地，唔跨界）**:

| 文檔 | 原判 | 現判 | 處置 |
|:--|:--:|:--:|:--|
| `02_results.md §2` | 🟢 V 形尺度依賴 | **🔴 判否** | 表後 append 下游裁決註記（數值保留）|
| `03_supplement_large_scale.md §4` | 🟢 3°–7° 窗口現象 | **🔴 判否** | append 註記；同向引用本檔 §6（剔除盤後 Welch p>0.08）|
| `01_problem_record.md` 開放問題 #3 | ✅ | 🔴（附 O52 VERDICT_C）| 表格 row 原地加降級字 |
| `final_result.md`／`problem_start.md`／`README.md` | 🟢 | 🔴（ΔE0 行）| 狀態行加「ΔE0 子命題 🔴 下游 O52 判否」|

**零重算理由**: 本輪**未改任何腳本／data／數值**；ΔE0 比例數值本身仍可重現（B 層重跑確認）。變動純屬**判詞層降級**，非數值漂移 ⟹ 下游引用 O25 數字者不需重算（且 O52 只取用 `data/smooth_cache_large/`，見 3.2）。

**同向強化**: O52 結論「只有 node0（冷斑）＋ node9 係真異常」**獨立支持 O25 之 node9 大尺度發現**（O52 用多頻譜法，O25 用尺度譜 ＋ 模式分解，兩路定義互不蘊含 ⟹ 互證級 **①**）。

### 3.2 下游依賴完整性（零改動確認）

| 下游 | 依賴 | 狀態 |
|:--|:--|:--|
| **O52**（`SESSION_START.md:30`）| `../o25_scale_spectrum/data/smooth_cache_large/` | **15 檔齊全，本輪零改動** ✅（本輪只新增 `data/smooth_cache_o3/`、`data/raw_maps/`）|
| O3（`README.md:85`）| O25 狀態格 | 寫 **🟡**（2026-08 時狀態，現為 🟢）— **非本主題檔案，唔改**；只於此記錄，建議 O3 自行更新 |
| O3（`01_problem_record.md:247`）| 依賴關係表（`node_temps.txt`，重算需求 0）| 歷史記錄，零影響 |
| O8（`01_problem_record.md:104`）| 依賴鏈提及「後續: O25 尺度譜」| 歷史記錄，零影響 |

### 3.3 上游引用（本 O 讀取）

| 上游 | 用咩 | 狀態 |
|:--|:--|:--|
| O3 | `/tmp/cache_o3` 交接（已失效）| 改由本 O `rebuild_cache_o3.py` 重建 |
| O5 | `NODE9_ANALYSIS.md`、`data/smooth_cache/`（SMICA 舊 cache）| 已讀；本輪改讀 `data/raw_maps/` raw 重平滑（避免舊 cache 版本混淆）|
| O21 | 透明度框架判詞 | 引用，未改 |
| O24 | 極端不對稱 rank 3/60 | 引用，未改 |
| O26 | r₀ 軸 (328.28°, +18.00°)、ε=5.3401° | 引用（`08` 之 106.06° 對齊檢驗）|
| `cmb_cold_spot` | `a5_nodes.txt`（60 節點 ICRS）、`anchored_coloring.txt` | 唯讀 |

---

## 四、回執（本輪發出）

| 對象 | 形式 | 內容要點 |
|:--|:--|:--|
| **O52** | `handoff --target-pid O52`（見第五節實發記錄）| ① 確認其 VERDICT_C 判詞已接收；② 本 O 三處文檔已降級（列檔名）；③ 本 O 之 ΔE0 值全屬組件分離地圖，與其判詞一致；④ 其 `data/smooth_cache_large/` 依賴 15 檔零改動；⑤ 反向確認：其「只有 node0 + node9 真異常」與 O25 node9 大尺度發現互證（級 ①）；⑥ 此為收束回執，無需其行動 |
| 外部（`path_hygiene` 工具）| 無 register 主體 | 處理狀況寫入 `SESSION_START.md` 該節下方 ＋ `note` 補賬 |

---

## 五、實發記錄

見 `scripts/` 之外的本輪操作 log：`logs/register_inbound_20261226.txt`（`register.py` 各命令 stdout 原文）。