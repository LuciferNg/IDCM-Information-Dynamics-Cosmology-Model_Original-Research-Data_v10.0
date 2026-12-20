# O74 — 投影幾何與相位相移機制

> **狀態**: 🟡 部分閉合｜ **v10.0** ｜ ★★★

## 一句話

CMB 頻率投影扣除**單 site 角** `π/44` 之機制已由格林函數推導閉合（2π 因子抵消）；
`θ*/θ_site = 7/48` 之**分母 48 已推導**，**分子 7 仍屬 O73 輸入**（其「SU(12) 推導」已否證）。

## 判決摘要

| 主題 | 判 | 依據 |
|:--|:--:|:--|
| 2π 因子難題：`Δω/ω_ring = θ_site = π/44` | 🟢 已推導 | `(1/2π)×2π = 1` 抵消；`docs/01` §3 |
| `ω_cmb = ω_ring(1−π/44) = 67.4070861` | 🟢 閉合 | dev 0.0699022% vs Planck 67.36 |
| `θ_site = 2π/88 = π/44` 樞紐 | 🟢 恆等 | L2 差 0 |
| `48 = B²N_gen = 3×16` = SM Weyl dof | 🟢 已推導 | O88 獨立 enumeration |
| `7 = rank(SU(12)) − B` | 🔴 否證 | Lucas 恆等式 `L₄=L₅−L₃`（B=L₃）；mult(7)=19 vs 平均 2.91 |
| `θ* = 7π/2112` 樣本外 | 🟡 未確認 | 3/4 < 2σ（Planck 0.48σ、ACT 1.48σ、SPT-3G 1.83σ；SPT+DESI 2.51σ）|
| 命名規範化 Ω→f | ⚪️ 移交 | O75 |

## 有效部分

- 原始輸入 `R_world = 4129.94 Mpc`（O73 5sf）｜`ω_ring = 72.59`（c/R_world）
- 格林歸一化 `(1/2π)` × 環上測度 `2π` = 1 ⟹ 淨留 `θ_site = π/44`
- `λ_sync = 294.8770264492 Mpc`；`λ_sync/R_world = θ_site`；`r_s = 147.4385132246 Mpc`
- `D_A = 24R/7 = 14159.7942857 Mpc`；`θ* = π·L₄/(4·B·N_gen·N_d) = 0.0104124756511025 rad`

## 檔案導覽

| 想睇 | 去邊 |
|:--|:--|
| 現行結論（零歷史）| `final_result.md` |
| 降級表 ＋ 審計發現 F1–F3 ｜ 舊驗證報告（已降級）| `docs/03_audit_findings.md` ｜ `docs/02_verification_report.md` |
| 殘留 ＋ 新開放問題台帳 | `docs/04_residual_open_problems.md` |
| L1 各腳本（8/7/13/9/8 全 PASS）| `scripts/01`–`scripts/05` |
| 獨立重算 28/28 ｜ 文檔核對 23/23 ｜ 全鏈審計 16/16 | `l2_independent_verify.py` ｜ `l3_doc_crosscheck.py` ｜ `audit_verify.py` |
| 問題記錄 ＋ 殘留台帳 | `docs/01_problem_record.md` |
| 起手式快照 ＋ 補正 | `SESSION_START.md` |

## 上游 / 下游

- **上游**：O73（ω_ring ＋ `D_A=24R/7` 之 7）→ O88（48 = SM dof）→ O59（rank 11）→ O85（B=4）→ O34（環譜）
- **下游**：無本記錄專屬下游；O73 之「機制 → O74-A」已回執

## 重現

```bash
for f in scripts/[0-9][0-9]_*.py; do /usr/bin/python3 "$f"; done   # 全部 exit 0
/usr/bin/python3 scripts/l2_independent_verify.py                 # 28/28 IDENT
```

## 統計

| 項 | 數 |
|:--|:--|
| scripts | 8（L1: 01–05；L2；L3；audit）｜ docs 3 ｜ data 8 |
| L1 雙跑 / L2 IDENT | 5/5 IDENTICAL ｜ 28/28（獨立 22 ＋ 定義性 6）|
| 各腳本自檢 | 8+7+13+9+8 = 45/45 |
