# O224 docs/08 — 2026-12-28 收尾輪：register 入站裁定 ＋ 文檔／數字無漂移審計

> 本檔為 append-only 新檔（不改舊檔）。日期由系統 `date` 核：**2026-12-28 HKT**。
> 本輪為**裁決輪（零新數值推導）**：入站 handoff 2 條裁定 ＋ 四件套補建 ＋ 文檔數字／引用審計。
> 所有已閉合數值**不變**；新增 (c) 之語意層判詞、一項新殘留 `SQ1`、四項文檔更正。

---

## 0. 入站一覽（register.jsonl，2026-12-28 讀；pid=O224）

| ts | 來源 | kind | 內容（摘要）| 狀態 |
|:--|:--|:--|:--|:--|
| 2026-09-30T21:18:54 | O222 | handed_off | 分流交接（Q4／B1／B2／B3R2／R25／R27C／R29）| 已回應（2026-09-30）|
| 2026-09-30T21:20:05 | O222 | handed_off | 分流交接（ref 更正）| 已回應 |
| 2026-09-30T21:21:32 | O222 | handed_off | 分流交接（見 §六）| 已回應 |
| 2026-10-02T04:50:01 | **O227** | handed_off | **3c 預言之可證偽檢驗（log₂120？）** | **待承接 → 本輪裁定 §2** |
| 2026-10-02T20:14:52 | **O220** | handed_off | **(c) 多體界之語意裁定入口（H2）** | **待承接 → 本輪裁定 §1** |

- 出向（pid=O224）：15 條（note 10／handed_off 2（O222）／registered 1／progress 1／conclusion 1）。
  2026-10-02T20:14:59 曾以 **note**（非 handoff）回覆 O220 —— note 唔清 pending ⟹ 兩條旗標自 10-02 起懸空。
- **待承接 2 → 本輪全部以 `handoff` 回執清零**（`docs/08` 為 ref）。

## 0.1 幽靈 handoff 掃描（SESSION_START.md ＋ 01_problem_record.md）

- 關鍵詞集：`移交|handoff|handed|修正點|待重驗|未重驗|待處理|待辦|TODO|已接納|已處理|處置`。
- 命中全部屬本 O 自有文字（「處置」＝ docs/02 §5 之憲章 finding 處理；「已處理／處置」＝ 歷輪紀錄），**0 條他 session 之直接 append 移交節**。
- register 無對應之 `handed_off` 缺口：0。
- ⟹ **幽靈 handoff = 0**（無需補 register 賬、無需加處理段）。本掃描落賬：本檔 ＋ 一條 register `note`。

---

## 1. O220 H2 — (c) 多體界之語意裁定

### 1.1 入站問句（O220 `docs/26_dispatch_memo_20261002.md` §H2）

> `(c)` 多體（GHZ／Mermin）通道之界，語意層仍未裁定。量化內容：n=3：全量 62⁶ 精確
> `max Mermin₃ = 22/15 < 2`；n=4：全 62⁸ 精確全域 `max M₄ = 512/120 = 64/15 > 4`（古典界）；
> 超越量 32/480 = 6.667%；五個 Bell 窗（含最嚴 anti_str）全域極值全部恰為 ±512/120 ⟹ 唔係放寬約束
> 之產物 ⟹「IDCM 內唯一可能真係有非古典共享結構之實算入口」。方法論鐵律：界須枚舉，禁由無信號推論
> （PR-box |S|=4 且無信號係反例）。**狀態：🔴 未裁定（裁定權在 O224／O222）**。

### 1.2 裁定（三層）

**(i) 數值層（不變，已閉合；本輪重驗）**

| 量 | 值 | 來源 |
|:--|:--|:--|
| 五窗全域極值（全 62⁸）| 全部 **±512/120 = ±64/15 = ±4.266667** | `data/16_windows_global.json`；`docs/06` §7 |
| 靜態 LHV 界（4⁴ = 256 確定性策略窮舉）| **480/120 = 4** | `docs/06` §3.1 |
| 超額 | 512 − 480 = **32**（32/480 = **6.667%**）| 同上 |
| n = 3（全 62⁶，零剪枝）| **22/15 = 1.466667 < 2** | `docs/01` §四；`scripts/04b_window.py` |
| 覆蓋 | `outer_tuples` 總和 = 62⁶ = 56,800,235,584；C1–C9 **9/9 PASS** | `logs/16_aggregate.out` |

**(ii) 語意層（本輪新增裁定）：「超越 480/120」唔等於「非古典共享結構」。**

1. **無資源**：(a)🔴 相位層不可能（`[2I,2I] = 2I` 完全群 ⟹ `Hom(2I,U(1))` 平凡；全實特徵標；忠實 2 維表
   FS = −1，四元數型）；(b)🔴 張量層不可能（0/1891 非交換對；交換代數 = 12 點古典商）
   ⟹ 無相位、無張量因子 ⟹ 無糾纏／共享結構可言。
