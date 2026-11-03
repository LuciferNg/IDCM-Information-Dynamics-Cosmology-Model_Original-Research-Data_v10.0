# 05 — 新O1 階段性 Closeout（2026-10-22）

<!-- registry
pid:     O1/edge-length
title:   新O1: 邊長 26.09° — A₅ 群論精確閉合
state:   closed
verdict: closed
flags:   -
owner:   O1
created: 2026-10-22
updated: 2026-10-22
prereq:  O1
source:  scripts 01-12 + 04_audit_full
-->

## 狀態

🟢 **階段性 closeout 完成** — `closed` / verdict `closed`（register `O1/edge-length`，2026-10-22）

---

## T0 — 閉合水位（首次建立）

本 O 首次 closed-out ⟹ 全部檔案全檔驗（無水位豁免）。

| # | 檔案 | mtime | 上次 closed-out | 已驗範圍 | 狀態 |
|:-:|:-----|:------|:----------------|:---------|:-----|
| 1 | `01_problem_record.md` | 2026-10-22 (本輪) | 2026-10-22 20:05 | 全文 | ✅ 已驗 |
| 2 | `02_results.md` | 2026-10-15 23:34 | 2026-10-22 | 全文 | ✅ 已驗 |
| 3 | `03_delta_closure.md` | 2026-10-15 23:34 | 2026-10-22 | 全文 | ✅ 已驗 |
| 4 | `04_audit_full.md` | 2026-10-22 (本輪) | 2026-10-22 20:05 | 全文 | ✅ 已驗 |
| 5 | `05_closeout.md` | 2026-10-22 (本檔) | — | — | ✅ 本輪產物 |
| 6 | `final_result.md` | 2026-10-22 (本輪) | 2026-10-22 | 全文 | ✅ 已驗 |
| 7 | `SESSION_START.md` | 2026-10-22 (本輪新建) | 2026-10-22 | 全文 | ✅ 已驗 |
| 8-17 | `scripts/01…10` | 2026-08-16 14:50–15:01 | 2026-10-22 | 全文+重跑 | ✅ 已驗 |
| 18 | `scripts/11_audit_fix_theta_field.py` | 2026-10-22 | 2026-10-22 | 全文+執行 | ✅ 已驗 |
| 19 | `scripts/12_audit_independent.py` | 2026-10-22 (本輪) | 2026-10-22 | 全文+執行 | ✅ 已驗 |
| 20-27 | `data/*.txt` (7 + 1 備份) | 2026-10-22 19:57–20:03 | 2026-10-22 | 內容核對 | ✅ 已驗 |

⚠️ 4 個歷史 md（02/03 及已被覆檢嘅 01/final_result 舊版）mtime 全部 2026-10-15 23:34:45 = 批次搬移產物，非逐檔寫入證據；內容與推導時序索引一致 ⟹ 判無回溯污染。

---

## T1 — 獨立重驗（`scripts/12_audit_independent.py`，**21/21 PASS**）

**獨立性措施**：零 import 原 script 01-11；由原始輸入（`cmb_cold_spot/data/a5_nodes.txt` 節點 0 + φ 幾何定義）重算；**算法層獨立** = quaternion 旋轉（原用 3×3 矩陣）＋ mpmath dps=40（原用 numpy float64）。

> ⚠️ **本節 B 行「δ5 = 22.6509381463°」已作廢**（2026-11-04）：真值 **26.09279326°**（MR1/MR2）。21/21 程序本身有效；該行數字係當時錯軸定義下嘅輸出。

| 段 | 驗證 | 結果 |
|:--:|:-----|:-----|
| A | 幾何基元：20 頂點 / 12 面心 / 頂點球心角 41.8103148958° | 3/3 ✅ |
| B | δ = 15.1085157437°、δ5 = 22.6509381463° | 2/2 ✅ |
| C | θ **三條獨立路徑**：球面餘弦定律 / quaternion 120° / 代數 `cos²δ−sin²δ/2` 全部 = **26.0913571445°**，三路差 **1.1e-39°** | 4/4 ✅ |
| D | 邊長 mean 26.091345605°、min 26.0913194302°、max 26.0913823494°、60 節點全部 ≈26.09° | 5/5 ✅ |
| E | 旋轉不變性：逐節點 nn 最大差 **4.4e-39°**（真·不變量） | 2/2 ✅ |
| F | A₅ 群大小 **60**（mod ±q 雙覆蓋）、角譜命中 26.0914←120°、26.1664←72°、31.6787←180°、42.9712←144° | 5/5 ✅ |

