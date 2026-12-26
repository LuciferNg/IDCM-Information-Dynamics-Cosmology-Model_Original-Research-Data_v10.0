# O18: H_eff(z) 高 z 極限 — (1+z)^1.0 vs ΛCDM (1+z)^1.5

## 問題陳述

IDCM 預測 H_eff(z) ∝ (1+z)^1.0（投影距離幾何），ΛCDM 預測 (1+z)^1.5（膨脹歷史）。呢個係**高 z 分辨預測**。

## 推導時序索引

| # | 時間 | 事件 | 檔案 | 結果 |
|:-:|:----|:----|:-----|:-----|
| 1 | 2026-08-20 15:08 | 數據收集 + 初始斜率擬合 | `scripts/01_hz_compilation.py` → `data/hz_results.json`, `data/hz_slope_fit.png` | α=0.969±0.039, IDCM 0.78σ, ΛCDM 13.5σ |
| 2 | 2026-08-20 15:17 | Master 管線 5 重診斷 | `scripts/o18_full_closure.py` | 診斷 1-5 全部 🟢 |
| 3 | 2026-08-20 15:18 | 閉合記錄寫入 | `01_problem_record.md`, `02_closure_record.md` | 🟢 終極閉合 |
| 4 | 2026-08-20 16:20 | README + SESSION_START 更新 | `README.md`, `SESSION_START.md` | 完整檔案集 |
| 5 | 2026-09-11 14:04 | 搬遷至新 repo + 管線重跑確認 | `data/o18_full_closure.json`, `data/o18_4panel_diagnostic.png` | 數值完全一致 ✅ |
| 6 | 2026-12-26 | 補齊推導文檔層（六份七段） | `03`–`08_derivation_*.md` | 推導文檔層建立 |
| 7 | 2026-12-26 | audit-verify 首跑 → 揪出兩處真錯 | `scripts/02_audit_verify.py` | 30/32（D4 FAIL：H_eff(0.1) 臆測值；B4 FAIL：缺對照表） |
| 8 | 2026-12-26 | 冪律摘要統計量檢定（新推導） | `09_derivation_powerlaw_summary.md` | **−2.35σ 新張力**；撤回「凹性解釋」 |
| 9 | 2026-12-26 | 修正 ＋ 四件套同步 | `04`/`05`/`07` 更正, `problem_start.md` 補建 | 待 audit 末跑確認 |
| **10** | **2026-12-26** | **幽靈 handoff 發現（O169 2026-09-15 append「修正點」；用詞「未重驗」不在 audit 舊關鍵詞 ⟹ E1 假 PASS）** | `SESSION_START.md` 尾段 | 🔴 伸長律 `E=1+2φ⁻¹ℓ` 已作廢 |
| **11** | **2026-12-26** | **讀上游正典（O169 docs/16 + scripts/22、O170 docs/12）取現行律** | 唯讀 | `E(ℓ)=1+ℓ+(⟨sec⟩_{1..K(z)}−1)(1−4^{−6ℓ})`，m=6 |
| **12** | **2026-12-26** | **新律全量重算（三律並列）** | `scripts/03_new_law_recompute.py` → `data/03_new_law_recompute.json`, `logs/03_new_law_recompute.log` | **27/27 PASS**；χ²/dof 0.651837 → **0.896377** |
| **13** | **2026-12-26** | **新推導文檔 ＋ 05–09 作廢律 banner ＋ 四件套同步至新律口徑 ＋ 幽靈 handoff §處理狀況 append** | `10_derivation_o169_law_recompute.md`；`SESSION_START.md` §處理狀況；`problem_start/final_result/README` | 🟡 主判詞存活；R14 撤回、R15 新開放 |

## 推導文檔 ↔ 腳本 ↔ 判詞 對照