2. **該 M₄ 唔係 Bell scenario 之 correlation table**：四體 correlator 係**序貫**（sequential）物件 ——

   ```
   E4(a,b,c,d) = (1/120) Σ_s K[s][a] · K[s·h_a][b] · K[s·h_a·h_b][c] · K[s·h_a·h_b·h_c][d]
   ```

   （`scripts/12_n4_global.py::build_e4`：`s2b[a] = NMUL[:, hxa[a]]`、`s3 = NMUL[s2, hxa[b]]`、
   `s4 = NMUL[s3, hxa[c]]`；同形如 `scripts/04b_window.py` 之 E3。）party 2 以後之響應**依賴前面各
   party 之設定**（經狀態更新 `s ← s·h`）⟹ 唔滿足 static multipartite Bell scenario 之
   「每方響應只依 λ 與自己設定」⟹ **480 之界**（4⁴ = 256 個確定性策略）係 **static LHV 界** ⟹
   **對本物件不適用**。
3. **機器本身係確定性 λ-模型**：λ = s ∈ 2I（120 態，均勻），隱變量深度 = 1（(e) N7）⟹ 一切 correlator
   係確定性序貫過程之平均 ⟹ 唔存在非古典資源。`512/120` 只顯示「該序貫 correlator 出離 static LHV
   polytope」，唔顯示任何量子式共享。

**(iii) 對 (c) 判詞之修訂（append-only；`docs/01` §四 追加第三筆 dated cross-reference，原標籤不動）**

- n = 3：**🔴 維持**（22/15 < 2）。
- n = 4：**「靜態 LHV 界被超越」為真**；**「非古典共享結構」為否**（§1.2）。
- ⟹ (c) 標籤：**🔴 → 🟡 partial**（五判項現為 (a)🔴 (b)🔴 (c)🟡 (d)✅ (e)✅）。
- **新殘留 `SQ1`**（雙字母碼）：**序貫模型族之正確古典界未算** —— 「同樣 causal order、允許響應依賴
  較早設定之確定性 λ-模型族」上的 max M₄ 未算（512/120 或非該族之上界）。非本輪可判。

### 1.3 方法論鐵律（複述確認）

O220 引（＝ O224 docs/02 §5 之 M6 原句）：「界須枚舉，禁由無信號推論（PR-box |S|=4 且無信號係反例）」
—— **確認成立**。

---

## 2. O227 3c 預言之裁定

### 2.1 入站問句（O227/R1 `docs/02_r1_results.md`）

> 凍結讀出族之 sign-blind 上限 = `log₂|I| = log₂60 = 5.906891 bits`（因 `ker(2I→SO(3)) = Z₂`）；
> 若引入 B2 缺失之複相位（sign-sensitive）層，上限升至 `log₂120 = 6.906891 bits`。
> **可證偽檢驗：在該層下隨機性上限是否恰為 6.906891 bits。**

### 2.2 裁定

1. **第一段（sign-blind 上限 = log₂60）**：**確認一致**。本 O (d) V2/V7：讀出之完整左不變核 =
   {1, −1}（階 2）⟹ 120 態恰坍縮 **60 軌道**；`data/01_relock.json`：`behaviour_classes = 60`、
   `class_sizes` 全 2；(e) N7：`log₂60 = 5.906890596 bits`。與 O227 之 `ker(2I→SO(3)) = Z₂` 為**不同路徑、
   同值**（互證：O224 由軌道枚舉、O227 由核）。
2. **第二段（sign-sensitive 層 ⟹ log₂120）**：**在凍結庫存內前提不成立**。(a)🔴 已證：2I 完全群 ⟹
   無 1 維（相位）表、全實特徵標、忠實 2 維表 FS = −1（四元數型）⟹ **複相位層唔存在**。引入須開
   **門 (C)**（+1 個 `S² → U(1)` 讀出映射；違反凍結零新參數）⟹ **該預言在凍結域內不可測**
   （非真非假：前提缺席）。
3. **反事實（若真要答其可證偽檢驗）**：若開門 (C) 且新讀出為 sign-sensitive（左不變核平凡 ⟹ 120
   軌道全分辨），則 `cap = log₂120 = 6.906890596 bits` 為**計數恆等**（Z₂ 坍縮正是 sign-blind 之內容）
   ⟹ 反事實下成立；但**此非本記錄判詞**：本記錄判詞為 (a)🔴，該值只屬逃生圖門 (C) 之值。
4. **結論**：**無矛盾**。O227 之條件句已明寫「若引入」；該條件在本 O 已判不可能 ⟹ 兩者一致於
   `log₂60`，分歧於「該層存在與否」＝ 本 O (a)🔴。

---

## 3. 本輪審計（audit-verify 2026-12-28）

### 3.1 既有審計重跑

| 審計 | 結果 | 備註 |
|:--|:--|:--|
| `scripts/07_audit.py` | **19/21 PASS（2 FAIL）** | FAIL = A1（預註冊 mtime 儀器，環境）＋ A11（O222 寫入足跡歸因，環境）；內容級 350/350 仍 PASS |
| `scripts/chain_audit.py` | **VERDICT: CHAIN COMPLETE（0 failed）** | 42 支腳本、產物歸屬、driver 49 條命令、鏡射 27/27 雜湊 |
| `data/16_r5_manifest.sha256` | **全數驗證 OK** | `sha256sum -c` 零 FAILED |

