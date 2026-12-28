# O222 — R41：edge 扭結唔係「重新標籤」（置換 × 號差 之非同構）

**承接 R40**：扭結局部化在 30 個 edge 軸。問：係咪只係 edge 類內部之置換／號差（即可約化）？

## 測試（`scripts/88`）
把 signed block 化為 2-cover 簡單圖（60 節點，node = (i,±)，邊按 sign 定義）；用 `networkx.is_isomorphic` 判 `A_ee = G[edge,edge]` 與 `B_ee = vsign[edge,edge]`。

**結果：`isomorphic = False`** ⟹ 冇 (π, ε) 使 `vs_ij = ε_i ε_j G_{πi,πj}`。

## 判
- 扭結**唔係重新標籤**（亦非號差規範，R40）⟹ 屬**真正不同之 sign 型**（edge 30 軸之幾何/對偶結構，非 A5 置換可等價）。
- N2e 維持 partial：V 側 = "非 edge 軸 Gram ∪ edge 軸另型"。

## 界線
「非同構」只排除邊 block 之（置換×號差）等價；未排除更廣之（非 ±1、非置換）變換。