**副產物（新資訊，非矛盾）**：群元素角距離譜完整 37 個值（26.0914 … 174.6599）。文檔只列 4–5 個（實際用嘅殼層）。
**交叉確認**：角譜含 **113.5425°** = 07 腳本 bug 寫入 data 嘅原值 ⟹ 證實「該值係群元素角，非公式值」嘅診斷正確。

### T1 過程實錄（審計員有罪推定 ×3）

首跑 15/21，4 個 FAIL 全部喺**我嘅 verifier**（文檔零錯），按 skill §10-A 逐個拆：
1. `qrot` 用 closure 捕獲全域 `qx,qy,qz`，**忽略傳入 q** ⟹ 所有群元素當同一旋轉（角譜只得一個值）
2. quaternion **SU(2)→SO(3) 雙覆蓋**：q 同 −q 同一旋轉 ⟹ 群算成 120 而非 60（需 canonical key）
3. α 計算雙重錯（`tr = 2|w|` 再 `acos(tr)`，應為 `α = 2·acos(|w|)`）
4. std 檢查**對象錯**：文檔「std=0」指「同一節點旋轉前後不變」，我誤驗「60 節點間離散度」（後者天然 2.15e-5°）
5. `acos` 浮點略超 1 返回 complex ⟹ 加 clip 保護

修完 21/21。**教訓**：驗「不變量」要 pin 清楚「邊個量對邊個量不變」。

---

## T2 — 文檔完整性 + 數值交叉核對

見 `04_audit_full.md` §5：9 條文檔數值聲稱全部對上實測，**零文檔數值錯誤**。
唯一錯誤欄位在 `data/edge_formula.txt`（07 L121 loop 變量覆蓋 bug），已由 `scripts/11` 修正並備份。

## T3 — 時序完整性

- scripts 01-10 mtime 2026-08-16 14:50:42 → 15:01:55 **逐檔遞增** = 真實推導次序
- 11/12 及本輪 md = 2026-10-22（append-only，最後加入）
- 無回溯污染；無跨文檔污染（舊 doc 保留原文，新結論只入新檔）

## T4 — 推導時序索引

`01_problem_record.md` §推導時序索引：13 行（14:50 → 15:02 原始 + 10-22 審計/修正/closeout 行）。

## T5 — final_result.md

依 `open_problems_fresh/RESULT_TEMPLATE.md`：狀態 / 結論 / 關鍵公式 / 依賴 / 審計。已加獨立驗證 21/21。

## T6 — Git 提交

見 `git log`（本輪 scoped commit：只 add 本 O 目錄檔案）。

---

## §4.9 推導落碟完整性（六項）

| # | 核對 | 結果 |
|:-:|:-----|:-----|
| ① | 腳本集對稱（磁碟 12 ↔ 時序索引 12） | ✅ 差集空 |
| ② | 逆向綁定（每個 headline 數字有 producer script） | ✅ 26.09/15.1085/θ/群元素 全部有 01/06/07/08/12 |
| ③ | 路徑衛生（`/tmp`、`/var/tmp`、`cache` 寫入模式） | ✅ **0 命中** |
| ④ | scratch 鏡射 | 審計 log 留 scratch（`o1_audit/`），關鍵結論已入 `04`/`05` |
| ⑤ | inline 推導偵測 | ✅ 全部 headline 數字有落碟 script（無幽靈推導） |
| ⑥ | driver of record | 缺 `run_chain.sh` — 🟡 記錄為後續項（非阻塞，鏈短且逐支可跑） |

## §4.10 登記面覆蓋

| 核對 | 結果 |
|:-----|:-----|
| 正向（每個結果 → register 事件） | ✅ registered + closed + note×2 |
| 新問題註冊 | ✅ `O1/edge-length`（ref 恰一條路徑） |
| 反向（register ↔ 記錄） | ✅ 無幽靈項 |
| `check` 對基線 | ✅ HARD DRIFT 52（= 開輪前）、STATUS-DRIFT 0、BLOCK-UNREGISTERED 0、本 pid 零 REF-MISSING |
| 機器塊 | ✅ 01 + SESSION_START 各一，`state=closed` 三邊一致（NO-BLOCK 646→645） |
| README | ⚠️ 未加 O1 行（README 在 O 目錄外，需明示批准才改）→ **記錄為待批項** |

---

## 殘餘項（階段性 closeout 定義）

