# O2 新 Session 啟動文件 — 熱斑等級驗證

> 開新 session 時: 載入下面 skills, 然後將「啟動 prompt」複製做第一條訊息。

---

## 所需 Skills（載入順序）

### 1. `polyhedral-graph-analysis`（核心, 必須）
- 60 節點 A₅ 軌道圖結構、阻挫著色、SMICA 驗證完整 pipeline
- **§7 Real-data verification**: SMICA 下載/平滑/統計方法（排列檢驗、隨機著色對照）
- **§9 群論邊長**: 26.09° = arccos(cos²δ−sin²δ/2) 閉合
- **§10 旋轉不變性**: 分辨真結構 vs 座標系假象
- 重點: 節點振幅可能係 Fibonacci ladder (F₃/F₄/F₅ by BFS 距離), 唔係 uniform

### 2. `camb-cmb-verification`（輔助, 需要時）
- CAMB 2.0 API 坑（raw_cl, unlensed_scalar, 單位轉換）
- SMICA 真數據 workflow（下載 URL、平滑 sigma、座標鏈）
- 冷斑振幅閉合背景

### 3. `web-access-protocol`（需要時）
- 下載額外數據（Vielva 2007 熱斑目錄、Planck 冷斑目錄）時用

## 前置資料（session 內需知）

```
SMICA 地圖: /tmp/smica2.fits (2.01GB, NSIDE 2048, 已下載)
60 節點: /home/wsl/Projects/IDCM/IDCM-v10.0/main_problems/p4_cmb_cold_spot/data/a5_nodes.txt
著色結果: data/anchored_coloring.txt (冷30/熱30)
阻挫邊: data/frustration_edges.txt (32條)
冷斑: (l,b)=(209°,-57°), ICRS (48.30,-20.44), SMICA 5°平滑 = -134.2μK
對徑點: (29°,+57°), 最近節點 5.34°
斐波等級: F₅=150μK(冷斑✅), F₆=240μK, F₇=390μK, F₈=631μK
```

## 啟動 Prompt（複製做第一條訊息）

```
開 O2 熱斑等級驗證專案: /home/wsl/Projects/IDCM/IDCM-v10.0/open_problems_fresh/o2_hot_spot_levels/

任務: 用 Planck SMICA 真數據驗證 IDCM Fibonacci 熱斑等級結構
(冷斑=5×RMS=F₅ 已閉合; 預測 F₆=240μK, F₇=390μK, F₈=631μK 熱斑)

載入 skills: polyhedral-graph-analysis (SMICA 驗證 §7, 群論 §9, 旋轉不變 §10), camb-cmb-verification (如需)

執行步驟:
1. 熱節點平均: 60 節點中 30 個「熱色」節點 (anchored_coloring.txt) 喺 SMICA 5° 平滑圖嘅平均溫度 (應 > 0)
2. 對徑點掃描: (29°,+57°) 附近 5° 內最大正溫度
3. 全天最熱點: SMICA 5° 平滑後全天最大值, 對比 F₆/F₇/F₈ 預測
4. 等級擬合: 最熱 N 點 vs Fibonacci 等級表
5. 文獻對比: Vielva 2007 熱斑目錄 (如可取得)

每步: 寫 scripts/NN_*.py + 驗證 + 記錄 (01_problem_record.md 狀態表更新)
誠實記錄: 熱斑等級存在 (🟢) 定唔存在 (🔴/🟡)
最後: 雙重驗證 (獨立重算所有數字) + 更新 01_problem_record + README
```

## 檔案結構

```
o2_hot_spot_levels/
├── 01_problem_record.md   # 問題 + 狀態表 (已建立)
├── scripts/
│   ├── 01_hot_node_mean.py      # 熱節點平均溫度
│   ├── 02_antipode_scan.py      # 對徑點掃描
│   ├── 03_allsky_hotspots.py    # 全天熱點
│   ├── 04_fib_ladder_fit.py     # 等級擬合
│   └── 05_verify.py             # 雙重驗證
├── data/
└── NN_results.md
```

## 常見坑 (預先提醒)

