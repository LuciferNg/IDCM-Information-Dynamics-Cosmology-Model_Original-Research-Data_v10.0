> ## 🔴 註（2026-11-05）
> 本文為 handoff **發送記錄**（歷史，原文不動）。其中「真圖 = Truncated dodecahedron」一條
> 係**換錯圖**之產物，**不得引用**：已於 §六 批次撤回，並另發 14 條更正 handoff；
> 正典為 **RID**（見 `docs/34`、`docs/51`）。

# 28 — Handoff Outbox（P4 相關，待發）

> **本檔只係草稿**。2026-11-04 session 硬禁令：嚴禁寫入 P4 以外任何檔案
> ⟹ `problem_register/register.jsonl` 未寫入。以下為待授權發送之 handoff 內容。

## 一、回執（incoming handoff 處理結果）

### H-1 `O1/edge-length → P4`（2026-11-04T03:18, ref `o1_edge_length/07_r2_upstream_fix_spec.md`）

**處理：✅ 已完成修正 + 全鏈重算**

- 三項驗收判準全中（scripts/32）：26.5651° / 10.8123° / 2/20 / 37.377368140650° 單值 / 20-20
- 錯群保持頂點集 = **False**；真群 = **True**
- `data/a5_nodes.txt` vs 錯 orbit 偏差 0.000054°；vs 真 orbit **21.403569°**
- 已重建：`data/a5_nodes_true.txt`（δ3 單值 15.108512871°）
- 真圖：**Truncated dodecahedron** 60v/90e/32f（20Δ+12十邊形），degree 3
- 下游重算：SMICA 統計全部反轉（z −3.25σ → **+1.14σ**, p 0.0186 → **0.7525**）
- 詳見 `docs/27_true_orbit_audit.md`

**→ 回執建議**：`O1/MR7` partial → **closed**（上游已修）；cite `main_problems/p4_cmb_cold_spot/docs/27_true_orbit_audit.md`

### H-2 `O83 → P4`（2026-10-23T19:40, ref `o83_correlator_cmb/docs/06_a3_a5_a6_attack.md`）

**處理：✅ 已獨立驗證 + 文檔更正**

- 重算 Planck PR3 TT-full（2507 行實讀）：RMS = 110.7769 μK = 4.064463e−5（O83 全對）
- ε⁵/8 偏差 −72.9%（3.69×）；需 14.5669° 平滑（非任何註冊角）
- 已改：`docs/26_rms_smoothing_audit.md` + README/final_result
- 新殘項：`P4/rms-smoothing-angle`（14.5669° 結構來源）

**→ 回執建議**：O83 已收；P4 側已完成，不需再跟。

## 二、對外通知（P4 → 下游 12 個 O）

**訊息核心（共用）**：`a5_nodes.txt` 非真 A₅ orbit（錯 5-fold 軸），已由
`a5_nodes_true.txt` 取代。若該 O 使用 a5_nodes 之**節點位置／軸／最近鄰／圖結構**，
其結論須重評。真 orbit 特徵：δ3 單值 15.108512871°；最近鄰 19.468175°×30 +
26.091352°×60；圖 = truncated dodecahedron（degree 3, 90 邊, 20Δ+12十邊形）。

| # | target | 需重評之依賴 | P4 已知影響 |
|:-:|:--|:--|:--|
| 1 | O2 | a5_nodes 節點位置 | 規格 §5 已述：O2 核心結論零依賴 a5_nodes（已回覆不受影響） |
| 2 | O3 | 60 節點溫度統計 | 新值：mean 2.21 / std 52.46 μK（舊 45.8） |
| 3 | O4 | 節點集/Fibonacci 等級 | 圖由 4-regular 改 3-regular，等級模型須重評 |
| 4 | O5 | catalogue 對比（節點位置） | 60 點位置全換 |
| 5 | O7 | 阻挫分佈 32 | 真圖阻挫 = 24（錨定），非 32 |
| 6 | O26 | node57 對徑區域 | **真 orbit 無對徑節點**；node57 前提消失 |
| 7 | O136 | γ 譜/節點 | 未評估，需依賴審核 |
| 8 | O137 | 9 模式 = I-60 軌道 | I-60 軌道定義或受影響 |
| 9 | O143 | 節點/著色 | 著色結構改變 |
| 10 | O150 | 未評估 | 需依賴審核 |
| 11 | O182 | 未評估 | 需依賴審核 |
| 12 | O223 | |GeoAut|=60 手性 I | 手性幾何體改為 truncated dodecahedron（δ_m=9.734088°） |

