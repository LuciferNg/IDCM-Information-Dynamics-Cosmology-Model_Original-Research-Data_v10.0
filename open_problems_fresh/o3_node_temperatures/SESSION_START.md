# O3 新 Session 啟動文件 — 60 節點溫度統計

> 開新 session 時: 載入下面 skills, 然後將「啟動 prompt」複製做第一條訊息。

---

## 所需 Skills（載入順序）

### 1. `polyhedral-graph-analysis`（核心, 必須）
- §7 Real-data verification: SMICA 下載/平滑/統計方法（排列檢驗、隨機著色對照）
- §10 旋轉不變性: 分辨真結構 vs 座標系假象
- 60 節點圖結構 + 著色背景

### 2. `camb-cmb-verification`（輔助, 需要時）
- SMICA 真數據 workflow（下載 URL、平滑 sigma、座標鏈）

### 3. `theoretical-physics-validation`（輔助）
- 統計檢驗設計: null test 同 positive test 並重

## 前置資料（session 內需知）

```
SMICA 地圖: /tmp/smica2.fits (2.01GB, NSIDE 2048, 已下載)
60 節點: /home/wsl/Projects/IDCM/IDCM-v10.0/main_problems/p4_cmb_cold_spot/data/a5_nodes.txt
著色結果: data/anchored_coloring.txt (冷30/熱30)
BFS 距離: 到冷斑距離分佈 1+4+8+11+12+11+8+4+1 (直徑8)
已知: 冷斑 -134.2μK, 節點47 -123.4μK, 節點57 +8.2μK
冷色平均 -12.4μK, 熱色平均 +9.9μK, 相關 r=-0.244
平滑: 4.17° FWHM (sigma = fwhm_rad/(2*sqrt(2*log(2))))
```

## 啟動 Prompt（複製做第一條訊息）

```
開 O3 節點溫度統計專案: /home/wsl/Projects/IDCM/IDCM-v10.0/open_problems_fresh/o3_node_temperatures/

任務: 完整測量 60 節點喺 Planck SMICA 5° 平滑圖嘅溫度, 建立統計:
1. 60 節點溫度分佈 (mean/std/min/max) + K-S 檢驗 vs 高斯
2. 冷色(30) vs 熱色(30) 分離顯著性 (bootstrap)
3. 節點極端值 vs 1000 組隨機 60 點對比
4. 溫度 vs BFS 距離相關 (Spearman, ladder 檢驗)
5. 節點 57 謎題: 冷色著色但 +8.2μK (解釋?)

載入 skills: polyhedral-graph-analysis (§7 SMICA 方法), camb-cmb-verification

方法: 讀 SMICA → 4.17° FWHM 平滑 → remove_dipole → 60 節點抽值
統計: model-free (bootstrap/排列/K-S), 唔好淨靠平均
誠實: 如果 60 節點溫度冇顯著特殊 → 🔴/🟡 負結果都要記錄
最後: 雙重驗證 (獨立重算) + 更新 01_problem_record + README
```

## 檔案結構

```
o3_node_temperatures/
├── 01_problem_record.md   # 問題 + 狀態表 (已建立)
├── SESSION_START.md       # 本文檔
├── scripts/
│   ├── 01_node_temps.py
│   ├── 02_stats_tests.py
│   ├── 03_extreme_test.py
│   ├── 04_ladder_corr.py
│   └── 05_verify.py
└── data/
```

## 常見坑 (預先提醒)

1. SMICA 讀取前確認檔案完整 (2.01GB)
2. 必須平滑到 4.17° (唔平滑冇信號, 0.07σ)
3. 冷熱分離要用 bootstrap CI, 唔好淨報 mean 差
4. 節點 57 謎題可能係「著色同溫度符號唔直接對應」— 思考但唔好強推
5. 隨機對照要 1000+ 次先穩

---

## ⚠️ 2026-11-04 audit-verify 修正點 (append-only, 原文不動)

- **可重現性**: scripts/01-19 原樣跑曾全部 rc=1（stale BASE `IDCM/IDCM-v10.0/...` + `/tmp` 地圖缺席）→ 已修路徑至現址 + `data/maps/` symlink（持久）；現 19/19 rc=0，`node_temps.txt` md5 不變（零數字漂移）。
- **原始地圖缺席**: 2GB SMICA/NILC/Commander 全盤缺席（`/tmp` 清空、`/mnt/c`、`/mnt/d`、`/home/wsl` 均無）→ 05/06/11/13/15/19 改 cache-first，輸出明文標示 `MODE=cache_only` / `[skip: cache 缺席]`。
- **上游身份**: O1 handoff (2026-11-04) 指 `a5_nodes.txt` 非真 A₅ orbit；O3 數值結論零影響，僅「A₅ 幾何強制」標籤降標 — 見 `01_problem_record.md` §上游輸入身份審計。
- **時鐘漂移**: 本輪系統 `date` 顯示 2026-09-11，真實日期 2026-11-04（register ts 證實）。


---

