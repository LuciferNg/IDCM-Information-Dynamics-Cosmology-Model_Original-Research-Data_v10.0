# O20 — 問題起始狀態 (problem_start)

**狀態**: 🟡 部分閉合（殘留攻堅輪 2026-12-26 後）：EE 峰位 🟢 · TE 成對 🟢（±44·L₄/4）· B lensing 🔴 closed-no-go · EE 幅度 🔴 closed-no-go · 相位生成式 🔴 closed-no-go · 外部精度 🟡
**PID**: v10.0/O20 ｜ **建立**: 2026-08-20 ｜ **最後同步**: 2026-12-26
**本檔性質**: 問題入口（四件套之一）。活文檔時序索引 → `01_problem_record.md`；完整推導 → `02_complete_record.md` ＋ `03`–`08`；現行水位數字唯一來源 → `data/09_canonical_state.json`。

---

## 一、問題陳述（原始）

CMB **E/B 極化峰位置**有冇 IDCM 結構公式？
（起始 prompt：`SESSION_START.md`「啟動 Prompt」— 四步：E 峰位、TE 相位 offset、B lensing 峰、極化峰＝溫度峰＋偏移？）

### 起始時嘅已知事實（2026-08-20，session 開始前）

| 量 | 值 | 來源 |
|:---|:---|:-----|
| TT 峰公式 | ℓ_m = 44×(M−C(9−m,2)) + ((m−1)×9 mod 25) | O9（已閉合）|
| TT 峰 m=1..7 | 220 / 537 / 810 / 1014 / 1121 / 1340 / 1412 | O9 |
| M | 33（K_Tree 深度）| O9 |
| 44 | 2N_d（K_Chain 44-site）| O9 / O95 |
| ΛCDM 預期 | E 峰相對 T 峰有 π/2 相位偏移（聲波速度 vs 密度）| 文獻 |
| B lensing | ℓ ≈ 1000（透鏡 B 峰）| 文獻 |

**起始缺口**: 極化峰**位置**完全未推導；E 峰是否 TT 中點（π/2 相移）未驗；B lensing 峰無任何結構式。

---

## 二、閉合結果（對照起始缺口）

```
EE 峰（🟢 7/7 零殘差，零自由參數）:
  ℓ_E(k) = 44 × (F₆ + L₄·(k−1)) + 22 + Δ_chiral(k)       k = 1..7
         = 44 × (8 + 7(k−1)) + 22 + Δ_chiral(k)
  Δ_chiral(k) = { F₈=21, 22−B²=6, B⁰=1, √B=2, B=4, 2F₅=10, B²=16 }
  CAMB raw EE = 395 / 688 / 991 / 1300 / 1610 / 1924 / 2238（逐位相同）
```