## 三、register 建議指令（待授權執行）

```
# 回執
register.py progress --pid O1/MR7 --verdict closed --ref main_problems/p4_cmb_cold_spot/docs/27_true_orbit_audit.md \
  --note "P4 已修上游 5-fold 軸；a5_nodes_true.txt 重建，δ3 單值 15.108512871°；真圖 truncated dodecahedron"

# 新殘項（已在 2026-10-24 註冊一條，本輪再加）
register.py register --pid P4/true-orbit-downstream --owner P4 --state open \
  --title "P4 殘項: 真 orbit (truncated dodecahedron) 下之符號機制與統計重推" \
  --ref main_problems/p4_cmb_cold_spot/docs/27_true_orbit_audit.md

# 對外 12 條
register.py handoff --pid P4 --target-pid O26 --ref main_problems/p4_cmb_cold_spot/docs/27_true_orbit_audit.md \
  --note "..."
```
---

## 六、2026-11-05 更正批次（撤回 11-04 錯前提 handoff）

**觸發**：調律者指出 IDCM 選圖 = **Rhombicosidodecahedron + 手性偏轉**，非「A₅ 任意 orbit」。
實測 `a5_nodes.txt` = RID（60v/120e/62f, degree 4, χ=2），即 IDCM 原選圖本身。

### 6.1 逐條判定

| # | 原 handoff | 原內容 | 判定 | 處置 |
|:-:|:--|:--|:--:|:--|
| 1–12 | P4 → O2, O3, O4, O5, O7, O26, O136, O137, O143, O150, O182, O223 | 「a5_nodes 非真 A₅ orbit；真圖 = truncated dodecahedron」 | 🔴 前提錯 | 已發更正（14/14 成功） |
| 13 | P4 → O6 | 「節點57 對徑前提消失（166.96°）」 | 🔴 錯 | 已更正：RID 節點0↔57 = **174.659897°**，對徑關係**仍成立** |
| 14 | P4 → O38 | AA5：ε⁵/8 需 14.5669° 平滑 | ✅ 仍成立 | 不動（RMS 審計與 orbit 無關） |

### 6.2 更正要點（已發送）

① 「非真 A₅ orbit」→ **判斷錯誤**：δ3 四群只表示**點位微擾**，圖拓撲正確。
② 「真圖 = truncated dodecahedron」→ **撤回**：該圖係冷斑方向作種子之 orbit，非 IDCM 選圖。
③ 統計：RID + BFS 錨定 → 阻挫 |ΔT| 34.48 vs 53.12，打亂溫度重跑同流程 null（−0.61±7.39）
   → **p = 0.0050（2.6σ）**；前報 z=+1.14σ / p=0.7525 作廢。
④ RID 最大角距 174.6599°（節點0↔57），180−max = 5.34°。

### 6.3 二階污染（需對方自行處理）

`O4` 曾據 P4 11-04 handoff 向 **O1/edge-length、O3、O5、O7、O137、O223** 發出 6 條
「a5_nodes 非真 orbit，真檔 a5_nodes_true.txt」通知 —— 前提同樣錯誤。
P4 已發 handoff 要求 O4 自行更正（P4 不寫入 O4 目錄，版本/範圍閘）。

### 6.4 register 狀態

14 條更正 handoff 全部寫入（P4 → O2…O223、O6、O1/edge-length）；原文不動（append-only）。
