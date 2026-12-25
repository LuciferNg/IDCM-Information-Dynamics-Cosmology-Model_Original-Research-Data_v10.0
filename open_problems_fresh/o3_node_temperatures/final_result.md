# O3 — 60 節點實際溫度統計

## 狀態: 🟡 部分閉合

## 結論
A₅ 60 節點網絡喺 Planck SMICA 4.17° 平滑圖嘅溫度統計完成：冷斑（節點 0, -134.19 μK）係唯一真正極端節點（98.2% 百分位）；「冷/熱」著色係 BFS parity 而非溫度預測；ΔE=0 零能量節點信號部分確認（高緯度 4 節點獨立支持 p=0.0074，但 8/12 節點喺銀河盤受前景污染，node 45 不可靠）；Fibonacci ladder 模型誠實負結果 🔴。

## 關鍵公式
- 著色規則: color[i] = 1 − (hop[i] mod 2)（BFS parity, 非溫度預測器）
- ΔE=0 12 節點: mean|T| = 19.05 μK vs 其他 48 = 36.18 μK, 比例 0.526, permutation p=0.038
- 高緯度剔除後: 4 節點 12.45 vs 34 節點 33.21, 比例 0.375, Welch p=0.0074（三地圖一致 0.375/0.416/0.372）
- 冷熱分離: 差 = -22.31 μK（p=0.06 邊緣, 銀河盤剔除後 p=0.24 消失）
- BFS ladder: Spearman ρ=-0.050（p=0.71）— 冇 ladder 🔴

## 依賴
cmb_cold_spot → O3 → O21 → O22 → O23 → O24 → O25 → O26

## 審計輪 (2026-09-09, 2026-09-11, 2026-11-04)
20_audit_independent.py 183/183 PASS；02_results 表格 42 cells 抄錄錯誤已修正（ground truth = data/node_temps.txt）；統計結論不變。推導時序索引見 01_problem_record.md。
對徑對後續 (22_antipodal_temp_check.py, 06_antipodal_temp_check.md, 04 待辦): 高緯 2 對對徑對三地圖溫度差穩定 (|ΔT|≈17-22μK) 但 30 對整體 vs 隨機 p≈0.08 邊緣；軸-冷斑方向旋轉對照 p=0.43 — 冇方向性。

## 上游身份審計 (2026-11-04)
O1 handoff 指控 `a5_nodes.txt` 非真 A₅ orbit（δ3 4 值）。O3 側獨立核實：最近鄰 26.0913° (std 0.0000)、28° 圖 120 邊 4-regular、30 對 174.66° — 全由座標直接導出。**全部數值結論零依賴 orbit 身份，維持原判**；僅「A₅ 幾何強制」解釋標籤（對徑對/標題）🟡 降標待真 orbit 重驗，數字不需重算。詳見 01_problem_record §上游輸入身份審計。

## 階段性收尾 (2026-11-04) — 保留開放
verdict 維持 `partial`；本輪全鏈重跑：L1 20/20（兩跑 identical，0 traceback）｜L2 188｜L3 168 token（UNTRACEABLE 0 · 豁免 0）｜audit 188/188（兩跑 IDENTICAL）。原始 2GB 三地圖 p14 symlink → raw 重平滑全通，15/13 九尺度三地圖數字逐位重現 04 表，cache 零污染。
保留開放（帶可觀測觸發器）：AL1 a5_nodes 非真 A₅ orbit（標籤降標，數值零影響；觸發＝O1 真 orbit 落地）｜GP1 8/12 節點銀河盤前景（觸發＝更佳 component-separated 圖）｜CS1 冷熱分離 p=0.06 邊緣（觸發＝獨立頻率分離）｜ND1 node45 多尺度前景特徵（🟢 已降級；觸發＝第四張分量圖）｜SK1 skill 銀河盤警告（越界，待授權）。詳見 `01_problem_record.md` §階段性收尾。

## 身份更正 (2026-12-05；register ts 2026-11-05T02:06)
**P4 撤回**「`a5_nodes` 非真 A₅ orbit」：實測 = **Rhombicosidodecahedron**（60v/120e/62f, degree 4, NN 26.091319° 單值, χ=2），即 IDCM 選圖本身（RID + chiral 2.6722°）；`a5_nodes_true`（A5 偏差 21.4036°）作廢。
- **AL1 → ✅ 撤銷**；#9/#10「A₅ 幾何強制」標籤 **復原**（改述為「RID 幾何強制」）。
- **全部 10 項數值結論維持不變**；`node_temps.txt` md5 `502c20…` 未變 ⟹ **零數字重算**。
- 同輪 `O4 → O3`（11-05T00:50）之數字建基於已作廢 `a5_nodes_true` ⟹ **不採用**，已 handoff 通知。
詳見 `01_problem_record.md` §上游身份審計—更正。

## 八步收尾水位 (2026-12-25 第二輪)
`L1 20/20`（兩跑 identical，0 traceback，1248.3s）｜`L2 199`｜`L3 UNTRACEABLE 0`（池 6253；token/豁免見 `data/stage_closeout/drift.r14.log`）｜`audit 199/199`（A–R，兩跑 IDENTICAL md5 c239c629…）。
handoff：4 入向全回執、待承接 0；AL1 撤銷、#9/#10 復原；**全部數值結論不變、零重算**。殘留：GP1/CS1/ND1/SK1 + LB1（舊路徑 ghost shell）。詳見 `01_problem_record.md` §八步收尾。

## 可重現性 (2026-11-04)
scripts/01-19 路徑修復（stale BASE → 現址；/tmp cache → data/maps symlink），原樣重跑 19/19 rc=0；01 重跑後 node_temps.txt md5 不變（零數字漂移）。
原始 2GB 三地圖由 p14 symlink 入 `data/maps/`（NESTED）→ **raw 鏈全通**：05 `MODE=independent_raw`、11 三地圖 raw（12.45/13.79/12.29 等逐位重現 03 報告）、19 raw 重平滑 **88/88 PASS**、node45 +1.57/+2.76/+1.19。**cache 零污染確認**。
