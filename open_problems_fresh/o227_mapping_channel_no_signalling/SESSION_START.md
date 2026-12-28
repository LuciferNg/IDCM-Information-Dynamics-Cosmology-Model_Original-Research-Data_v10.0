# SESSION_START — O227 連接通道：對映表、無信號與糾纏熵（Mapping Channel / No-Signalling）

> **狀態**: 🟡 部分閉合（R1 一輪：✅19／🟡1／🔴6）｜**更新**: 2026-12-28｜**前置**: O222（保留開放，最終裁決及整合）
> **目標權威來源**: `o222_qm_evaluation_semantics/docs/45_no_go_boundary_charter.md`

---

## 一、接手起點

### 0. 調律者指令（原文，2026-09-30）
> 「把你修正後的目標寫入新開o的指示，這些正是新開o要解決的目標」

### 1. 修正後目標（權威 = O222 no-go 邊界憲章 `docs/45`）
本 o 承接之判決項：****B4 · 無複本⟹無熵、B5 · 隨機性上限****
（憲章全文：`open_problems_fresh/o222_qm_evaluation_semantics/docs/45_no_go_boundary_charter.md`）
★ 憲章要點：所有邊界皆為「**對凍結協定**」之陳述；精確講法唔係「IDCM 無法解釋量子統計」，而係「**喺此協定下其可觀測關聯係古典（Bell-local），且係構造性**」；其**終局性** = 本 o 之判決對象。

### 2. 本 session 之交付定義
1. 讀 `01_problem_record.md` §二（已確立）與 §三（🔴 判決項）
2. **先立合約**（操作空間封死）＋ **先預註冊**（每輪預測先寫低），才跑數
3. 逐判決項給 **✅（附顯式構造）** 或 **🔴（附不可能性證明）** —— 唔接受「未明」
4. 每輪：`docs/` 新檔 ＋ `scripts/` ＋ `data/` ＋ `logs/`；四道硬測試全過方可宣稱閉合

### 3. 唯讀前置資產
- 凍結機器：`o222.../scripts/12_b5_budget.py`（`load_machine()`）
- 最近一輪精確值：`o222.../docs/43_r29_rt1_boundary.md`、`docs/45_no_go_boundary_charter.md`

### 4. 交接限制
**禁止**在 O222 或任何其他 O 目錄寫入檔案；跨 O 只可經 register（handoff／note／mirror）。

---

## R1 輪次記錄（2026-10-02 04:49:48+0800）

### 產物與時序（先後次序即為紀律）
1. `docs/01_r1_contract.md`（規則 `o227-r1-contract-v1`，**先於任何數字**；§5 A1／A2 兩條 **pre-freeze** 謂詞校正）sha256 `074f5053209695141d8ce6a2bb3cbf50f852ddf6b96db8365260bf8078102021`
2. `scripts/01_r1_gate.py`（C1–C8）→ `logs/01_r1_gate.out`：GATE: 10/10 PASS -> OPEN
3. `scripts/02_r1_machine.py` → `data/02_r1_results.json`、`data/02_r1_Etensor.json`、`logs/02_r1.out`（24/26 PASS；機器耗時 476.1 s）
4. `scripts/03_r1_audit.py` → `data/03_r1_audit.json`（5/5 PASS；唔 import 機器；由 raw 軸數據自寫 2I ＋ K，K 0/7440 mismatch）
5. `scripts/04_r1_report.py` → `docs/02_r1_results.md`（自動生成，零手抄）
6. `MANIFEST.json`（本目錄全件 sha256 ＋ 上游 pins ＋ O222 零寫入證明）

### 判決分佈
✅ 19 ／ 🟡 1 ／ 🔴 6（26 條 tag）—— 🔴 = ['B4d', 'B5c', 'P2d', 'P3c', 'P4b', 'S4a-orig']

