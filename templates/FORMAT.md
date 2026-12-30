# IDCM 五件套格式規格 — v11 最新標準

> 版本：v11.0（2026-12-31 凍結）｜範圍：v11 `main_problems/m{n}_<slug>/`（及 v10 `open_problems_fresh/o{n}_<slug>/`）新開／重寫五件套。
> 同目錄五個範本檔：`README.md`｜`01_problem_record.md`｜`problem_start.md`｜`SESSION_START.md`｜`final_result.md`
> 用法：複製五檔 → 全文替換 `<...>` 佔位 → 刪走指引 `>` blockquote → 跑 §6 驗證。**唔准憑記憶自創格式**。

---

## 1 五件套（2026-12 起）

| # | 檔案 | 角色 | 讀者 | 寫入模式 |
|:-:|:--|:--|:--|:--|
| 1 | `README.md` | 對外導引：狀態、一句話、檔案表、依賴、註冊 | 人／外部 | 每次狀態變更重寫「當前態」 |
| 2 | `01_problem_record.md` | 推導時序索引：問題、出處、已知、判準、輪次 | 接手者 | **append-only**（舊節一字不改） |
| 3 | `problem_start.md` | 開題卡：問題入口＋邊界＋入口＋快照 | 新 session 入口 | 快照可更新 |
| 4 | `SESSION_START.md` | 起手式：第一步、硬界線、入站出站、開工記錄 | 下一個 session | 開工記錄 **append-only** |
| 5 | `final_result.md` | 當前結果態摘要（**零歷史**） | 下載者 AI | 只寫當前態 |

「四件套」＝ 1,2,4,5（v10 舊制）；2026-12 起加 `problem_start.md` → **五件套**。
五檔外仲有 `docs/NN_*.md` ↔ `scripts/NN_*.py`（一對一）、`data/`、`logs/`。

### 1.1 五件套各自之存在目的（定義，2026-12-31）

| 檔 | 存在目的（一句） | 佢回答咩問題 | 冇佢會點 |
|:--|:--|:--|:--|
| `README.md` | 目錄門牌 | 「呢個記錄係咩、現在咩狀態、要讀邊份、依賴邊個？」 | 外人／新 session 冇入口 |
| `01_problem_record.md` | 問題與判準之時序索引（append-only） | 「原本問咩？缺口出自邊？每輪點判？」 | 判詞冇出處、可被回溯改寫 |
| `problem_start.md` | 開題卡（問題入口） | 「3 分鐘上手：問題／邊界／入口／快照」 | 每次都要重讀全史 |
| `SESSION_START.md` | 起手式（操作層） | 「下一步做咩？硬界線／入站出站／誰開過工？」 | 接手者越界或重做 |
| `final_result.md` | 當前結果態唯一摘要（零歷史） | 「今日答案係咩（唔帶歷史）」 | 判詞散落 docs |

**權威分配**：生命週期狀態 → `register.jsonl`；結果態 → `final_result.md`；時序／判準 → `01_problem_record.md`；
操作入口 → `SESSION_START.md`；導引 → `README.md`；`problem_start.md` = 入口卡（投影，非新真相）。

---

## 2 通用鐵律

- **R1 標題**：`# M{n} — <名稱>`（全形破折號 `—`，兩邊各一空格）。`check_readme_spec.py` 用
  `^(O\d+|P\d+(/[\w-]+)?|M\d+)\s*[—-]\s*\S` 檢 README 標題，唔符 → FAIL。
- **R2 pid 大寫、資料夾細寫**：`M65` ↔ `m65_wfield_flavon_interface`；引用一律用 pid，唔用資料夾名。
- **R3 內部碼**：殘留項／子問題／判據碼一律「**兩個大寫字母＋數字**」（`AA1`、`KE3`、`TC2`）。
  禁單字母＋數字（`A1`＝同全域 pid 撞形）、禁點號式（`m14.1`＝同版本號撞形）。舊碼保留不改。
- **R4 版本隔離**：只引本版本；引 v10 要標 `(v10)`／`v10 O76`，唔准把 v10 數同 v11 數混算。
- **R5 文檔引用**：用檔名 `docs/05_xxx.md`；`scripts/NN` ↔ `docs/NN` 一對一（NN 對齊）。
- **R6 append-only**：舊節／舊行唔改唔刪；更正加新節（`## §十（續）R{n} — …（append-only）`、
  `## 更正（append-only）`）。撤回要寫「撤回」字樣＋新判詞，原文照留。
- **R7 `final_result.md` 只存當前結果態**：禁迭代史、舊值→新值對照、日期敘事、更正附註。
  （否證本身係結果要寫；「幾時發現錯」係歷史唔寫。）
- **R8 每個數字要有 producer**：`scripts/NN`（PASS 數）或 `data/*.json`／log 檔名。冇 producer 唔准落筆。
- **R9 狀態詞（README 狀態行／檔案表）只准六詞**：
  `全部閉合`／`部分閉合`／`開放`／`已註冊`／`撤回`／`已合併`。**README 狀態行禁 emoji**（checker 會 FAIL）。
  （`final_result.md` 嘅 `## 狀態: 🟢/🟡/⚪/🔴` 四態照舊可用。）
