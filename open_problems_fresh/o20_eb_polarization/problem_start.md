# O20 — 問題起始狀態 (problem_start)

**狀態**: 🟡 部分閉合（EE 🟢 7/7 零殘差；TE 🟡 前 5 對規律、第 6 對未解；B lensing 🔴 開放）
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
| E 峰位置公式 | **44×(F₆+L₄(k−1)) + 22 + Δ_chiral** — 整數階梯為純等差（公差 L₄=7）| `04_ee_integer_ladder.md` ＋ `05_phase_chiral_closure.md` 🟢 |
| E 峰＝TT 中點？ | **否**。中點假設只得部分峰命中（TE_3/4/6、EE_2）；EE 實為獨立等差階梯 | `03_ee_peak_detection.md` 🟢（假設被推翻）|
| TE 相位 offset | 🟡 TE 峰成對包圍 EE 整數位置，前 5 對對內間距 150–158（≈44×3.5）；第 6 對 323 未解 | `06_te_pair_structure.md` 🟡 |
| B lensing 峰 | 🔴 887 = 44×20+7、1145 = 44×26+1；不落 22/23ℓ_sync，未結構化 | `07_b_lensing_residual.md` 🔴 |
| EE 峰數 | 7（與 TT 同階數，k=8 退化）| `04_ee_integer_ladder.md` 🟢 |

**上游**: O9（TT 峰位公式，本推導之 ℓ_sync=44 基準）
**下游**: 無已登記下游（B lensing 若結構化，將接 O83 correlator／CMB 透鏡鏈）

---

## 三、驗證與文檔（最新 2026-12-26）

- 驗證：`scripts/99_master_verify.py` **82/83**（唯一未過 = TE 第 6 對高 ℓ，屬已知 🟡）· `scripts/98_independent_verify.py` **50/50**（從零重推，不重用舊代碼）· `scripts/09_canonical_state.py` **54/54**（canon 數字唯一來源）· `scripts/10_audit_verify.py`（清冊＋覆蓋＋文檔數字）· `scripts/11_chain_rerun.py`（01–07 兩跑 byte-identical）
- 審計／裁定：`AUDIT_VERIFY_20261226.md` · `REGISTER_INBOUND_20261226.md`
- 結果全文：`final_result.md` · `02_complete_record.md` · `03_ee_peak_detection.md` · `04_ee_integer_ladder.md` · `05_phase_chiral_closure.md` · `06_te_pair_structure.md` · `07_b_lensing_residual.md` · `08_independent_verification_record.md`
- 輸入 provenance（唯讀外部）：CAMB 2.0.1（本機 Planck 2018 fiducial）· `open_problems_fresh/o9_high_ell_peaks/data/planck_ee.txt`（200 bins）· `spt3g_tne_bdp.txt` ＋ `spt_tt150_windows.txt`（SPT-3G D1）· `act_dr6_cmb_sacc.fits`（ACT DR6）
- 產物 canon：`data/09_canonical_state.json`（54/54）。`data/polarization_*.json`／`ee_structural_formula.json`／`phase_analysis.json`／`b_lensing_peaks.json` 屬**階段快照**（見 `08` §四 快照語義表）
- register：`state=open`（`state_source=inferred`，2026-09-11 登記 / 2026-10-24 conclusion）；入站 **0**、出向 **0**（本輪前）；待承接 **0**
- 四件套：`problem_start.md`（本檔）· `SESSION_START.md` · `README.md` · `final_result.md`（＋ `01_problem_record.md` 時序索引）

---

## 四、殘留現況（2026-12-26 審計輪後）

| # | 項 | 判定 | 歸屬 |
|:-:|:--|:--|:--|
| RE1 | TE 峰成對結構公式（對內間距 44×L₄/2 之結構來源；整數中心首項半整數、末項 +5.5）| 🟡 開放 | 本 O |
| RE2 | TE 第 6 對（ℓ=1996/2319）間距 323 之機制（候選：樹狀飽和／阻尼尾節點重排）| 🟡 開放 | 本 O |
| RE3 | B lensing 峰 887 / 1145 結構公式（需透鏡核；透鏡域 owner = O83）| 🔴 開放 | 本 O（跨域部分經 register handoff）|
| RE4 | EE 峰幅度 A_EE(k) | 🔴 未開始 | 本 O |
| RE5 | Planck/ACT 高 S/N EE 精驗（Planck binned 現 5 峰、bin 離散 Δℓ=5；SPT 50ℓ bin）| 🟡 待外部數據 | 外部 |
| RE7 | Δ_chiral 之**單一生成式**未得（現為 7 個逐點代數身份，屬後驗配對）| 🟡 開放 | 本 O |
| RE8 | 階段快照語義分離（原 `polarization_peaks` 空集欄位）| 🟢 **已解**（CR1 修正後重跑 = 8 峰；canon = `data/09_canonical_state.json`）| 本 O |
| RE6 | 上游狀態快照 stale（`o246 docs/03` 列 O20 為 `open`；`o83 docs/02` 列 E/B 🔴→O20）| ⚪ 已發 handoff 通報（2026-12-26）| 對方 |

### 新開放問題（2026-12-26 審計輪新增，源自入站掃描）

| # | 項 | 類 | 歸屬 |
|:-:|:--|:--|:--|
| XX1 | `o246` C 類掃描表之 O20 行需刷新（register 已 `partial`）| 行政 | O246（已 handoff）|
| XX2 | **r（張量標量比）** — `o110 B4` 明列為偏振欠缺項；本 O 全程未處理（EE/TE/B-lensing 皆與張量無關）| 🔴 未開始 | **本 O 範圍外**（候選：新開 O 或 handoff）|
| XX3 | `o83` §7 row 2 需細分 E（已閉）/ B（未閉）兩狀態 | 行政 | O83（已 handoff）|

報告：`08_independent_verification_record.md` §五、`AUDIT_VERIFY_20261226.md` §五／§九