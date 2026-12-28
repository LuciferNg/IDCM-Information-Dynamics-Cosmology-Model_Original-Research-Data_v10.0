# docs/15 — 第十六至十七輪（2026-12-28）：E5 定義更正 ＋ n = 5（M5）全域攻擊

**腳本**：`scripts/10_e5.py`（更正後）、`scripts/32_e5_global_attack.py`、`scripts/33_e5_deep_search.py`
**產物**：`data/10_e5.json`（更正）、`data/11_determinism.json`（重驗）、`data/32_e5_global_attack.json`、`data/33_e5_deep_search.json`
**日誌**：`logs/10_e5.out`、`logs/11_determinism.out`、`logs/32_e5_global_attack.out`、`logs/33_e5_deep_search.out`

---

## 0. 摘要

1. **更正**：第三輪 `10_e5.py` 之 E5 加速器 loop 偏離 `E_n` 正典（d、e 兩因子各多推一步 `h`）。當時之 probe tuple `(0,1,0,1,0)` 在正確／錯誤兩式**皆取 0**，故 probe PASS 係空洞。修正後 `max|E5| = 48/120`（argmax 改為 `(V00,V00,V01,V02,V00)`）；值集、off-grid、三角界數字不變 ⟹ n = 5 判詞不變。
2. **n = 5 攻擊**：`M5 = F5(e) + G5(e')` 分離恆等 12/12 驗證；池內精確（k = 3 → 272/120；k = 4 → 336/120）；全域 heuristic 下界 **560 → 640/120**，2-flip 局部最優，exact 整數覆核一致。LHV 界 480/120 被超（與 n = 4 之 512/120 同一語意 caveat，見 docs/08）。

---

## 1. 更正：第三輪 E5 之定義偏差

### 1.1 正典定義

`docs/01` L65／`docs/04` L99 之 `E_n` 定義（先讀後進位）：

```
E_n(a_1..a_n) = (1/120) Σ_s Π_{j=1..n} K[ s · h_{a_1}···h_{a_{j−1}} ][ a_j ]
```

對照 `scripts/09_global_n.py`（E3／E4 實作，L108–110／L431–432）確認其為 read-then-advance。

### 1.2 第三輪 `10_e5.py` loop 之實際算式

舊 loop（原文已於本輪更正，備份 `~/.hermes/cache/scratch/10_e5.py.bak_20261228`）：

```
s4   = NMUL[s4c, hxa[d]]      # 先推 h_d
W4   = W3 * KA[s4, d]         # 再讀 d
D4   = signed bincount(s4)
V    = D4 @ T                 # T[s',e] = K[s' · h_e][e]  → e 也多推一步
```

即舊式為

```
E5_old = (1/120) Σ_s K[s][a] K[s h_a][b] K[s h_a h_b][c] K[s h_a h_b h_c h_d][d] K[s h_a h_b h_c h_d h_e][e]
```

（d、e 兩因子各多推一步 `h`）。

### 1.3 為何未被捉

- probe tuple `(0,1,0,1,0)` 在**兩式**都 = 0 ⟹ probe PASS 恆真（空洞）。
- `07_audit` A10 只核結構欄位（`off_grid`、`absmax_num` 存在、`decisive` 一致），不核算式。

### 1.4 修法與重跑

- loop 改正為 read-then-advance：`W4 = W3*KA[s4c,d]`、`s5 = NMUL[s4c,hxa[d]]`、`V = D5 @ KA`；
- probe 改為 3 tuples：`(0,1,0,1,0)`、`(0,0,0,1,2)`、`(0,0,0,0,0)`；其中 `(0,0,0,1,2)` 係**鑑別性** tuple（舊式 48、正典 0）；
- `10_e5.py` 重跑：**2/2 PASS**；`max|E5| = 48/120` at `(V00,V00,V01,V02,V00)`；off-grid 0；值集 `{0,16,32,48}`；
- `11_determinism.py` 重跑：**3/3 PASS**（D1/D2/D3）。

### 1.5 影響表

| 量 | round 3 舊 | 更正後 |
|---|---|---|
| max\|E5\| | 48/120 | 48/120 |
| argmax | (V00,V00,V00,V01,V02) | (V00,V00,V01,V02,V00) |
| 值集 | {0,16,32,48} | {0,16,32,48} |
| off-grid | 0 | 0 |
| 16·max\|E5\| | 768/120 = 6.4 | 768/120 = 6.4 |
| n = 5 判詞 | OPEN | OPEN |

⟹ **無下游數字改動**（唯一改動：argmax 字串）。

---

## 2. `scripts/32_e5_global_attack.py`（round 16）— n = 5 攻擊

預註冊 P1–P5；**5/5 PASS**。

