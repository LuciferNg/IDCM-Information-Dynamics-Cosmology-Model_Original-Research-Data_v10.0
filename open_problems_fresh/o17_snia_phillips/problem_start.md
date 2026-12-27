# O17 — 問題起始狀態 (problem_start)

**狀態**: 🟡 部分閉合（本檔為問題入口；活文檔時序索引見 `01_problem_record.md`）

**PID**: v10.0/O17 ｜ **建立**: 2026-08-20 ｜ **最後同步**: 2026-12-26 ｜ **位置**: `open_problems_fresh/o17_snia_phillips/`

---

## 一、問題陳述（原始）

完整距離階梯嘅 K_Chain 結構推導：第 2 Rung（SN Ia 峰值光度 `M_B` 零點 + Phillips 關係）＋ 第 3 Rung（Maser 幾何距離 1.80% 偏移）；並將四類 H₀ 校準偏移統一至結構家族。

### 起始時嘅已知事實

| 量 | 值 | 來源 |
|:---|:---|:-----|
| `H₀_idcm` | 72.59 km/s/Mpc（`c/R_world`）| O73 |
| `λ_sync` | 294.88 Mpc = `πR_world/44` | O73／P3 |
| `κ` | 1/16 | IDCM 耦合尺度 |
| `N_d` | 44 | O95（K_Chain site 數）|
| 第 1 Rung Cepheid | `β_V=−1.432`（0.13%）、`β_I=−1.608`（0.01%）| O16 |
| SN Ia 觀測零點 | `M_B=−19.253±0.027` | Riess+2022（SH0ES）|
| Maser 觀測 | `H₀=73.9±3.0`（Pesce+2020 raw）| 當時未知 PV 修正問題 |
| 四大校準偏移 | TRGB `−κφ⁻¹`、Miras `+κφ⁻¹/4`、SH0ES `+φ⁻¹/100`、Maser 待定 | O16／O186 |

**起始缺口**: SN Ia `M_B` 無結構公式；Phillips `α/β` 無結構來源；Maser 1.80% 偏移無公式；四類校準偏移未統一。

---

## 二、閉合結果（對照起始缺口）

```
M_B = −2.5·log₁₀(λ_sync·κ·N_d) − 12 = −19.2724        → 觀測 −19.253±0.027（0.10%）
Maser 候選 = H₀_idcm × (1 + φ⁻¹/34) = 73.9095        → 舊對 raw 73.9 0.01%（2026-12-25 撤回）
34 = F₉ = N_d − 10 = 44 − 10                          → 代數身份保留
TRGB = 72.59×(1−κφ⁻¹) = 69.786（0.02%）｜Miras = 73.291（0.01%）｜SH0ES = 73.039（0.00%）
```

| 子問題 | 起始狀態 | 現行判詞（2026-12-26）| 證據 |
|:---|:---|:---|:---|
| SN Ia `M_B` 零點 | 無公式 | 🟢 閉合 0.10% | `scripts/01_verify.py` 6/6 |
| Phillips `α` | 無來源 | 🔴 原式 0.0955 **排除**：DES `0.161±0.001`（65.5σ）、Pantheon+ `0.148±0.004`（13.1σ）| `01_derivation.md` §11 |
| Phillips `β` | 無來源 | 🔴 原式 2φ=3.236 **張力** 3.87σ（DES 3.12±0.03）| `01_derivation.md` §11 |
| Maser 1.80% 偏移 | 無公式 | 🔴 經驗閉合撤回；代數 34=F₉ 保留 | `scripts/03_maser_anchor_audit.py` 7/7 |
| 四大校準統一 | 未統一 | 🟢 三大恆星校準不變；Maser 行撤回 | `02_maser_closure.md` §3＋附註 |
| 距離階梯 3 Rung | 未一體化 | 🟡 第 1–2 Rung 閉合；第 3 Rung 經驗錨失效 | `SESSION_START.md` |

**上游更正（2026-12-25 接收）**: P20 raw Maser `73.9±3.0` 係未修正 peculiar velocity；PV-corrected 中央值 `69.7–71.6`（中位 70.8）；幾何 `72.59` 對 4 值 `max|z|=1.112σ` 相容；候選 `73.9095` 4/4 較遠（`2ΔlnL=+0.32…+1.39`）。

**下游**: 無本 O 專屬下游；O186（校準家族）為並行／原 duplicate；P8 接收 O186 MCP 更新（非本 O 代推）。

---

## 三、驗證與文檔（最新 2026-12-26）

- **驗證**: `scripts/01_verify.py` **6/6** ｜ `scripts/02_maser_closure.py` **5/5** ｜ `scripts/03_maser_anchor_audit.py` **7/7** ｜ `scripts/05_phillips_modern_audit.py` **7/7** ｜ `scripts/04_audit_verify.py`（全鏈審計）
- **外部核對**: O16 於 2026-12-26 09:47 獨立重算（不取本 O 數字作輸入）4/4 全對：max|z_geom|=1.112、max|z_cand|=1.619、|2ΔlnL|=0.683/1.386/0.318/0.988、候選 73.9095、PV 中位 70.8、dev 4.39% → **互證級 ①**（符號約定差異已註明）。
- **審計報告**: `04_audit_verify.md`；產物 `data/04_audit_verify.json`；logs `logs/01_verify.txt`、`logs/02_maser_closure.txt`、`logs/03_maser_anchor_audit.txt`、`logs/04_audit_verify.txt`
- **推導文檔**: `01_derivation.md`（第 2 Rung）、`02_maser_closure.md`（第 3 Rung＋四大校準）、`03_o16_handoff_adjudication.md`（上游更正裁定）
- **register**: incoming 2（O16 Maser 更正＋2026-12-26 回執確認；兩者已處理）、待承接 **0**；`state=partial`, `verdict=partial`
- **四件套**: `problem_start.md`（本檔）· `SESSION_START.md` · `README.md` · `final_result.md`（＋ `01_problem_record.md` append-only 時序索引）

---

## 四、殘留現況（2026-12-26）

| # | 項 | 判定 | 歸屬 |
|:-:|:--|:--|:--|
| R1 | Maser 候選 `φ⁻¹/34` 經驗依據 | 🔴 撤回（只對 raw 73.9；PV-corrected 4/4 利幾何）| 本 O（代數保留 🟡）|
| R2 | Phillips `α` 結構 | 🔴 原式 `φ⁻²/4` **排除**（DES 65.5σ / Pantheon+ 13.1σ）；無結構公式 | 本 O（重開）|
| R3 | Phillips `β` 結構 | 🔴 原式 `2φ` **張力** 3.87σ；無結構公式 | 本 O（重開）|
| R4 | 幾何 `72.59` 正面確認 | 🟡 相容但未確認（max 1.11σ）| 本 O＋外部數據 |
| R5 | MCP erratum 最終距離 | 🟡 待文獻（O186 已標 transcribed）| O186／外部 |
| R6 | O127/O170/O148/P8 引用 MCP H₀ | 🟡 屬他主題；O186 已 handoff P8，其餘未見 | 他主題（不代推）|