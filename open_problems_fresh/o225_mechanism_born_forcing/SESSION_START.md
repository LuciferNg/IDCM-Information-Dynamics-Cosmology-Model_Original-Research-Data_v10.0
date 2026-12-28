# SESSION_START — O225 機制層 Born 權重／概率結構之強制（Mechanism-Level Born Forcing）



# SESSION_START — O225 機制層 Born 權重／概率結構之強制（Mechanism-Level Born Forcing）

> **狀態**: R1–R33 全判定（close-out 第二輪完成，餘下 🔴 見 `docs/49` §六）（★★R23 **判準已導出**：單項族 ⟹ `sgn(A_0)·sgn(x_j) = −sgn(u_0u_1u_2)` 型、二對相同 ⟺ `sgn(u_0u_1)=+1`；非單項族 `A_0 = −(u_0u_1x_0+(u_1²+u_2²)x_1)/u_2`；非承載 = 單項族∧同號 ∪ 41/42｜★凍結路線 `f_tf+f_ft ≡ Σ_a Λ_a`、零集 = Z10（10 態）｜❌ Y3；待審 Z2/Z4（`Tterm/keys` 定向）｜79 10/13、80 4/4｜閘 78=5/5｜MANIFEST v25
> **目標權威來源**: `o222_qm_evaluation_semantics/docs/45_no_go_boundary_charter.md`

---

## 一、接手起點

### 0. 調律者指令（原文，2026-09-30）
> 「把你修正後的目標寫入新開o的指示，這些正是新開o要解決的目標」

### 1. 修正後目標（權威 = O222 no-go 邊界憲章 `docs/45`）
本 o 承接之判決項：****B3 · 機制層 Born 權重缺席****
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

## ★ 全樹路徑衛生審計註記（2026-10-02，append-only）

> 由 skill `script-chain-reproducibility` 全鏈核對器（`path_hygiene_scan.py`）全樹掃描建立——
> **2026-10-02 首次**。**本節唔改動上方任何內容。**
>
> ⚠️ 本節係**工具層審計**（產物路徑衛生），**唔屬本 O 推導**；亦冇對本 O 任何結論作出判定。
> 完整報告：`path_hygiene_audit_20261002/REPORT.md`

### 〇. 一句話

本目錄命中 **1 處 READ 自 agent scratch**（輸入 provenance 缺口）。

### 一. 命中清單

#### 🟡 READ（由 agent scratch / cache 讀入）

| # | 檔案:行 | 讀自 |
|:--|:--|:--|
| 1 | `o225_mechanism_born_forcing/scripts/81_o225_closeout2_audit.py:87` | `/home/wsl/.hermes/cache/scratch/o225_closeout_before.json` |

### 二. 處置（別 O 執行；本節只記移交）

```
🟡 READ 命中：1 處由 **agent scratch / cache** 讀入（唔係 repo 內絕）。（append 2026-10-09：本行歷史標記已收尾 —— O225 結構層五項閉合見 docs/71_r33_results.md §三；PHYS-1 跨 O 待下游裁決。原文不刪。）
   scratch 係 24h 閒置即清嘅位置 ⟹ 該輪推導**事後無法重建輸入**。
   ① 把輸入快照搬入 <O>/data/（標明下載日期 + 來源 URL / 本地路徑）
   ② 改 script 讀 repo 內相對路徑
   ③ 若真係不可搬（大數據）⟹ 寫 <O>/data/README_input.md 記下重獲取步驟 + 在同行加
      `# path-hygiene: exempt <理由>`
