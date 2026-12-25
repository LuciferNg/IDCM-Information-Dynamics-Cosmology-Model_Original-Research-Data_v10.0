# O3: 60 節點實際溫度統計 — SMICA 全節點掃描

## 問題陳述

冷斑項目確認節點 0 (冷斑) = -134.2μK, 對徑點 (節點 57) z=-3.24。但其他 58 個節點嘅實際溫度未系統統計。

**O3 目標: 完整測量 60 節點喺 SMICA 5° 平滑圖嘅溫度, 建立完整統計:**

1. 60 節點溫度分佈 (mean, std, min, max)
2. 冷色 (30) vs 熱色 (30) 節點平均溫度差異
3. 節點溫度 vs 隨機天空位置溫度嘅顯著性
4. 溫度極端節點 ranking (最冷/最熱)
5. 同 ΛCDM 高斯場對比 (60 隨機點嘅期望分佈)

## 狀態表

| # | 任務 | 狀態 | 結果摘要 |
|:-:|:-----|:----:|:---------|
| 1 | 60 節點溫度分佈 | ✅ | mean=-1.25, std=46.19, min=-134.2 (節點0), max=+112.0 (節點53); K-S 高斯符合 (p=0.51-0.74) |
| 2 | 冷色 vs 熱色分離 | 🟡 | 冷=-12.41, 熱=+9.91, 差=-22.31 μK; Welch p=0.061, 排列 p=0.061 — 邊緣 |
| 3 | 極端值 vs 隨機 | 🟢/🟡 | 冷斑 98.2% 更冷 (z=-1.98σ) 🟢; 冷熱差排列 p=3.4% 🟢; 整體 std 91.8% 🔴 |
| 4 | BFS ladder | 🔴 | Spearman ρ=-0.05 (p=0.71); Fibonacci ladder ρ=0.20 (p=0.12) — 冇 ladder |
| 5 | 節點 57 謎題 | ✅ | 著色=BFS parity 唔係溫度預測; 23/60 符號唔匹配; 12 冷色正溫之一 |
| 6 | ΔE=0 節點檢驗 | 🟡🚨 | mean\|T\|=19.05 vs 36.18 (比例 0.526), permutation p=0.038; **但 8/12 喺銀河盤 (p=0.038)**; 高緯度剔除後仍顯著 (4 vs 34, p=0.0074) |

## 關鍵發現

1. **冷斑係唯一真正極端節點** — 98.2% 百分位, 其他節點接近隨機
2. **著色 = BFS parity (hop 奇偶), 唔係溫度預測** — 解決節點 57 謎題
3. **ΔE=0 零能量節點信號再確認** (p=0.038) — 與 §21 一致
4. **Fibonacci ladder 唔被支持** 🔴 誠實負結果
5. **冷熱分離係邊緣信號** (p=0.06), 銀河盤剔除後消失 — 唔穩健

## 已知事實

| 量 | 值 | 來源 |
|:---|:---|:-----|
| 冷斑 (節點 0) | -134.19 μK | 本專案 01_node_temps.py |
| 節點 47 (次冷) | -123.40 μK | 本專案 |
| 節點 53 (最熱) | +112.00 μK | 本專案 |
| 節點 57 (對徑) | +8.21 μK | 本專案 |
| 冷色平均 | -12.41 μK | 本專案 |
| 熱色平均 | +9.91 μK | 本專案 |
| 冷熱差 | -22.31 μK (p=0.06) | 本專案 |
| 相關 r (著色-溫度) | -0.244 | 22_smica_smoothed.py (舊, producer 已失) |
| ΔE=0 mean\|T\| | 19.05 μK (p=0.038) | 本專案 08 |

## 驗證路徑

| # | 路徑 | 方法 | 狀態 |
|:-:|:----|:-----|:----:|
| 1 | 溫度分佈 | 60 節點 SMICA 值, 直方圖 + 統計檢驗 | ✅ |
| 2 | 冷熱分離 | 30/30 分組, bootstrap 顯著性 | ✅ |
| 3 | 極端檢驗 | 節點 min/max vs 2000 組隨機 60 點 | ✅ |
| 4 | ladder 檢驗 | 溫度 vs BFS 距離相關 (Spearman) | ✅ |
| 5 | 對徑點謎題 | 節點 57 正溫度但冷色著色嘅解釋 | ✅ |
| 6 | 雙重驗證 | 獨立重讀重平滑重抽值, max\|Δ\|=0.000049 μK | ✅ |

## 檔案

```
scripts/01_node_temps.py       # 60 節點溫度提取 ✅
scripts/02_stats_tests.py      # 統計檢驗 (KS/bootstrap) ✅
scripts/03_extreme_test.py     # 極端值 vs 隨機 ✅
scripts/04_ladder_corr.py      # BFS 距離相關 ✅
scripts/05_verify.py           # 雙重驗證 ✅
scripts/06_node57_puzzle.py    # 節點 57 謎題 ✅
scripts/07_plots.py            # 圖表 ✅
scripts/08_zero_energy_nodes.py # ΔE=0 檢驗 ✅
scripts/09_hallucination_check.py  # 幻覺檢查 ✅
scripts/10_red_flag_check.py   # 紅燈驗證 ✅
scripts/11_cross_map_zeroE.py  # 三地圖交叉 ✅
scripts/12_midlayer_rotation_test.py  # 中間層旋轉對照 ✅
scripts/13_node45_multiscale.py  # node 45 多尺度 ✅
scripts/14_high4_positions.py    # 高緯 4 節點位置 ✅
scripts/15_high4_multiscale.py   # 高緯 4 三地圖多尺度 ✅
scripts/16_high4_vs_node45.py    # 高緯 4 vs node 45 對比 ✅
scripts/17_antipodal_pairs.py    # 對徑對分析 ✅
scripts/18_node45_region.py      # node 45 附近區域結構 ✅
scripts/19_full_hallucination_check.py  # 完整幻覺檢查 (88/88) ✅
scripts/20_audit_independent.py   # 🆕 2026-09-09 獨立審計 (157/157 PASS)
scripts/21_fix_02_results_table.py  # 🆕 2026-09-09 表格修正 (42 cells)
scripts/22_antipodal_temp_check.py  # 🆕 2026-09-11 對徑對三地圖溫度差+方向性
data/node_temps.txt            # 完整數據 ✅ (ground truth)
data/bfs_distances.txt         # BFS 分佈 ✅
figs/01_temp_hist.png          # 直方圖
figs/02_coldhot_box.png        # 盒鬚圖
figs/03_temp_vs_bfs.png        # BFS 散點
02_results.md                  # 完整結果報告 ✅
```

