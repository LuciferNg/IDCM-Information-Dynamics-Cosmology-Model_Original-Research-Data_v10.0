# O224 docs/13 — SQ3 續（二）：判決查詢（Σv ≤ 79）＋ 長跑（2026-12-28）

> 接 `docs/12`（K\* ∈ [26,80]）。本輪改為**判決式**：問「有冇 x 使 K(x) ≤ T？」（CP-SAT，同 docs/12 編碼
> ＋ `sum(v) ≤ T`）。若 T = 79 得 **INFEASIBLE** ⟹ K\* = 80 ⟹ SQ3 閉合（配 K=80 見證）。
> 腳本 `scripts/24_sq3_cpsat_decision.py`｜`data/24_sq3_decision.json`｜logs `24_sq3_decision_T79*.out`。

## 1. 結果

| run | time limit | status |
|:--|--:|:--|
| `--bound 79`（前景）| 540 s | **UNKNOWN** |
| `--bound 79`（背景長跑 proc_d2e3505f5e92）| 3000 s | *進行中* → 結果以 `logs/24_sq3_decision_T79_long.out` 為準 |

## 2. 備註

- UNKNOWN ≠ 任何結論：K\* ∈ [26, 80] 不變（docs/12）。
- 長跑若 INFEASIBLE ⟹ K\* = 80（SQ3 閉合）；若 FEASIBLE ⟹ 新見證（K ≤ 79，改上界）。
- 判詞不變：(a)🔴 (b)🔴 (c)🔴 (d)✅ (e)✅。


## 3. 長跑結果（2026-12-28 16:17；append-only）

`--bound 79 --time 3000 --axes argmax`（proc_d2e3505f5e92，8 workers）→ **UNKNOWN**，wall = 3000.5 s
（`logs/24_sq3_decision_T79_long.out`；`data/24_sq3_decision.json`：status UNKNOWN、time_limit_s 3000、wall_s 3000.5）。

- 未得 INFEASIBLE／FEASIBLE ⟹ **K\* ∈ [26, 80] 不變**（docs/12），**SQ3 🟡 仍開放**。
- 註：決策式（無 objective）timeout 時**冇返回 dual bound**；3 倍時間（540 → 3000 s）未見收斂訊號。
- 判詞不變：(a)🔴 (b)🔴 (c)🔴 (d)✅ (e)✅。