## ★ 全樹路徑衛生審計註記（2026-10-02，append-only）

> 由 skill `script-chain-reproducibility` 全鏈核對器（`path_hygiene_scan.py`）全樹掃描建立——
> **2026-10-02 首次**。**本節唔改動上方任何內容。**
>
> ⚠️ 本節係**工具層審計**（產物路徑衛生），**唔屬本 O 推導**；亦冇對本 O 任何結論作出判定。
> 完整報告：`path_hygiene_audit_20261002/REPORT.md`

### 〇. 一句話

本目錄命中 **2 處 WRITE**（推導產物寫出 repo 外）；**24 個 ghost-tree call site**。

### 一. 命中清單

#### 🔴 WRITE（違規）

| # | 檔案:行 | 寫去 |
|:--|:--|:--|
| 1 | `o3_node_temperatures/scripts/13_node45_multiscale.py:21` | `/tmp/cache_o3` |
| 2 | `o3_node_temperatures/scripts/15_high4_multiscale.py:18` | `/tmp/cache_o3` |

#### ⚠️ ghost tree 依赖

| # | 檔案:行 | 讀取目標（ghost tree 內）|
|:--|:--|:--|
| 1 | `o3_node_temperatures/scripts/01_node_temps.py:19` | `open_problems_fresh/o3_node_temperatures/data` |
| 2 | `o3_node_temperatures/scripts/01_node_temps.py:50` | `main_problems/p4_cmb_cold_spot/data/a5_nodes.txt` |
| 3 | `o3_node_temperatures/scripts/01_node_temps.py:99` | `main_problems/p4_cmb_cold_spot/data/anchored_coloring.txt` |
| 4 | `o3_node_temperatures/scripts/01_node_temps.py:114` | `open_problems_fresh/o3_node_temperatures/data/node_temps.txt` |
| 5 | `o3_node_temperatures/scripts/01_node_temps.py:119` | `open_problems_fresh/o3_node_temperatures/data/bfs_distances.txt` |
| … | （另有 19 處）| |

### 二. 處置（別 O 執行；本節只記移交）