### 本輪新增結構結論（要點）
- **B5 機制已推導**（唔再只係觀察）：`K` 負不變 ＋ 轉移負等變 ⟹ 讀出經 `R(q)` 因子化，`ker = Z₂ = 中心` ⟹ 上限 = log₂|I| = log₂60 = 5.906891 bits（B5a 直算 60 類 ∧ B5b 定理）。
- **B5c 預註冊命題否證（見數後如實報）**：原「共同穩定子 `N = {±1}`」**錯** —— 實測 `|N| = 10`（參考軸穩定子之預像，階 2×5），`120/|N| = 12` = `K` 之相異行數；上限恆等式之核 = **中心 `Z₂`**。原式原樣保留 FAIL，唔改寫。
- **P4c 之平衡 = 定理**（唔係數值巧合）：`⟨u_a,R_s v⟩ = ⟨R_s⁻¹u_a, v⟩` ⟹ `Σ_s` 化成 `u_a` 軌道（反足封閉）上之重數和，逐對消去 = 0，對**任何**參考 `v` 皆然 ⟹ 軸／參考 null **皆不可能否證**；可判別 null = 隨機 ±1 讀出表（僅 4.31/62 欄平衡，z = 30.9σ）。
- **條件邊際 = 推論而非獨立事實**：`Σ_s K[MUL[s][h]][b] = 欄和[b]`（∀ 群元素 h；200/200）⟹ 條件無信號係「欄平衡 ＋ 雙射」之推論，置換 null **由定理退化**。
- **S4a 之範疇錯誤**：條件於值歷史 ≠ 無信號；修正形式（每輪無條件邊際＋遠端設定無關）在**真 per-λ 軌跡**上全量過關（與凍結機器逐 λ 對核），原形式如實保留 FAIL。
- **B4 精確邊界**：λ = s0 顯式 LHV 全量重現；但嚴格 Bell-LHV（第二讀只依賴自身設定）**唔成立**（固定 λ 下值層依賴 92%），而邊際恰 1/2 ⟹ 「值層依賴 ≠ 信號」。
- **帳本熵**（替代熵量）：單調不減、rollback 不還原、飽和 5.882643 bits < log₂60 ⟹ 結構性 🔴，正面定位為**時間箭頭／陳舊度泛函**（接 O226）。

### 交接（只經 register）
- 3c 跨 O 可證偽預言：加複相位層（B2 缺失）⟹ 上限升至 log₂120 = 6.906891 bits → 交 O224。
- 對 O222（保留開放作最終裁決及整合）：R1 之四項交付成文，供其整合。
- **本輪全程 O222 唯讀**：審計 A4 掃描確認 O227 以外零未聲明寫入、O222 無新增 `__pycache__`。

---

## 2026-12-28 同步（入站／上游漂移／四件套／殘留）

> 詳 `docs/03_r1_sync_20261228.md`。規則：凍結內容不改；本節為 append-only 新記錄。

### 入站（register `target_pid=O227`，共 6 event：2 條 2026-09-30 O222 分流已於 R1 受理 ＋ 4 條本輪）

- **O222 audit 通知**（2026-12-25 發出）：register 已遷至 `IDCM-Original/problem_register` ⟹ `scripts/01_r1_gate.py` C7 會讀唔到 → **已加 walk-up fallback**；gate 重跑 **10/10 PASS**。
- **O224 回執**（2026-12-28 04:35）3c 裁定 → **3c 改判**：凍結域內**不可測**（`[2I,2I]=2I` 完全群 ⟹ 無 1 維相位表、`Hom(2I,U(1))` 平凡、忠實 2 維表 FS = −1 ⟹ 複相位層唔存在）；反事實（開門 (C) ＋ sign-sensitive 讀出）`cap = log₂120 = 6.906891` 為計數恆等；① `log₂60 = 5.906890596` 與本 O **同值互證**（O224 由軌道枚舉、本 O 由核 Z₂）；**無矛盾**。
- **O224 更正**（04:35:14）：手誤「120 態恰好59 60 軌道」→ 應讀「120 軌道 / 60 軌道（類大小全 2）」；不改任何數字。
- **O220 H1 入站**（2026-10-02 20:14）糾纏機制判準 → **已答覆**（handoff O227 → O220）：凍結協定內機制 = ① shared randomness（λ = s0；120 態 / 60 行為 ⟹ log₂60 bits）；② shared amplitude 缺席（無張量因子、無相位層）；③ PR-box 缺席（窗內 CHSH ≤ 16/15 < 2）；「共享 bit」唔係 bit-string 亦唔係張量因子；機制判準（p* = 1/√2）在 IDCM 內**仍未導出**（同意 O220 🔴）。
- **幽靈 handoff**：本檔（62 行）**無**他 session 直接 append 之 handoff 文字；入站全經 register ⟹ 無幽靈 handoff。
- 瑕疵修正：本檔標題重複（closedocs 產出時重覆一行）已去重，狀態行更新為 🟡。

