# O224 docs/11 — SQ3：固定軸組之精確 max（2026-12-28，第八輪）

> 接 `docs/10` §3 之殘留 **SQ3**：固定軸組（`argmax`／`first8`）下 C_2I 之精確 max。
> 腳本 `scripts/22_sq3_fixed_axis_search.py`（＋歸檔 `22_sq3_fixed_axis_search_v1.py`，SA 初版）｜
> `data/22_sq3_fixed_axis_search.json`｜`logs/22_sq3.out`。

## 0. 化約（先於數字）

`x ∈ GF(2)^960`（0↔+1）下，960 條方程 `A x = c` 唔可滿足（`scripts/21` UNSAT）。對任何 x，令
`K(x) = #違反方程 = wt(A x + c)`，則 **`M4_num = 960 − 2K`**。精確 GF(2) 消元：**rank(A) = 599**（兩個軸組皆同）
⟹ 餘維 361 ⟹ SQ3 ＝ **coset-leader / syndrome-decoding**（[960,599] 二元碼、361-bit syndrome）。

## 1. 結果

| # | 項 | 結果 |
|:-:|:--|:--|
| **U1** | rank / codim | **599 / 361**（argmax 與 first8 相同）|
| **U2** | 混合搜索（K 響應起點 → 貪心下降 → ILS 20000 tours × 2 seeds）| **K = 80 ⟹ M4 = 800/120 = 20/3 = 6.666667**（**兩個軸組都達到**）；per-term 違反數：argmax `[7,11,18,8,5,15,10,6]`、first8 `[12,2,9,17,17,9,4,10]`；見證 bits 存 `data/22`（獨立重算 K=80 ✓）|
| **U3** | z3 pseudo-Boolean（PbLe over 960 violation indicators）| T=88／80／70 各 120 s 皆 **unknown** ⟹ 唔可行（記錄）|
| **U4** | 小權重窮舉（syndrome meet-in-the-middle，wt ≤ 4）| **none ⟹ K\* ≥ 5 ⟹ M4 ≤ 950/120** |
| 附 | 由隨機起點 SA（v1 腳本）| K≈116–118（M4 696–728）—— 遠弱於貪心＋ILS |

## 2. 界限

```
800/120 = 6.666667  ≤  max（固定軸組）  ≤  950/120 = 7.916667      （K* ∈ [5, 80]）
```

- 兩個軸組各自 4 次 30k-tour 獨立搜索全停喺 **K=80**（+ 本輪 2 次 20k tours）⟹ 80 極可能 = K*，但**未有證明**。

## 3. 方法記錄（如實）

1. z3 PbLe 唔掂（unknown）。
2. 隨機起點 SA 弱；由凍結 K 響應起點＋貪心下降＋ILS 強（K 224 → 108 → 80）。
3. 小權重 MITM 只做到 wt ≤ 4（960² pair-sum 級別）；wt 5+ 需要更大量記憶／更好算法。
4. 軌道分塊唔可行：8 條 h 生成子群 `|H| = 120`（index 1）⟹ 無分解。

## 4. 殘留

| # | 項 | 狀態 |
|:-:|:--|:--|
| **SQ3** | 固定軸組精確 max | 🟡 **仍開放**：`800/120 ≤ max < 950/120`（K* ∈ [5,80]）；下一步 = MaxSAT/ILP 精確解、或對偶证书 packing 上界 |
| — | SQ2（類界 8）、SQ1（8）| ✅ 已閉合（docs/10、docs/09）|
