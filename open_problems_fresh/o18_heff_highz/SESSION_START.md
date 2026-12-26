# O18 新 Session 啟動文件 — H_eff(z) 高 z 極限

## 🟡 主判詞存活（新律重算）｜🔴 NL1 BAO 回歸｜🔴 NL2 0.12% 閉合失效

⚠ **本 O 原 5 診斷建基於已作廢伸長律 `E = 1+2φ⁻¹ℓ`** — 見本檔尾 §O169 修正點 與其下 §處理狀況。現行正典口徑見 `10_derivation_o169_law_recompute.md`。

本檔為入口；完整時序見 `01_problem_record.md`，殘留見 `problem_start.md` §四。

## 所需 Skills

1. `web-access-protocol` (核心, 數據下載)
2. `theoretical-physics-validation` (輔助)

## 前置資料

```
H_eff(0.03) = 73.13 ✅ (0.12%)
IDCM: ∝ (1+z)^1.0
ΛCDM: ∝ (1+z)^1.5
```

## 最終結果（新律口徑，2026-12-26）

| 診斷 | 舊律（作廢） | **新律（現行正典）** |
|:----|:-----------:|:------------------:|
| D_app(ℓ) 0-param χ²/dof | 0.651837 | **0.896377** 🟢 |
| — CC／BAO／LENS | 0.680／0.828／0.089 | **0.493／2.368／0.161** |
| H_eff(0) = c/R | 72.5900 | **72.5900** 🟢 EXACT |
| H_eff(0.03) | 73.1273 | **71.3036**（SH0ES −2.4%） |
| H_eff(0.1) | 74.8067 | **71.2637** |
| ΛCDM (1.5) 排除 | 13.50σ | **13.50σ** 🟢 |
| 幂律摘要張力 | +2.305σ | **−2.088σ** |

## 使用前言（給接手者）

- ⚠ **唯一正典證成句** = 零參數 D_app(ℓ) 直算 47 點 χ²/dof（新律 0.896377）。**唔係**「α=0.969 與 1.0 在 0.78σ 一致」——H_eff 非幂律（α_local 0.281→1.128 新律），且張力方向依律而變。
- ⚠ H_eff(0)=72.59 之「精確還原」屬恆等還原（R_H ≡ c/H₀），無獨立信息。
- ⚠ 原「SH0ES z=0.03 0.12% 閉合」係**舊律假象**，已撤回（NL2）。
- ⚠ `01_hz_compilation.py` 子集 print 將 log₁₀(1+z) 誤標為 `z=`（真 z 範圍 0.07–2.33 見 log L6）。

## 關鍵檔案

- `scripts/o18_full_closure.py` — 原 5 診斷（**舊律**，保留作歷史）
- `scripts/03_new_law_recompute.py` — **新律三律並列重算（現行正典，27/27）**
- `scripts/02_audit_verify.py` — A–F 審計
- `05_derivation_dapp_topology.md`（舊律正典，已標作廢）、`09_derivation_powerlaw_summary.md`、`10_derivation_o169_law_recompute.md`（**新正典**）
- `problem_start.md`、`final_result.md`、`02_closure_record.md`（＋§更正附註）

---

## ⚠️ O169 修正點 (2026-09-15) — 待本 O 重驗

**修正點** (上游 O169):

- 伸長定律 `E = 1 + 2φ⁻¹ℓ` **已證偽** (DESI DR2 D_M×6 排除 4.88σ) → `E(ℓ) = ℓ + 1.11911398` (= ⟨γ⟩_odd/2·ℓ + 1/⟨v_g⟩_{1..22}); `δ(ℓ) = −φ⁻³(ℓ−1/2)`, `C = 1−2φ⁻¹ = −(√5−2)`

**問題** (本 O 受影響點):

- `final_result.md:10`, `02_closure_record.md:18`
- `scripts/o18_full_closure.py:53,89-93,228,358-360,503` — ★ D_app + **H(z) 由 dD/dℓ → 高 ℓ 極限**
- ★★**重點**: line 358-360 用 `dD/dℓ → R_H·2φ⁻¹` 導出 `H(z) → H₀(1+z)ln4/(2φ⁻¹)` — 新 `dE/dℓ = 1` → **H(z) 公式全變** (→ `H₀(1+z)·ln4`); 需重推整個高 z H(z) 結論

