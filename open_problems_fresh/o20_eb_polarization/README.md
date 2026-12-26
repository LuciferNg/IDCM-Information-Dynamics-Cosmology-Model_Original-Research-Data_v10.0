# O20 — E/B 極化峰位置結構推導

## 狀態: 🟡 部分閉合 — EE 🟢 7/7 零殘差（零自由參數）｜TE 🟡 前 5 對｜B lensing 🔴 未結構化

**canon 數字唯一來源**: `data/09_canonical_state.json`（54/54）。`data/polarization_*.json` 等為階段快照，語義見 `08_independent_verification_record.md` §四。

## 核心公式

```
ℓ_E(k) = 44 × (F₆ + L₄·(k−1)) + 22 + Δ_chiral(k)        k = 1..7
       = 44 × (8 + 7(k−1)) + 22 + Δ_chiral(k)
Δ_chiral = {F₈=21, 22−B²=6, B⁰=1, √B=2, B=4, 2F₅=10, B²=16}
```

| k | n_int = 8+7(k−1) | φ(k) = 22+Δ | ℓ_E(CAMB raw) | 殘差 |
|:-:|:--:|:--:|:--:|:--:|
| 1 | 8 | 43 | 395 | 0 |
| 2 | 15 | 28 | 688 | 0 |
| 3 | 22 | 23 | 991 | 0 |
| 4 | 29 | 24 | 1300 | 0 |
| 5 | 36 | 26 | 1610 | 0 |
| 6 | 43 | 32 | 1924 | 0 |
| 7 | 50 | 38 | 2238 | 0 |

⚠️ 相位 Δ_chiral 屬**後驗配對**（先見序列後配對），非強制推導 — `05_phase_chiral_closure.md` §六。

## 文件索引

- 四件套：`problem_start.md` · `SESSION_START.md` · `README.md`（本檔）· `final_result.md`
- 時序索引：`01_problem_record.md`（append-only）· 完整記錄：`02_complete_record.md`
- 推導文檔：`03_ee_peak_detection.md` · `04_ee_integer_ladder.md` · `05_phase_chiral_closure.md` · `06_te_pair_structure.md` · `07_b_lensing_residual.md` · `08_independent_verification_record.md`
- 審計／入站：`AUDIT_VERIFY_20261226.md` · `REGISTER_INBOUND_20261226.md`

## 腳本（`/usr/bin/python3`，`PYTHONDONTWRITEBYTECODE=1`）

- 推導鏈：`scripts/01_polarization_peaks.py` → `02_raw_ee_analysis.py` → `03_ee_structural_formula.py` → `04_final_closure.py` → `05_b_lensing.py` → `06_phase_analysis.py` → `07_chiral_phase_closure.py`
- canon：`scripts/09_canonical_state.py`（→ `data/09_canonical_state.json`）
- 驗證：`scripts/98_independent_verify.py`（50/50）· `scripts/99_master_verify.py`（82/83，唯一未過 = TE 第 6 對高 ℓ，已知 🟡）
- 審計：`scripts/10_audit_verify.py`（27/27）· `scripts/11_chain_rerun.py`（17/17，全鏈兩輪零漂移）
- 重跑：`cd <本目錄> && /usr/bin/python3 scripts/09_canonical_state.py && /usr/bin/python3 scripts/10_audit_verify.py && /usr/bin/python3 scripts/11_chain_rerun.py`

## 產物

`data/09_canonical_state.json`（canon）· `data/polarization_peaks.json` · `data/ee_structural_formula.json` · `data/polarization_final.json` · `data/phase_analysis.json` · `data/phase_chiral_closure.json` · `data/b_lensing_peaks.json` · `data/master_verify_report.json` · `data/independent_verify_report.json` · `data/10_audit_verify.json` · `data/11_chain_rerun.json`
日誌：`logs/09_canonical_state.txt` · `logs/10_audit_verify.txt` · `logs/11_chain_rerun.txt` · `logs/11/`

## 依賴

上游 O9（TT 峰位公式、ℓ_sync = 44）→ O20
下游：無已登記；B lensing 若結構化 → O83 透鏡域（須經 register handoff）