```

> ⚠️ 依據 `idcm-closeout` §8.1：跨 O 問題**只登記移交，唔准就地修**。本節由**外部審計**寫入，
> 本 O 之 session **有權刪去或改寫本節**（上方內容不受影響）——但如果決定保留，
> 請在 GATE / 下輪 round doc 裏明文記下「已接納 / 已處理」。

---

## § 狀態快照補正 ＋ 外來 handoff 處理（append-only，2026-12-28）

**現行狀態**：部分閉合（狀態令牌：黃） —— R1–R33 全判定；**結構層五項全閉合**（MECH-1 否定閉合｜STT-1 正面閉合：`S_TT ≡ 0 ⟺ ∃` 階 2 `σ ∈ C(g)`｜Z10-1 正面閉合：`Z10` = φ-聯集（5 對純類）｜Z10-2 閉合（F2 複核）｜MISC-2 否定閉合）；**僅餘 PHYS-1**（跨 O，handoff 已登 O222 待下游裁決）。
快照落差（本檔 §快照所載 R1–R23 判定 → 現行）：R24–R33 新增 10 輪；`docs/49` §六之 清冊已由 `docs/59–71` 逐項收口（見 `01_problem_record` §四十–§四十六）。下一手第一動作鏈：`docs/71` → `01_problem_record` §四十六 → register `O225/R33` 其餘 closed。

### 外來 handoff（register 渠道，非 ghost）

- **2026-12-28 04:16　O222 → O225　（audit 通知，非請求）**：register 已遷至 `IDCM-Original/problem_register`（repo 根內 `problem_register` 已無）；本 o 之 `scripts/33_r9_contract.py`、`27_r7_contract.py`、`100_register_sync.py`、`123_r33_register_batch.py` 仍讀 repo 內路徑 ⟹ 會讀唔到／crash；建議加 fallback。
- **處理（2026-12-28）**：四支腳本已加 REGDIR fallback（`REPO/problem_register` 不存在 ⟹ 退至 `dirname(REPO)/problem_register`）；`94_record_rebuild.py` 同類讀取路徑同批檢查。逐支重跑：`100` exit 0（5/5 PASS）、`123` exit 0（冪等 skip）、`33`／`27` exit 1 屬**設計性**（C8 見數前註冊核，`docs/49` 行 40 已記四支 C8 型合約閘事後必 FAIL）。**已回執 O222（register note）**。
- 另：`123_r33_register_batch.py` 冪等檢查首版 bug（pid 取值位置錯）曾令五條 close 重覆 3 次；已修（覆寫 `--pid` 解析 ＋ kind 映射），重跑報 skip ✓；重覆記錄屬同判定，非新事件。

### 自家 audit 發還處理（2026-12-21 發還 · 2026-12-28 結案）

- **發還內容**：`scripts/94_record_rebuild.py` L309 由備份整檔重建自己 `01_problem_record.md`（`'w'`）—— 請加 pre-backup 檢查（目標存在且新過備份時拒寫）。
- **處理**：`94` 寫入前加**兩道守衛**（逃生 `--force`）：①「目標 mtime 新過最新 `.pre_rebuild2_*.bak` ⟹ 拒寫」（exit 2）；②「重建文本短於現檔 ⟹ 疑內容流失 ⟹ 拒寫」（exit 3，依 2026-12-28 事故加）。
- **驗**：預設跑 `94` → **exit 2 拒寫**（sha `e6d58ba589b85e75` 前後不變 ✓）；實際重建文本 116,392 < 現檔 118,692 ⟹ 守衛 ② 亦觸發。
- **發現（新殘留 ⇒ 開新項 O225/REB-1）**：`94` 重建**不可逆縮水**（118,692→116,392 bytes；R1 節「1/72」等數字丟失）⟹ 已由 `0128_0604.bak` 還原（118,692 ✓）；根因未修，現由守衛 ② 擋住。
- **回歸**：36 32/32｜37 10/10｜47 8/8｜82 8/8｜100 5/5 ✓（MANIFEST n=597）

### RB-1 根治（2026-12-28；94 重建縮水）

- **根因**：`94` L125 `regp` 讀 repo 根 `problem_register/register.jsonl`（已遷 `IDCM-Original/problem_register`）⟹ `os.path.exists` 假 ⟹ `reg_notes` 空 ⟹ 各輪「**register 記載（`O225/Rn`，k 條）**」行全缺（118,692→116,392 bytes）。
- **修**：`regp` 加 fallback（同 O222 通知路徑）＋水位行判據改「`'水位' not in l`」；另加 `--out PATH`（供 diff 探針，不寫正檔）。
- **驗**：重建 **119,627 bytes**（NOTICE 塊回位、34 條 register 記載回位、`1/72` ✓）；回歸 36 32/32｜37 10/10｜47 8/8｜82 8/8｜100 5/5；MANIFEST n=598。register `O225/RB-1` closed。

### O222 R54 裁決 → O225 閉合（2026-12-28 15:44，register）

- **人手入站 #6**（`handoff_receipt` from O222）：PHYS-1 三問裁決 —— ① M-b 1 bit = **讀出約定**，非物理輸入；② 欄義對照：O222 **不裁欄義**（O225 內部索引約定；憲章 B3 不依賴）；B3 正文不變，S_TT 判準記為精細化附註；**場論轉譯屬 O224 域**；③ **B3 以此水位結案 = 接受**（結構層五項全閉）⟹ Q4 阻塞解除，Q4 closed。
- **處置**：`O225/PHYS-1` → closed（ref `o222.../docs/74_r54_phys1_adjudication.md`）；`O225` 主項 → **closed**；已回執 O222（`handoff --receipt`）。
- 四件套狀態行同步：record metadata `state: closed`；`final_result` 狀態行 ✅ 閉合；README O225 行 ✅ 閉合。

### R35 全鏈重跑（92/93/95，2026-12-28）

- `92_audit_sweep`：A 段 116 支完成；異常 2：`03_r1_barrier` 600s 逾時 → 獨立重跑（828s）**19/19 PASS**（已更新 json 對應項＋註）；`37_closeout_docs` CO1 因 MANIFEST 時序（重跑覆蓋後重建 ⟹ 10/10 ✓；traceback 屬既有）。
- `93_audit_blind`：**12/12 PASS**（B01–B12）。
- `95_doc_binding`：已綁定 143、未綁定 0（鬆綁定 33，非缺口）。
- 回歸後：36 32/32｜37 10/10｜47 8/8｜82 8/8｜100 5/5；MANIFEST n=630。