1. SMICA 讀取前確認檔案完整 (2.01GB, 唔好 1.95GB 截斷版)
2. 必須平滑到結構尺度 (冷斑 4.17° FWHM), 唔平滑冇信號
3. 統計用 model-free 檢驗 (排列/隨機對照), 唔好淨靠平均
4. 熱斑等級係「結構預測」— 如果 60 節點熱色平均係正但唔達 F₆, 記錄 🟡 並分析 (可能係 ladder)
5. 負結果都係數據 — 唔好假裝閉合


---

## ★ 全樹路徑衛生審計註記（2026-10-02，append-only）

> 由 skill `script-chain-reproducibility` 全鏈核對器（`path_hygiene_scan.py`）全樹掃描建立——
> **2026-10-02 首次**。**本節唔改動上方任何內容。**
>
> ⚠️ 本節係**工具層審計**（產物路徑衛生），**唔屬本 O 推導**；亦冇對本 O 任何結論作出判定。
> 完整報告：`path_hygiene_audit_20261002/REPORT.md`

### 〇. 一句話

本目錄命中 **20 個 ghost-tree call site**。

### 一. 命中清單

#### ⚠️ ghost tree 依赖

| # | 檔案:行 | 讀取目標（ghost tree 內）|
|:--|:--|:--|
| 1 | `o2_hot_spot_levels/scripts/01_hot_node_mean.py:23` | `open_problems_fresh/o2_hot_spot_levels/data` |
| 2 | `o2_hot_spot_levels/scripts/01_hot_node_mean.py:153` | `open_problems_fresh/o2_hot_spot_levels/data/hot_node_temps.txt` |
| 3 | `o2_hot_spot_levels/scripts/01_hot_node_mean.py:159` | `open_problems_fresh/o2_hot_spot_levels/data/all_node_temps_smoothed.txt` |
| 4 | `o2_hot_spot_levels/scripts/02_antipode_scan.py:19` | `open_problems_fresh/o2_hot_spot_levels/data` |
| 5 | `o2_hot_spot_levels/scripts/02_antipode_scan.py:160` | `open_problems_fresh/o2_hot_spot_levels/data/antipode_scan.txt` |
| … | （另有 15 處）| |

### 二. 處置（別 O 執行；本節只記移交）

```
⚠️ ghost tree 依赖：20 個 call site 讀 `/home/wsl/Projects/IDCM/IDCM-v10.0/`。
   ① 把所需檔搬入本 O `data/`（或記明「唯讀外部輸入」）
   ② `BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))` ＋ 相對路徑
   ③ 風險（已量化）：ghost tree 係 2026-09-08 副本（全樹 288K）。全樹 301 個 call site 分類：
      ① 69 個目標仍存在（讀嘅係**陳舊副本**）；② 231 個目標已失踪但同相對路徑在 repo 存在
      （⟹ **改一行即可，零資料損失**）；③ 1 個 repo 內完全冇。逐 O 對照表 → 同報告目錄 `ghost_dispatch.md`
```

> ⚠️ 依據 `idcm-closeout` §8.1：跨 O 問題**只登記移交，唔准就地修**。本節由**外部審計**寫入，
> 本 O 之 session **有權刪去或改寫本節**（上方內容不受影響）——但如果決定保留，
> 請在 GATE / 下輪 round doc 裏明文記下「已接納 / 已處理」。

---

## ★ O2 現況（2026-11-06 全鏈審計後，append-only；上方內容屬 2026-09 啟動版，路徑已過時）

> ⚠️ 上方「前置資料」段之 `/home/wsl/Projects/IDCM/IDCM-v10.0/…` 屬 **ghost tree**（2026-09-08 副本）。
> 現行路徑一律 `IDCM-Original/IDCM-v10.0--It-From-Beat/…`；實測本 O scripts **0 個 ghost 引用、0 個 /tmp 引用**。

### 一、權威輸入（正典）

```
節點：main_problems/p4_cmb_cold_spot/data/a5_nodes.txt          （RID，60 點，degree 4）
著色：main_problems/p4_cmb_cold_spot/data/anchored_coloring.txt  （BFS 錨定，cold 30 / hot 30）
地圖：open_problems_fresh/o2_hot_spot_levels/data/maps/{smica2(symlink),nilc,commander}.fits
```

### 二、四數（現況，皆真跑）