| # | 項 | 狀態 | 說明 |
|:-:|:---|:----:|:-----|
| 1 | `run_chain.sh` driver | ✅ **已建** | §4.9⑥ 完成：`scripts/run_chain.sh`（預設 dry-run，`--execute` 真跑）；**實測 12/12 rc=0**，`logs/` 12 份正典 log；11 排喺 07 之後（07 已知 bug 需 11 修正）|
| 2 | README O1 行 | ✅ **已加** | 行 220 `\| **O1/edge-length** \|` 🟢 已閉合（含全部關鍵數值）；**第一 cell 用子 pid**（非 O1 主號）以避免與 register `O1=merged` 誤配 |
| 3 | COLLISION-STALE O1 | ✅ **已 retire** | `register.py` 新增 `collision --retire NUM`（與 `unreserve` 對稱：原 collision 事件永久保留 + 追加 `collision_resolved`，replay 時 DELETE）；rebuild 2850 events 一致；COLLISION-STALE **3 → 2** |
| 4 | `07` L121 變量覆蓋 bug | ✅ | 已修 data + 記錄；**舊 script 保留**（不回溯改，歷史完整性）|
| 5 | STATUS-DRIFT（本輪引入） | ✅ **已修** | README 行寫 `O1` 令 readme_nums 誤認 O1 主號 ⟹ `O1 register=merged README=closed`；改第一 cell 為 `O1/edge-length`（regex 不匹配）⟹ **STATUS-DRIFT 0** |

---

## §6 2026-11-04 audit-verify 追加（本檔之後嘅工作）

| 項 | 狀態 | 說明 |
|:---|:----:|:-----|
| 四數基建（L1/L2/L3/audit）| ✅ | L1 7/7 · L2 53 keys+8 id · L3 49 claims · audit 35/35（負控制 9 閘）|
| MR1 5-fold 軸定義錯 | ✅ 已判定 | `(0,±1,±φ)` 距真面中心 26.5651°；真面心由 verts 5-cycle 平均 |
| MR2 δ5 / 共面 | ✅ 已更正 | 真 δ5 = 26.09279326°；δ3+δ5 = 41.201309° ⟹ 唔共面 |
| MR3 a5_nodes 身份 | ✅ 已判定 | 唔係真 A₅ orbit（δ3 4 群）；已發 12 個 handoff |
| **MR4 邊長身份** | ✅ **已解** | 真 orbit 最近鄰 = **2δ2** = 19.4681888781982°（繞 2-fold 邊中點軸 180°）|
| **MR5 群角譜** | ✅ **已解** | 37 = 階2(15)+階3(10)+階5(12)；1+15+20+24 = 60 |
| 三軸三式（零參數）| ✅ | 3-fold/120°→26.091357 · 2-fold/180°→19.468189 · 5-fold/72°→29.964923 |
| 殘留 | **0** | 全部開放項已解或已判定；12 個 handoff 覆蓋 a5_nodes 使用者 |

---

## §7 commit 還原波及檢查（2026-11-04，用戶指示任務 3）

**背景**：用戶指出 audit-verify 及 MR1-MR5 期間「曾經還原過 commit」，要求檢查有無波及 O1。

### §7.1 檢查方法（四層）

| 層 | 檢查 | 結果 |
|:-:|:---|:---|
| L1 | `git reflog`（reset／checkout／revert／amend）| ✅ **O1 嘅 commit 零 reset**（a8f08eec / b5734ad0 / 2b73fff3 全部正常 commit）|
| L2 | `git fsck --lost-found`（dangling commit = 被棄 commit）| ⚠️ 全庫 **13 個 dangling commits**，逐個核 `diff-tree` ⟹ **O1 檔數全部 = 0**（全屬其他 session 10-05～10-27 歷史）|
| L3 | **hash 回退偵測**（同一檔案同一 sha 在非相鄰 commit 重現）| ⚠️ **發現 1 次**：`final_result.md` 於 `ed168ec2f` 返回 `f6e9962a9` 版本 |
| L4 | 工作區 vs HEAD + 檔案完整性 | ✅ `git status` 乾淨、`git diff HEAD` 零差異、追蹤 74 檔全在磁碟、HEAD 樹無缺失 |

### §7.2 唯一波及事件（已判定：無損原創內容）

```
ed168ec2f  2026-10-24 05:10:43  "移除 final_result.md 迭代史 section（188 檔；用戶指示
            final_result 唔需要迭代史；結論序列保留喺 register.conclusion）"
影響：O1 只動 final_result.md（2423B → 1851B，減 572B）
精確 diff：被移除者 = <!-- conclusion-history:start --> … <!-- conclusion-history:end -->
            machine-generated 鏡像塊（1 條結論摘要 + 表頭，共 8 行）
```