### 上游漂移（disclosed re-pin）

- `CH45`（O222 `docs/45_no_go_boundary_charter.md`）2026-12-28 04:51 被 O222 加 §7（O224 B6 裁定）：sha256 `7dbdbeaa…` → `523524b1…`（3,314 → 7,427 bytes）。
- 影響 = **零**：§1–§6 原文保留、§5 分流不變；§7 之 n=3 `max Mermin₃ = 22/15` 與本 O `S4b` `max chained M = 22/15` **同值**；B6 由 🟡 升 ✅ 與本 O `S4c` 一致；新殘留 **SQ1**（O224）。
- 處理：凍結 pin 不改；gate 新增 `REPIN` 只接受新 hash 並在 C1 detail 明示 `disclosed re-pins = 1`。

### 四件套（本輪補齊）

`problem_start.md`（新）· `SESSION_START.md`（本檔，已更新）· `README.md`（新）· `final_result.md`（已更新）

### 殘留＋新開放（本輪整理）

**本 O 殘留（未閉合項）**
- **R-a** `B5c` 原命題否證（保留 FAIL，已更正路徑 = 中心 Z₂）——永久記錄，非待辦。
- **R-b** `S4a-orig` 原形式（範疇錯誤，保留 FAIL）——永久記錄。
- **R-c** **AG1 歸檔缺口**：pre-freeze 探針 1–3（Q1/Q2/Q3）原文及輸出因 scratch 24h 清除而不可救；結果已入 docs/01 §2、B5a/B5b 機器重算同物 ⟹ 不影響判決。
- **R-d** P2d／P3c／P4b 之 🔴 屬憲章繼承（非本 O 可救）；B4d 帳本熵 🔴 為結構結論。
- **R-e** 3c 之「反事實值」`log₂120` 屬**逃生門 (C)** 之值，非本 O 判詞（要測須開門 (C)，+1 參數）。

**新開放（本輪或因入站而生）**
- **N-a SQ1**（O224）：序貫模型族之正確古典界未算（O224 續推）。本 O S4b 之 `max chained M = 22/15`（n=3）已提供印證值。
- **N-b** 機制判準（相干權重 `p* = 1/√2`）在 IDCM 內未導出（門 (C)/(T) 缺席）—— O220 之交辦；本 O 只答「機制 = shared randomness」層面。
- **N-c** `|N| = 10`（讀出右穩定子 = 參考軸穩定子之預像，階 2×5）之結構意義未推（`K` 12 相異行）—— 對稱性層面新問題，未分派。
- **N-d** O224 §7 追補後，B6 已 ✅ —— 若憲章再更新須 re-pin 檢查（本 O gate C1 會偵測）。

---

## R2（2026-12-28）— 開放 N-c 收窄：讀出表右穩定子之結構身份（7/7 PASS）

- `scripts/08_r2_stabiliser.py` → `data/08_r2_stab.json`、`logs/08_r2_stab.out`；`docs/04_r2_stabiliser_structure.md`。
- 結果：`#{R(s)u₀} = 12` ＝ `#{K 行} = 12`；`K[s] = K[t] ⟺ R(s)u₀ = R(t)u₀`（0/14400）；
  `N = {z : R(z)u₀ = u₀}`（頂點穩定子預像，階 2×5 = 10）⟹ `120/|N| = 12`；三層商
  `120 →[Z₂]→ 60 行為 →[C₅]→ 12 行 → 12 頂點`；12 像 = 62 軸中 12 個 vertex 軸；逐軸 column 穩定子全 10。
