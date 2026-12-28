# O221 / docs/40 — Round 32b：線性階閉合審計（scripts/43）— V1/V2 窗口穩定性 FAIL、V4 BORDERLINE

**日期**：2026-12-28（預註冊 2026-10-11；host 執行 2026-12-28）｜ **腳本**：`scripts/43_linear_close_audit.py`（8 checks）
**結果**：**5 PASS + 3 記錄 FAIL**（零門檻放寬）｜ **輸出**：`logs/43_linear_close.out`
**接續**：docs/39（R32）、docs/37 附註（R31-N0 更正）、docs/20（判準）

## 0. 預註冊（凍結 2026-10-11；跑前修正）
R32（scripts/42）之直接後續：線性階（FD）deficit 之窗口／EPS 穩定性（V1/V1E/V2/V2E）、cube 精確零之機制（V3a/V3b）、線性階閉合判決（V4）。
跑前修正（2026-10-11）：① log-magnitude LS 斜率之零點穿越守衛（min|q| < 1e-3·max → LS 無效剔除）；② V4 判決改「門檻帶」：|d|+σ<0.05 → CLOSED；|d|−σ≥0.05 → cleanly over；其餘 → BORDERLINE（不宣稱閉合）。

## 1. 結果（host rerun）
| 判 | 內容 | 判決 |
|:--|:--|:--:|
| V1 | vert FD deficit window scan：6 窗 [−0.06518, −0.03701, −0.04725, −0.03061, −0.05110, −0.04237]；LS-fit +0.36086；σ_def **0.14259** | ✗ FAIL |
| V1E | vert EPS scan（4→8 窗；1e−3/1e−4/1e−5）[−0.06518, −0.05770, −0.05732]，σ 0.00362，mean −0.06007 | ✓ PASS |
| V2 | naive FD deficit window scan：6 窗 [0.84800, 0.91754, 0.89309, 0.93250, 0.88277, 0.90465]，range **0.0845**；LS +0.70026；raw 2-pt ref 1.07373 | ✗ FAIL |
| V2E | naive raw α(M=8)：conf **1.0012**、TT **0.9732** | ✓✓ PASS |
| V3a | M=4 cube conf response exact 0.0 under forward / reversed / cumsum | ✓ PASS |
| V3b | per-column z-fibre sums exact-zero **64/64**（slabs 4/4） | ✓ PASS |
| V4 | d_fd = **+0.0125 ± 0.1426**（band [−0.1301, +0.1551] vs 0.05）→ **BORDERLINE** | ✗ 記錄 FAIL |

**RESULT: 5/8 PASS + 3 記錄 FAIL。**

## 2. 判讀
- **V1 FAIL**：vert FD deficit 非 window-stable。六窗單獨 std = **0.0110**（> 0.010 門檻，已紅）；全六點 log-magnitude LS fit = +0.3609（離群，把 σ 拉到 0.1426）。兩種讀數都 FAIL ⟹ 一階 deficit 未達「well-defined」標準。
- **V2 FAIL**：naive FD deficit 之 window range 0.0845 > 0.05（六窗 0.848–0.933）。相對 raw 2-pt +1.0737（偏 0.19）已大為收窄，但一階 FD deficit 仍非單一常數 ⟹「canonical +0.88」只可視為中值級陳述（FD 4→16 窗 = +0.88277 恰是 docs/20 的 0.8827）。
- **V1E / V2E PASS**：EPS 穩定性成立（一階部分 EPS-無關：σ 0.00362；naive raw α=1.0012/0.9732）⟹ R32 之「一階線性」結論不變。
- **V3a / V3b PASS**：cube 精確零係結構性——任何求和次序都 0.0（非數值 underflow）；相消 locus 在每個 (x0,x1,x2) column 的 z-fibre 上 **64/64 bitwise 0**。反射配對假設（z→(M−z)、z→(M−1−z)）在探測中被否證（max|g+g′| 1.15e−2）。
- **V4 BORDERLINE**：|d_fd| = 0.0125 ± 0.1426（含 LS）／六窗均值 −0.0456 ± 0.0110（不含 LS）——兩種讀法**都跨 0.05 門檻** ⟹ 線性階**唔可宣稱閉合**。殘餘⑤ 未閉合之判詞不變；候選③（A_TT 主判準）仍待調律者批准。

## 3. 本輪新事實（結構）
- cube 精確零之機制：per-column z-fibre 相消（64/64 bitwise）——非反射配對。
- FD 線性階 deficit：vert −0.0456±0.0110（六窗）、naive +0.896±0.030（六窗）+0.8828（4→16）。
- 本輪**唔改**任何既有數字判詞：docs/39 之 L1–L5、docs/37 之實證 null 全部有效。

**檔案索引**：`scripts/43_linear_close_audit.py`、`logs/43_linear_close.out`、`docs/39_linearized_deficit.md`、`docs/38_fold_language_blind_pre.md`、`docs/37_mc_null_5sigma.md`、`docs/20_residual5_confirmation.md`。