| claim | 內容 | 結果 |
|---|---|---|
| P1 | E5 表重建（正典定義；62⁵ = 916,132,832 項） | max 48 at (V00,V00,V01,V02,V00)；值集 {0,16,32,48}；off-grid 0 |
| P5 | `M5 = F5(e) + G5(e')` 兩極值恆等；12 個 outers 全 62×62 枚舉 | 全部 lhs = rhs |
| P2 | 池內精確：前 k 個 vertex 軸（k=3：59,049；k=4：1,048,576） | 272/120、336/120；≥480 者 0 |
| P3 | 全域 heuristic（600 restarts ＋ 400 kicks） | **560/120 = 4.6667** at `(V08,E07,E27,E12,E28,E11,V06,E03,F15,V09)`；random 400,000 樣本 max 304 |
| P4 | 最佳 tuple 之 exact 整數重算 | table = −560 = exact |

---

## 3. `scripts/33_e5_deep_search.py`（round 17）— 深搜

預註冊 Q1–Q3；**3/3 PASS**。

| claim | 內容 | 結果 |
|---|---|---|
| Q1 | 深搜：168,914 restarts（600 s）＋ 117,437 kicks（400 s） | **640/120** at `(E03,V05,F02,V08,F01,E18,V09,E18,V01,F04)`；exact = −640（與表一致）|
| Q2 | 2-flip 局部最優（45 對 × 62² 全枚舉） | 無改進（best2 = 640）|
| Q3 | 交叉核對 ≥ round 16 之 560 | 640 ≥ 560 ✓ |

---

## 4. 判定與含意

- **(c) 判詞不變**：n = 4 全域 = 512/120（docs/06）；n = 5 現時 **下界 640/120**、**上界 768/120 = 6.4**（三角界 16·max|E5|） ⟹ `max|M5| ∈ [640, 768]/120`，**未閉合**。
- 超過 LHV 界 480/120（= 4）——與 n = 4 之 512/120 同語意：`E_n` 係**序貫 correlator**（`s←s·h`），並非 Bell setting；docs/08 已裁此語意。
- 下界係**heuristic**（非證明 max）；2-flip 局部最優只屬局部性質。
- 下一步（未做）：exact 全域（分離後 62⁸ 外層，成本 ≈ n = 4 之 62⁶ 再 ×62²）；或更緊放鬆界；或結構定理。

---

## 5. 方法學新增（33–35）

33. **對稱 probe 漏洞**：probe tuple 在正確／錯誤式子都取 0 ⟹ 該 probe 無鑑別力。probe 集合至少要有一個 tuple 在兩式**取值不同**（此處 `(0,0,0,1,2)`：舊 48、正典 0）。
34. **同族算式要對照上游實作**：E5 之 fetch 次序直接比對 `09` 之 E4 loop（read-then-advance），唔可以只信自己 docstring 一致。
35. **更正影響評估**：更正後要列出「舊值／新值／判詞」三欄；此處 max、值集、off-grid、16·max 全同，只有 argmax 改 ⟹ 無下游重算。


---

## 6. 第十八輪（2026-12-29）：續推 — 池 k = 5 ＋ 長搜 ＋ 3-flip

`scripts/34_e5_search_round18.py`（預註冊 R1–R4；**4/4 PASS**；`data/34_e5_search_round18.json`）。

| claim | 內容 | 結果 |
|---|---|---|
| R1 | 池內精確 k = 5（首 5 個 vertex 軸；5^10 = 9,765,625） | max 384/120 at (V04,V01,V04,V02,V02,V02,V01,V01,V01,V04)；≥480 者 0 |
| R2 | 長搜：357,832 restarts（1200 s）＋ 290,164 kicks（900 s） | best 仍 **640/120**（tuple 同 round 17）；exact −640 ✓ |
| R3 | 3-flip 局部最優（120 三元組 × 62³ 全枚舉） | 無改進（best3 = 640） |
| R4 | 交叉核對 ≥ 640 | 640 ✓ |

小結：池內趨勢 k=3 → 272、k=4 → 336、k=5 → 384；全域下界 640 未再推進（再 357,832 restarts ＋ 290,164 kicks），3-flip 局部最優。界不變：`max|M5| ∈ [640, 768]/120`。


---

## 7. 第十九輪（2026-12-29）：精確 5-塊極大化（exact block maximisation）

`scripts/35_e5_block5_exact.py`（預註冊 S1–S4；**4/4 PASS**；`data/35_e5_block5_exact.json`）。

| claim | 內容 | 結果 |
|---|---|---|
| S1 | 固定五個 primed 設定（p = (E03,V05,F02,V08,F01,E18,V09,E18,V01,F04) 之奇位），全枚舉 62^5 = 916,132,832 個 unprimed 組合 | max **640/120**（162 s）；improved = False |
| S2 | 對稱：固定五個 unprimed，全枚舉 62^5 個 primed 組合 | max **640/120**（163 s）；improved = False |
| S3 | 交替塊極大化（如改進則迭代） | 0 次迭代（無改進）|
| S4 | 交叉核對 ≥ 640 | 640 ✓ |

小結： incumbent tuple 喺**兩個 5-塊方向**都係精確最優（唔係抽樣、唔係 heuristic）⟹ 5-block local optimality 證畢。
連同 round 17–18 之 2-flip／3-flip 局部最優，下界 640/120 已冇局部可推嘅餘地；界不變 `max|M5| ∈ [640, 768]/120`。