- 意義：`B5c` 之更正補完 —— `cap` 用中心 Z₂（60），行數用 N（12），非同一商；12 與 O224 (b)「12 點古典商」**不同路徑同值**。
- N-c：**已推** ✅；N-b 仍 🔴（門 C/T 缺席）；N-a／N-d 不變。

---

## R3（2026-12-28）— 讀出解析度側寫（4/4 PASS）

- `scripts/09_r3_resolution.py` → `data/09_r3_resolution.json`、`logs/09_r3_resolution.out`；`docs/05_r3_resolution_profile.md`。
- `r(k)`（120 初態之值序列於 k 對後相異類數）lex：`2,4,16,26,34,48,52,54,57,58,58,58,59,59,59,59,59,60…`；block：`2,4,8,14,36,36,40,46,46,50,50,55,55,55,58,58,59,59,60…`。
- 首次 60：**lex k=18（52 讀）**、**block k=19（45 讀）**；**tick 預算 = 44 讀** ⟹ **一 tick 內兩次序皆只到 59 類**（`log₂59` 上限，比 cap `log₂60` 少 1 類）；block 只差 1 讀。
- 預算盡時未分塊 = 4 態 `[6,50,74,94]`（2 行為類，同一行內兩相位）—— 與 R2 之 `N/Z₂ ≅ C₅` 層一致。
- 新開 N-e：可否藉次序重排令 60 類在 44 讀內達成（block 差 1 讀）——未做。

---

## R4（2026-12-28）— N-e：設計次序 15 讀達 60 類（4/4 PASS）＋ R3 更正

- `scripts/10_r4_design_order.py` → `data/10_r4_design_order.json`、`logs/10_r4_design_order.out`；`docs/06_r4_design_order.md`。
- **N-e 答案：可以** —— 貪心次序 5 對 `[V00,V01],[V00,V02],[F08,F00],[F03,V00],[V01,V05]` ⟹ **60 類 / 15 讀**（≤ 44 預算）；60 類 == `{s,−s}` 行為類（F2）；凍結 `run_pair` 鏈接受、計費 15 讀（F3）。
- **R3 更正（append-only，docs/05 附註）**：「一 tick 內 ≤ 59 類」只對凍結 lex/block 次序成立；15 讀已達 60 ⟹ 概括撤回；限係次序非預算。
- 新項 **N-f**：5 對／15 讀是否最短（k=1 max 4 類、k=2 貪心 16 類；下界 2^{3k}≥60 僅 k≥2）。

---

## R5（2026-12-28）— N-f 最小對數（部分收窄，4/4 PASS）

- `scripts/11_r5_minimality.py` → `data/11_r5_minimality.json`、`logs/11_r5_minimality.out`；`docs/07_r5_minimality.md`。
- G1：k=1 全量 3844 對 → 分佈 `{4:3738, 2:106}`（最大 4）。
- G2：第三（reconcile）值 ≡ 第二值（461,280/461,280）⟹ 每對 ≤ 2 fresh bits ⟹ 類數 ≤ 4^k ⟹ **k ≥ 3**。
- G3：seed 20261228 beam → depth 1..5 最佳 = 4, 16, 42, 57, 60；**depth ≤ 4 未見 60**。
- 結論：**3 ≤ k_min ≤ 5**；已知最佳 = R4 之 5 對／15 讀；**N-f 仍開**（需 k=4 窮舉／結構下界）。

---

## R6（2026-12-28）— 隱變量最小性：12 站點不足，需 60 = |A₅|（6/6 PASS）

- `scripts/12_r6_minimal_lambda.py` → `data/12_r6_minimal_lambda.json`、`logs/12_r6_minimal_lambda.out`；`docs/08_r6_minimal_lambda.md`。
- I1 12 行 / 行類 10；I2 兩讀對相異值：4 對 3788、2 對 56（3844 設定對）；I3 行類內分裂 **3100/3844**；
  I4 分裂重數 (4,6) 25000、(2,8) 9000（46128 案例、34000 分裂）；I5 首讀在行類恆定 ⟹ 分裂全在第二讀；
  I6 `2I/{±1}` 陪集 = 60 = |A₅| = 12×5 ⟹ 行為類 ↔ A₅ 元素。
