# O10 — 問題起始狀態 (problem_start)

**狀態**: 🟢 已閉合（本檔為問題入口；活文檔時序索引見 `01_problem_record.md`）

**PID**: v10.0/O10 ｜ **建立**: 2026-08-16 ｜ **最後同步**: 2026-12-26 ｜ **前身**: P3（退役 P 宇宙 2026-09-27 alias）

---

## 一、問題陳述（原始）

CMB 峰高度比 A_m/A₁ 有冇結構公式？
（起始 prompt：`SESSION_START.md`「啟動 Prompt」— Planck binned 重測、指數衰減、組合因子、WKB 包絡、擴散阻尼五方向）

### 起始時嘅已知事實

| 量 | 值 | 來源 |
|:---|:---|:-----|
| A₂/A₁ | 0.456（觀測）vs 3ε = 0.4635（IDCM，1.6%）| 本 O 前置 |
| A₃/A₁ | 0.246（觀測）vs φ⁻⁴ = 0.146（41% ❌）| 未閉合 |
| A₄/A₁ | 0.140（觀測）vs φ⁻⁵ = 0.090（36% ❌）| 未閉合 |
| ε | φ⁻¹ ÷ 4 = 0.1545 | IDCM |
| 文獻峰高 | D₁≈5700, D₂≈2600, D₃≈1400, D₄≈800 μK² | 文獻（**後來證實 D₃/D₄ 錯 82%/56%**）|

**起始缺口**: A₃/A₁、A₄/A₁ 無結構公式；觀測量口徑（D_ℓ 抑或 C_ℓ）未明示。

---

## 二、閉合結果（對照起始缺口）

```
真峰只有 5 個（Planck 質數位置 {1,2,3,5,7}）
A(p_j) = 3ε·M/(M+1)·Π(F_k/F_{k+1})·exp[−(ℓ/ℓ_D)^{3/2}]   M=33, ℓ_D=9055   → Planck RMS 0.30%
峰位相位 ℓ ≡ ±1, ±21 (mod 44)，符號 (−1)^{j−1}            → 5/5
```

| 量 | 值 | 判定 |
|:---|:---|:-----|
| 文獻 D₃ | 1400 → 真值 **2553**（+82%）| 📝 文獻錯，非 IDCM 問題 |
| 文獻 D₄ | 800 → 真值 **1246**（+56%）| 📝 同上 |
| 質數孿生對 (2,3) | P₁ = 3ε → 0.4412（−4.8%，ISW）| 🟡 ISW 項（P2 低 ℓ 理論）|
| 質數孿生對 (5,7) | P₂ = 3εφ⁻² = 0.177051 → Planck 0.17785（+0.45%）| 🟢 三實驗 <0.7% |
| 0.970 因子 | = M/(M+1) = 33/34（dev +0.04%）| 🟢 零自由參數 |
| F_m | K_Tree {1,2}-步路徑重數 | 🟢 8/8 ＋ 6/6 |
| 相位量子化 | ℓ mod 44 ∈ {±1, ±21}，符號 (−1)^(j−1) | 🟢 5/5 |
| A_m 口徑 | **A_m ≡ D_ℓ 比**（ℓ(ℓ+1)C_ℓ ÷ 2π 之比，基準 ℓ=221、D₁=5816.48）| 🟢 2026-12-26 明示 |
| ℓ_D = 9055 | 擬合值 | 🟡 未結構化 |
| 峰 8,9（P₄）| 三實驗全部唔存在（ℓ>1500 damping tail）| 🔴 判死（階梯 m≤3）|

**下游**: `O10/high-l-tail-transfer`（高ℓ尾傳輸函數，owner P3，住 `main_problems/p3_cmb_cl`）· `O10/o221-sinc-cl-mapping`（觀測端映射，owner P3）
**上游**: O9（峰位公式）· O48（峰高模型）· O83（A6 度量因子缺口提出者）· O2（C-06 查詢）· P3（前身）

---

## 三、驗證與文檔（最新 2026-12-26）

- 驗證：`73_full_verification` **25/25** · `74_doc_consistency` **6/6** · `76_number_check_fixed` **9/9** · `77_doc_deep_check` 全綠 · `78_register_inbound_verify` **13/13** · `79_audit_verify`（清冊 ＋ 數字）· `80_chain_rerun`（推導鏈 01–77 兩跑 **identical 77/77**、rc=0 73/77、未預期 FAIL 0、產物**漂移 0**）
- 審計／裁定：`AUDIT_VERIFY_20261226.md` · `REGISTER_INBOUND_20261226.md`
- 結果全文：`final_result.md` · `02_results.md` · `03_deltal2_and_silk.md` · `04_prime_peaks_and_silk.md` · `05_prime_peaks_closure.md` · `06_factor_and_phase.md` · `07_final_verification_record.md`
- 輸入 provenance：唯讀外部輸入 `open_problems_fresh/o9_high_ell_peaks/data/planck_tt.txt`（binned 215 bins，13115 B，md5 `00ec0b292f44862cff70d52b50b0f3f2`）；SPT／ACT 原始檔同住 o9 data（唯讀）
- register：incoming 5（本體 2 ＋ 子 pid 3）、待承接 **0**（本體 `closed` / `closed`）
- 四件套：`01_problem_record.md` · `SESSION_START.md` · `README.md` · `final_result.md`（＋ 本檔）

---

## 四、殘留現況（2026-12-26 第三輪後）

| # | 項 | 判定 | 歸屬 |
|:-:|:--|:--|:--|
| R1 | A6 度量因子 ℓ(ℓ+1)÷2π 結構來源 | 🟡 開放 | **O83** |
| R2 | ℓ_D = 9055 結構化 | 🔴 **不可判**（1σ [7000,13900]；需精度 ≤0.107%，現 1.4–1.9%）| 出路 → 子 pid `O10/high-l-tail-transfer`（已 handoff）／O83 |
| R3 | 質數峰「質數性」機制 | 🔴 未解 | **O48** |
| R4 | P₁ −4.8% ISW | 🟡 | P2 |
| R5 | 連續傳輸函數 | 🔴（v10 唯一核 = δ）| O83 ＋ O256 |
| R6 | m=11,13 峰 | 🔴 **不可判**（「N = 質數對和」非預測規則）| 位置屬 O9／P3 |
| R7/R8 | 兩個子 pid 記錄 | 🟡 | P3 ／ O202 |
| R9/R10 | 4 支作廢腳本 ＋ 2 項記錄層 stale | ⚪ 已附註 | 本 O |

報告 `08_residual_R2_R6.md`（＋ `AUDIT_VERIFY_20261226.md`）
