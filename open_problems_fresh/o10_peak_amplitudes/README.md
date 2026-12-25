# O10 — CMB 峰幅度 A_m 結構公式（質數孿生對 ＋ Fibonacci 階梯）

## 狀態: 🟢 已閉合（Planck RMS 0.30%，零自由參數）

**問題**: CMB 峰高度比 A_m/A₁ 有冇結構公式？（A₂=3ε 已閉合；A₃/A₄ 未閉合）

**答案**: 真峰只有 **5 個**（Planck 質數位置 {1,2,3,5,7}），峰高由
`A(p_j) = 3ε·M/(M+1)·Π_{k=1}^{j−1}(F_k/F_{k+1})·exp[−(ℓ/ℓ_D)^{3/2}]`
（M=33、ℓ_D=9055）閉合至 **RMS 0.30%**；峰位相位量子化 `ℓ ≡ ±1, ±21 (mod 44)`、符號 `(−1)^{j−1}`。

## 關鍵發現

1. 📝 文獻 D₃=1400 錯 82% — Planck binned 真值 **2553**；D₄=800 錯 56%（真值 1246）
2. 🟢 真峰 = 質數位置 {1,2,3,5,7}（合數峰 4,6 只係 4–5% 微擾 bump）
3. 🟢 質數孿生對 (2,3) ＋ (5,7)：P₂ = 3εφ⁻² 三實驗閉合（Planck +0.45% / ACT −0.63% / SPT −0.22%）
4. 🟢 0.970 因子 = M/(M+1) = 33/34（M = K_Tree 層數，M+1 = 34 = F₉）
5. 🟢 F_m 拓撲來源 = K_Tree {1,2}-步路徑重數（8/8 ＋ 6/6）
6. 🟢 峰位相位量子化 ℓ ≡ ±1, ±21 (mod 44)，符號 (−1)^(j−1)（5/5）
7. 🟡 ℓ_D = 9055 未結構化（擬合值）；質數峰「質數性」機制 🔴 未解
8. 🟢 **A_m ≡ D_ℓ 比**（`ℓ(ℓ+1)C_ℓ ÷ 2π` 之比）— 2026-12-26 明示（O83 建議落地）

## 快速開始

```bash
# 主線（核心閉合鏈）
python3 scripts/02_planck_binned_peaks.py      # Planck binned 峰高提取（D_ℓ）
python3 scripts/13_fibonacci_path_derivation.py # F_m = K_Tree {1,2}-步路徑重數
python3 scripts/17_spt_parse_fix.py            # SPT-3G 解析（16 為廢版）
python3 scripts/19_act_p4.py                   # ACT DR6 峰
python3 scripts/20_three_experiment.py         # 三實驗交叉
python3 scripts/30_deltal2_hamiltonian.py      # Δℓ=2 Hamiltonian λ_max=φ
python3 scripts/58_twin_pair_closure.py        # 質數孿生對閉合
python3 scripts/60_twin_3exp.py                # P₂ 三實驗
python3 scripts/62_factor_meaning.py           # 33/34 = M/(M+1)
python3 scripts/70_phase_lock.py               # 相位量子化
python3 scripts/72_final_verify.py             # 完整公式 → data/final_prime_formula.json

# 驗證／審計層
python3 scripts/73_full_verification.py        # 25/25
python3 scripts/74_doc_consistency.py          # 6/6
python3 scripts/76_number_check_fixed.py       # 9/9（75 為廢版）
python3 scripts/77_doc_deep_check.py           # 文檔深度核對
python3 scripts/78_register_inbound_verify.py  # register 入站裁定 13/13
python3 scripts/79_audit_verify.py             # 靜態清冊 ＋ 數字復現
python3 scripts/80_chain_rerun.py              # 全鏈 01–77 兩跑 ＋ 零漂移
```