| 起始缺口 | 現判 | 判定來源 |
|:---|:---|:---|
| E 峰位置公式 | **44×(F₆+L₄(k−1)) + 22 + Δ_chiral** — 整數階梯為純等差（公差 L₄=7）；⚠ 係**恆等分解**，Δ 之代數身份屬後驗標籤（見下行）| `04_ee_integer_ladder.md` 🟢 ＋ `11_phase_generating_nogo.md` 🔴（推導級別）|
| E 峰＝TT 中點？ | **否**。中點假設只得部分峰命中（TE_3/4/6、EE_2）；EE 實為獨立等差階梯 | `03_ee_peak_detection.md` 🟢（假設被推翻）|
| TE 相位 offset | 🔴 **已撤回（2026-12-27，CR31＋CR34）**：±77 = ΛCDM d(k) 平均值（74.59）之四捨五入，非結構預言；見 `26_re20_lcdm_dk.md`／`27_re21_derive_dk_no_go.md`。原判（🟢 閉 2026-12-26）：ℓ_TE = ℓ_E(k) ± 44·L₄/4 = ±77，14/14 落 ±16；對內間距 154（實測 153.56）；手性 5/5 | `09_te_pair_closure.md`（原文保留）|
| B lensing 峰 | 🔴 **closed-no-go**：unlensed BB ≡ 0（全透鏡生成）；峰寬 FWHM ≈ 8.6×ℓ_sync ⟹ 峰位無階梯語義；舊「44n+r」係除法算式同義反覆，**撤回** | `12_bb_lensing_nogo.md` 🔴 |
| EE 峰幅度 | 🔴 **closed-no-go**：純阻尼包絡 R²=0.744；半節點固定中心（ℓ₀=968 零參數）R²=0.966 仍餘 1 自由參數 σ=666.67；幅度由轉移函數決定，非 IDCM 專屬量 | `10_ee_amplitude_nogo.md` 🔴 |
| 外部一致性（Planck／SPT）| 🟡 **一致**：Planck 加權擬合 χ²/dof=1.11、標度 s=1.000281±0.00268；SPT-3G χ²/dof=0.53、s=1.000802。精度受限（Planck 只測 k=1,2,4；k=7 超覆蓋；SPT 量化 ±25）| `13_external_precision.md` 🟡 |
| EE 峰數 | 7（與 TT 同階數，k=8 退化）| `04_ee_integer_ladder.md` 🟢 |

**上游**: O9（TT 峰位公式，本推導之 ℓ_sync=44 基準）
**下游**: 無已登記下游（B lensing 若結構化，將接 O83 correlator／CMB 透鏡鏈）

---

## 三、驗證與文檔（最新 2026-12-26）

- 驗證（本輪現算）：`scripts/09_canonical_state.py` **145/145**（canon 唯一來源）· `scripts/98_independent_verify.py` **88/88**（含 CV6–CV13 ＋ CV14–CV16 獨立重推，不重用舊代碼）· `scripts/99_master_verify.py` **81/81 全綠**（TE 判據已改為 ±77，舊「中點配對」判據錯誤已撤）· `scripts/10_audit_verify.py` **28/28** · `scripts/11_chain_rerun.py` 36 支 ×2 跑零漂移
- 審計／裁定：`AUDIT_VERIFY_20261226.md` · `REGISTER_INBOUND_20261226.md`
- 結果全文：`final_result.md` · `02_complete_record.md` · `03_ee_peak_detection.md` · `04_ee_integer_ladder.md` · `05_phase_chiral_closure.md` · `06_te_pair_structure.md` · `07_b_lensing_residual.md` · `08_independent_verification_record.md` · `09_te_pair_closure.md` · `10_ee_amplitude_nogo.md` · `11_phase_generating_nogo.md` · `12_bb_lensing_nogo.md` · `13_external_precision.md`（殘留攻堅輪）· `14_ladder_origin.md` · `15_ladder_window.md`（RE14 窗）· `16_re13_re9_closure.md`（RE13/RE9）· `17_re15_lattice_alignment.md`（RE15）· `18_re14_acoustic_phase.md`（RE14）· `19_re10_amplitude_envelope.md`（RE10 ＋ CR20）· `20_re9_drift_diagnosis.md`（RE9 診斷）· `21_re16_acoustic_period.md`（RE16）· `22_re13_high_ell_act_dr6.md`（RE13 高 ℓ）· `23_re17_offset.md`（RE17/RE18）· `24_re18_discrimination.md`（RE18，判詞已撤回）· `25_re19_te_structure.md`（RE19 ＋ CR30）· `26_re20_lcdm_dk.md`（RE20；CR31）· `27_re21_derive_dk_no_go.md`（RE21 no-go；CR34）· `28_o83_handoff_adjudication.md`（O83 入站裁定）· **`29_re12_bb_lensing_anchor.md`（RE12 BB 觀測錨，2026-12-30）**
- 輸入 provenance（唯讀外部）：CAMB 2.0.1（本機 Planck 2018 fiducial）· `open_problems_fresh/o9_high_ell_peaks/data/planck_ee.txt`（200 bins）· `spt3g_tne_bdp.txt` ＋ `spt_tt150_windows.txt`（SPT-3G D1）· `act_dr6_cmb_sacc.fits`（ACT DR6）
- 產物 canon：`data/09_canonical_state.json`（**145/145**）。`data/polarization_*.json`／`ee_structural_formula.json`／`phase_analysis.json`／`b_lensing_peaks.json` 屬**階段快照**（見 `08` §四 快照語義表）；本輪新增 `12`–`16` 之 JSON 屬推導產物
- register：`state=partial` / `verdict=partial`（2026-12-26 同步，原 `open` 係 `state_source=inferred` 之猜測）；入站 **0**、待承接 **0**；本輪出向 handoff 2 封（O83、O246）
- 四件套：`problem_start.md`（本檔）· `SESSION_START.md` · `README.md` · `final_result.md`（＋ `01_problem_record.md` 時序索引）

