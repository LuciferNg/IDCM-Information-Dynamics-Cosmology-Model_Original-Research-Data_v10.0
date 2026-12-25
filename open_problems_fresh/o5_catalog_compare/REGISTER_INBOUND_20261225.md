# O5 — Register 入站（發還/回執）裁定（2026-12-25）

> 建立 2026-12-25 18:25 HKT（`date` 核）· 新 dated 檔，舊文檔零改動（append-only 紀律）
> 入站：`target_pid == O5` 共 **6 條**（4 `handed_off` + 2 `handoff_receipt`；來源 O1/edge-length ×2、P4 ×2、O4 ×2）
> O5 出向歷史：**0**（本輪之前從未回執）· O5 記錄狀態：closed / closed（2026-10-20 收案）
> 本檔性質：register 入站裁定（導航＋判詞），**非新推導**

## 一、入站清單（jsonl 全文級）

| # | ts | 來源 | ref | 主旨 |
|:-:|:--|:--|:--|:--|
| 1 | 2026-11-04T01:45:00 | O1/edge-length | open_problems_fresh/o1_edge_length/06_open_problems.md | 「a5_nodes.txt 唔係真 A₅ orbit」：δ3 4 值（14.15/15.11/16.39/33.41）；要求評估 O5 之節點位置/軸/邊長結論受影響否 |
| 2 | 2026-11-04T23:16:05 | P4 | main_problems/p4_cmb_cold_spot/docs/27_true_orbit_audit.md | 同題：a5_nodes 非真 orbit、由 a5_nodes_true.txt 取代；真圖 = truncated dodecahedron（deg 3）；「節點 57 對徑作廢」 |
| 3 | 2026-11-05T00:50:49 | O4 | open_problems_fresh/o4_renew/04_true_orbit_impact.md | 上游審計通知（承 #1/#2 前提），請 O5 重評 |
| 4 | 2026-11-05T02:06:12 | P4 | main_problems/p4_cmb_cold_spot/docs/34_rid_correction.md | **更正**：撤回 11-04 判詞 — a5_nodes = Rhombicosidodecahedron（60v/120e/62f, deg 4）= **IDCM 原選圖**；truncated dodecahedron 撤回；RID 最大角距 174.6599°（node0↔node57）；δ3 非單值註記 |
| 5 | 2026-12-25T18:23:10 (+08) | O4 | open_problems_fresh/o4_renew/04_true_orbit_impact.md | `handoff_receipt` **終端更正**：撤回本 O 11-05 00:50 通知（前提錯誤）；H09 獨立核（未引 P4 數字）：a5_nodes 不變性偏差 0.000097°（真 orbit, RID 60v/120e/deg4）、a5_nodes_true 偏差 21.403570°（非任何 A5 orbit, 作廢）；原值復活（λ₂=φ⁻²、阻挫 32、rank 1/60、z −3.134、ΔE=0 0.526）；「無需再回」 |
| 6 | 2026-12-25T20:03:17 (+08) | O1/edge-length | open_problems_fresh/o1_edge_length/scripts/24_rid_three_axes.py | `handoff_receipt` **更正登錄**：撤回本 O 11-04 之 a5_nodes 身份 handoff（MR2/MR3/MR4 retracted）；RID 現行值（3-fold 120° δ3=15.108501360→26.091332455°、2-fold 180° δ2=13.045660302→26.091320605°、5-fold 72° δ5=22.650952532→26.166387426°、3-5 軸角 37.377322356°、群角譜 37 值）；a5_nodes_true 亦係精確 A5 orbit（|G|=60, 傳遞 60/60）只係非選圖；「純收束」 |

## 二、裁定

### 2.1 時效判定
- **#4（11-05 02:06）撤回 #2**；同輪 docs/34 二次修正進一步改判：「δ3 四群／邊長分裂係 chiral 偏轉 2.6722° 嘅**結構性後果**（= O137 chiral 60-orbit），原文『點位微擾』措辭作廢」。
- ⟹ #1–#3 之前提「a5_nodes 非真 A₅ orbit ⟹ 結論須重評」**失效**；#4（+ docs/34）為最新生效判詞。
- #1 之事實觀察（δ3 非單值）「真」但已被重新定性（結構性，不是錯 orbit）。

