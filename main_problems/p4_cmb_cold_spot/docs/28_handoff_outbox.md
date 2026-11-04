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