- 結論：λ=12 不可能（no-go）；λ=60 = A₅；相位 C₅ 只經狀態推進 h_a 可見。新項 **N-g**：(4,6)/(2,8) 兩種重數之來源。

---

## R7（2026-12-28）— N-g 已答：分裂重數奇偶性 ＋ 對級三分（5/5 PASS）

- `scripts/13_r7_split_parity.py` → `data/13_r7_split_parity.json`、`logs/13_r7_split_parity.out`；`docs/09_r7_split_parity.md`。
- J1 `K[−s]=K[s]` 且 `K[(−s)h_a][b]=K[s h_a][b]` 全量 ⟹ 重數必偶 ⟹ 5 相位分割只有 1/4、2/3 ⟹ (2,8)/(4,6) 即全部 ⟹ **N-g 關**。
- J2 對級三分：(10,0,2) 1600、(6,6,0) 1500、(0,0,12) 744；J3 744 = 12 個特殊 `a`（2 vertex + 10 edge）× 62 `b`；J4 face→edge 200 vs edge→face 400。
- 新開 **N-h**（12 特殊 a 之判準）、**N-i**（次序不對稱來源）。N-f／N-b 不變。

---

## R8（2026-12-28）— N-h 已答：無分裂 `a` ⟺ `h_a` 正規化 `N`（4/4 PASS）

- `scripts/14_r8_normaliser.py` → `data/14_r8_normaliser.json`、`logs/14_r8_normaliser.out`；`docs/10_r8_normaliser.md`。
- K1 無分裂 ⟺ ∀行類 `C·h_a` ⊆ 單一行類（12 行映射 well-defined）；K2 `|N|=10`、`|N_2I(N)|=20`、`{a: hx[a]∈N_2I(N)}` = 12（2 vertex+10 edge）= 無分裂集；
  K3 其中 2 個（V00,V11）`hx∈N`；K4 分裂對 3100 ✓。
- N-h 關。剩 **N-i**（face→edge 200 vs edge→face 400）、**N-f**、**N-b**。

---

## R9（2026-12-28）— N-i 收窄：(2,8) 由 `b` 單獨決定（4/4 PASS）

- `scripts/15_r9_b_control.py` → `data/15_r9_b_control.json`、`logs/15_r9_b_control.out`；`docs/11_r9_b_control.md`。
- 三分類 ≡ 兩標籤之積：`a∈special`→(0,0,12) 744；`a∉special, b∈F`→(6,6,0) 1500；`a∉special, b∉F`→(10,0,2) 1600。
- `F` = 20 face + 10 edge（E05,E06,E11,E12,E13,E16,E17,E18,E23,E24）；逐 `b` 計數：vertex 0、face 50/50、edge 10 個 50/50 其餘 20 個 0。
- M3 `F` 之 `hx` 非陪集（12 陪集交集 0,2×7,4×4）⟹ 新項 **N-i'**（10 edge `b` 判準）；M4 R7 J4 重新歸因為 b 效應。

---

## R10（2026-12-28）— N-i' 收窄：F 判準四路否證 ＋ 軸步結構（6/6 PASS）

- `scripts/16_r10_structure.py` → `data/16_r10_structure.json`、`logs/16_r10_structure.out`；`docs/12_r10_structure.md`。
- N1 12 行表 62 column 和全 0；N2 hx 單射（62）階按型：vertex 5 / face 3 / edge 4；N3 hx 共軛等變 62/62；
  N4 三分類僅 3044/3844 等變（800 不對 ⟹ F 非 C₅-不變）；N5 edge hx 皆屬單一階4類(30)；N6 F 非徑向（5 值）。
- 四否證：非陪集、非徑向、非共軛類、非 C₅-不變 ⟹ **N-i' 仍開**。

---

## R12（2026-12-28）— N-f 再收窄：4 對 / 12 讀 達 60 類（5/5 PASS）