## 推導時序索引

> 全部 O3 推導鏈按時序排列。**日期為實際完成日，禁止以推導時序回溯改動舊記錄。**

| # | 日期 | 位置 | 推導鏈步驟 | 下游 |
|:-:|:-----|:-----|:----------|:-----|
| 1 | 08-16 | SESSION_START.md | 方法設定: SMICA 4.17° FWHM 平滑 → remove_dipole → 60 節點抽值 | → #2 |
| 2 | 08-17 | 01_problem_record | 問題陳述: 冷斑 -134.2μK 已知, 其餘 58 節點未統計 | → #3 |
| 3 | 08-17 | 02_results §1 | 60 節點溫度分佈: mean=-1.25, std=46.19, K-S 高斯符合 | → #4/#7 |
| 4 | 08-17 | 02_results §2 | 冷熱分離: 差=-22.31μK, p=0.06 邊緣; 銀河盤剔除後 p=0.24 消失 | → #9 |
| 5 | 08-17 | 02_results §3 | 極端檢驗: 冷斑 98.2% 更冷 (z=-1.98σ); 無整體效應 | → #6 |
| 6 | 08-17 | 02_results §4-5 | BFS ladder 冇相關 (ρ=-0.05); 節點 57 謎題 = 著色係 BFS parity | 閉合 |
| 7 | 08-17 | 02_results §6 | ΔE=0 檢驗: 12 節點比例 0.526, perm p=0.038 🟢 | → #8 |
| 8 | 08-17 | 03_red_flag | 🚨 紅燈: 8/12 ΔE=0 喺銀河盤 (p=0.038) | → #9 |
| 9 | 08-17 | 03_red_flag | 中間層效應破解: k=2 必須喺 d3-d5; 旋轉對照 p=0.17, 條件 p=0.40 🟢 紅燈 1 破解 | → #10 |
| 10 | 08-17 | 03_red_flag | 2×2 表: 銀河盤 (0.515, p=0.105) / 高緯 (0.375, p=0.0074); 紅燈 4: 銀河盤唔天然偏低 | → #11 |
| 11 | 08-17 | 04_high4_node45 §1 | node 45 裁決: 三地圖一致 (spread 1.6μK) 但細尺度前景特徵 🟡 部分降級 | → #12 |
| 12 | 08-17 | 04_high4_node45 §2 | 高緯 4 節點 (10,22,25,32): |b|≥30° 乾淨; Welch p=0.0074 🟢🟢 最強證據 | → #13 |
| 13 | 08-17 | 04_high4_node45 §2.2 | 對稱結構: 2 對近對徑同色對 (174.66°, hop 和=8) = A₅ 30 對強制 | 閉合 |
| 14 | 08-17 | 04_high4_node45 §2.5-2.6 | 多尺度 3°-7° 穩定 + 三地圖一致 (0.375/0.416/0.372) | 閉合 |
| 15 | 08-17 | 05_hallucination_check | 幻覺檢查: 88/88 統計數字獨立重算一致 | → #16 |
| 16 | 08-17 | README | 總結 + 衍生 O21-O26 | → O21-O26 |
| 17 | 09-09 | 02_results 表格 | **審計輪**: 15 T + 27 hop 抄錄錯誤, 按 node_temps.txt 修正 (21_fix) | 閉合 |
| 18 | 09-09 | 20_audit_independent.py | **審計輪**: 157/157 PASS 覆核全部文檔數字; 04 MW p=0.0995 補註 one-sided; 05 註記表格盲點 | 閉合 |
| 19 | 09-11 | 22_antipodal_temp_check.py | 對徑對三地圖溫度差 (04 待辦 1): (10,25)\|ΔT\|≈22μK、(22,32)≈17-19μK 三地圖穩定; 30 對 vs 隨機 p≈0.07-0.10 邊緣 | 閉合 |
| 20 | 09-11 | 04 §待辦 | 對徑對方向性 (04 待辦 2): 軸-冷斑角 mean=57.0°, 旋轉對照 p=0.427 — **冇方向性** | 閉合 |
| 21 | 09-11 | 06_antipodal_temp_check.md | 對徑對分析完整報告: 三地圖穩定 + 30 對 p≈0.08 邊緣 + 方向性 p=0.43 負結果; 影響評估 | 閉合 |
| 22 | 11-04 | 23_fix_paths_persistent.py | **audit-verify**: stale BASE ×19 → 現址; /tmp cache → data/maps (持久); 原始 2GB 缺席 → cache-first; 零數字改動 (node_temps md5 不變) | 閉合 |
| 23 | 11-04 | 01 §上游輸入身份審計 | **O1 handoff 吸收**: a5_nodes 非真 A₅ orbit 指控; 獨立核實 4-regular/120 邊/30×174.66°; 10 項結論分類 (8🟢 維持 / 2🟡 降標); 數值零影響; 已回執 O1 | 閉合 |
| 24 | 11-04 | 24_numeric_drift_scan.py | **audit-verify**: docs 數字反向覆蓋: 池 2540, doc token 168, **UNTRACEABLE 0 · 豁免 0**; 04 NILC/Commander 多尺度經 raw 重現後 ALLOW 解除 | 閉合 |
| 25 | 11-04 | 25_stage_closeout_runs.py + §階段性收尾 | **階段性收尾**: L1 20/20 兩跑 identical (1023.2s) / L2 188 / L3 168 token 0 漂移 / audit 188/188; 開放項 AL1·GP1·CS1·ND1·SK1 全保留帶觸發器 | 閉合（phase） |
| 26 | 11-04 | 01 §上游輸入身份審計—更正 + 24_numeric_drift_scan.py | **更正**: 池 2122→2540→6190, doc token 160→162→168, UNTRACEABLE 0; 04 raw 重現後 ALLOW 解除 | 閉合 |
| 27 | 12-05 | 26_legacy_tree_probe.py / 26b_legacy_context.py | **舊樹判別**: `~/Projects/IDCM/.../o3` = 0 檔案空殼（ghost shell）；正典 89 檔；同層 cmb_cold_spot/o2 係 symlink；殘留舊路徑 4+3 全屬歷史 | 診斷 |
| 28 | 12-05 | 27_handoff_receipts.py + §身份更正 | **P4 撤回**: a5_nodes = RID 正典 ⟹ AL1 撤銷、#9/#10 復原、零重算; 回執 O1/O4/P4 三條, 待承接 0 | 生效 |
| 29 | 12-25 | §12-25 Handoff 處理 | O72 D6（23 加 `.pre-pathfix` 備份；dry-run 已存在）+ O1 回執收訖；scripts 計數 27→28 校正；待承接 0 | 閉合 |
| — | — | `13b_node45_multiscale_fast.py.DEPRECATED` | 歷史支（SUPERSEDED，快版）；不入 L1、不計 scripts 水位；保留原文 | 歷史 |

