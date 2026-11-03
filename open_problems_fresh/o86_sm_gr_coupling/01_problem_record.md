# O86 — SM × IDCM × GR 耦合 Lagrangian

> **創建日期**: 2026-08-25
> **狀態**: 🟡 **部分閉合 (partial, 2026-10-08 同步 README/register)**
> **來源**: O72 Q10 移交
> **前置**: O80 (W-field Lagrangian) 🟢, O76 (z 紅移) 🟢

## 問題

冇耦合 Lagrangian。建立 metric coupling, spacetime 身份。z 紅移 (O76) 係前置。

優先度: ★★★
> **完整記錄**: `docs/01_problem_record.md`（推導時序索引 §七/§十三–§十六）；本 stub 還原自 git HEAD（2026-08-25 註冊時點），狀態行於 2026-10-08 同步。

---

## ⚠️ P6 handoff 影響傳播（2026-10-24，append-only 附註）

P6 收到兩條 handoff 並完成全量重算（P6 `docs/13_handoff_impact_recalc.md` + `scripts/10`）：
① O257 → M_comp「0.051% 閉合」降級為**量級 ±3%**（1/76 修正後驗 ⟹ 主項 1/γ₆ 只係量級；M_cal 係 PDG 反推 ⟹ 三重 fit 循環）
② M4 → **A 譜身份 negative**（13104 組合 0 命中，密度 5.21% ⟹ A 嘅譜表達未閉合，歸 M4）

**傳播規則**：A ∝ M_comp ⟹ 絕對質量 ±3%；Δm² ∝ A² ⟹ ±6%；比值（A cancel）不受影響。

- **本 O m₃ = A·γ₆² = 0.0536815 eV 值不變**（H1 接受維持），但精度降為 **±3%**（±0.0016 eV）——M_comp 量級不確定傳播。
- **A 譜身份 = 🔴 open**（M4 R4 negative：13104 組合 0 命中、密度 5.21%）；A 唔再由 M_comp 0.051% 閉合支撐。
- 若本 O 引用 A 作精確標度，須改標量級（P6 docs/13 §2-3）。
