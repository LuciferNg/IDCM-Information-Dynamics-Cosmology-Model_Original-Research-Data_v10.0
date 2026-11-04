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
| 9 | 對徑對 30 對 / 174.66° / hop 和=8 / 同色 | 依賴節點集幾何 | 🟡 **降標** | 數值事實成立 (本節實測); 「A₅ orbit 幾何強制」標籤待真 orbit 重驗 |
| 10 | 標題「A₅ 60 節點網絡」 | 依賴節點集身份 | 🟡 **降標** | 改述為「60 節點集 (身份待 O1 重驗)」; 結論數字不變 |

**判詞**: O3 全部**數值結論**只依賴 60 個天空座標嘅數值，唔依賴「佢哋係真 A₅ orbit」；上游身份爭議**零影響**數值結論。唯一受影響係幾何解釋標籤（#9/#10）—— 降標至「待真 orbit 重驗」，數字不需重算。理由：本節獨立實測 4-regular/120 邊/30 對 174.66° 均由座標直接導出，任何 60 點集合同樣可驗。

**回執**: 已發 register handoff → `O1/edge-length`（2026-11-04T12:00:20，讀回核 target_pid ✅）。

### §水位 檔案閉合水位 (2026-11-04 audit-verify)

**四數（階段性收尾，本輪全鏈）**: `L1 20/20 (兩跑 identical, 0 traceback) ｜ L2 188 ｜ L3 168 token (UNTRACEABLE 0 · 豁免 0) ｜ audit 188/188 (兩跑 IDENTICAL)`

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
| AL1 | `a5_nodes.txt` 非真 A₅ orbit（δ3 4 值；真 orbit δ3=15.108516） | 🟡 標籤降標；**數值結論零影響** | §上游輸入身份審計；register handoff O1/edge-length |
| GP1 | 8/12 ΔE=0 節點落喺銀河盤（\|b\|<20° 前景污染） | 🟡 永久觀測限制 | `03_red_flag_galactic_plane.md` |
| CS1 | 冷熱分離 p=0.06 邊緣；剔銀河盤後消失 | 🟡 非結構信號 | `02_results.md` §冷熱分離 |
| ND1 | node45 多尺度有前景特徵（4.17° 三地圖一致 1.19–2.76 μK） | 🟢 已降級（非紅燈） | `04_high4_node45_study.md` |
| SK1 | 03 建議 4：更新 cosmology skill 銀河盤警告 | ⚫ 越界未做（待授權） | `03_red_flag_galactic_plane.md` §建議 |

### 四、重開觸發器（可觀測事件）

1. **AL1** — O1 真 A₅ orbit（真面中心 72° 生成元）落地 ⟹ 重跑節點指派，重驗對徑對／標題嘅「幾何強制」標籤。**數字不需重算**（全部只依賴座標值）。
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

## 坑 (記錄俾將來)

1. scipy 新版本 `kstest` 唔接受 `args=` — 要用 `stats.norm(loc,scale).cdf` 傳入
2. matplotlib 新版 `boxplot` 用 `tick_labels=` 唔係 `labels=`
3. 平滑地圖要 cache (`/tmp/smica2_smooth417.fits`) 避免重複 2 分鐘平滑
4. 隨機對照中 shuffle 同 choice 要分開 RNG 操作, 唔好誤用像素索引做 permutation
5. 銀河盤 (|b|<20°) 有 22/60 節點 — 統計要報告剔除前後
