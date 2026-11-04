# O206 docs/48 — 未推完開放問題清單（2026-11-04）

> **性質**：清單（inventory），非新推導。
> **方法**：`01_problem_record.md` + `SESSION_START.md` + `final_result.md` 全量 🔴/🟡 掃描，
> 依 `idcm-audit-verify` §4.1 三級判準分類（已帶書面判定 / 對照表收口 / 未覆蓋）。
> **配套**：register handoff 對帳見 `01_problem_record.md` §15.2。

---

## 摘要

| 類別 | 條數 | 說明 |
|:--|:-:|:--|
| **A 原殘餘 4 條** | **0 未處理** | A1/A3 ✅ 本 O 閉合；A2/A4 ➡️ handoff O57/O239 |
| B 已移交他 O | 7 | 有 handoff／已標歸屬 |
| C 已判定負面（歷史） | 6 | 證偽／正交／No-Go，保留記錄 |
| D 歷史快照（非未閉合） | 12 | 第一輪原文，已被後續判決覆蓋 |

---

## A. 本 O 殘餘處置（2026-11-04 更新）

> 原 4 條：A1/A3 本 O 內處理完成；A2/A4 屬他 O，已 handoff。

### A1 ✅ 測量機制 O206 ↔ O212 — **診斷性閉合**（原「記錄矛盾」）

- 已推：`scripts/48_measurement_bridge.py`（**14/14 PASS**）→ `docs/49_measurement_bridge.md`
- 結果：讀數 = `S · u(n)`；費米扇區 S ↔ C_f **完全簡併**（設計矩陣 rank 1）；
  玻色 `m = S√γ`（C_b=1）無簡併 ⟹ 連續 dof = 0（離散投影）+ 1（標度）+ 0 = **1** ≡ O212
- 裁決：🟢 **診斷性閉合**（非新物理預言；剩「意識形式」屬本體論邊界）
- `docs/44 §5` 之「🟡 仍 open」已加附註改判；O212 dof=1 獲得**第二條獨立路徑**支撑

### A2 ➡️ Σm_ν 生死測試 — **已 handoff O57**（2026-11-04）

- 預言記錄保留：0.0973116 eV ±3%（帶 [0.09439, 0.10020]）
- 框架依賴：DESI DR2 ΛCDM < 0.0642（超 ~1.5×）／w₀wₐ < 0.163（存活）
- 正式生死判決需 IDCM 自身框架 ⟹ 屬 O57；handoff 已發

### A3 ✅ 玻色塔盲測 — **O207 已完成**（2026-10-24）

- O207 conclusion：五層分解（尺度/頻率譜/形狀/結構/場論）+ 盲測協定（m₇ 可判定）+ 塔觀察執行
- 塔觀察**零訊號未排除**（屬 O207 待決，非本 O）

### A4 ➡️ α = φ²（O239 R14）— **已 handoff O239**（2026-11-04）

- 本 O 側：docs/12 池子 null 判「α 數值身份不可辨識」（移除 Σγ=90 後 P = 0.5090，更強）
- 待 O239 交代：`γ = −19/4` 係獨立結構（stair 深度 19）抑或由 α 反解；
  若反解則 `α = γ/β = φ²` 屬恆等變形
- handoff 已發（要求 docs/17 預註冊／盲測證據）

## B. 已移交他 O（7 條，非本 O 殘餘）

| # | 項 | 歸屬 | 狀態 |
|:-:|:--|:--|:--|
| B1 | C_f label 機制 / 生成器 | O233 | closed（partial） |
| B2 | 簇 B/C 水平值（55/88、√8） | docs/26 判 A₅ 偽影；O247 Q1 | closed |
| B3 | docs/37 內部不一致 | O38 / O136 | 維持 🔴（他 O 記錄） |
| B4 | 宇宙預算（3/60, 16/60, 41/60） | O215 | 已移交；11-04 再 handoff O163 六條 |
| B5 | μ² 索引身份（0 vs 3） | O38（11-04 handoff） | 已交付 |
| B6 | Σm_ν 全譜裁決 | O57 / P6 / O66 | A2 所述 |
| B7 | CSSG-v2「好 78 倍」scheme 未審計 | CSSG-v2 專案 | 已記錄（docs/47）；專案已被 v3 取代 |

---

## C. 已判定負面（6 條，歷史保留）

| # | 項 | 判定 | 出處 |
|:-:|:--|:--|:--|
| C1 | f(n) 逐模式頻率假說 | 🔴 證偽（F1 = 約定，非結構強制） | docs/02 |
| C2 | \|Δm\|^α 作為零參數閉合 | 🔴 正交降級（P=0.127） | docs/24 |
| C3 | F2b 頻率自洽 Dyson | 🔴 唔收斂（+2 定理） | docs/04 |
| C4 | F2c 阻挫邊位移 | 🔴 RMS 0.4044 + null P=0.102 | docs/05 |
| C5 | F3 阻尼三路 | 🔴 全否定 | docs/06 |
| C6 | O204「費米 m = M₀γ_n」 | 🔴 唔成立（β = −2.40） | docs/14 |

---

## D. 歷史快照（12 條，非未閉合）

`SESSION_START.md` 6 條 OPEN（L59 f(n)／L141 閉合條件／L211 映射缺口／L259 2-參數／L544 變焦／L611 生成規則）
＋ `01_problem_record.md` 6 條 OPEN（L60 f(n)／L69 F1／L71 F2／L77 F7／L119 註冊狀態／L356 Σm_ν）
— 全部屬第一輪原文，已由 docs/02–07、docs/24、docs/26、§15 判決覆蓋；按快照原則**不改本體**。
（L356 Σm_ν 例外：內容仍 active → 已提升為 A2。）

---

## 掃描可重現

```bash
# 殘餘行掃描（§4.1 三級判準）
grep -nE "🔴|🟡" 01_problem_record.md SESSION_START.md final_result.md
# 數字／引用全量審計
/usr/bin/python3 scripts/l3b_full_doc_audit.py   # → data/l3b_full_doc_audit.json
# α 池子重算
/usr/bin/python3 scripts/47_alpha_pool_reaudit.py # → data/47_alpha_pool_reaudit.json
```