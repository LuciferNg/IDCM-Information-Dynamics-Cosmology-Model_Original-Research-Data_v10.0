# O20 — Register 入站（發還／回執）裁定（2026-12-26）

> 建立 2026-12-26（`date` 核：2026-12-26 16:18 HKT）· 新 dated 檔；**舊文檔原文零改動**（append-only）
> 掃描基準：`problem_register/register.jsonl`（7911 條事件，按 `pid`／`target_pid`／`owner` 結構欄精確 match，非 substring）
> 本檔性質：register 入站裁定（導航＋判詞），**非新推導**；零數值改動

---

## 一、入站清單

### 1.1 致 `O20`（本輪處理對象）

| # | ts | 來源 | kind | 主旨 |
|:-:|:--|:--|:--|:--|
| — | — | — | — | **無** |

**入站 = 0 條。** O20 全部事件只有 2 條，均為自己：

| # | ts | pid | kind | 內容 |
|:-:|:--|:--|:--|:--|
| 1 | 2026-09-11T14:06:11 | O20 | `registered` | 登記（state=open, num=20）|
| 2 | 2026-10-24T02:32:24 | O20 | `conclusion` | EE 極化峰結論（全文見 register）|

**出向（`pid == O20 & kind == handed_off`）= 0 條** ⟹ O20 從來未發過 handoff 給任何主題。
**待承接（`status --pid O20`）= 0**。

### 1.2 幽靈 Handoff（文檔式 append 交接）掃描

判據三件並報（缺一即「未證」）：

| # | 證據 | 實測 |
|:-:|:--|:--|
| 1 | 檔 mtime ≤ 本輪最後寫入 | `SESSION_START.md` = **2026-10-15 23:34:44**；`01_problem_record.md` = **2026-10-15 23:34:44** ⟹ 兩者皆早於本輪（2026-12-26），**無他人近日 append** |
| 2 | 全文塊標題逐個對得上自己輪次 | `SESSION_START.md` 只有 5 塊：`所需 Skills` / `前置資料` / `啟動 Prompt` / `常見坑`（＋首行標題）—— **無任何審計節／移交節** |
| 3 | register 無 `target_pid == O20` 且未回應事件 | ✅（§1.1 入站 0）|
| 4 | 關鍵詞掃描 `移交|handoff|HANDOFF|處置|待處理|待辦|TODO` | `SESSION_START.md` **0 命中**；`01_problem_record.md` **0 命中** |

**判定：幽靈 handoff = 0 條**（四件證據齊，屬正向證據而非單純「掃唔到」）。

---

## 二、上游／下游文檔指向（非 register 管道）

依 skill 常駐三則（「上游更新唔止經 register 入站」），掃全 `open_problems_fresh/` 找提及 `O20` 之文檔：

| # | 文檔 | 行 | 原文 | 判讀 |
|:-:|:--|:-:|:--|:--|
| 1 | `o83_correlator_cmb/docs/02_derivation_record.md` | 234 | `| 2 | Polarization (E/B 模式) | 🔴 → O20 | 獨立問題 |` | **指派型指向**：O83 明寫 E/B 屬 O20 獨立問題、自己唔做 ⟹ 本 O 承接正確；現況 EE 🟢 閉合、B 🔴 未閉合 ⟹ O83 該行可細分（E 已閉 / B 未閉）|
| 2 | `o246_tan_sin_cos_tan_n_88/docs/03_open_scan_table.md` | 105 | `| C | O20 | open | O20: E/B 極化峰位置預測 |` | **狀態快照 stale**：C 類掃描表把 O20 記為 `open`；本輪 register verdict 將同步為 `partial`（EE 閉合）⟹ 該快照需刷新 |
| 3 | `o110_system_integration/docs/03_framework_gap_analysis.md` | 76 | `| B4 | 宇宙微波背景偏振 | O20 | 🟡 部分 | E/B 模式分解, r 張量標量比 |` | **一致**：與本 O 現判 🟡 相符；其「欠缺」欄提到 r（張量標量比）——**本 O 未處理 r**，屬另一問題（見 §五 XX2）|

三處皆非 register 事件 ⟹ 以 §四 處置（handoff），**不改對方任何檔**（跨記錄硬規則）。

---

## 三、裁定

### 3.1 入站裁定

**無入站 ⟹ 無發還／回執需要裁**。O20 之 `conclusion`（2026-10-24）為自己發出，非入站。

