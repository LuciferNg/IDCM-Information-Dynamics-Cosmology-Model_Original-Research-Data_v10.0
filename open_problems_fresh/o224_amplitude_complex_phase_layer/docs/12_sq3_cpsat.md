# O224 docs/12 — SQ3 續：CP-SAT 雙界（2026-12-28）

> 接 `docs/11` §4（SQ3 開放，K* ∈ [5,80]）。本輪用 OR-tools CP-SAT 收緊下界。
> 腳本 `scripts/23_sq3_cpsat.py`｜`data/23_sq3_cpsat.json`｜`logs/23_sq3_cpsat.out`、`logs/23_sq3_cpsat_540.out`。

## 1. 編碼

960 個 BoolVar `x`（響應 bits）＋ 960 個 violation `v`；每條方程
`AddBoolXOr([x_a,x_b,x_c,x_d,v_e])`（rhs=1）或加一個固定-True literal（rhs=0）⟺
`v_e = 1 ⟺ 方程被違反`。目標 `Minimize(sum(v))`。以 `data/22` 之 K=80 見證作 hint。

## 2. 結果（argmax 軸組）

| wall time | objective | dual bound | 出處 |
|--:|--:|--:|:--|
| 300 s | 80 | 23 | 測試 run（`logs/23_cpsat_test.out`）|
| 420 s | 80 | 23 | `logs/23_sq3_cpsat.out` |
| 540 s | 80 | **26** | `logs/23_sq3_cpsat_540.out`；`data/23_sq3_cpsat.json` |

⟹ **K\* ∈ [26, 80]** ⟹ **M₄ ∈ [800/120, 908/120] = [6.6667, 7.5667]**。
（對照 docs/11：之前 5 ≤ K* ≤ 80。）

## 3. 備註

- CP-SAT 之 `BestObjectiveBound` 係合法對偶界（LP/presolve 推理）。
- 之前 z3 PbLe 3×120 s 全 unknown；CP-SAT 有進展但下界升得慢（420→540 s 才 +3）。
- 下一步：更長 run、利用 2I 左乘對稱破缺、或對偶证书 packing。
- 判詞不變：(a)🔴 (b)🔴 (c)🔴 (d)✅ (e)✅；SQ3 🟡 仍開放（K*∈[26,80]）。
