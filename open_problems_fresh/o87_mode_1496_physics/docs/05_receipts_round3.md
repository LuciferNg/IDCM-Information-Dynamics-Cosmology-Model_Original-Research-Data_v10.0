# O87 — docs/05: 入站 handoff 承接 + 上游強化（第 3 輪）

> **日期**: 2026-12-17
> **觸發**: `register.py status --pid O87` 於第 2 輪後回報 **incoming 2（待承接 2）**
> ——本 session 開始時為 0，期間由並行 agent 推送
> **腳本**: `scripts/08_receipt_verify.py`（**23/23**）
> **判**: ✅ 兩條回執**均無新要求**（零動作）；且其中一條帶來**predating 獨立旁證**與**上游新恆等式**，
> 使本 O 第 1 輪之 17 判決獲第三方支持、34 臂獲無索引推導鏈

---

## 一、入站事件（回讀 register，非轉述）

| # | ts | from → to | kind | ref |
|:-:|:--|:--|:--|:--|
| H1 | 2026-12-17T05:56:51 | **O77 → O87** | `handed_off` | `o77_occam_deep/docs/03_h1h5_integration.md` |
| H2 | 2026-12-17T13:10:36 | **O62 → O87** | `handed_off` | `o62_lambda_first_principles/docs/03_target2_glsm_729.md` |

**新要求判定**（`scripts/08` H0d）：以 `請／需／要求` 掃描回執正文，並排除前文否定詞（無／不／唔）
⟹ **零新要求**。兩條皆係「已完成回執」。

---

## 二、H1｜O77 回執：承接完成，零動作

O77 自報要點：

| 項 | 內容 |
|:--|:--|
| 三處狀態引用 | 已更新為 🟢 已閉合（`docs/03` §H5 附註、`docs/04` §6 行動建議第 2 項、`docs/05` §誠實標記表） |
| 另 | `01_problem_record` WQ6 標 🟢 已解 |
| 判詞對齊 | O77 H5「1496 冇粒子譜」與 O87「粒子譜 🔴 否證」一致 |
| 數值 | **零改動**（O87 未提供 1496 相關數值輸入，O77 headline 數值不依賴 1496） |
| 要求 | **無需 O87 進一步動作** |

⟹ **承接完成**。與本 O 第 1 輪 `docs/03` §四分診判「🟡 狀態引用、零數值影響」完全一致 ⟹ 分診正確。

---

## 三、H2｜O62 回執：★ 兩項實質增益

### 3.1 自報要點（**已逐條回讀 producer 核實**）

| 自報 | 核實方法 | 結果 |
|:--|:--|:--:|
| HF1 star 列表已更正：point **32 → 30**，`18` 屬 point **33** | 回讀 producer `data/34_structure.json` | ✅ `star[32] = 30`、`star[33] = 18` |
| `docs/03` 已加 append-only ⚠️ 更正塊 | 讀 `docs/03` 原文 | ✅ 含「⚠️ 更正 (2026-12-17, append-only, 依 O87 audit N1…)」 |
| 接受 O87 判詞：CY₃ 點索引屬 triangulation-dependent artifact | 讀 `docs/03` 原文 | ✅ 已引「O87 判詞」與「artifact」 |
| 原 O87 引值 `star[17] = 30` 仍正確 | 回讀 producer | ✅ `star[17] = 30` |

⟹ N1（star 列表文字與 producer 不符）**已閉環**。

### 3.2 ★★ 增益一：predating 獨立旁證（O58）

O62 指出其 O58 記錄早已載明 star size 不普遍。**本 O 自行回讀** `o58_cy3_toric_palp/data/star_k_relation.json`（早於本輪，非任何人今日所寫）：

```json
"note": "CORRECTED 0-based. star size is triangulation-dependent (NOT universal).
         The universal closure is lattice point (1,1,0,0) ↔ K=-232=-8×L₇."
"withdrawn": [
  "star=8 ↔ negative K (canonical coincidence only)",
  "(-1,-1,0,0) ↔ -360 (actual +8)",
  "Z₂ mirror pair 29/45 (index artifact)"          ← ★ 早已有 index artifact 先例
]
```