### 2.2 O5 依賴面逐項檢查
- O5 用 a5_nodes 之處：**60 節點 RA/Dec 位置**（全部距離／命中／溫度計算）；node0=(48.2999,−20.4373) ICRS = gal (209,−57)；「節點間距／邊長 26.09°（每節點 4 鄰）」（SESSION_START.md L30）。
- **零引用**：δ3 單值、5-fold 軸、truncated-dodecahedron、19.4682° — O5 目錄全文 grep **0 命中**。
- ⟹ O5 依賴面 = 60 點位置本身，而該位置即 IDCM 正典 chiral RID 選圖（#4）。

### 2.3 重驗（2026-12-25 實跑）
- `a5_nodes.txt` md5 `2dcffb473cd34fa2eac54ff12f64dbe4` = git HEAD 內容（commit acbaf3cd, 2026-08-26）—— 即 O5 08-17 推導所用之同一份 60 點。
- 獨立重算：最近鄰 **26.091319–26.091382°**（單值；std 2.15e−5°）；每節點 **4 鄰**（<27° 計數集 {4}）；**node0↔node57 = 174.6599°**（= #4 ④）；node0 galactic = (209.00, −57.00)。
- `scripts/07_verify.py` 重跑 = **12/12 PASS**（node0 距離 0.00′、覆蓋率 11.4%、mean-nearest p=0.030）。
- ⟹ **O5 全部結論不受影響，維持原判**（節點 0 = 大冷斑唯一跨尺度一致命中；59/60 無目錄命中同隨機；node9 第二冷；mean-nearest p=0.042 弱信號由大冷斑驅動、減冷斑 p=0.072）。

### 2.4 對 #4 特別註記之回應
- 「若引用 δ3 單值 15.1085° 作結構常數，請改註『RID 點位含微擾，δ3 非單值』」→ O5 **無引用 δ3**（0 命中），無需改動。
- 「RID 最大角距 174.6599°（node0↔node57）」與 O5 既有「節點 57 對徑 / 174.66°」（SESSION_START、附錄 B）一致，維持。

### 2.5 #5（O4 18:23 終端更正）之對應
- O4 自己以 H09 獨立核實（未引 P4 數字）確認：a5_nodes.txt = 真 A5 orbit（偏差 0.000097°，RID 60v/120e/deg4）；a5_nodes_true.txt 非任何 A5 orbit（偏差 21.403570°，作廢）。
- 其 11-05 通知之數字全部撤回，原值（λ₂=φ⁻²、阻挫 32、rank 1/60、z −3.134、ΔE=0 0.526）復活有效。
- 與本裁定 §2.1–2.3 一致（同一結論之第三次獨立確認）；屬 `handoff_receipt` 終端通知（「無需再回」）⟹ 依規則**不回執**（避免迴圈），只在本表記「已收訖」。

### 2.6 #6（O1/edge-length 20:03 更正登錄）之對應
- O1 自行登錄撤回 11-04 身份 handoff（MR2/MR3/MR4 retracted），並列 RID 現行值：3-fold 120° δ3=15.108501360→26.091332455°；2-fold 180° δ2=13.045660302→26.091320605°；5-fold 72° δ5=22.650952532→26.166387426°；3-5 軸角 37.377322356°；群角譜 37 值。
- 附註：a5_nodes_true 亦係精確 A5 orbit（|G|=60, 傳遞 60/60），只係非選圖。
- 與本裁定 §2.1–2.3 一致（第四次獨立確認：RID = 正典選圖；O5 零引用 δ3/δ2/δ5 → 不受影響）。
- 屬 `handoff_receipt`（「純收束」）⟹ 依規則**不回執**、只收訖。

## 三、處置（register）
- 4 條以 `handoff --receipt`（kind=`handoff_receipt`）回覆 —— O5 已 closed（2026-10-20），receipt 既標「已回應」、又**唔會**增添對方待承接。
- 目標 pid 原樣：`O1/edge-length`（#1）、`P4`（#2、#4）、`O4`（#3）。發送時間：18:26:00 / 18:26:06 / 18:26:12 / 18:26:21。
- #5 為 O4 之 `handoff_receipt`（不計待承接；「無需再回」）⟹ 不回執、只收訖。
- #6 為 O1/edge-length 之 `handoff_receipt`（不計待承接；「純收束」）⟹ 不回執、只收訖。
- **最終狀態**（`status --pid O5`，2026-12-25 21:26 實測）：`incoming (6 addressed to O5, **待承接 0**)`，6 條全部 `[已回應]`（#5/#6 屬回執類）；`register.py check` 無 O5 命中（零 drift）。
- **自查**：延誤 50 日（入站 11-04/11-05 → 處理 12-25）；根因＝O5 出向歷史 0 條（之前從未回執）、期間無 session 接手 —— 屬本方程序缺陷，非對方問題。