---

## 四、殘留現況（2026-12-26 審計輪後）

| # | 項 | 判定 | 歸屬 |
|:-:|:--|:--|:--|
| RE1 | TE 成對結構 | 🔴 **已撤回（CR31＋CR34，2026-12-27）**；原判 🟢（±77，14/14；間距 154）—— 波浪 = ΛCDM d(k)，見 `26`／`27` | 本 O |
| RE2 | TE 第 6 對 323 | 🟢 **閉（偵測器缺陷）**（ℓ=2169 弱極值 \|D\|=0.031 被門檻濾走）| 本 O |
| RE3 | B lensing 峰結構 | 🔴 **closed-no-go**（BB 全透鏡生成、FWHM 8.6×ℓ_sync；44n+r 同義反覆已撤）| 本 O（透鏡核屬 O83）|
| RE4 | EE 峰幅度 A_EE(k) | 🔴 **closed-no-go**（R² 0.744 / 0.966，仍餘 1 自由參數 σ）| 本 O |
| RE5 | 外部精度（Planck／SPT）| 🟡 **一致但受限**（χ²/dof 1.11 / 0.53；s = 1.00028 / 1.00080）| 外部 |
| RE7 | Δ_chiral 單一生成式 | 🔴 **closed-no-go**（族掃密度零選擇力；右翼幾何 k=6 被否證）| 本 O |
| RE8 | 階段快照語義分離（原 `polarization_peaks` 空集欄位）| 🟢 **已解**（CR1 修正後重跑 = 8 峰；canon = `data/09_canonical_state.json`）| 本 O |
| RE6 | 上游狀態快照 stale（`o246 docs/03` 列 O20 為 `open`；`o83 docs/02` 列 E/B 🔴→O20）| ⚪ 已發 handoff 通報（2026-12-26）| 對方 |
| **RE9** | ±77 之逐點 \|dev\| ≤ 16（最大 20.8% of 偏移）之來源 —— 係相位殘差？B×L₄ 級修正？| 🟡 開放（低優先）| 本 O |
| **RE10** | MV2 半節點包絡之 σ = 666.67 有無結構身份（**禁** φ 冪擬合）| 🟡 開放 | 本 O |
| **RE11** | 整數階梯起源 —— **已推進（第三輪）**：χ 鏈譜窗選擇被否（13.6% ⟹ 無原理）；改由聲學標度：**d = round(ℓ_A/ℓ_sync) = round(301.729/44) = 7**（量化誤差 +2.08%），起點 = d+1 ⟹ dof 2→1 | 🟡 **部分閉合**（物理識別，非純結構必然）| 本 O |
| **RE15** | ±77 lattice alignment —— **已改去配對化**：全部 14 個 ΛCDM TE 極值，δ̄ = **6.43**（8.3% 格寬）、14/14 落半格、13/14 落四分之一格、間距比 **+0.10%**；相位 p 值有內在界限（不可作結構判據）；±77 與 ℓ_A/4 不可分辨 | 🟢 **已消除歧義** | 本 O |
| **RE14** | 階梯生成式已定：**n_int(k) = ⌊k·r⌋ + 2**（r = ℓ_A/ℓ_sync 現算，7/7 全中）；窗 r ∈ [48/7, 7) ⟺ ℓ_A ∈ [301.714, 308)（k=7 邊距 +0.16σ ⟹ 刀刃；失效模式 ℓ_E(7)=2194 未被 Planck EE 觸及）。**c = 2 已定**：= EE 聲學相位（CAMB 均值 0.3725 ℓ_A）量化到 44-格（反推 c = 2.054 → 2；逐 k 散度 0.160）；EE−TT = +0.530 ≈ 0.5（反相）⟹ **c 屬 Boltzmann 物理，非鏈結構量** | 🟢 **重新分類閉合** | 本 O |
| **RE12** | BB 若要結構化：需透鏡核（O83）＋ 高 S/N B 模數據（BICEP/Keck、SPT-3G B 分頻）| 🟡 開放 | O83 ＋ 外部 |
| **RE13** | k ≥ 5 之精度檢驗：需 ACT DR6 細 bin／SPT-3G D1 全 bandpower（Δℓ ≈ 20–30）／Planck SMICA 全圖直接峰擬合 | 🟡 開放 | 外部 |