| 推導文檔 | 主腳本 | 產物 | 判詞 |
|:--------|:------|:-----|:-----|
| `03_derivation_data_compilation.md` | `scripts/01_hz_compilation.py` | `data/hz_results.json` | 🟢 47 點三層分明 |
| `04_derivation_slope_fit.md` | `scripts/01_hz_compilation.py` | `data/hz_results.json` | 🟡 α=0.969±0.039（**不可作證成句**，見 09／10） |
| `05_derivation_dapp_topology.md` | `scripts/o18_full_closure.py` | `data/o18_full_closure.json` | ❗**舊律**（χ²/dof 0.651837 歷史基線） |
| `06_derivation_bao_fiducial.md` | `scripts/o18_full_closure.py` | `data/o18_full_closure.json` | ❗ 舊律；κ 算術與「r_d∝1/H₀ 被否證」不受影響 |
| `07_derivation_boundary_locks.md` | `scripts/o18_full_closure.py` | `data/o18_full_closure.json` | ❗ 舊律（新律值見 10） |
| `08_derivation_cc_envelope.md` | `scripts/o18_full_closure.py` | `data/o18_full_closure.json` | 🟢 **不受律影響**（MC 只依賴數據） |
| `09_derivation_powerlaw_summary.md` | `scripts/02_audit_verify.py` | `data/o18_full_closure.json` + `data/hz_results.json` | ❗＋口徑更正（α_struct 0.87861，+2.305σ） |
| **`10_derivation_o169_law_recompute.md`** | **`scripts/03_new_law_recompute.py`** | `data/03_new_law_recompute.json` | 🟡 **新正典**：χ²/dof=0.896377，判詞存活 |
| 審計 | `scripts/02_audit_verify.py` | `data/02_audit_verify.json` | A–F 六段 |

## 狀態

🟡 **主判詞存活（2026-12-26 新律重算）**｜🔴 R14 撤回．R15 新開放

> ⚠ 2026-08-20 之「🟢 終極閉合 — 5 重診斷全部通過，0 開放問題」只反映當時（舊伸長律）狀態；該律已作廢（DESI DR2 4.88σ）。現行判詞見上及 `problem_start.md` §二／§四。

## 已知事實

| 量 | 值 | 來源 |
|:---|:---|:-----|
| H_eff(0.03) | 73.13 (0.12% ✅) | O2 推導 |
| D_app(ℓ) χ² (47 pts, 0 params) | **30.6 (0.65/dof)** | Master 管線 |
| H_eff(0.03) 自洽性 | **73.1273, 0.004% 偏差** | D_app(ℓ) 鎖定 |
| H_eff(0) | **72.5900, 0.000% 偏差** | D_app(ℓ) 鎖定 |
| BAO 獨立確認 | **χ²=9.1/11 (0.83/dof)** | 無需修正 |
| CC ±5% 包絡 MC | **中位數 α=1.063, 0% 與 ΛCDM 一致** | 悲觀測試 |
| IDCM 預測 | (1+z)^1.0 | 投影幾何 |
| ΛCDM 預測 | (1+z)^1.5 | 膨脹歷史 |

## 5 重診斷結果

| # | 診斷 | 結果 | 關鍵數字 |
|:-:|:----|:----:|:--------|
| 1 | D_app(ℓ) 0-param 預測 | 🟢 | χ²/dof=0.65, RMS=0.81σ |
| 2 | BAO fiducial bias | 🟢 | BAO 已一致, 無需修正 |
| 3 | 低 z 邊界鎖定 (z=0.03) | 🟢 | 73.1273 vs 73.13, 0.004% |
| 4 | 高 z 二階導數 (ℓ>0.5) | 🟢 | z>1 斜率 1.31σ 一致 |
| 5 | CC ±5% 悲觀包絡 | 🟢 | 0% 與 ΛCDM 一致 |

## 相關檔案

| 檔案 | 說明 |
|:----|:------|
| `02_closure_record.md` | 完整閉合記錄 |
| `scripts/o18_full_closure.py` | 單一 Master 管線 |
| `data/o18_4panel_diagnostic.png` | 4 面板綜合診斷圖 |
| `data/o18_full_closure.json` | 完整 JSON 報告 |

## 技能

- web-access-protocol (數據收集)