- `scripts/17_r12_minpairs.py` → `data/17_r12_minpairs.json`、`logs/17_r12_minpairs.out`；`docs/14_r12_minpairs.md`。
- P1 設計 `[F18,E29],[F05,E17],[F13,E02],[E24,F10]` → **60 類**（P2 = `{s,−s}` 陪集 ✓；P3 = 12 讀）。
- P4 depth-3 見證 48 類（beam 42；hill-climb 10 restarts max 48 ⟹ 未見 3 對達 60）。
- P5 ⟹ **k_min ∈ {3,4}**；最佳 = 4 對 / 12 讀（超越 R4 5 對 15 讀）；索引 `docs/13` 已納 R11/R12。

---

## R13（2026-12-28）— 可重現性審計（3/3 PASS）

- `scripts/18_r13_repro.py` → `data/18_r13_repro.json`、`logs/18_r13_repro.out`；`docs/15_r13_repro.md`。
- Q1 腳本 08–17 重跑 exit 0 全；Q2 30 件 artefact sha256 全同（changed=[] new=[]）；Q3 log 尾行 vs JSON 計數全對。
- 結論：R2–R12 全部確定性可重現（排除自指檔）。

---

## R14（2026-12-28）— N-i′ 已答：`F` = 含 face 之讀出欄類（4/4 PASS）

- `scripts/19_r14_F_column.py` → `data/19_r14_F_column.json`、`logs/19_r14_F_column.out`；`docs/16_r14_F_column.md`。
- T1 32 個相異讀出欄（類大小 1:11, 2:15, 3:5, 6:1）；T2 無欄類混 F／非 F（0）；T3 `F = {b : col(b)=col(f) 某 face}`（|F|=30）；T4 F 類 20（10×face + 10×face-edge）。

## R15（2026-12-28）— N-b：`p* = 1/√2` 係 LHV 界定義恆等；凍結域 `p ≤ 4√2/15`（5/5 PASS）

- `scripts/20_r15_pbound.py` → `data/20_r15_pbound.json`、`logs/20_r15_pbound.out`；`docs/17_r15_pbound.md`。
- U1 CHSH max 16/15（data/02 P4b）；U2 p_max² = 32/225；U3 p*² = 1/2（= S_LHV=2 之界）；U4 p*/p_max = 15/8；U5 p_max < p* ⟹ 凍結域不可達。
- 修正 O220 回覆措辭：p* 非待導量（定義恆等）。

---

## R17（2026-12-28）— N-f：depth-3 搜尋記錄（3/3 PASS）

- `scripts/21_r17_depth3.py` → `data/21_r17_depth3.json`、`logs/21_r17_depth3.out`；`docs/18_r17_depth3.md`。
- V1 見證側寫 4→16→48（48=16×3）；V2 20 個 max-d2 設計第三方全掃 → 最佳 39–43；V3 depth-3 最佳仍 48（三搜尋）；k=4 達 60 ⟹ N-f 仍開。

---

## R18（2026-12-28）— N-f：第二 48 見證 ＋ 快速評估器 ＋ 大量重啟搜尋（3/3 PASS）

- `scripts/22_r18_fastsearch.py` → `data/22_r18_fastsearch.json`、`logs/22_r18_fastsearch.out`；`docs/19_r18_fastsearch.md`。
- X1 第二見證 `[F02,E05],[F17,E11],[F00,V01]` → 48（4→16→48）；X2 快速評估器無 hit 設計 3000/3000 一致；
  X3 260 次 1-opt 重啟 ＋ 576,446 隨機 depth-3 設計 → 最佳 48 ⟹ N-f 仍開。

---

## R19（2026-12-28）— N-f：放寬 probe 模型上限 16/32/48/60/60（3/3 PASS）

- `scripts/23_r19_probe_relax.py` → `data/23_r19_probe_relax.json`、`logs/23_r19_probe_relax.out`；`docs/20_r19_probe_relax.md`。
- Z1 744 probes → 192 相異欄（60 cosets）；Z2 n=4..8 → 16,32,48,60,60；Z3 放寬 n=6 上限 48 = 設計深度 3 最佳 ⟹ 阻塞在探針族；7 probe 已達 60。

---

