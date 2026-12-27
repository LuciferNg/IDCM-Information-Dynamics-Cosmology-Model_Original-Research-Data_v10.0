# O17 Session Start — SN Ia 第 2 Rung + Maser 第 3 Rung

> 本檔為 routing 入口：本記錄是什麼／先讀邊 3 份／當前狀態與禁區。
> 活文檔時序索引見 `01_problem_record.md`；結論摘要見 `final_result.md`。

## 記錄定位

- **pid**: v10.0/O17｜**目錄**: `open_problems_fresh/o17_snia_phillips/`
- **問題**: 距離階梯第 2 Rung（SN Ia `M_B` 零點、Phillips 關係）＋ 第 3 Rung（Maser 幾何偏移）
- **上游**: O73（`ω_ring=72.59`, `λ_sync=πR_world/44`）→ O16（Cepheid PL，第 1 Rung）→ **O17**
- **相關**: O186（TRGB/Miras 校準家族；原 O17 duplicate，2026-10-04 搬移）｜P8（H₀ 張力帳本，接收 O186 MCP 更新）

## 先讀（3 份）

1. `01_problem_record.md` — 問題、核心發現、推導時序索引、文檔↔腳本↔判詞索引
2. `03_o16_handoff_adjudication.md` — Maser 錨點上游更正裁定（PV-corrected，2026-12-25）
3. `final_result.md` — 結論摘要（≤25 行）

## 當前狀態（2026-12-26）

**狀態：🟡 部分閉合**（register `state=partial`, `verdict=partial`）

| 項 | 判詞 | 證據 |
|:--|:--|:--|
| 第 2 Rung: `M_B` | 🟢 閉合 0.10% | `scripts/01_verify.py` 6/6；`M_B=−19.2724` vs `−19.253±0.027` |
| 第 3 Rung: Maser 經驗錨 | 🔴 撤回（raw 73.9 未 PV 修正）| `scripts/03_maser_anchor_audit.py` 7/7；PV-corrected 中位 70.8 |
| 第 3 Rung: 代數身份 | 🟡 保留（純代數，無經驗依據）| `34 = F₉ = N_d−10` |
| 三大校準（TRGB/Miras/SH0ES）| 🟢 不受影響 | `scripts/02_maser_closure.py` 5/5 |
| Phillips（α/β）| 🔴 α 排除 65.5σ、β 張力 3.87σ（原式失效）| `01_derivation.md` §11 |
| 幾何 72.59 vs PV-corrected | 🟡 max\|z\|=1.11σ 相容，未正面確認 | `03_o16_handoff_adjudication.md` |

- **四件套**: `problem_start.md`／`SESSION_START.md`（本檔）／`README.md`／`final_result.md`；另 `01_problem_record.md` 為 append-only 時序索引。
- **register**: `state=partial`, `verdict=partial`（2026-12-25 `progress`）。

## Handoff 處理記錄（register ＋ 幽靈）

| 日期 | 來源 | 類型 | 處置 |
|:--|:--|:--|:--|
| 2026-12-06 | O16 | `handed_off`（Maser H₀ 錨點 PV 更正）| ✅ 2026-12-25 裁定＋回執＋`progress partial`；詳見 `03_o16_handoff_adjudication.md`。|
| 2026-12-26 | O16 | `handed_off`（回執確認）| ✅ O16 獨立重算 4/4 全對（不取我方數字；符號約定差異註明）；明言「無需你再行動」→ 不回覆（避免迴圈）；詳見 `03_o16_handoff_adjudication.md` 附錄。|
| 2026-12-26 | — | 幽靈 handoff 掃描 | ✅ 本目錄 md 無外來 append 之未處理 handoff；register 待承接 0。|

## 禁區

- 舊「Maser `73.9095` vs raw `73.9` = `0.01%` 命中」只對**未 PV 修正**值成立，**不得再作經驗證據**（見 `02_maser_closure.md` 附註）。
- 版本隔離：v10.0 O17 不引用 v11.0 內容。
- 本輪用戶禁 git；統一由用戶 commit。

## 下一步（殘留）

1. 🔴 Phillips `α/β` 無結構公式（原式 `φ⁻²/4`／`2φ` 已排除／張力；DES-SN5YR 2024）。
2. 🟡 幾何 `72.59` 對 4 個 PV-corrected 值相容但未獲正面確認（等 erratum 最終距離／更大樣本）。
3. 🔴 Maser 候選 `φ⁻¹/34` 無經驗支持；代數身份保留。

## 檔案索引

```
01_problem_record.md                     # 問題記錄 + 推導時序 + 文檔索引
01_derivation.md                         # 第 2 Rung 推導（M_B / Phillips）
02_maser_closure.md                      # 第 3 Rung 推導（Maser / 四大校準）
03_o16_handoff_adjudication.md           # O16 入向 handoff 裁定
04_audit_verify.md                       # 全鏈審計記錄（2026-12-26）
final_result.md                          # 結論摘要
README.md                                # 一頁式索引
problem_start.md                         # 問題入口（原始陳述 → 閉合對照）
scripts/01_verify.py                     # 第 2 Rung 驗證
scripts/02_maser_closure.py              # 第 3 Rung + 四大校準驗證
scripts/03_maser_anchor_audit.py         # Maser 錨點獨立重算
scripts/04_audit_verify.py               # 全鏈 audit-verify
data/04_audit_verify.json                # 審計產物
logs/01_verify.txt                       # canonical logs
logs/02_maser_closure.txt
logs/03_maser_anchor_audit.txt
logs/04_audit_verify.txt
```