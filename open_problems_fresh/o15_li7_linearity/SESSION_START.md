# O15 新 Session 啟動文件 — ⁷Li 線性檢驗

> ⚠️ **本 O 現行狀態（2026-12-26, append-only 加註 — 原文見下）**：
> 上游 `p1_bbn` 更正註 (2026-10-09, O73 O5-1/O5-3) 已把 η_B 由 6.0622e-10 改為 **6.2116238e-10**；
> 本檔 §前置資料 之 1.584e-10 (0.25%) 為 **🔴 舊律值（已作廢）**。
> **現行值**：⁷Li/H = **1.6229e-10**（+2.72%, 0.14σ）｜ D/H = **2.4568e-5**（−2.78%）｜
> ³He/H = **9.3843e-6**（Cooke 2022 上限 1σ 內一致）｜ n/p = 0.14262、Y_p = 0.2496（不變）。
> 重算 `scripts/08_o5_3_upstream_recompute.py`；審計 `scripts/09_audit_verify.py`；
> 全文更正見 `01_problem_record.md` §六。

## 所需 Skills

1. `web-access-protocol` (核心, 文獻)
2. `theoretical-physics-validation` (輔助)

## 前置資料

```
⁷Li/H = 1.584e-10 (0.25% ✅) = η_B × 2ε(1−ε)
|IDCM: ⁷Li/H = η_B × 2ε(1−ε)  →  ∝ η_B (線性)
ΛCDM: ⁷Li/H 標準 BBN 核網絡計算 → 敏感度 α ≈ 2.1–2.4 (超線性, 唔係簡單 η_B²)
ε = φ⁻¹/4
```

⚠️ **重要釐清 (2026-08-20):** 「ΛCDM: η_B²」只係粗略近似。標準 BBN 嘅 ⁷Li 敏感度指數 α = d(log Y_Li)/d(log η_B) 隨 η_B 變化 (1.2→3.3→1.8)，唔係固定 2。IDCM 真正嘅強證據係 **絕對值閉合 (0.25%)**，唔係 η_B 幂律。直接 η_B 斜率檢驗不可行，因為 η_B 係全域常數。

## 啟動 Prompt

```
開 O15 ⁷Li 線性專案: /home/wsl/Projects/IDCM/IDCM-v10.0/open_problems_fresh/o15_li7_linearity/

任務: 檢驗 ⁷Li ∝ η_B 線性預測 (vs ΛCDM 超線性 η_B^α, α≈2.1-2.4)

背景: IDCM ⁷Li = η_B × 2ε(1−ε) 閉合 (0.25%)
關鍵分辨: 線性 vs 超線性依賴 — 但 η_B 係全域常數
真正強證據: 絕對值閉合 1.584e-10 (0.25%)

步驟:
1. 文獻: η_B 敏感度指數 α 嘅標準 BBN 值
2. 直接斜率檢驗可行性評估
3. 替代驗證路徑 (絕對值閉合, Spite plateau, 共享結構)
4. 2ε 兩步管道微觀機制推導

載入 skills: web-access-protocol, theoretical-physics-validation
誠實: 如果直接斜率檢驗不可行 → 列替代路徑
最後: 更新 01_problem_record + README
```

## 常見坑

1. ⁷Li 觀測好少 — 大部分係 Spite plateau 恆星
2. 高z DLA ⁷Li 幾乎冇 — 樣本極少
3. 線性 vs 二次: 需要 η_B 範圍夠闊先分辨到 — 但 η_B 係全域常數
4. 恆星耗盡效應可能污染 — 要小心
5. 「ΛCDM: η_B²」只係粗略近似 — 實際敏感度指數 α ≈ 2.1-2.4 並隨 η_B 變化

---

## ✅ 處理狀況（2026-12-26, append-only）