```
L1  21/21 byte-identical ×2（01–15, 19–25）｜ L2 53 keys ｜ L3 15/15 claims
drift guard 37+/37 claim、stale 0、斷鏈 0、md 覆蓋 13/13
audit 0 FAIL / 0 WARN ×2 IDENTICAL ｜ selftest 注入全咬
```

### 三、主結論（一句）

> 節點族 `S_V` = +20.59 μK：固定 frame z = +2.24σ；**計 frame look-elsewhere（21,600 配置）後 p = 0.0393（+1.76σ）**。
> 位置族（F₅/F₆/F₇）：**掃描發現、非預言**（6.25σ 定點上限不作宣稱）。
> 振幅族：F₆ = 277.7 μK @1.0°（三圖 0.3%）、F₇ = 353.1 μK @0.5°（0.06%）、F₈ 未見。

### 四、開放問題

見 `docs/14_open_problems.md`（A 類本 O 可推 5 項、B 類已封閉 7 項、C 類屬他 O 6 項、D 類上游依賴 4 項）。

### 五、本節與上方啟動 prompt 之關係

上方 prompt 之 5 個步驟（01–05）早已完成並擴展至 25 支腳本；**啟動 prompt 只作歷史記錄**，
新 session 請以 `docs/14_open_problems.md` + `final_result.md` 為入口。

---

## 現況（2026-11-06 夜 · 第五／六輪後）

```
四族判定：位置 🔴（譜旋轉不變）｜節點 🔴（p_joint 0.360）｜手性 🔴（p_chi 0.255）｜振幅 🔴（p_ladder 0.64）
殘餘唯一未決：單尺度 F₅ ↔ M(3.0°)
  v1（目標=L2 登記值 150.20, seed 20261111）：p₅ = 0/300 🟢
  ★ 但 150.20 = 5ε⁵/8·T_CMB 之四捨五入；結構值 = 149.9978 ⟹ d₅ 由 0.0218% 鬆到 0.1130%
  v2（目標=結構值, 新 seed 20261112）：scripts/32 執行中 ⟹ 判詞以 v2 為準
四數（截至 §R）：L1 30/30 ID（01–16, 19–30, 32 ＋ l2；09/09b/17/18 排除）｜L2 53 keys
               ｜L3 15/15｜audit 30 PASS ×2 ID｜drift 64/64 claim、22/22 md
三向對賬：scripts 34 支全在 scripts/｜孤兒 0（docs/24 登記）｜產物 35 個全部有記錄
四件套：README.md（新建）｜SESSION_START.md（本段）｜01_problem_record.md（§R）｜final_result.md（已補）
新腳本：31（三向對賬）、32（結構值單尺度 null）；新文檔：22/23/24
```

開新 session 時：先讀 `README.md` 檔案表 → `docs/14_open_problems.md`（A2-08/09/10）→ `docs/23`（v2 進度）。

### 現況補充（2026-11-06 深夜 · 結構值單尺度 null 完成）

```
A2-08 v2（結構值 149.9978 μK）：p₅^struct = 1/300 = 0.0033 🟢（限制性，docs/25）
三圖：SMICA 0.1130%｜NILC 0.2146%｜Commander 1.9518% ⟹ Commander 不支持 ⟹ 只可作假設
四族（位置/節點/手性/振幅階梯）全死；F₅ 單尺度存活但不可宣稱
下一步外部依賴：SO DR1 / ACT DR6 獨立數據重測（docs/14 A2-08）
```

### 現況補充（2026-11-06 夜續 · 入向回執處理完）

```
register 入向 8 條全部 [已回應]（待承接 0）
本輪處理：O137 21:38 回執（四邊面系統性非平面）→ scripts/34 獨立重現 + 下游影響逐項核（判詞 0 項改變）
新檔：scripts/34、data/face_planarity_check.txt、docs/26；§S
四數：L1 31/31 ID｜drift 85/85（28/28 md）｜L3 15/15｜audit 34 PASS ×2 ID｜selftest 4 注入
```

### 現況補充（2026-12-25 · 第八輪：入向 O1 回執 ＋ 無 git 全鏈複核）