- **R10 日期**：`YYYY-MM-DD`；每輪開工先 `date`，唔順手把上一輪日期 +1。
- **R11 每個發現 → 獨立 `docs/NN`**；四件套唔係推導紀錄，細節住 docs。
- **R12 唔准寫未跑過嘅結果**；PASS 數一律由 audit 實跑得出，唔准手續。

---

## 3 各檔案骨架（最小必要，可加不可減）

### 3.1 `README.md`（建議 ≤60 行）

```
# M{n} — <名稱>

## 狀態: <部分閉合>（<YYYY-MM-DD>）

## 一句話
<1–3 行問題本體>

## 檔案
| 檔案 | 描述 | 狀態 |
|:--|:--|:--|
| `01_problem_record.md` | 推導時序索引（append-only） | <狀態> |
| `problem_start.md` | 開題卡（問題／邊界／入口） | <狀態> |
| `SESSION_START.md` | 起手式 | <狀態> |
| `final_result.md` | 判詞摘要 | <狀態> |

## 依賴
<v11：M…；v10：O…（只讀）>

## 註冊
pid `M{n}`｜state `<state>`｜verdict `<verdict>`｜<日期>
```

必要：`## 狀態`（無 emoji）＋ `## 檔案`（3 欄表）。README **唔係賬本**：唔放狀態史。

### 3.2 `01_problem_record.md`（append-only）

節序（v11 M61–M66 現行）：

```
§一 問題（一句）｜§二 缺口出處（原句級）｜§三 已知（★ 不可重做清單）
§四 問題 T1–Tn｜§五 判準 K｜§六 禁區 Z｜§七 交付格式｜§八 依賴（只讀）
§九 可即刻開跑之理由（成本初估）｜§十 輪次索引與判詞（append-only）
§十（續）R{n} — …（append-only）  ← 每輪加一節，舊節不動
```

### 3.3 `problem_start.md`（開題卡）

```
# M{n} — problem_start（開題卡）

## §1 問題 ＋ 邊界
## §2 入口（只讀）
## §3 交付狀態（快照 <YYYY-MM-DD>）
## §4 索引
```

### 3.4 `SESSION_START.md`

```
# M{n} SESSION_START — <名稱>

## 一、一句話
## 二、第一步（唔准跳）
## 三、硬界線
## 四、入站／出站
## 五、開工記錄（<YYYY-MM-DD>，append-only）
```

### 3.5 `final_result.md`

```
# M{n} — <名稱>

## 狀態: 🟢 已閉合 ｜ 🟡 部分閉合 ｜ ⚪ 未推導 ｜ 🔴 否證

## 結論（一句）
## 判詞表
## 關鍵公式
## 條件／邊界
## 殘留（本 M 未閉）
## 交付
```

---

## 4 機器塊 `<!-- registry -->`（可選）

`problem_register/register.py check` 只認此塊做 `state` 對帳（**`BLOCK-DRIFT`** 硬漂移的前提），
`register.py blocks` 查覆蓋率同欄位齊全。

- **建議放 `SESSION_START.md` 一個**（v11 M65／M66 做法）；`01_problem_record.md` 唔另放（一個檔一個真相）。
- 必填欄：`pid` `title` `state` `verdict` `flags` `owner` `created` `updated` `prereq` `source`。
- 寫咗就要同 `register.jsonl` 完全一致：`state`／`verdict` 一改（close／partial／reopen）**同輪**改 block，
  否則 `BLOCK-DRIFT`。
- 唔寫唔算錯（`NO-BLOCK` 係資訊級）。

---

## 5 五件套一致性（收尾必核）

1. 五檔嘅狀態、判詞、PASS 數、日期**互相一致**（以 audit 實跑輸出為唯一真值）。
2. `docs/` NN 連續、`scripts/` ↔ `docs/` 雙向覆蓋零孤兒。
3. `README` 狀態詞 ∈ 六詞；標題 `# M{n} —`。
4. `final_result.md` 冇歷史敘事（`grep -nE '舊值|更正|原先|後來'` 應 0）。
5. `register.py check | grep -c '<pid>'` = 0；`register.py status --pid M{n}` 之 state 與五檔一致。

---

## 6 驗證命令

```bash
# README 規範（系列 README：標題、## 狀態、## 檔案、無 emoji）
/usr/bin/python3 ~/.hermes/skills/idcm/idcm-readme-standards/scripts/check_readme_spec.py \
    ~/Projects/IDCM-Original/IDCM-v11.0--Reality-Architecture --all-series

# register 對帳（BLOCK-DRIFT / NO-BLOCK）
/usr/bin/python3 ~/Projects/IDCM-Original/problem_register/register.py check
/usr/bin/python3 ~/Projects/IDCM-Original/problem_register/register.py blocks
```

---

## 7 重寫既有主題流程（唔准跳）

1. `date` 取今日；備份五檔（`cp -p *.md ../backups/…` 或 repo `_backup/`）。
2. 讀原文 → 抽出「當前態」事實（狀態、判詞、PASS 數、日期）→ 逐項對 register。
3. 按本規格重排；**舊節原文照搬**（唔改內容），只補缺節。
4. 跑 §6 驗證到 0 違規；`register.py check` 對本 pid 0 命中。
5. commit 只含本目錄（+ 需要時共用 README 一行）。