### 3.2 狀態同步裁定（本輪）

- 現況：register `state = open`、`verdict = null`、`state_source = **inferred**`（backfill 由「有冇 problem_record」猜出，不會自動跟文檔）。
- 文檔現判：`problem_start.md` / `final_result.md` / `README.md` 皆寫 🟡 **部分閉合**（EE 🟢 7/7 零殘差；TE 🟡；B lensing 🔴）。
- 判定：**state 與記錄矛盾** ⟹ 依 skill 四件套新制同步 `progress --verdict partial`（`partial` ⟹ state=partial）。**唔用 `close`**：本 O 仍有 🔴／🟡 殘留（RE1–RE7），close 會誤示完成。
- 同步後須 `register.py check | grep -n 'O20'` 零命中（零 STATUS-DRIFT）。

### 3.3 上游 stale 之裁定

| 項 | 裁定 | 動作 |
|:--|:--|:--|
| o246 掃描表記 `open` | 該表為**日期化快照**，非判詞 ⟹ 屬對方刷新責任 | handoff（要求刷新）|
| o83 §7 row 2 記 `🔴 → O20` | 屬**指派記錄**；本 O 已完成 E 半、B 半仍 🔴 ⟹ 回報細分 | handoff（回報 + 建議細分）|
| o110 B4 記 `🟡 部分` | 一致，無需動作；其 r（張量標量比）**非本 O 範圍** | 不發；列入 §五 XX2 |

---

## 四、處置（register）

| # | 方向 | 動作 | 理由 |
|:-:|:--|:--|:--|
| 1 | `O20` → `O83` | `handoff --target-pid O83 --request` | 回報 E 半閉合（`ℓ_E(k)` 7/7 零殘差）、B 半仍 🔴（BB 887/1145 未結構化）⟹ 其 §7 row 2 可細分；`ref` = 本檔 |
| 2 | `O20` → `O246` | `handoff --target-pid O246 --request` | 其 C 類掃描表 line 105 記 O20 `open`；本輪 register 同步 `partial` ⟹ 請下輪掃描刷新 |
| 3 | `O20` → 自己 | `progress --verdict partial` ＋ `note` | 狀態同步（§3.2）＋ 本輪審計輪記錄（含兩處偵測器缺陷修正、canon 檔建立）|

- `ref` 一律 = `open_problems_fresh/o20_eb_polarization/REGISTER_INBOUND_20261226.md`（repo-relative，先落碟後發）
- ⚠ 邊界：本 O **不改** `o83_correlator_cmb/`、`o246_tan_sin_cos_tan_n_88/`、`o110_system_integration/` 任何檔（跨記錄硬規則）；其判詞狀態照舊。
- ⚠ 未發 O110：其行文一致，且 r（張量標量比）不屬本 O 域；如日後要處理 r，須另開 O 或 handoff。

---

## 五、新增開放項（源自本輪入站掃描）

| # | 項 | 類 | 歸屬 |
|:-:|:--|:--|:--|
| XX1 | `o246` C 類掃描表之 O20 行需刷新（register 已 `partial`）| 行政 | O246（已 handoff）|
| XX2 | **r（張量標量比）** — `o110 B4` 明列為偏振欠缺項；本 O 全程未處理（EE/TE/B-lensing 皆標量-張量無關）| 🔴 未開始 | **本 O 範圍外**；候選：新開 O 或 handoff |
| XX3 | `o83` §7 row 2 需細分 E／B 兩狀態 | 行政 | O83（已 handoff）|

---

## 六、自查（延誤）

| 項 | 延誤 | 根因 |
|:--|:--|:--|
| 無入站（0 條）| — | 本 O 從未發過 handoff（出向 0），對方亦未發 ⟹ 無帳面延誤 |
| register `state=open` 與文檔 🟡 不符 | 自 2026-10-24 conclusion 起 **63 日** | `state_source=inferred` 只認「有冇 problem_record」，唔會跟文檔判詞 ⟹ 本方程序缺陷（本輪修）|

- 判詞狀態：EE 🟢 不變、TE 🟡 不變、B 🔴 不變；**零數值改動**
- 文件層改動：新增本檔 ＋ 本輪新文檔（`problem_start.md`、`03`–`08`、`AUDIT_VERIFY_20261226.md`）＋ 四件套同步；`SESSION_START.md` 只 append 審計節（原文不改）