### 新開放問題（2026-12-26 審計輪新增，源自入站掃描）

| # | 項 | 類 | 歸屬 |
|:-:|:--|:--|:--|
| XX1 | `o246` C 類掃描表之 O20 行需刷新（register 已 `partial`）| 行政 | O246（已 handoff）|
| XX2 | **r（張量標量比）** — `o110 B4` 明列為偏振欠缺項；本 O 全程未處理（EE/TE/B-lensing 皆與張量無關）| 🔴 未開始 | **本 O 範圍外**（候選：新開 O 或 handoff）|
| XX3 | `o83` §7 row 2 需細分 E（已閉）/ B（未閉）兩狀態 | 行政 | O83（已 handoff）|

報告：`08_independent_verification_record.md` §五、`AUDIT_VERIFY_20261226.md` §五／§九

---

## §符號更正 CR8（2026-12-26，append-only）

本文檔（或其所引段落）寫「44 = 2N_d」，與 canonical 裁決相反。`main_problems/p3_cmb_cl/final_result.md` 第 33–35／59 行已明確裁定：

```
N_d = 44（K_Chain 維度）⟹ 2N_d = 88
2π 全圈投影 = 2πR_H/λ_sync = 87.999113 = 88 = 2N_d   ← 兩者係唔同量，原文混淆
ℓ_sync 標籤：「= 2N_d」→ N_d（ℓ_sync = 43.9996；2N_d = 88 係 2π 全圈）
```

**正確寫法：ℓ_sync = 44 = N_d；88 = 2N_d。** 本 O 腳本常數（`Nd = 44`、`N_CH = 88`）本身正確，無需改。原文保留，以本附註為準。詳見 `14_ladder_origin.md` §五。

---

## 殘留現況（現行，append-only，2026-12-30）

- **RE12** 🟢 O20 側完備（ACT DR6 b20 BB：A_lens = 0.9472 ± 0.2618、σ_δ ≳ 400 ℓ = 10.5 格；B 半結構化屬 O83）→ `29_re12_bb_lensing_anchor.md`
- **RE13** 🟢 已閉（k=7 已測：2225.96 ± 8.66）→ `22_re13_high_ell_act_dr6.md`
- **RE17–RE22** 🟢 已閉／解散（波浪 = ΛCDM d(k)；±77 已撤回 CR31/CR34；RE21 no-go；RE22 O83 裁定）→ `23`–`28`
- 未閉殘留 **0**；唯一對外依賴 = O83 之透鏡核（B 半）