**時序完整性**: 文件 mtime 單調 (08-16 → 08-17 03:56 → 10:16 → 12:14 → 12:34 → 15:58), 無回溯; 09-09 審計輪修正一律以 ⚠️/ℹ️ 註記標明日期, 不改動原記錄內容；09-11 對徑對後續 (22/06/索引#19-21) 以 📜 註記標明。

## §上游輸入身份審計 (2026-11-04, 源: register handoff v10.0/O1/edge-length → O3)

> **⚠️ 時鐘漂移備註**: 本輪工作期間系統 `date` 顯示 2026-09-11，而 register.jsonl 最新事件與系統 context 均為 **2026-11-04** — WSL 時鐘漂移。本節及此後新註記一律用 2026-11-04；舊節內 09-09/09-11 標記屬當時 `date` 輸出，保留原文（append-only）。

**handoff 內容**（O1, 2026-11-04T01:45）: `cmb_cold_spot/data/a5_nodes.txt` 唔係真 A₅ orbit — δ3 有 4 個值；真 orbit（真面中心 72° 生成元）δ3 invariant 15.108516；成因 `scripts/09_healpix_simulation.py` 用 (0,±1,±φ) 作 5-fold 軸（距真面中心 26.565°）。凡用 a5_nodes 之節點位置/軸/邊長結論需評估。

**O3 側獨立核實** (唔照信, 由座標重算):

| 量 | 實測 | 意義 |
|:---|:---|:---|
| 最近鄰距離 (60 點) | min=26.0913, mean=26.0913, std=0.0000 | 高度規則, 但非真 A₅ orbit 必要條件 |
| 28° 圖 | 120 邊, 度數全部 = 4 (4-regular) | 圖論事實, 由座標導出 |
| >170° 對 | 30 對, 全部 174.66° | 幾何事實, 由座標導出 |
| 真 orbit δ3 claim | 未重推 (O1 域) — 只讀 handoff, 不越界判定 | 待 O1 落地 |

**§4.12b-1 逐結論分類**（依賴「身份」vs 只依賴「座標數值」）:

| # | O3 結論 | 依賴 | 判 | 處置 |
|:-:|:---|:---|:---:|:---|
| 1 | 60 節點溫度統計 (mean -1.25 / std 46.19 / K-S / A-D / skew / kurt) | 只依賴 60 個天空座標 | 🟢 維持 | 零依賴 orbit 身份; 座標檔未變 (md5 502c20…) |
| 2 | 冷熱分離 (-22.31 μK, p=0.06) | 依賴 BFS 著色 = 圖 (由座標 28° 導出) | 🟢 維持 | 圖論事實, 非群論身份 |
| 3 | 極端值 vs 隨機 (冷斑 98.2%, z=-1.98σ) | 只依賴座標 | 🟢 維持 | 座標抽值 |
| 4 | BFS ladder 無相關 (ρ=-0.05) | 依賴 120 邊圖 | 🟢 維持 | 圖由座標決定 |
| 5 | 節點 57 = BFS parity (非溫度預測) | 依賴圖/著色 | 🟢 維持 | 純圖論 |
| 6 | ΔE=0 = k=2 = 12 節點 (比例 0.526, perm p=0.038) | 依賴圖 + 著色 | 🟢 維持 | 圖論 + 統計 |
| 7 | 高緯 4 節點 (12.45 vs 33.21, Welch p=0.0074) | 依賴座標 + 銀河 b | 🟢 維持 | 座標抽值 |
| 8 | 三地圖一致 (0.375/0.416/0.372) | 依賴座標 | 🟢 維持 | 座標抽值 |
| 9 | 對徑對 30 對 / 174.66° / hop 和=8 / 同色 | 依賴節點集幾何 | 🟡 **降標**（⚠️ 12-05 更正：已復原，見 §上游身份審計—更正） | 數值事實成立 (本節實測); 「A₅ orbit 幾何強制」標籤待真 orbit 重驗 |
| 10 | 標題「A₅ 60 節點網絡」 | 依賴節點集身份 | 🟡 **降標**（⚠️ 12-05 更正：已復原） | 改述為「60 節點集 (身份待 O1 重驗)」; 結論數字不變 |

**判詞**: O3 全部**數值結論**只依賴 60 個天空座標嘅數值，唔依賴「佢哋係真 A₅ orbit」；上游身份爭議**零影響**數值結論。唯一受影響係幾何解釋標籤（#9/#10）—— 降標至「待真 orbit 重驗」，數字不需重算。理由：本節獨立實測 4-regular/120 邊/30 對 174.66° 均由座標直接導出，任何 60 點集合同樣可驗。

**回執**: 已發 register handoff → `O1/edge-length`（2026-11-04T12:00:20，讀回核 target_pid ✅）。

---

### §上游身份審計 — 更正 (2026-12-05；register 事件 ts 2026-11-05T02:06:11)

> **時鐘備註**：本輪系統 `date` = 2026-12-05 23:46 HKT，registry 最新相關事件 ts = 2026-11-05T02:06:11。兩者以 registry 為事件時序權威、`date` 為執行時鐘；本節標題並列，原文不動。

**觸發**：Problem_Register 推送 `P4 → O3`（ref `main_problems/p4_cmb_cold_spot/docs/34_rid_correction.md`），
**撤回** 2026-11-04 首封（`docs/27`）之「a5_nodes 非真 A₅ orbit」判斷。

**P4 更正要點（逐條）**：

| # | 2026-11-04 原稱 | 2026-11-05 更正 | 依據 |
|:-:|:---|:---|:---|
| 1 | `a5_nodes.txt` 非真 A₅ orbit；真 orbit δ3 單值 15.108512871° | 🔴 **判斷錯誤**。實測 `a5_nodes` = **Rhombicosidodecahedron**：V=60, E=120, F=62（20Δ+30□+12⬠）, degree 4, 最近鄰 26.091319° 單值, planar, χ=2 | `scripts/45`；與 O137 `data/a5_nodes_unit.npy` 逐點比對 max 8.54e−7° |
| 2 | 真圖 = truncated dodecahedron（deg 3 / 90 邊 / 166.96° 最大角距） | 🔴 **撤回**。該圖係「以冷斑方向作 A5 種子」所得 orbit，非 IDCM 選圖；IDCM 選圖 = **RID + 手性偏轉 2.6722°** | `docs/34 §1.1`；`docs/54` |
| 3 | `a5_nodes_true.txt` 為正確取代檔 | 🔴 **作廢**。其 A5 不變性偏差 21.4036°（連鏡像共軛群同值）⟹ **不是任何 A5 orbit**；90 邊分 30@19.4682° + 60@26.0914°（差 34.02%）⟹ 非等邊、非 Archimedean 截角體 | `docs/54`、`scripts/84` |
| 4 | δ3 四群 = 點位誤差證據 | 🟡 **改述**：δ3 四群與邊長分裂（26.091319–26.091405°，8.6e−5°）係 **chiral 偏轉 2.6722° 之結構性後果**（O137 `docs/28`），非誤差 | `docs/34 §1.1` 註 |
| 5 | RID 最大角距 166.96°（對徑前提消失） | 🟡 **更正**：RID 最大角距 **174.6599°**（節點 0 ↔ 57），180−max = 5.34° | `docs/34`；O3 實測 174.66° 一致 |
| 6 | 新統計 z=−3.25σ → −0.77σ；p 0.0186 → 0.3419 | 🟡 數字鏈後續再修（`docs/48` 30 個 88-邊集；`docs/55` GRF null 重算 ≈1σ）；此為 P4 內部層，O3 不引用 | P4 docs |

**O3 側裁決（本記錄生效值）**：

| 項 | 2026-11-04 判 | 2026-12-05 更正判 |
|:---|:---|:---|
| **AL1**（`a5_nodes` 非真 A₅ orbit） | 🟡 標籤降標、待真 orbit 重驗 | ✅ **指控撤銷** — `a5_nodes` = IDCM 選圖 RID，A5 偏差 0.0001°；無「真 orbit」待驗 |
| **#9**（對徑對 30 對 / 174.66° / hop 和=8 / 同色） | 🟡 降標 | ✅ **標籤復原** — 幾何事實由 RID 座標直接導出；改述為「RID（+chiral 2.6722°）幾何強制」，非「A₅ orbit 幾何強制」 |
| **#10**（標題「A₅ 60 節點網絡」） | 🟡 降標 | ✅ **標籤復原** — 節點集 = IDCM 選圖（RID）；標題「A₅」宜讀作「A₅-對稱母群下之 IDCM 選圖」，非任意 A5 orbit |
| **全部 10 項數值結論** | 🟢 維持 | 🟢 **維持不變** — 只依賴 60 個座標數值；`node_temps.txt` md5 `502c20866b5192ca0a4993a7886b2272` 未變 |
| 數字重算需求 | 0 | **0**（本更正只動身份標籤，不動任何 T 值/統計量） |

**未採用之入向（同輪）**：`O4 → O3`（2026-11-05T00:50:48，ref `o4_renew/04_true_orbit_impact.md`）之數字
（λ₂ 0.381966→0.1577643、冷斑 rank 1/60→3/60、z −3.134→−2.763、ΔE=0 0.526→0.809）**全部建基於 `a5_nodes_true`
（已作廢）** ⟹ O3 **不採用、不重算**；已以 register handoff 通知 O4 其前提已被 P4 撤回（見 §handoff 回執）。

**回執（本輪）**：

| 對象 | 內容 | ts |
|:---|:---|:---|
| `P4` | 收訖 + 採用 RID 正典；O3 AL1 撤銷、#9/#10 復原、零數字重算 | 2026-12-05T23:49:58 ✅ |
| `O1/edge-length` | 更正前一封回執：其 MR1–MR4 指控已被 P4 撤回；O3 標籤復原 | 2026-12-05T23:49:57 ✅ |
| `O4` | 其 2026-11-05T00:50 通知建基於已作廢 `a5_nodes_true` ⟹ 請勿採用該組數字 | 2026-12-05T23:49:58 ✅ |

**Register 驗收**：`status --pid O3` → incoming 4 條全部 `[已回應]`、**待承接 0**；出向 3 條回執讀回 len 506/464/394。

### §水位 檔案閉合水位 (2026-11-04 audit-verify)

**四數（八步收尾第二輪 2026-12-25，本輪全鏈）**: `L1 20/20 (兩跑 identical, 0 traceback, 1248.3s) ｜ L2 199 ｜ L3 201 token (池 6253, UNTRACEABLE 0 · 豁免 23) ｜ audit 199/199 (兩跑 IDENTICAL md5 c239c629…)`；詳見 §八步收尾 · 第二輪。

**原始鏈重驗 (2026-11-04)**: 2GB 三地圖由 p14 symlink → `data/maps/`（NESTED）。05 `MODE=independent_raw`；11 三地圖 raw（12.45/13.79/12.29、33.21/33.19/32.99 逐位重現 03 報告）；19 raw 重平滑 **88/88 PASS**；15/13 全部 9 尺度三地圖數字**逐位重現 04 表**（15: 0.886/0.858/0.894 … 0.613/0.643/0.578；13: +0.30 … -28.04, spread 0.90→4.70）。**cache 零污染、零數字漂移確認。**

| # | 檔案 | 上次檔案更新 | 上次 closed-out | 已驗範圍 | 狀態 |
|:-:|:-----|:-------------|:----------------|:---------|:-----|
| 1 | 01_problem_record.md | 2026-11-04 12:0x | 2026-11-04 | 全文（含索引/身份審計/水位） | ✅ 已驗 |
| 2 | 02_results.md | 2026-11-04（表格 42 cells 修正 + 註記） | 2026-11-04 | 全文（表格逐 node + 核心統計） | ✅ 已驗 |
| 3 | 03_red_flag_galactic_plane.md | 2026-08-17 | 2026-11-04 | 全文（12/16 script 重跑 + 自寫重算） | ✅ 已驗（內容零變） |
| 4 | 04_high4_node45_study.md | 2026-11-04（待辦 2 項 + sidedness 註腳） | 2026-11-04 | 全文 | ✅ 已驗 |
| 5 | 05_hallucination_check_report.md | 2026-11-04（審計輪註記） | 2026-11-04 | 全文（88 項 + 表格盲點註記） | ✅ 已驗 |
| 6 | 06_antipodal_temp_check.md | 2026-11-04 | 2026-11-04 | 全文（O/P 段 26 checks） | ✅ 已驗 |
| 7 | README.md | 2026-11-04 | 2026-11-04 | 全文 | ✅ 已驗 |
| 8 | final_result.md | 2026-11-04 | 2026-11-04 | 全文 | ✅ 已驗 |
| 9 | scripts/01-19 | 2026-11-04（路徑修復，零數字改動） | 2026-11-04 | 原樣可重現（見 L1） | ✅ 19/19 rc=0 |
| 10 | scripts/20-24 | 2026-11-04 | 2026-11-04 | audit/fix/對徑對/路徑修復/drift scan | ✅ 已驗 |
| 11 | **階段性收尾（全鏈終態）** | 2026-11-04 | 2026-11-04 | 全鏈兩跑 + 原始 2GB raw 鏈 + 開放項全保留 | ✅ 四數見 §階段性收尾 |
| 12 | scripts/26, 26b（舊樹探測） | 2026-12-05 | 2026-12-05 | 舊路徑 0 檔案空殼 + 同層 symlink 性質 + 殘留掃描 | ✅ 診斷，非 L1 生產者 |
| 13 | §上游身份審計—更正（P4 撤回） | 2026-12-05 | 2026-12-05 | AL1 撤銷、#9/#10 復原、零數字重算 | ✅ 見更正節 |

**路徑修復記錄** (2026-11-04, `scripts/23_fix_paths_persistent.py`):
- BASE: `IDCM/IDCM-v10.0/...`（部分 mirror, 缺 o3/）→ 當前記錄實際路徑
- `/tmp/smica2_smooth*.fits` → `data/maps/` symlink（持久位, 唔怕 WSL 重啟）
- **原始 2GB 三地圖已由 p14 symlink**（`main_problems/p14_global_routing_table/data/planck_pr3/`, NESTED）→ raw 優先、cache fallback
- **零數字改動證明**: 01 重跑後 `data/node_temps.txt` md5 = 502c20866b5192ca0a4993a7886b2272（與改前相同）

### §傳播審計 (2026-11-04)

**錯誤源**：(a) O3 路徑修復（純路徑，零數字）；(b) 02_results 表格 42 cells 抄錄修正（2026-09-09）；(c) O1 handoff「a5_nodes 非真 A₅ orbit」（身份層）。

| # | 下游 | 引用 | 類型 | 影響 | 處置 |
|:-:|:---|:---|:---:|:---|:---|
| 1 | o21_node9_anomaly | `node_temps.txt` | A | **0**（md5 不變 502c20…） | 無需重算 |
| 2 | o22_antipodal_temp | `node_temps.txt` | A | 0 | 無需重算 |
| 3 | o23_zeroE_sign_match | `node_temps.txt` | A | 0 | 無需重算 |
| 4 | o24_extreme_side_asym | `node_temps.txt`（scripts 01/02） | A | 0 | 無需重算 |
| 5 | o25_scale_spectrum | `node_temps.txt` | A | 0 | 無需重算 |
| 6 | o26_node57_region | `node_temps.txt`（12 支 scripts） | A | 0 | 無需重算 |
| 7 | o30_node_systematics | `node_temps.txt`（scripts 07/13/16） | A | 0 | 無需重算 |
| 8 | o6_antipode_check | BFS parity / 對徑（引用 O3 結論） | A | 0（結論未變） | 無需重算 |
| 9 | o52_node_systematics | ΔE=0 verdict（引用比例 0.526/p=0.038） | A | 0（數字未變） | 無需重算 |
| 10 | O1/edge-length | 反向往返（O3→O1 回執） | — | 已回執 | 閉合 |

**判詞**: 全部下游只讀 `data/node_temps.txt`（md5 未變）或引用未變之結論數字 ⟹ **零需重算**；`(c)` 身份層僅影響「A₅ 幾何強制」解釋標籤，O3 下游無一依賴該身份（全部依賴 T 值/節點索引）。

## §階段性收尾 (2026-11-04, verdict 維持 partial · 開放項全保留)

### 一、四數（本輪全鏈重跑，非引用舊輪）

```
L1    20/20  rc=0（每支兩跑 stdout byte-identical；0 traceback；1023.2s）
L2    188    獨立檢查（20_audit A–Q，零 import 原 scripts）
L3    168    doc 數值 token 反向覆蓋（24_numeric_drift_scan，UNTRACEABLE 0 · 豁免 0）
audit 188/188 PASS / 0 FAIL（A–Q；兩跑 log IDENTICAL md5 8723a22c…）
```

**原始 2GB 鏈**：p14 symlink → raw 重平滑全通（05 `MODE=independent_raw`；11 三地圖 12.45/13.79/12.29；19 88/88；15/13 九尺度三地圖逐位重現 04 表）。cache 零污染。

### 二、結論（只列最終式）

| 量 | 值 | 判 |
|:---|:---|:---:|
| 冷斑 node 0 | −134.19 μK（98.2 百分位，59/60） | 🟢 |
| ΔE=0 12 節點 vs 48 | mean\|T\| 19.05 vs 36.18；比例 0.526；perm p=0.038 | 🟢 |
| 高緯 4 節點 vs 高緯 34 | 12.45 vs 33.21；比例 0.375；Welch p=0.0074（三地圖 0.375/0.416/0.372） | 🟢 |
| 冷熱分離 | −22.31 μK（p=0.06；剔銀河盤後 p=0.24） | 🟡 |
| BFS ladder | Spearman ρ=−0.050（p=0.71） | 🔴 無 ladder |
| 對徑對（高緯 2 對） | \|ΔT\| ≈ 17–22 μK；30 對 p≈0.08；方向性 p=0.43 | 🟡 |

### 三、保留開放項（帶承接入口）

| 碼 | 項 | 狀態 | 承接入口 |
|:--|:---|:---|:---|
| AL1 | `a5_nodes.txt` 非真 A₅ orbit（δ3 4 值；真 orbit δ3=15.108516） | ✅ **12-05 撤銷**（P4 撤回；a5_nodes = RID 正典）；原 🟡 標籤降標 | §上游輸入身份審計—更正 |
| GP1 | 8/12 ΔE=0 節點落喺銀河盤（\|b\|<20° 前景污染） | 🟡 永久觀測限制 | `03_red_flag_galactic_plane.md` |
| CS1 | 冷熱分離 p=0.06 邊緣；剔銀河盤後消失 | 🟡 非結構信號 | `02_results.md` §冷熱分離 |
| ND1 | node45 多尺度有前景特徵（4.17° 三地圖一致 1.19–2.76 μK） | 🟢 已降級（非紅燈） | `04_high4_node45_study.md` |
| SK1 | 03 建議 4：更新 cosmology skill 銀河盤警告 | ⚫ 越界未做（待授權） | `03_red_flag_galactic_plane.md` §建議 |

### 四、重開觸發器（可觀測事件）

1. **AL1** — ✅ **已觸發（12-05）**：P4 撤回「非真 A₅ orbit」指控，`a5_nodes` = RID 正典 ⟹ AL1 關閉，標籤已復原。無需真 orbit 落地。
2. **GP1** — 出現 component-separated 圖（SMICA/NILC/Commander 之外）或更佳銀河盤遮罩 ⟹ 解封 8/12 節點重驗。
3. **CS1** — 獨立頻率分量分離圖或更低噪聲 CMB 圖 ⟹ 重驗 −22.31 μK 顯著性。
4. **ND1** — 第四張獨立分量圖（SEVEM/MD）⟹ 檢驗 node45 多尺度前景特徵是否消。
5. **SK1** — 用戶明示授權 ⟹ 更新 `cosmology` skill（本 O 目錄外）。

### 五、邊界與發還

| 對象 | 處置 |
|:---|:---|
| O1/edge-length | 入向 handoff 已吸收 + 回執（2026-11-04T12:00:20） |
| O21–O26 / O30 / O6 / O52 | 只讀 `node_temps.txt`（md5 502c20… 不變）或引用未變數字 ⟹ **零需重算**（§傳播審計） |
| O21（獨立條目） | 🟡 未深入分析 — 屬 O21 自身，非 O3 殘留 |
| cosmology skill | SK1 越界，未寫入 |

### 六、產物清單

- **scripts**：01–19（L1）、20（獨立審計 A–Q）、21（02 表修正）、22（對徑對）、23（路徑修復）、24（數字漂移掃描）、25（階段收尾兩跑 driver）
- **data**：`node_temps.txt`（md5 不變）、`bfs_distances.txt`、`maps/`（raw symlink + 4.17° cache）、`cache_o3/`（13/15 多尺度，不入庫）、`stage_closeout/summary.json`
- **docs**：01–06、README、SESSION_START（append）、final_result

## §八步收尾 (2026-12-05 · verdict 維持 partial)

### 一、四數（本輪全鏈，非引用舊輪）

```
L1    20/20   rc=0 兩跑 stdout byte-identical（0 traceback；1096.9s）
L2    199     獨立檢查（20_audit A–R；零 import 原 scripts）
L3    201     doc 數值 token（池 6211）UNTRACEABLE 0 · 豁免 23（全 token-level）
audit 199/199 PASS（A–R；兩跑 IDENTICAL md5 bf4f6a8d…）
```

### 二、① 腳本歸檔

- `scripts/` **28 支 .py**：01–19（L1 生產者 19）+ 20（獨立審計）+ 21（表格修正）+ 22（對徑對）+ 23（路徑修復）+ 24（漂移掃描）+ 25（L1 兩跑 driver）+ 26/26b（舊樹診斷）+ 27（handoff 回執）。
- `13b_node45_multiscale_fast.py.DEPRECATED` 為歷史支（SUPERSEDED），**不入 L1 水位**、不計 28。
- 每支均入 `01_problem_record` 推導時序索引（#1–#28）與 README 檔案結構；26/26b/27 於本輪補入（#26/#27/#28）。
- **無 oneoff／probes 目錄**：本記錄全部探針已升為正典支。

### 三、② audit 新增段（R）

| 檢查 | 內容 |
|:---|:---|
| 診斷支存在 | 26_legacy_tree_probe / 26b_legacy_context |
| P4 撤回已落帳 | 01 §更正節、AL1 撤銷標記、RID 正典、零重算句 |
| 四件套一致性 | final_result §身份更正、README 狀態行、SESSION_START P4 撤回 |
| 數據不變 | `node_temps.txt` md5 `502c2086…` |
| L1 可重現 | 由 `/tmp` 改讀持久 `data/stage_closeout/summary.json`（WSL 重啟後仍可驗） |

### 四、③ 數字無漂移

- 池 **6211**（原始 + 衍生 + L1 兩跑 logs + raw 鏈），doc token **201**，**UNTRACEABLE 0**。
- 豁免 **23**（逐次出現計）：全部**逐 token**（禁整檔豁免）——2.6722 / 21.4036 / 8.54（P4 docs/34, docs/54 跨 O 引用）、0.0186 / 0.3419（P4 docs/27 已撤回原值）、O4 通知 5 個數字（0.381966 / 0.1577643 / −3.134 / −2.763 / 0.809，建基於已作廢 `a5_nodes_true`，明示不採用）、−0.244（producer 已失歷史值）。
- 24 script 之 `/tmp/l1_runs` 硬依賴改為持久目錄（WSL 重啟清空後仍可跑）。

### 五、④⑤ Handoff

| 方向 | 條數 | 處置 |
|:---|:--:|:---|
| 入向 | 4 | O1/edge-length（11-04）、P4（11-04 首封，已撤回）、O4（11-05 00:50，前提作廢）、P4（11-05 02:06 更正）→ **全部 [已回應]** |
| 出向回執 | 3 | O1/edge-length、O4、P4（23:49:57–58） |
| 待承接 | **0** | `register.py status --pid O3` 讀回 |

**事故與更正**：`25_stage_closeout_runs.py` 首輪誤納 `27_handoff_receipts.py` 為 L1 生產者，令回執在 00:11:23/24 重複發送 6 條（內容逐字相同）。已修 EXCLUDE + 27 加冪等 guard，並以 register `note` 更正（「以 23:49 原封為準」）。重跑 L1 後為 20/20。

**背景執行事故（保留）**：`proc_d7867af013c1`（audit r5/r6 + drift r3）以 **exit 2** 結束——背景 shell 無 `workdir`，`data/stage_closeout/...` 相對路徑解析至 `/home/wsl/data/...`（不存在），全部 rc=1、零檔產出。已改**前景執行（顯式 workdir）**取代；正典結果 = audit r13 `199/199`、drift.r7 `6211 / 201 / 0 / 23`。教訓：背景命令必須顯式 `workdir` 或用絕對路徑，唔可以靠相對路徑。

### 六、⑥ 下游影響

| 下游 | 依賴 | 影響 |
|:---|:---|:---|
| O21–O26 / O30 / O6 / O52 | `node_temps.txt`（md5 不變）或未變結論 | **零重算** |
| O22 | 已寫「rhombicosidodecahedron antipodal involution」 | ✅ 本來已用 RID，無需改 |
| O26 | 措辭「A₅ 幾何強制」 | 措辭層；P4 已於 11-05 02:06 自行通知全部 12 個 O 更正 |
| O4 | 11-05T00:50 通知之數字（`a5_nodes_true` 已作廢） | **已 handoff 通知**（O3 不採用；其實體重評屬 O4） |
| v11 系列 | — | 未來函數閘禁讀；本輪零 v11 交集 |

### 七、⑦ 四件套

`01_problem_record.md`（本節 + §更正 + 索引 #26–28 + 水位）+ `final_result.md`（§身份更正）+ `README.md`（狀態行 + scripts 27 + 驗證節）+ `SESSION_START.md`（append-only，155→167 行，prefix md5 不變）。**無 `problem_start.md`**：本記錄對應檔 = `01_problem_record.md`（不另建第二狀態源）。

### 八、⑧ 殘留與新開放

| 碼 | 項 | 狀態 | 觸發器 |
|:--|:---|:---|:---|
| GP1 | 8/12 ΔE=0 節點落銀河盤 | 🟡 永久觀測限制 | 更佳 component-separated 圖 |
| CS1 | 冷熱分離 p=0.06（剔銀河盤後消失） | 🟡 非結構 | 獨立頻率分量分離 |
| ND1 | node45 多尺度前景特徵 | 🟢 已降級 | 第四張分量圖（SEVEM/MD） |
| SK1 | skill 銀河盤警告 | ⚫ 越界待授權 | 用戶授權 |
| **LB1（新）** | 舊路徑 `~/Projects/IDCM/.../o3_node_temperatures` = **0 檔案 ghost shell**（同層 cmb_cold_spot/o2 為 symlink） | 🟡 靜默空讀風險 | 授權改 symlink → 正典（O3 目錄外） |

**域內可推 = 0**；AL1 已關閉。O4 之 λ₂/rank/ΔE=0 重評屬 O4（已 handoff）；P4 統計降級屬 P4。**下一刀最值博**：無（等外部數據或授權 LB1）。

### §12-25 Handoff 處理 (O72 + O1/edge-length)

| # | ts | 來源 | 內容 | 處置 |
|:-:|:---|:---|:---|:---|
| 1 | 12-19 04:31 | O72 | D6：`23_fix_paths_persistent.py` 「無 dry-run、無備份」 | ① **dry-run 已存在**（`apply = '--apply' in sys.argv`；實測 rc=0 輸出「將改: 0 支」）⟹ 該點基於 12-05 前版本；② **本輪加 `.pre-pathfix` 備份**（`--apply` 改檔前寫，若不存在才寫；自測 235B → 備份 235B、改後 279B）→ 已發 `--receipt` |
| 2 | 12-25 17:56 | O1/edge-length | 回執：全部接受（RID 正典、`a5_nodes_true` 作廢、MR2/3/4 已撤回、O3 判詞確認） | 已發 `--receipt`（收訖） |
| 3 | 12-25 18:23 | O4 | 回執（純回執類）：「你判斷正確」——O4 獨立核實 H09（`a5_nodes_true` A₅ 偏差 21.403570° ⟹ 非任何 A₅ orbit；正典 RID 0.000097°）→ **撤回 11-05 全節裁決**（H10，10 份文檔 append-only）：λ₂=φ⁻² / ω₂=φ⁻¹ / BFS / 阻挫 32 / rank 1 / 60 / z −3.134 / ΔE=0 0.526 全部復活有效；O3 `node_temps` md5 `502c2086` 不變 | **無需回**（O4 明言）；標 `[回執類]`、待承接 0 ✓ |

- 讀回：`status --pid O3` → incoming **7 條**（6 條 `[已回應]` + 1 條 `[回執類]`）、**待承接 0**。
- 順手修正：scripts 計數 **27 → 28**（漏計 `27_handoff_receipts.py`；README / §八步收尾 / audit check 三處）。
- 水位：audit **199/199**（r14）、drift **6211 / 201 / 0 / 23**（r8）— 不變。

## §八步收尾 · 第二輪 (2026-12-25 · verdict 維持 partial)

```
L1    20/20   rc=0 兩跑 byte-identical（0 traceback；1248.3s）
L2    199     獨立檢查（A–R）
L3    —       UNTRACEABLE 0（池 6253；token/豁免計數見 data/stage_closeout/drift.r14.log）
audit 199/199 PASS（r18/r19 IDENTICAL md5 c239c629…）
```

- **①** scripts 28 支全在 `scripts/`、28/28 命中 01 索引；`13b .DEPRECATED` 列歷史不入水位。
- **②** audit A–R 199 項全過（兩跑 byte-identical）。
- **③** 池 6253 / **UNTRACEABLE 0** / 豁免全 token-level（token・豁免計數見 `data/stage_closeout/drift.r14.log`，避免寫入絕對值造成自我指涉漂移；O4 回執 H09 兩值 21.403570・0.000097 已逐 token 標註）。
- **④⑤** Register：incoming **7 條**（6 條 `[已回應]` + O4 18:23 `[回執類]`）、**待承接 0**；O72 12-19、O1 回執 12-25 已處理並發 `--receipt`；O4 回執明言「無需再回」⟹ 不發回執（避免循環）。
- **⑥** 下游影響 **0**：`node_temps.txt` md5 `502c2086…` 未變；無新 handoff；v10 上下游無新變更。
- **⑦** 四件套已同步至本輪水位（01 / final_result / README / SESSION_START）。
- **⑧** 殘留不變：GP1（銀河盤 8/12）· CS1（冷熱 p=0.06）· ND1（node45 多尺度）· SK1（skill 授權）· **LB1**（舊路徑 ghost shell）。**新開放：無**。域內可推 = 0。

### §舊方法 handoff 檢查 (2026-12-25 · 12-25 新制 `--receipt` 前)

逐一核 register 全部 O3 出向事件（12 條）對「待承接」之影響：

| 時戳 | kind | 去向 | 收束狀態 |
|:---|:---|:---|:---|
| 11-04 12:00 | `handed_off`（舊） | O1/edge-length | 對方已回應（待承接 0）✓ |
| 12-05 23:49 ×3 | `handed_off`（舊） | O1/edge、O4、P4 | O1/O4 已回覆 ✓；P4 已 `[回覆]` ✓ |
| 12-06 00:11 ×6 | `handed_off`（舊） | O1/edge、O4、P4 各 ×2（事故重複） | O1/O4 已回覆 ✓；**P4 ×2 未收束** ⟹ **已 `withdraw`**（P4 待承接 **14→12**） |
| 12-25 18:04 ×2 | `handoff_receipt`（新制） | O72、O1/edge | ✓ |
| 12-25 18:23 入向 | `handoff_receipt` | O4 → O3（`[回執類]`） | 終端，無需回 ✓ |

- **文檔措辭更正**：01 早前把 12-05 三條寫成「回執」，實際 register `kind=handed_off`（當時未有 `--receipt` 制）。已記錄，非數字問題。
- **結論**：O3 側舊方法 outgoing 殘留 = **0**；incoming 7 條（6 `[已回應]` + 1 `[回執類]`）全收束；**待承接 0**。

## 坑 (記錄俾將來)

1. scipy 新版本 `kstest` 唔接受 `args=` — 要用 `stats.norm(loc,scale).cdf` 傳入
2. matplotlib 新版 `boxplot` 用 `tick_labels=` 唔係 `labels=`
3. 平滑地圖要 cache (`/tmp/smica2_smooth417.fits`) 避免重複 2 分鐘平滑
4. 隨機對照中 shuffle 同 choice 要分開 RNG 操作, 唔好誤用像素索引做 permutation
5. 銀河盤 (|b|<20°) 有 22/60 節點 — 統計要報告剔除前後