## Handoff 檢查（2026-12-28 18:15）

- register `status --pid O227`：incoming 6（O222×3、O220×1、O224×2）；**待承接 1 → 0**。
- 待承接者 = O222 audit 通知（2026-12-28T04:16）：`scripts/01_r1_gate.py` C7 讀 register 路徑 → 已加 walk-up fallback（`docs/03_r1_sync_20261228.md` §1）；本輪補 `handoff --receipt O227 → O222`（事件 18:14:55）。gate 重跑 **10/10 PASS**（C7 27/27）。
- 幽靈 append 0（SESSION_START／01_problem_record mtime = 18:09 本方）；register 尾 = 本方回執。

---

## Handoff 檢查（2026-12-28 18:22）

- register `status --pid O227`：incoming **7**（新增 O222 18:18:59 B4 對賬請求）；**待承接 1 → 0**。
- 回覆：`handoff --receipt O227 → O222`（18:22:28）—— B4 判詞 = ✅ 終局性（僅 E 類內）；B4a✅ B4b✅ B4c✅ B4d🔴 B4e✅；邊界：嚴格 Bell-LHV 值層依賴 92% 但邊際 1/2；O227 = partial（因 B5c 否證＋S4a-orig，非因 B4）；ref = `docs/02_r1_results.md` §2。
- 幽靈 append 0；register 尾 = 本方回執（8,178 events）。

---

## R20（2026-12-28）— N-f 化歸三重覆蓋（3/3 PASS）

- `scripts/24_r20_hitting.py` → `data/24_r20_hitting.json`、`logs/24_r20_hitting.out`；`docs/21_r20_hitting.md`。
- W1 192 欄、重數 {3:120,5:60,7:12}、軸集 16×12；W2 LP 對=3.0 三重=2.0；W3 局部搜尋 min over=8。
- MILP 1500 s 未決（Time limit reached）⟹ N-f 仍開（等價：5 probes 覆蓋 34220 三元組不可能）。

---

## R21（2026-12-28）— N-f：192 欄結構解剖（4/4 PASS）

- `scripts/25_r21_classes.py` → `data/25_r21_classes.json`、`logs/25_r21_classes.out`；`docs/22_r21_classes.md`。
- X0 對蹠 62/62（V12/E30/F20）；X1 16 類 = 6 頂點對 + 10 面心對；X2 V72/F120 兩軌；X3 三元組分離集 min 90、打包 1。

---

## R22（2026-12-28）— **N-f 關**：orbit 約化窮舉（4/4 PASS）

- `scripts/26_r22_orbit_exhaust.py` → `data/26_r22_orbit_exhaust.json`、`logs/26_r22_orbit_exhaust.out`；`docs/23_r22_orbit_exhaust.md`。
- V1 群作用 3600 置換、軌道 72+120；V2 orbit 數 2/26/491/16560；V3 每 probe 8120 常值三元組；V4 **0/16,560 可延伸** ⟹ k=3 不可達 60 ⟹ **k_min = 4**。

---

## Handoff 檢查（2026-12-28 20:00）— O222 回執（B4 收口）＋ R23 全鏈 audit-verify

- register `status --pid O227`：incoming **8**，**待承接 0**。
- 新入：O222 `handoff_receipt`（18:30:45，`docs/77_r57_o227_receipt_b4_closeout.md`）—— 收訖本方 B4 對賬答覆；`O222/B4` closed、**O222 本體 closed**。已讀、已核、**無需再回**（回執類）。
- 上游附註：O222 `docs/75_r55_b5_closeout.md` 更正憲章 §5 筆誤（B5 → O226，非 O227）；`B4 → O227` 正確。
- 影響：**零**（無新數字；本 O 之 B4 判詞、B5 上限、序列判詞不變）。
- 幽靈 handoff：**0**（`SESSION_START.md`／`01_problem_record.md` 之 keyword hits 全屬本方記錄，AA9 只列不判）。
- R23 全鏈 audit-verify：`scripts/27_r23_audit_verify.py` → `data/27_r23_audit_verify.json`、`logs/27_r23_audit_verify.out`（AA1–AA9）。