### 入站 handoff（register，唯一一條）
- **O13 → O15, 2026-12-26T03:41:23, kind=handed_off**（上游更正通知）：
  `p1_bbn` 更正註 R2 (2026-10-09) + `11_o163` §4.2 (2026-11-04) 已把 D/H 2.555e−5 → **2.456846e−5**
  （η_B = 6.2116238e−10）⟹ ³He/H = φ⁻²×D/H = 9.384e−6（舊 9.759e−6 作廢）；
  9.76e−6 係 IDCM 自預測（循環）非 Cooke 觀測；Cooke 2022 (³He/H)_p < (1.09±0.18)e−5 只係上限。
  O13 列出本 O 舊值位置：01_problem_record.md L54、scripts/99_final_audit.py L31/132/133/181、
  scripts/07_geometric_locking.py L82、scripts/06_geometric_locking.py L69/71、scripts/03_derive_2eps_mechanism.py L28/29。
- **處理（已做齊）**：
  1. 重算 `scripts/08_o5_3_upstream_recompute.py` — 三律對照，上游 4/4 自報值獨立復現（相對差 <1e-6），不變量 8/8。
  2. 審計 `scripts/09_audit_verify.py` — 全鏈（檔案覆蓋、現行值、舊值標記、不變量）。
  3. `01_problem_record.md`：頂部更正 banner ＋ 文末 §六（6.1–6.8）append-only 更正節（原文一字不動）。
  4. 舊支 docstring 加 2026-12-26 註（01–07 + 99_verify_all + 99_final_audit）。
  5. 四件套（本檔 / README.md / final_result.md / 01_problem_record.md）同步現行值。
  6. register：回執 O13（`--receipt`）、本 O close、跨 O 舊值引用（P10 / O77）發 handoff。
- **判詞**：不變 — ⁷Li 仍閉合（+2.72% = 0.14σ）；幾何鎖定定理 D/H DLA χ²/dof 0.170（10/10）。

### 幽靈 handoff 掃描（本檔 + 01_problem_record.md）
- 掃 `移交|handoff|待處理|TODO|已接納|已處理`：2026-12-26 前 **零**其他 session append 段落（`register` target_pid=O15 = 0 條，除上面 O13 一條）。
- 結論：無未處理幽靈 handoff；毋須寫「已接納」補丁。

### 檔案清單補完
- 原 §檔案清單 漏列 `scripts/99_final_audit.py`；2026-12-26 新增 `scripts/08_o5_3_upstream_recompute.py`、
  `scripts/09_audit_verify.py`。現行共 **11 支**（見 `01_problem_record.md` §6.6）。

### 推導文檔層補齊（2026-12-26, 用戶指出「O15 完全沒有推導過程的文檔」）
- 本 O 原屬 flat 舊式記錄：只有 `01_problem_record.md` 一段式摘要，**無逐步推導文檔**。
- 已補 **7 份推導文檔 ＋ 1 份審計文檔**（root 平排編號，同族 flat 慣例）：
  `02_derivation_eta_b_sensitivity.md`、`03_derivation_alternative_paths.md`、
  `04_derivation_2eps_channel.md`、`05_derivation_eps_first_principles.md`、
  `06_derivation_he3_independence.md`、`07_derivation_geometric_locking.md`、
  `08_derivation_upstream_o5_3_recompute.md`、`AUDIT_VERIFY_20261226.md`。
- 每份內含：問題 → 前設（來源）→ 推導步驟（逐式）→ 數值（現行 canon ＋ 舊值標 🔴）→ 驗證（腳本 / log / 獨立重算）→ 判詞與殘留 → 檔案索引（全路徑）。
- 索引：`01_problem_record.md` §七（含「文檔 ↔ 腳本 ↔ 判詞」對照表）；README §推導文檔。
- **舊文檔原文一字不改**；本輪只新增文檔，**未改任何推導或數值** ⟹ 判詞零變動、下游零重算。
- 審計側同步擴充（`scripts/09_audit_verify.py` F 段）：文檔集合齊、編號連續、文檔↔腳本**雙向**覆蓋、
  README／記錄索引齊。