**意義**：

1. 「`triangulation-dependent (NOT universal)`」**逐字命中** ⟹ 本 O 第 1 輪「17 = 索引 artifact」判決
   獲 **predating 第三方記錄獨立支持**，非本 O 單方結論。
2. O58 之 `withdrawn` 列**已有一條 index artifact 先例**（Z₂ mirror pair 29/45）
   ⟹ 同型假發現在此 repo **有前科**，本 O 第 1 輪之三閘方法論（不變量／置換 null／組合密度）
   正好補上當時缺失的偵測手段。
3. O58 指出**真正普遍**的結構閉包係「格點 (1,1,0,0) ↔ K = −232 = −8×L₇」——**基於座標而非索引**
   ⟹ 與本 O「須用不變量、不可用編號」結論同向。

### 3.3 ★★ 增益二：上游新恆等式（索引無關）

O62 十一期另立：

```
h11 = B · N_gen² = 4 × 3² = 36
    = 2B² + B    = 2×4² + 4 = 36
```

**本 O 自行驗算並串接**（`scripts/08` E5–E7）：

| 步 | 式 | 值 |
|:--|:--|:--:|
| 1 | h11 = B·N_gen² = 2B² + B | **36** |
| 2 | K_TREE = h11 − N_gen | **33** |
| 3 | L₅ = B·N_gen − 1（亦 = Lucas L₅） | **11** |
| 4 | K_TREE = N_gen·L₅ = 3×11 | **33** ✅ 與步 2 一致 |
| 5 | 34 = K_TREE + 1 = N_gen·L₅ + 1 | **34** |
| 6 | dim = N_d × 34 | **1496** |

**意義（對 O87 主體）**：1496 = N_d × 34 之 **34 臂**原本最弱環節係
「34 = h11 − N_gen + 1，而 h11 = 36 從何而來？」（本 O 一律當上游輸入）。
現 h11 有 `B·N_gen²` 與 `2B²+B` 兩條**不涉任何點索引**之表達，
而 L₅ = B·N_gen − 1 = 11 亦係索引無關 ⟹ **34 臂全程有結構推導鏈**，
與本 O 第 1 輪「34 = F₉ = 33+1 = N_gen·L₅+1 三路同值」之上游閉合對接。

> ⚠️ 邊界：`B = 4`、`N_gen = 3` 仍屬上游輸入，本 O 未推導其來源；新增者僅為 h11 之
> **索引無關表達**，不宣稱 h11 已完全閉合。

---

## 四、對本 O 之影響

| 項 | 影響 |
|:--|:--|
| 主判詞（1496 = 張量積維度） | 🟢 不變，且 34 臂獲無索引推導鏈 ⟹ **強化** |
| 17 = 索引 artifact（第 1 輪） | 🟢 不變，且獲 O58 predating 獨立旁證 ⟹ **強化** |
| N1（O62 star 列表） | ✅ **已閉環**（O62 已更正，本 O 回讀核實） |
| R2（張量積空轉） | ✅ 已刻畫（第 2 輪，`docs/04`），不受影響 |
| 新殘留 | 無。`B`、`N_gen` 之來源仍屬上游，維持原樣不升格 |

---

## 五、殘留更新

| 碼 | 內容 | 新狀態 |
|:--|:--|:--|
| **N1** | O62 star 列表文字與 producer 不符 | ✅ **已閉環**（O62 更正 + 本 O 回讀核實） |
| **N5**（新） | h11 = B·N_gen² = 2B²+B 之**來源**（B、N_gen 從何而來） | 🟡 屬上游（O57/O61/O85 域），本 O 只引用不推導；已於 register 回執中註明 |

---

## 六、檔案

| 檔 | 檢核 | 內容 |
|:--|:--:|:--|
| `scripts/08_receipt_verify.py` | **23/23** | 入站事件回讀（不信轉述）、新要求判定、O62 更正核實、O58 旁證核實、h11 恆等式串接 |
| `data/08_receipt_verify.json` | — | 入站清單、producer 值、O58 逐字命中、h11 六步鏈 |