**判定**：
- ✅ **冇丟失任何原創內容** — 被刪者係 machine-generated 鏡像，正文（§狀態/§結論/§關鍵公式/§依賴/§審計/§獨立驗證）全部保留
- ✅ **政策合規** — 該 commit 係並行 session 依用戶指示嘅全 repo 188 檔批量操作
- ✅ **結論序列有備份** — `register.conclusion` 內 `pid=O1` hash `ba651d24bd7c1614`（2026-10-24T02:32:22）完好，`conclusion-history --pid O1` 可重建該塊

### §7.3 連帶發現並修正：conclusion 停在已推翻嘅舊結論

| 項 | 狀態 |
|:---|:---|
| 舊 conclusion | `ba651d24bd7c1614`（2026-10-24）— 內容為「一般位置軌道 / 邊長 26.0913 / 共面」，**已被 MR1-MR5 推翻** |
| 修正 | 2026-11-04 補 **新 conclusion `8eba9397b499dd84`**（`--supersedes ba651d24bd7c1614`），含 MR1–MR5 全部更正 + 四數 |
| 副作用 | 無 — append-only，舊結論保留；`register.py conclusion-history --pid O1/edge-length` 現顯示新結論 |

### §7.4 其他檢查（全部通過）

| 檢查 | 結果 |
|:---|:---|
| 磁碟檔案數 vs git 追蹤 | 75 vs 74（差 1 = `data/edge_formula.txt.bak_20261022_224650`，備份檔，故意不追蹤）|
| 追蹤但磁碟缺失 | **0** ✅ |
| HEAD 樹有但磁碟無 | **0** ✅ |
| 核心檔內容 sanity（6 檔 × 關鍵字串）| **6/6 全通過** ✅ |
| 今日 commits 觸及 O1 | 3 個（全屬本 session：a8f08eec / b5734ad0 / 2b73fff3）；並行 P1 commit `d46338f9` **未觸及 O1** ✅ |

**結論：commit 還原確實波及 O1（1 檔），但只移除 machine-generated 鏡像塊，零原創內容丟失；現時 HEAD 完整。連帶修正 conclusion 停在舊結論之問題。**

**check 對基線**：HARD DRIFT **52 → 49**（改善 3：COLLISION-STALE −1、BLOCK-DRIFT −2）；STATUS-DRIFT **0**；本 pid 零 drift。

**階段性 closeout 判定**：核心結論（θ 閉合 0.000011°）**三重獨立驗證全綠**（原鏈 8/8 + 全量重跑 10/10 + 獨立 verifier 21/21）；文檔零數值錯；登記面完整；**殘餘 5 項全部完成/關閉，零結構性缺口**。

---

> ⚠️ **2026-11-04 cross-reference（`06_open_problems.md`）— 本節判定已被取代**
>
> 上句「零結構性缺口」**只對本 closeout 當時嘅 T0–T6 檢查範圍成立**。同日後續嘅「開放問題整理」（`scripts/13`–`18`）揭發 **3 個結構性錯誤**：
>
> | 項 | 本檔當時假定 | 真值（06 檔）|
> |:---|:---|:---|
> | 5-fold 軸 | `(0,±1,±φ)` 係面中心 | ❌ 距真面中心 26.5651°；真值由 verts 5-cycle 平均算（頂點→面心 37.377368°）→ **MR1** |
> | δ5 | 22.650938°（δ3+δ5=37.7595 稱共面）| **26.09279326°**；δ3+δ5 = 41.2013°，差軸角 3.82° ⟹ **唔共面** → **MR2** |
> | a5_nodes 60 點 | 「冷斑自由軌道（一般位置）」| **唔係**真 A₅ orbit（δ3 有 4 個值）；真 orbit δ3 invariant → **MR3** |
> | 「邊長 26.0913」身份 | 冷斑最近鄰 | 真 A₅ orbit 最近鄰 = **19.4682°**（degree 3）；26.091357° 係 **120° 旋轉距離／第二近鄰** → **MR4** |
>
> **仍然成立**：θ = arccos(cos²δ3−sin²δ3/2) = 26.091357° 數學正確 ✅；δ3 = 15.108516° ✅；3-5 軸角 37.377368° ✅；三重驗證程序本身無誤 ✅。
> **「閉合偏差 0.000011°」** = 錯群數據 vs 公式值之差（artifact），唔係物理殘餘（真 orbit 該殼層與公式**零偏差**）。
>
> 原記錄保留作時序歷史（本檔當時唔知 MR1–MR5）；**數值與判定以 `06_open_problems.md` 為準**。