### 3.2 新增：文檔數字／引用無漂移審計 `scripts/19_doc_drift_audit.py` → `logs/19_doc_drift_audit.out`

| 檢查 | 內容 | 結果 |
|:--|:--|:--|
| C1 | 文檔內檔路徑引用（scripts／data／logs／docs）存在（排除跨主題引用與 KK pattern）| 95 個引用，**0 未解析** |
| C2 | `docs/*.md` 全被四件套／索引引用 | **7/7** |
| C3 | `scripts/*` 全被文檔引用 | **43/43**（含本輪新增 `19_doc_drift_audit.py`）|
| C4 | 文檔內數值 token 可溯源至 data／logs／scripts（＋派生白名單）| 854 token，**0 不可溯** |
| C5 | 關鍵錨值在 data 出現 | 512／480／11318／22 全 ✓ |

### 3.3 本輪審計抓到並修正之項

| # | 項 | 處置 |
|:--|:--|:--|
| 1 | `docs/04_residuals.md` §二 方法學 註：「tie 係測度零（**1212** 項為 0 之集合）」— data 為 **1200**（`data/01_relock.json` `ties=1200`；同節上文亦寫 1200）| **append-only 更正**（見該檔尾）|
| 2 | `docs/07_script_chain.md` §4 把 `MANIFEST.json` 列於本 O 之 `data/frozen/` — 實際 O224 frozen 只 4 檔（`04_b2_settings`／`08_a2_h_table`／`09_a2_correlation`／`o222_snapshot.sha256`），MANIFEST 係 **O222** 之檔 | **append-only 更正**（見該檔尾）|
| 3 | `docs/07_script_chain.md` 列 `logs/17_check_g1.out` 但當時未有該檔 | **補跑** `scripts/17_windows_global_gpu.py --check` → `logs/17_check_g1.out`（**exit 0**，G1 ALL OK ＆ G5 無浮點）|
| 4 | `docs/05_global_n.md` 「\|E4\|=120 出現次數 9,450」無 data 列 | **本輪重算**（`build_e4`，62⁴）：`count(\|E4\|=120) = 9450` ✓（白名單註「重算值」）|
| 5 | `scripts/19_doc_drift_audit.py` 新支未被文檔引用（C3 FAIL）| 本檔引用 ＋ `README.md` 引用 |
| 6 | 四件套缺 `problem_start.md`＋`README.md` | **補建**（見 §5）|

### 3.4 下游影響

- **零**：本輪無任何數值改動；(a)(d)(e) 判詞不變；(b) 不變；(c) 由 🔴 → 🟡（語意層，見 §1）。
- 沒有下游 O 依賴 O224 之被修項（1212 與 MANIFEST 僅為本 O 文檔措辭）。
- O220／O227 兩封回執為最終（無請求新事項）。

---

## 4. 殘留現況（2026-12-28）

| # | 項 | 判詞／去向 |
|:-:|:--|:--|
| （無）| 第三輪起兩個殘界（eight／eight_anti）| ✅ 已閉（R5）|
| **SQ1** | **序貫模型族之正確古典界未算**（新，§1.2）| 本 O 續推（下一輪：定義族 → 精確枚舉）|
| — | (a)🔴 (b)🔴 (d)✅ (e)✅；`sign_rank(K)=3` ✅（R2）；n=4 全域 max ✅ | 已閉 |

---

## 5. 四件套（2026-12-28 同步）

| 檔 | 狀態 |
|:--|:--|
| `problem_start.md` | **本輪新建**（問題入口，照 v10 新制）|
| `README.md` | **本輪新建**（狀態行／一頁摘要／檔案索引／重跑指令）|
| `SESSION_START.md` | append §九（本輪）|
| `final_result.md` | append §六（本輪）|
| `01_problem_record.md` | append §十三（本輪）|
| `docs/01` | append §四 第三筆 cross-ref（(c) 語意裁定）|
| `docs/04`／`docs/07` | append 更正註（§3.3 #1／#2）|

本檔：`docs/08_handoff_adjudication_20261228.md`；新增腳本 `scripts/19_doc_drift_audit.py`；
新增 log `logs/17_check_g1.out`、`logs/19_doc_drift_audit.out`。


---

## 6. 回執紀錄（2026-12-28）

| # | 出向 | 內容 | 旗標 |
|:-:|:--|:--|:--|
| 1 | O227 | 3c 預言裁定（§2）；清除其 2026-10-02 入站待承接 | handoff（request） |
| 2 | O227 | 【更正上一封】手誤「恰好59 60 軌道」→「恰好 60 軌道」| handoff（**誤用非 --receipt**：會令 O227 側多 1 條待承接；已披露，今次不改） |
| 3 | O220 | §H2 (c) 語意裁定（§1）；清除其 2026-10-02 入站待承接 | handoff（request） |
| 4 | O222 | 回報通道對賬（五判詞＋(c) 語意裁定；原 2026-09-30 通道）| handoff |
| 5 | self | 收尾輪 note | note |

register 現況：**待承接 0**（incoming 5，全 `[已回應]`）；state/verdict = partial。