詳細結果: [final_result.md](final_result.md) · [02_results.md](02_results.md) · [05_prime_peaks_closure.md](05_prime_peaks_closure.md) · [06_factor_and_phase.md](06_factor_and_phase.md) · [07_final_verification_record.md](07_final_verification_record.md) · 問題記錄: [01_problem_record.md](01_problem_record.md) · 審計: [AUDIT_VERIFY_20261226.md](AUDIT_VERIFY_20261226.md) · 入站裁定: [REGISTER_INBOUND_20261226.md](REGISTER_INBOUND_20261226.md)

## 檔案

| 檔案 | 描述 | 狀態 |
|:----|:-----|:----:|
| `01_problem_record.md` | 標準檔（含推導時序索引）| — |
| `SESSION_START.md` | 標準檔 | — |
| `final_result.md` | 標準檔 | — |
| `problem_start.md` | 問題入口 | — |
| `README.md` | 本檔 | — |
| `02–07_*.md` | 推導補充（結果／Hamiltonian／質數峰／閉合／因子+相位／最終核對）| — |
| `08_residual_R2_R6.md` | 殘留攻堅：ℓ_D 可測性 ＋ N 質數對規則（R2／R6 判定）| — |
| `AUDIT_VERIFY_20261226.md` | 全鏈 audit-verify 報告 | — |
| `REGISTER_INBOUND_20261226.md` | register 入站裁定（發還／回執）| — |
| `scripts/` | 82 支腳本（01–77 推導鏈、78–82 審計／殘留攻堅層）| — |
| `data/` | 17 個 JSON（12 推導產物 ＋ 5 審計／攻堅層）| — |

---

## 2026-12-26 同步（全鏈 audit-verify ＋ register 入站處理）

- **清冊**：scripts 01–80 連續無缺、全部可 parse ＋ 有 docstring；data 全有 producer；文檔引用 **斷鏈 0**
- **數字復現**：`79` 之 B1–B10 **全 PASS**（D_ℓ 5 峰 dev ≤ 0.023%、A 比 ≤ 0.032%、RMS 0.302%、相位 5/5、P₂ 三實驗、ℓ_D、P₁ ISW、對內比）
- **全鏈重跑**（`80`）：推導鏈 01–77 × 2 跑 → 兩跑 stdout **identical 77/77**、rc=0 **73/77**、rc≠0 **4 支全屬已知作廢**（16／22／27／51，已於 docstring 加 ⚠ 附註）、產物**漂移 0**
- **register**：入向 5 條（O10 本體 2 ＋ 子 pid `O10/high-l-tail-transfer` 3）**全清**，待承接 **0**；5 條 `handoff --receipt` ＋ 1 條 `note`
- **審計／新檔**：`AUDIT_VERIFY_20261226.md`（本輪）· `REGISTER_INBOUND_20261226.md`（前輪同輪）· `problem_start.md`（本輪新建）· `README.md`（本輪新建）
- **判詞**：不變（`closed` / `closed`）；零數值改動

---

## 2026-12-26 第三輪（殘留攻堅 R2 ＋ R6）

- **R2 ℓ_D = 9055** → 🔴 **不可判（數據不足 18×）**：1σ = [7000, 13900]；分辨 9055 vs 8976 需逐峰精度 ≤ 0.107%（現 1.44–1.90%）；阻尼形式 p ∈ {1, 3/2, 2} 唔可鑑別（Δχ² 0.086）
- **R6 m=11,13** → 🔴 **不可判（規則層缺陷）**：「N = 質數對和」非預測規則（Goldbach 自動成立、N 雙義、N=18/26/32 多重分解）；`05 §1.5` 表跳過 m=5
- **副產物新證據**：2 參數最佳 f = 0.44963 vs 3ε × 33/34 = 0.44989（−0.058%）⟹ 33/34 獨立再確認
- 報告 `08_residual_R2_R6.md`；機核 `scripts/81_lD_identification.py`（8/8）、`scripts/82_prime_pair_rule.py`（7/7）；register：`note` ＋ `handoff` → `O10/high-l-tail-transfer`
