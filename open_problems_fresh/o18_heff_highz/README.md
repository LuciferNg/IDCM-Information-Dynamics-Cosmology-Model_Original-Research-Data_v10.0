# O18: H_eff(z) 高 z 極限 🟡 主判詞存活（新律）｜🔴 R15 新開放

## 概要

⚠ **本 O 原 5 診斷建基於已作廢伸長律 `E = 1+2φ⁻¹ℓ`**（DESI DR2 D_M×6 排除 4.88σ，O169）。現行正典口徑見 `10_derivation_o169_law_recompute.md`。

**現行正典判據**：`E(ℓ) = 1 + ℓ + (⟨sec⟩_{1..K(z)}−1)(1−4^{−6ℓ})`，`D_A(ℓ)=R(1−4^{−ℓ})E(ℓ)`，**0 自由參數** ⟹ 47 點 χ²/dof = **0.896377**；ΛCDM (1+z)^1.5 排除 **13.50σ**。

## 推導文檔（七段結構）

| 文檔 | 內容 | 判詞 |
|:----|:-----|:----|
| `03_derivation_data_compilation.md` | 47 點編譯（CC 31／BAO 11／LENS 5） | 🟢 |
| `04_derivation_slope_fit.md` | log-log 冪律擬合 α=0.969±0.039 ＋ MC | 🟡 診斷，非證成 |
| `05_derivation_dapp_topology.md` | D_app(ℓ) 零參數預測 | ❗舊律（χ²/dof 0.651837 歷史） |
| `06_derivation_bao_fiducial.md` | BAO r_d fiducial 檢定 | ❗（κ 算術不受影響） |
| `07_derivation_boundary_locks.md` | 低 z 鎖定 ＋ 高 z 二階導數 | ❗（新律值見 10） |
| `08_derivation_cc_envelope.md` | CC ±5% 悲觀包絡 MC | 🟢 **不受律影響** |
| `09_derivation_powerlaw_summary.md` | 幂律摘要統計量 | ❗＋口徑更正 |
| **`10_derivation_o169_law_recompute.md`** | **三律並列重算（新正典，27/27）** | 🟡 主判詞存活 |

## 檔案索引

- 腳本：`scripts/01_hz_compilation.py`（編譯＋擬合＋MC）· `scripts/o18_full_closure.py`（原 5 診斷，舊律）· **`scripts/03_new_law_recompute.py`（新律三律並列）** · `scripts/02_audit_verify.py`（A–F 審計）
- log：`logs/01_hz_compilation.log` · `logs/o18_full_closure.log` · `logs/03_new_law_recompute.log` · `logs/02_audit_verify.log`
- 產物：`data/hz_results.json` · `data/o18_full_closure.json` · `data/03_new_law_recompute.json` · `data/02_audit_verify.json`
- 圖：`data/o18_4panel_diagnostic.png`（舊律）· `data/hz_slope_fit.png`
- 記錄：`problem_start.md` · `01_problem_record.md` · `02_closure_record.md`（＋§更正附註）· `final_result.md` · `SESSION_START.md`（含幽靈 handoff §處理狀況）

## 重跑指令

```
cd open_problems_fresh/o18_heff_highz
/usr/bin/python3 scripts/01_hz_compilation.py
/usr/bin/python3 scripts/o18_full_closure.py
/usr/bin/python3 scripts/03_new_law_recompute.py
/usr/bin/python3 scripts/02_audit_verify.py
```

## 數據集

47 點，z ∈ [0.07, 2.33]。來源：Moresco+2016、Simon+2005、Moresco+2012a、Moresco+2015、Stern+2010、Zhang+2014、Ratsimbazafy+2017、BOSS DR12、eBOSS DR16、DESI 2024、H0LICOW、TDCOSMO。

## 依賴

O2（H_eff(0.03)、N_d=44、φ⁻¹）→ **O169（伸長律，已兩代：E_old 作廢 → 低 ℓ 修正新律）** → O18