```
register 入向：O1 handoff_receipt（2026-12-25T17:55:50）⟹ O1 已撤回 MR2/MR3/MR4；MR5/MR6 基礎失效；
  MR1 保留；O2 §F.2 判詞獲上游確認 ⟹ **O2 判詞 0 項改變、0 個數字重算**（§T）
本輪四數（真跑，無 git）：L1 31/31 ID｜L2 53 keys｜L3 15/15｜drift 85/85（28/28 md）｜
  audit 34 PASS ×2 ID｜selftest 4 注入｜31 三向對賬 PASS（38 腳本／孤兒 0／39 產物／斷鏈 0）
四件套已同步：final_result（驗證四數＋上游身份）｜README（單尺度已測、data 39）｜docs/14 §G｜§T
開放殘留：單尺度 F₅（只可作假設）｜A2-04｜A2-05｜外部 A2-08/09/10
```

### 現況補充（2026-12-25 夜 · 第九輪：殘留攻堅 → 單尺度巧合判死）

```
A2-08 外部儀器重測（scripts/35, docs/27）：WMAP 9yr ILC v5（第 4 幅圖，非 Planck 資料）
  d₅^WMAP = 1.4105%（SMICA 0.1130% ⟹ 12.5×）｜p₅^WMAP = 47/300 = 0.1567 ⟹ 🔴 不重現
  ⟹ docs/25 之 🟢 只可視為 Planck 儀器特定 ⟹ **O2 再無任何殘餘數值巧合**
  （WMAP 與 Planck 同一天空 r = 0.99256 ⟹ 只對儀器噪音／波束獨立）
A2-05 已補（§U.2：R7 採納僅為口徑記帳規則，n=3、2.97σ，不得當新證據）
四數：L1 32/32 ID｜L2 53｜L3 15/15｜drift 92/92（29/29 md）｜audit 34 PASS ×2 ID｜selftest 4 注入｜31 PASS
殘留：A2-04（腳本可移植性，未做）｜外部 SO DR1／A2-09｜待回 A2-10（O7）
```

### 現況補充（2026-12-25 18:14 入向 · 第九輪續）

```
O1 收訖回執（純收束）：其 (3) 點「a5_nodes_true 自生群 |G|<60 非傳遞」經本 O scripts/36 重算 **不成立**
  —— a5_nodes_true |G|=60、傳遞 60/60、階 {1:1,2:15,3:20,5:24}、閉合 0 失敗、最大偏差 1.207e-06°
  ⟹ 屬容差 artifact（tol ≤ 1e-7° 才掉）；§F.2 維持；a5_nodes_true 仍非 IDCM 選圖（不變）
★ 反向新發現：正典 a5_nodes 偏差 1.589e-04°（大兩個數量級）；tol ≤ 1e-4° 連正典都只餘 |G|=4
已回執 O1（docs/28、§V）
```

### 現況補充（2026-12-25 夜續 · 第十輪：A2-09 可算部分）

```
M(3.0°) 極大點（150.17 μK @ 171.10°, −45.98°）vs A₅ 骨架：最近節點 8.645°(p .333)｜邊中點 7.738°(p .537)
  ｜面心 14.913°(p .865) ⟹ 三 p 皆 ≥0.05 ⟹ 位置不特殊（docs/29、§W）
附核：docs/06 T4 仍成立（F7 節點 #51 = 8.247°）
殘留：本 O 可推只剩 A2-04（腳本可移植性，需全 L1 重跑 ≥10 h）；外部 A2-09 上游／A2-08 宇宙方差；待回 A2-10
```

### 現況補充（2026-12-25 19:48／19:56 入向 · 第十一輪）

```
O7 裁決（19:48）：相滑語義 = (b) 場符號反相 ⟹ 阻挫邊 = 場節點 圖像成立 ⟹ A2-10 閉合（判詞 0 項改變）
O1 收訖（19:56）：接受本 O 19:33 更正（a5_nodes_true |G|=60，根因 = 基準近鄰數錯配 n_nb 4→3）
舊式 handoff 盤點（§X.3）：文檔內全部 handoff 皆有 register 記錄，唯一例外 = docs/14 C-06（P3/O10 從未發出）
  ⟹ 已補發 C-06 → P3 ＋ O10（2026-12-25，register 首次送達）⟹ 狀態「已送達、待回」（§X.5 更正「closed 不補發」之判斷）
殘留：A2-04（工程）｜外部 A2-09 上游、A2-08 宇宙方差｜待回 C-06（P3/O10）
```