**狀態**: [x] **已重驗（2026-12-26，見本節下方 §處理狀況）**

> 只加註, 未改本 O 結論檔 (01_problem_record.md / docs/ / final_result.md); 重驗後由本 O 自行寫入。

---

### §處理狀況（2026-12-26 append，本 O 專屬 session）

**① 接納與判別。** 本段屬**幽靈 handoff**：O169 直接 append 於本 O `SESSION_START.md` 尾部，`problem_register` **零事件**（本 O incoming = 0）。已按規矩：先核上游正典 → 本 O 重算 → 落記錄 → 補 register 登錄 ＋ 回執。

**② 上游裁決核實**（唯讀）：`o169.../docs/16_low_ell_elongation.md`（2026-09-23 第七輪）、O169 之 `22_low_ell_elongation.py`、`o170.../docs/12_h_lad_stale.md`。**確認 `E_old = 1 + 2φ⁻¹ℓ` 已作廢**（DESI DR2 D_M×6 排除 4.88σ）；現行正典 `E(ℓ) = 1 + ℓ + (⟨sec⟩_{1..K(z)} − 1)(1 − 4^{−mℓ})`，m = 6，K(z) = nint(7(3 + z/17))。

**③ 影響範圍（本 O 內全部觸及）。** 本段所列 6 處 `scripts/o18_full_closure.py` 行號（53, 89–93, 228, 358–360, 503）全部屬 `D_app`／`dD/dℓ`／`H_eff` 核心；line 358–360 之「`dD/dℓ → R_H·2φ⁻¹` ⟹ `H(z) → H₀(1+z)ln4/(2φ⁻¹)`」正是 handoff 所指會全變之推導。**本 O 5 個診斷全部重算。**

**④ 重算結果**（`scripts/03_new_law_recompute.py`，**27/27 PASS**，`logs/03_new_law_recompute.log`）：

| 項 | 舊律（作廢） | 新律（現行正典） | 判 |
|:--|:-----------:|:---------------:|:--:|
| D_app 零參數 χ²/dof（47 點） | 0.651837 | **0.896377** | 🟢 存活（<1） |
| CC / BAO / LENS 分層 | 0.680 / 0.828 / 0.089 | **0.493 / 2.368 / 0.161** | 🔴 BAO 回歸 |
| H_eff(0) | 72.5900 | **72.5900** | 🟢 EXACT 不變 |
| H_eff(0.03) | 73.1273（SH0ES +0.12%） | **71.3036**（SH0ES −2.4%） | 🔴 0.12% 閉合失效 |
| H_eff(0.1) | 74.8067 | **71.2637** | 已更新 |
| ΛCDM(1.5) 排除 | 13.50σ | **13.50σ**（α_OBS 口徑）／11.42σ（α_WIN 口徑） | 🟢 存活 |
| 幂律摘要張力 | +2.305σ | **−2.088σ** | 🟡 方向反轉 |

**⑤ 文檔處置。** `05`–`09` 全部加 **❗作廢律標記**（原文不改，append 標記）；新增 `10_derivation_o169_law_recompute.md`（三律並列正典）；`01_problem_record.md` §推導時序索引 ＋ §對照表已加本輪；四件套（本檔／`README.md`／`final_result.md`／`problem_start.md`）已同步至新律口徑。

**⑥ 殘留去向。** NL1 BAO 回歸（本 O 續推）／NL2 SH0ES 0.12% 閉合撤回（記於本 O，SH0ES 之 IDCM 解釋屬 O73/h0_tension，**不擅自跨主題處理**）／NL4 上游 ⟨sec⟩ 兩讀法不一致（屬 O169，**只記錄不裁決**）。

**⑦ register。** 已補登錄 ＋ 發回執（見 `problem_register` 之 O18 note／handoff）。

**⑧ 未擅自處理之事。** 未改 O169／O170 任何檔案；未改 `open_problems_fresh/README.md` 總表（本對話框僅限 O18 目錄）。
