# O13 — 問題起始狀態 (problem_start)

**狀態**: 🟢 已閉合（本檔為問題入口；活文檔時序索引見 `01_problem_record.md`）

**PID**: v10.0/O13 ｜ **建立**: 2026-08-20 ｜ **最後同步**: 2026-12-26

---

## 一、問題陳述（原始）

BBN 閉合: n/p = γ₇/γ₂₀ ≈ 1/7 (0.17% ✅) → Y_p = 0.2496 (1.77% ✅)。
**點解係 γ₇/γ₂₀ 而唔係其他模式比？**

### 起始時嘅已知事實

| 量 | 值 | 來源 |
|:---|:---|:-----|
| n/p | 0.14262 = γ₇/γ₂₀ | 觀測 0.142857 (1/7), 0.17% ✅ |
| Y_p | 0.2496 | 觀測 0.2453 ± 0.0034, 1.77% ✅ |
| γ₇ | 4sin²(7π/88) = 0.244642 | K_Chain, DM 模式 (m₇ = 13.8 MeV) |
| γ₂₀ | 4sin²(20π/88) = 1.715370 | K_Chain, 重子模式 |
| 7 + 20 | 27 = 3³ = N_gen³ | 結構 |
| 20 − 7 | 13 = F₇ | 結構 |

**起始缺口**: γ₇/γ₂₀ 比值缺機制；(a) W-field 投影機制 (b) DM 模式選擇 (c) ³He/D 預測。

---

## 二、閉合結果（對照起始缺口）

```
u → n=20 (B×F₅), d → n=7 (L₄ = φ⁴+φ⁻⁴)
n(udd) = γ₇²×γ₂₀ ;  p(uud) = γ₂₀²×γ₇  ⟹ n/p = γ₇/γ₂₀ = 0.142618 (0.17%)
7 = L₄ = N_gen + B = 3+4 ; 7+20 = 27 = 3³ = N_gen³ (isospin 雙重態)
³He/D = φ⁻² = 0.381966（結構預言）；D/H 指數 = −φ
```

| 量 | 值 | 判定 |
|:---|:---|:-----|
| 子問題 1: W-field 投影 | n/p = (γ₇²γ₂₀)/(γ₂₀²γ₇) = γ₇/γ₂₀ | 🟢 閉合 |
| 子問題 2: DM 模式 | 7 = L₄ = φ⁴+φ⁻⁴，第一個非 SM Lucas 模式 | 🟢 閉合 |
| 子問題 3: ³He/D 預測 | ³He/D = φ⁻²（結構預言） | 🟢 閉合 |
| ³He/H（2026-12-26 上游更新） | φ⁻²×D/H = 9.384×10⁻⁶，Cooke 2022 上限 1σ 內（0.84σ） | 🟡 一致（非百分比閉合） |
| D/H（2026-12-26） | 2.456846×10⁻⁵（η_B = 6.2116238×10⁻¹⁰） | 🟡 η_B 傳播（−2.78%） |
| n/p, Y_p | 0.142618 / 0.2496 | 🟢 不受 η_B 影響 |

**上游**: main_problems/p1_bbn（`06_complete_record.md` 更正註 R2 2026-10-09 ·
`11_o163_handoff_absorption.md` §4.2 2026-11-04）· K_Chain 譜 γ_n = 4sin²(πn/88)
**下游**: O33（投影機制）· O12（³He/H 分辨）· O15（⁷Li 管道；舊 D/H 值 → register handoff）

---

## 三、驗證與文檔（最新 2026-12-26）

- 驗證：`scripts/01_verify_structural_derivation.py` **14/14** · `02_complete_verification.py` **20/20**
  · `03_downstream_recompute.py` **13/13**（2026-12-26 上游 D/H 更正傳播）
  · `05_doc_numeric_crosscheck.py` **30/30**（文檔數值對賬 L3）
  · `04_audit_verify.py` **54/54**（audit：清冊＋重現＋獨立重算＋四件套一致性）
- 審計：`AUDIT_VERIFY_20261226.md`
- 結果全文：`final_result.md` · `02_structural_derivation.md` · `03_complete_closure.md`
  （含 §上游更正傳播 append-only 塊）
- 記錄：`01_problem_record.md`（時序索引 T0–T9）· `SESSION_START.md`（含 §狀態快照補正）
- register：incoming 1（O12 handoff 2026-12-26，已回執）· 待承接 **0**
- 四件套：`problem_start.md`（本檔）· `01_problem_record.md` · `SESSION_START.md` · `README.md` · `final_result.md`