---

## 8. 第二十輪（2026-12-29）：4-flip 精確 ＋ 池 k = 6

`scripts/36_e5_round20.py`（預註冊 T1–T3；**3/3 PASS**；`data/36_e5_round20.json`）。

| claim | 內容 | 結果 |
|---|---|---|
| T1 | 池內精確 k = 6（首 6 個 vertex 軸；6^10 = 60,466,176） | max **400/120** at (V02,V03,V01,V05,V04,V00,V00,V00,V04,V00)；≥480 者 0 |
| T2 | **4-flip 精確**：全部 C(10,4) = 210 個四元子集 × 62⁴ = 14,776,336，全枚舉 | 無改進（best4 = 640）；1931 s |
| T3 | 交叉核對 ≥ 640 | ✓ |

小結：池趨勢 k=3→272、k=4→336、k=5→384、k=6→400；4-flip 全部精確枚舉無改進 ⟹ 局部最優推到 **4-flip（任意四元）＋ 5-block（同側五元）**。界不變 `max|M5| ∈ [640, 768]/120`。


---

## 9. 第二十一輪（2026-12-30）：外層 8 維搜索 ＋ 精確內層極大化

`scripts/37_e5_outer_exact_inner.py`（預註冊 U1–U4；**4/4 PASS**；`data/37_e5_outer_exact_inner.json`）。

| claim | 內容 | 結果 |
|---|---|---|
| U1 | 分離恆等（內層精確）：24 個隨機 outer 上 `h(outer) = max(|max F + max G|, |min F + min G|)` 同 62×62 全枚舉一致 | agree = True |
| U2 | **外層座標上升 ＋ 精確內層**（(e,e′) 聯合最優，唔係交替）：102,912 隨機 restart（900 s）| best 仍 **640/120**；outer 同 round 17 |
| U3 | 外層局部最優：8 座標 × 62 值，精確內層 | 無改進（best3 = 640）|
| U4 | 交叉核對 ≥ 640 | ✓ |

小結：換言之，即使把 (e,e′) 用精確極大化（分離恆等），外層 8 維爬山仍停在 640。**10 萬次 outer restart 無改進** ⟹ 640 亦係外層座標上升嘅不動點。界不變 `max|M5| ∈ [640, 768]/120`。


---

## 10. 第二十二輪（2026-12-30）：外層 2-塊／3-塊精確極大化

`scripts/38_e5_outer_block23.py`（預註冊 V1–V3；**3/3 PASS**；`data/38_e5_outer_block23.json`）。

| claim | 內容 | 結果 |
|---|---|---|
| V1 | 外層 2-塊精確：28 對 × 62² = 107,632，精確內層 | best 640；ties 28（= 每對只係 incumbent 自已）；無改進 |
| V2 | 外層 3-塊精確：56 三元組 × 62³ = 13,346,368，精確內層 | best 640；ties 56（同樣只係 incumbent）；無改進（80 s）|
| V3 | 交叉核對 ≥ 640 | ✓ |

小結：**外層 3-塊精確局部最優**（不只 1 座標、連 2/3 個外層座標同時變都無改進）；ties = 每塊 1 個 ⟹ 喺所有 3-塊鄰域內，640 只由 incumbent 一點達到。界不變 `max|M5| ∈ [640, 768]/120`。


---

## 11. 第二十三輪（2026-12-30）：二十面體對稱 vs 凍結 tie rule

`scripts/39_symmetry_tiebreak.py`（預註冊 W1–W5；**5/5 PASS**；`data/39_symmetry_tiebreak.json`）。

| claim | 內容 | 結果 |
|---|---|---|
| W1 | 2I 之 120 個旋轉全部將 62 軸置換（bijective）| ✓；**distinct perms = 60**（±q 同旋轉）|
| W2 | 凍結讀出 K 之 tie 條目（u_a·R_s n_ref = 0）| **1,200 / 7,440** |
| W3 | 自然 τ 下之等變性 | mismatch **72,000 / 892,800**；只有 **10 / 120** 個 g 存在精確 row-permutation τ |
| W4 | 最佳 tuple 之 120 個軸置換影像之 \|M5\| | **count640 = 4 / 120**；min 0；max 640 |
| W5 | sanity（identity）| 640 ✓ |

W4 分佈（|M5| 值 → 個數；120 個旋轉）：`0:4, 16:30, 32:14, 48:16, 64:8, 80:10, 96:6, 112:4, 128:2, 144:4, 160:2, 272:4, 304:2, 336:2, 352:2, 464:2, 512:2, 560:2, 640:4`。

小結：**二十面體對稱被凍結 tie rule 破壞**（16% 條目為 tie ⟹ 等變性失效，只有 10 個 g 保結構 = n_ref 之 stabiliser）⟹ **唔可以用對稱性縮減搜索空間**；最佳點 640 之對稱影像大多遠低於 640（只有 4/120 保住 640，最低 0）。
