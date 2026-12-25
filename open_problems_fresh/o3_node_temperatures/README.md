# O3 — 60 節點實際溫度統計

## 狀態: 🟡 部分閉合（階段收尾 11-04；12-05 更正：AL1 撤銷、#9/#10 標籤復原、零數字重算；開放項 GP1/CS1/ND1/SK1）

> **狀態**: ✅ 完成 (2026-08-17)
> **方法**: Planck SMICA 4.17° FWHM 平滑 → remove_dipole → 60 節點抽值
> **核心問題**: A₅ 60 節點網絡喺真實 CMB 嘅溫度統計有冇結構?

## 速覽

| 結果 | 值 |
|:-----|:---|
| 冷斑 (節點 0) | **-134.19 μK** — 98.2% 極端百分位 🟢 |
| 冷熱分離 | -22.31 μK (p=0.06 邊緣) 🟡 |
| 溫度 vs BFS ladder | ρ=-0.05, p=0.71 — **冇 ladder** 🔴 |
| ΔE=0 節點 | mean\|T\| 比例 0.526, permutation **p=0.038** 🟢🟢 |
| 節點 57 謎題 | 已解釋: 著色 = BFS parity, 唔係溫度預測 ✅ |

## 最重要的 3 個發現

1. **冷斑係唯一真正極端節點** — 60 節點中只有節點 0 顯著偏離隨機場 (98.2 百分位, z=-1.98σ)。其他 59 個節點嘅溫度分佈符合高斯。

2. **「冷色/熱色」著色其實係圖論 BFS parity** — `color = 1 - (hop % 2)`, 純粹係二色性嘅必然, 唔係溫度預測器。呢個解決咗節點 57 謎題 (對徑點 +8.21 μK 但被標「冷色」): 佢只係 hop=8 偶數, 唔係預期冷。38% 節點 (23/60) 符號唔匹配, 匹配率 61.7% (p=0.09)。

3. **ΔE=0 零能量節點信號部分確認, 但有紅燈** — 12 個 k=2 節點 mean|T| = 19.05 μK vs 其他 48 個 36.18 μK (比例 0.526), permutation p=0.038。**🚨 但 8/12 節點 (67%) 位於銀河盤 (|b|<20°)**, 隨機期望只有 37% (p=0.038)。剔除銀河盤後高緯度 4 節點仍然顯著 (12.45 vs 33.21, p=0.0074), 所以信號唔係純銀河效應, 但 node 45 (+1.57 μK) 喺銀河盤內不可靠。詳細: `03_red_flag_galactic_plane.md`

## 誠實負結果

- **Fibonacci ladder 模型唔被支持** 🔴 — |T| vs hop 冇顯著相關 (ρ=0.20, p=0.12), BFS 層平均喺 ±25 μK 內隨機震盪
- **冷熱分離只係邊緣** 🟡 — 方向正確 (-22.3 μK) 但 p≈0.06, 剔除銀河盤後 p=0.24 消失
- **無「60 節點整體更極端」效應** — 除咗冷斑外, 節點 std 只係 91.8% 百分位

## 檔案結構

```
o3_node_temperatures/
├── 01_problem_record.md   # 問題 + 狀態表
├── 02_results.md          # 完整結果報告 (38 數字驗證)
├── 03_red_flag_galactic_plane.md  # 🚨 紅燈報告 (中間層效應破解)
├── 04_high4_node45_study.md       # 高緯度 4 節點 + node 45 研究 (完整測試版)
├── 05_hallucination_check_report.md  # ✅ 88/88 幻覺檢查報告
├── 06_antipodal_temp_check.md  # 🆕 2026-09-11 對徑對三地圖溫度差+方向性
├── SESSION_START.md       # 啟動文件
├── scripts/ (28 個)       # 01-19 原裝 + 20_audit/21_fix (09-09) + 22_antipodal (09-11) + 23_paths/24_drift/25_stage (11-04) + 26/26b legacy probes (12-05) + 27_handoff_receipts (12-05); 13b .DEPRECATED 不入水位
├── data/
│   ├── node_temps.txt     # 60 節點完整溫度 (ground truth)
│   ├── bfs_distances.txt  # BFS 分佈
│   └── maps/              # symlink → o5 smooth_cache (持久平滑版, 原始 2GB 缺席)
└── figs/
    ├── 01_temp_hist.png
    ├── 02_coldhot_box.png
    └── 03_temp_vs_bfs.png
```

## 驗證

雙重驗證 (05_verify.py): 獨立重讀 SMICA → 重平滑 → 重抽值 → 對比存檔
- max|Δ| = 0.000049 μK ✅
- BFS 分佈 {0:1, 1:4, 2:8, 3:11, 4:12, 5:11, 6:8, 7:4, 8:1} ✅
- 平滑尺度魯棒性: 3°/5°/7° 冷熱差方向一致 (-25.4/-20.6/-16.9 μK) ✅

**幻覺檢查 (19_full_hallucination_check.py)**: 88/88 全部通過 — 獨立重算所有記錄數字 (三地圖重平滑 + 圖論重建 + 統計重算), 零幻覺。詳見 `05_hallucination_check_report.md`

> ⚠️ **2026-09-09 審計輪**: `scripts/20_audit_independent.py` 獨立覆核全條目 157/157 PASS；
> 發現並修正 `02_results.md` 完整表格 15 T + 27 hop 抄錄錯誤 (`21_fix_02_results_table.py`,
> ground truth = `data/node_temps.txt`)。統計結論全部不變。詳見 01_problem_record 推導時序索引 #17-18。

> **2026-12-25 八步收尾第二輪**: `L1 20/20`（兩跑 identical，0 traceback，1248.3s）｜`L2 199`｜`L3 UNTRACEABLE 0`（池 6253；token/豁免見 `data/stage_closeout/drift.r14.log`）｜`audit 199/199`（A–R，兩跑 IDENTICAL md5 `c239c629…`）。
> L3 跨 O 引用逐 token 標註（禁整檔豁免）；
> handoff 4 入向全回執、**待承接 0**；AL1 撤銷（P4 撤回）+ #9/#10 復原、零數字重算。
> 舊路徑 `~/Projects/IDCM/.../o3` 證實為 **0 檔案 ghost shell**（非正典）。詳見 `01_problem_record.md` §八步收尾。

---

## O3 衍生問題 (O21-O26)

O3 完成後衍生 6 個開放問題, 已註冊做 O 系列延續:

| 編號 | 問題 | 狀態 |
|:---|:---|:---:|
| [O21](../o21_node9_anomaly/) | 節點 9 極端 anomaly (熱色但全場第二冷 -107 μK) | 🟡 |
| [O22](../o22_antipodal_temp/) | 30 對對徑對溫度相關性 | 🟡 |
| [O23](../o23_zeroE_sign_match/) | ΔE=0 符號匹配率 75% vs 58% | 🟡 |
| [O24](../o24_extreme_side_asym/) | 冷端匹配 8/10 vs 熱端 6/10 不對稱 | 🟡 |
| [O25](../o25_scale_spectrum/) | 溫度信號完整尺度譜 | 🟡 |
| [O26](../o26_node57_region/) | 節點 57 (對徑) 附近大尺度結構 | 🟡 |