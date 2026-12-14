# O163 — DM 真身 (DM Identity: Observational Constraints First)

> **狀態**: 🟡 階段性 closeout · 2026-09-10
> **水位**: 39 scripts / 39 docs · audit **162 PASS / 0 FAIL / 1 WARN**
> **核心**: `Ω = (3 : 16 : 41)/60`，DM = 幾何破缺 32/120，19:41 能量對應（41 邊 EXACT）

---

## 快速導航

| 想知 | 睇 |
|:--|:--|
| 結論摘要 | `final_result.md` |
| 完整推導時序 | `01_problem_record.md`（#1–#47） |
| 階段性收尾 | `01_problem_record.md` §九 |
| 開放問題 | §開放問題（下） |
| 審計報告 | `docs/37_audit_v3.md` |
| 逐項推導 | `docs/01`–`docs/39` |

---

## 結論

```
Ω_b    = (B−1)/60   = 3/60   = 5%      🟡 (1.42%, 能量機制屬 O201)
Ω_DM   = B²/60      = 16/60  = 26.7%   🟢 (32/120 幾何精確)
Ω_Λ    = (N_d−B+1)/60 = 41/60 = 68.3%  🟢 (⟨W⟩²/T⁰₀, 0.2%)
```

### 五個核心身份

| 數 | 身份 | 來源 |
|:--|:--|:--|
| **3** | rank(P_κ) = ⌈2 ln B⌉ | κ = 1/16 閘門 |
| **16** | γ_max² = B² = κ⁻¹ | K_chain Nyquist |
| **16/60** | 32 阻挫邊 / 120 總邊 | A₅ Rhombicosidodecahedron |
| **41** | N_d − B + 1 | 真空扇區 |
| **60** | 41Σγ/⟨W⟩² = Σγ×μ²/N_gen | Λ 錨定 ≡ 閘極比 |

---

## 開放問題（3 項）

| # | 問題 | 歸屬 | 狀態 |
|:-:|:--|:--|:--|
| **A1** | ✅ **消解**（兩池差 δ/38 = 0.0291%） | **O201** | ✅ 遺留 R1 |
| **A1′** | 60 ≈ 3e³ 數值驗證 | O215 | 🟡 等 CMB-S4 |
| **B** | Ω_b 1.42% 精度收窄 | O215 | 🟡 等精度 |

---

## 判死（13 項，禁重推）

質量制 / G5 θ / 13:2 / Gemini 7 項 / A1a / A1b / A1c / **A1d η_B** / 夸克數 / e⁻³ / 9 矩陣 / **Gemini 2-adic** / **42×0.1189%**

---

## 目錄結構

```
01_problem_record.md   主記錄（時序 #1–#47 + §九 收尾）
final_result.md        最終結果
README.md              本檔
SESSION_START.md       Session 狀態
docs/01–39             39 份推導文檔
scripts/01–39          39 支腳本（21/33/37 = 審計器）
data/
  ├─ 00_observational_constraints.md   C1–C10 觀測約束
  ├─ 01_planck_budget.json             Planck 預算
  ├─ planck_tt/te/ee.txt               Planck 譜
  ├─ 22_* / 33_* / 37_*                audit logs + cache
```

---

## 審計

```bash
/usr/bin/python3 scripts/37_audit_verify_v3.py
```

| 層 | 數 | 內容 |
|:--|:--|:--|
| L1 | 36 | determinism（scripts 01–39，排除 21/33/37） |
| L2 | 32 | 常數獨立重算（零 import scripts） |
| L3 | 35 | doc-claim 對賬（docs 01–39） |
| A1–A11 | 59 | 跨檔一致 / 傳播 / 時序 / append-only / NaN / 撤回 / 新 docs / 42 事後凑 / Gemini / O201 缺口 / O201 核實 |

**1 WARN**: `scripts/01` Model C `chi2=nan`（CAMB 純重子唔收斂，已知；以 `scripts/02` 為準）

---

## 相關 O 系列

| O | 關係 |
|:--|:--|
| O201 | A1 缺口歸屬（信息=能量 / equipartition） |
| O215 | 精度分級 / 60≈3e³ |
| P1 | BBN（已 handoff：60 升級 + A1d 澄清） |
| P11 | A₅ 阻挫 = Ω_DM |
| O72 | K_tree 角色澄清 |
| O120 | 3 模式 ≠ 3 世代 |
| O168 | η_B 結構沙漠 |
| O86 | T⁰₀ 量綱 |
| O243 | w=−1 vs DESI |
| O214 | Ω_i(ℓ) |