```
🔴 WRITE 命中：2 處把推導產物寫出 repo。
   ① 改寫入 <O>/data/（BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
   ② 重跑該 script 生成產物，並更新所有引用該 /tmp 路徑嘅地方
   ③ 舊 /tmp 產物**搬入 data/**（唔係複製——避免兩份不一致）
   ④ 重跑 path_hygiene_scan --o-dir 確認 WRITE=0

⚠️ ghost tree 依赖：24 個 call site 讀 `/home/wsl/Projects/IDCM/IDCM-v10.0/`。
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

## 📌 O3 階段性收尾 (2026-11-04) — audit-verify 全鏈終態

- **verdict**: `partial`（保留開放；唔升唔降）
- **四數**: L1 20/20 兩跑 byte-identical（0 traceback, 1023.2s）｜L2 188｜L3 168 token（UNTRACEABLE 0 · 豁免 0）｜audit 188/188（兩跑 IDENTICAL）
- **原始 2GB 鏈**: p14 symlink → `data/maps/`（NESTED）→ raw 重平滑全通；15/13 九尺度三地圖數字逐位重現 04 表；cache 零污染
- **保留開放**（可觀測觸發器）:
  - **AL1** a5_nodes 非真 A₅ orbit — 標籤降標、數值零影響；觸發＝O1 真 orbit 落地
  - **GP1** 8/12 ΔE=0 節點銀河盤前景 — 觸發＝更佳 component-separated 圖
  - **CS1** 冷熱分離 p=0.06 邊緣 — 觸發＝獨立頻率分量分離
  - **ND1** node45 多尺度前景特徵（🟢 已降級）— 觸發＝第四張分量圖
  - **SK1** skill 銀河盤警告（越界，待授權）
- **邊界**: O1/edge-length handoff 已吸收 + 回執；O21–O26/O30/O6/O52 零需重算；O21 屬獨立條目
- **詳**: `01_problem_record.md` §階段性收尾｜`final_result.md`


---

## 📌 八步收尾 + P4 身份更正 (2026-12-05；register ts 2026-11-05T02:06)

- **P4 撤回**「a5_nodes 非真 A₅ orbit」：實測 = RID（60v/120e/62f, degree 4, NN 26.091319°, χ=2）= IDCM 選圖本身（+chiral 2.6722°）。`a5_nodes_true` 作廢（A5 偏差 21.4036°）。
- **O3 裁決**：AL1 → ✅ 撤銷；#9/#10 標籤復原（改述「RID 幾何強制」）；全部 10 項數值結論 **維持**；`node_temps.txt` md5 502c2086… 未變 ⟹ **零重算**。
- **未採用**：O4 11-05T00:50 通知（建基於已作廢 a5_nodes_true）→ 已 handoff 更正。
- **舊路徑判別**：`~/Projects/IDCM/.../o3_node_temperatures` = 0 檔案空殼（ghost shell），非正典；正典 89 檔（scripts 26/26b 為診斷支）。
- **scripts 歸檔**：27 支 .py（13b .DEPRECATED 不入水位）；26/26b 已入 01 索引 #26/#27。
- **四件套**：01_problem_record（含 §更正）、final_result、README、SESSION_START 已同步。


---

## 📌 八步收尾（2026-12-05 · verdict 維持 partial）

- **四數**：L1 20/20（兩跑 identical，0 traceback，1096.9s）｜L2 199｜L3 191 token（池 6068，UNTRACEABLE 0 · 豁免 13）｜audit 199/199（A–R，兩跑 IDENTICAL md5 bf4f6a8d…）。
- **① 腳本**：27 支 .py 全入 scripts/ + 01 索引 #1–28；13b .DEPRECATED 不入水位；無 oneoff/probes 遺留。
- **④⑤ Handoff**：4 入向（O1、P4×2、O4）全部 [已回應]，待承接 **0**；出向 3 條回執（23:49）。27 驅動曾令回執重複 6 條，已修 driver + 冪等 guard，register note 更正（以 23:49 為準）。
- **⑥ 下游**：O21–O26/O30/O6/O52 零重算；O22 本已用 RID；O4 數字（a5_nodes_true 已作廢）已 handoff 不採用；v11 零交集。
- **⑧ 殘留**：GP1（銀河盤 8/12）、CS1（冷熱 p=0.06）、ND1（node45 多尺度）、SK1（skill 授權）、**LB1（新）舊路徑 ghost shell 0 檔案**。域內可推 = 0。

- **L3 更正（append-only）**：上列「191 token / 池 6068 / 豁免 13」為中途值；文檔續寫後最終為 **201 token / 池 6211 / 豁免 23 / UNTRACEABLE 0**（log `data/stage_closeout/drift.r4.log`）。原文保留，以此行為準。


---

## 📌 Register 推送處理（2026-12-25 · 待承接 0）

- **O72（12-19，D6）**：`23_fix_paths_persistent.py` — dry-run **已存在**（實測 rc=0「將改: 0 支」）；本輪加 **`.pre-pathfix` 備份**（自測 235B→備份 235B、改後 279B）；已發 `--receipt`。
- **O1/edge-length（12-25 17:56）**：回執全部接受（RID 正典、`a5_nodes_true` 作廢、MR2/3/4 撤回、O3 判詞確認）→ `--receipt` 收訖。
- **讀回**：incoming 6 條全部 [已回應]、待承接 **0**；scripts 計數 27→**28** 校正；audit 199/199、drift 6211/201/0/23 不變。


---

## 📌 八步收尾 · 第二輪（2026-12-25 · verdict partial）

- **四數**：L1 20/20（兩跑 identical，0 traceback，1248.3s）｜L2 199｜L3 201 token（池 6253，UNTRACEABLE 0 · 豁免 23）｜audit 199/199（A–R，兩跑 IDENTICAL md5 c239c629…）。
- **①** scripts 28/28 入索引；**②** audit 199 全過；**③** 池 6253 / 0 漂移 / 豁免 23。
- **④⑤** Register 6 條 incoming 全 [已回應]、**待承接 0**（本輪零新件）。
- **⑥** 下游零影響（node_temps md5 502c2086 不變）；**⑦** 四件套已同步。
- **⑧** 殘留 GP1/CS1/ND1/SK1/LB1；新開放：無；域內可推 = 0。


### O4 回執入帳（12-25 18:23 · 純回執類）

- O4 獨立核實 H09：`a5_nodes_true` A₅ 偏差 21.403570° ⟹ 非任何 A₅ orbit；正典 RID 0.000097° ⟹ **撤回 11-05 全節裁決**（H10，10 份文檔 append-only），O3 數字全部復活有效；`node_temps` md5 502c2086 不變。
- O4 明言「無需再回」⟹ 不發回執（避免循環）；標 `[回執類]`。
- **狀態**：incoming 7 條（6 [已回應] + 1 [回執類]）、待承接 **0**；L3 token 205 · 豁免 26 · UNTRACEABLE 0；audit 199/199。

- **更正**：上列「L3 token 205 · 豁免 26」為中途值；改為只報 **UNTRACEABLE 0**（池 6253），token/豁免計數見 `data/stage_closeout/drift.r14.log`（寫絕對值會自我指涉 +2 token 循環）。


### 舊方法 handoff 檢查（12-25 · 新制 `--receipt` 前）

- 核 register 全部 O3 出向 12 條：11-04（O1/edge）1 · 12-05 23:49 ×3 · 12-06 00:11 ×6（事故重複，舊 `handed_off`）· 12-25 ×2（新制 `handoff_receipt`）。
- **殘留一處**：O3→P4 於 00:11 之 2 條重複 `handed_off` 未收束，計入 P4 待承接 ⟹ 已 `withdraw`（P4 待承接 14→12）。
- O1/edge、O4 已回覆；O3 incoming 7 條全收束、**待承接 0**。文檔「回執」措辭已更正為 `kind=handed_off`。
