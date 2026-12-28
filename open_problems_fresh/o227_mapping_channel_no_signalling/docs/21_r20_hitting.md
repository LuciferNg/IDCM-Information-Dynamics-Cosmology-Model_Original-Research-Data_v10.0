# O227 R20 — N-f：化歸為「5-probe 三重覆蓋」；LP 界 3/2；爬山最佳 over=8；MILP 1500 s 未決

> 2026-12-28；開題自 N-f。凍結機器；精確重建 192 欄；seed 4242。腳本 `scripts/24_r20_hitting.py`；`data/24_r20_hitting.json`、`logs/24_r20_hitting.out`（**3/3 PASS**）。

## 化歸（初等）

6 probes 若能分離 60 cosets ⟹ 其中任 5 個之塊必 ≤2（否則三重態在 5-bit 已同 ⟹ 6-bit 至多二分 ⟹ 撞）。
反向：5 probes 全部塊 ≤2 ⟺ 無三重 coset 對 5 probes 全同 ⟺ 5 probes 覆蓋全部 34,220 個三元組。

**⟹ N-f ⟺ 無 5 probes 能覆蓋全部三元組（即 triple-hitting number ≥ 6）。**

## 判決

| tag | 謂詞 | 實測 |
|:--|:--|:--|
| W1 | probe 族結構 | 192 相異欄；重數 `{3:120, 5:60, 7:12}`；軸集 16 類 × 12 欄 |
| W2 | LP 鬆弛（HiGHS）| 對覆蓋 LP **3.000**；三重覆蓋 LP **2.000**（皆 ≤5 ⟹ LP 證不了）|
| W3 | 直接局部搜尋（80 重啟，seed 4242）| 最小 `over = Σ_b max(0,|b|−2)` = **8**；塊 `{2:18, 1:8, 4:4}` |

## 未決（如實記）

- **MILP**（5-probe 三重覆蓋可行性，HiGHS `milp`，34220 約束 × 192 二元）：`time_limit 1500 s` → **Time limit reached，無解亦未證不可行**（scratch log `o227_r20l_probe.out`；下界 3、最好解 6）。
- 故 **N-f 仍開**；本輪只收窄：
  1. 化歸至三重覆蓋（三行可檢，免去 6-probe 直接列舉）；
  2. LP 鬆弛 2（三重）／3（對）+ 局部搜尋 over=8（皆距 0 有距離）；
  3. 192 欄 = 16 軸集類 × 12 → 對稱約化之門（未用）。
- **仍待**：證 triple-hitting number ≥ 6（或造出 5-probe 覆蓋 = 見 60 類）。

## 殘留

- **N-f**（唯一未關）：等價於「5 probes 覆蓋 34220 三元組不可能」。
