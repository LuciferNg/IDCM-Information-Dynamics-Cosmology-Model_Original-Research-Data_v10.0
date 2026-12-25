# O6 — Register 入站（發還/回執）裁定（2026-12-25）

> 建立 2026-12-25 19:46 HKT（`date` 核）· 新 dated 檔，舊文檔零改動（append-only 紀律）
> 入站：`target_pid == O6` 共 **2 條**（全部 `handed_off`，來源均為 P4）
> O6 出向歷史：**0**（本輪之前從未回執）· O6 記錄狀態：closed / closed（2026-10-20 收案，verdict closed）
> 本檔性質：register 入站裁定（導航＋判詞），**非新推導**

## 一、入站清單（jsonl 全文級）

| # | ts | 來源 | kind | ref | 主旨 |
|:-:|:--|:--|:--|:--|:--|
| 1 | 2026-11-05T00:39:02 | P4 | handed_off | `main_problems/p4_cmb_cold_spot/docs/27_true_orbit_audit.md` | 「O6 前提消失（2026-11-04）」：稱 a5_nodes 非真 A₅ orbit、真圖 = truncated dodecahedron（deg 3/90 邊/最大角距 166.963944°）、「對徑概念在 A5 orbit 不存在」；建議 O6 降 tombstone 或改立「近對徑」問題 |
| 2 | 2026-11-05T02:06:13 | P4 | handed_off | `main_problems/p4_cmb_cold_spot/docs/34_rid_correction.md` | **P4 更正（撤回 11-04 前次 handoff）**：① a5_nodes = Rhombicosidodecahedron（60v/120e/62f, degree 4, χ=2）= IDCM 原選圖本身；② truncated dodecahedron 🔴 撤回；③ 新統計 (RID+BFS) 阻挫邊 p=0.0050 (2.6σ)；④ **RID 最大角距 174.659949°，節點 0↔節點 57 = 174.659897° ⟹ 原 174.66° 對徑關係在 RID 下有效；前次「對徑前提消失」通知 🔴 撤回** |

## 二、裁定

### 2.1 時效判定
- **#2（11-05 02:06）係同源 P4 對 #1（11-05 00:39）嘅自行更正**，明文寫「撤回 11-04 前次 handoff」。
- P4 側 docs/27 檔頭亦已加 `🔴 本文件結論已作廢（2026-11-05，append-only 註記）`：「本文建基於 truncated dodecahedron 為真圖 之錯誤前提（換錯圖）。正典 = Rhombicosidodecahedron（60v/120e/62f, degree 4），見 docs/34、docs/51。不得引用」。
- ⟹ **#1 判 `closed-superseded`（已撤回）**；#2（+ docs/34）為最新生效判詞。

### 2.2 #2 對 O6 之關鍵內容（判詞）
1. **a5_nodes = RID = IDCM 原選圖**（唔係「錯 orbit」）；δ3 4 群與邊長分裂係 O137 chiral 偏轉 2.6722° 嘅結構性後果，唔係誤差。
2. **對徑結論仍成立**：RID 最大角距 174.659949°（= max pairwise）、節點 0↔節點 57 = 174.659897°、180−max = 5.34°。
3. 新統計（阻挫邊 |ΔT| Δ=+18.64 μK, p=0.0050, 2.6σ）屬 O3/P4 統計範圍，**唔喺 O6 判詞依賴面**；O6 只引上游 anchor-control 之 z=-3.24（圖自同構強制），其判詞更新屬 O3/P4。

### 2.3 O6 依賴面檢查
- O6 全部計算只依賴：`cmb_cold_spot/data/a5_nodes.txt` 之 60 點 RA/Dec 座標 → 圖（<28° 邊）→ BFS hop/著色 → 對徑對（>170°）→ SMICA 節點溫度。
- **零引用**：truncated dodecahedron、a5_nodes_true.txt、δ3 單值 15.1085°、19.4682° 邊長、5-fold 軸 — O6 目錄 grep **0 命中**（除本檔外）。
- ⟹ 依賴面 = 60 點集本身 + 圖拓撲；#2 明言 a5_nodes = IDCM 原選圖（正典）⟹ **O6 前提不受影響，維持原判**。

### 2.4 重驗（2026-12-25 實跑，`scripts/09_p4_handoff_verify.py` → `data/s09_p4_handoff_verify_20261225.txt`）
- `a5_nodes.txt` md5 `2dcffb473cd34fa2eac54ff12f64dbe4`（與 O5 同日記錄一致）。**19/19 PASS**，全部由原始座標重算、唔引 P4 數字：
  - max pairwise = **174.659949°** @(28,37)；angle(0,57) = **174.659897°**；180−max = **5.340051°**
  - >170° 對 = **30**（全為 174.6599±0.01）
  - 邊（<28°）= **120**、degree = **{4}**；邊長兩簇各 60（26.091319–26.091405 / 26.166309–26.166418）；每點最近鄰 26.091319–26.091382°
  - 平面嵌入：F = **62**，面尺寸 **{3:20, 4:30, 5:12}**，Euler χ = **2** ⟹ RID 身份
  - **O6 原有結構不變**：hop[57]=8、color[57]=1、著色=parity 全 60、對徑對同色 30/30、hop 和=8 30/30

### 2.5 回執對 O6 兩條之回應摘要
- #1：`closed-superseded`（被同源 #2 撤回；P4 docs/27 亦已作廢標記）。
- #2：**接受**；O6 判詞不變（四層解釋各層皆不依賴被撤前提，獨立重核 19/19 PASS）。無需 P4 行動。

## 三、處置（register）

- 2 條以 `handoff --receipt`（kind=`handoff_receipt`）回覆 —— O6 已 closed（2026-10-20），receipt 既標「已回應」、又**唔會**增添 P4 待承接。
- 目標 pid 原樣：`P4`（#1、#2）。ref = `open_problems_fresh/o6_antipode_check/REGISTER_INBOUND_20261225.md`。
- 另落一條 `note --pid O6` 記本輪裁定（自身 log）。
- **最終狀態**（`status --pid O6`，2026-12-25 實測）：`incoming (2 addressed to O6, **待承接 0**)`，2 條全部 `[已回應]`。
- **自查**：延誤 50 日（入站 11-04/11-05 → 處理 12-25）；根因＝O6 出向歷史 0 條（之前從未回執）、期間無 session 接手 —— 屬本方程序缺陷，非對方問題。
