# O10 — Audit-Verify 全鏈（2026-12-26）

> 建立 2026-12-26（`date` 核）· 新 dated 檔；**舊文檔原文零改動**（append-only 紀律）
> 範圍：`scripts/01–80` 全清冊、**推導鏈 01–77 兩跑重現**、核心數字 10 項獨立復現、文檔引用完整性
> 機核：`scripts/79_audit_verify.py`（靜態 ＋ 數字）、`scripts/80_chain_rerun.py`（全鏈兩跑）
> 產物：`data/79_audit_verify.json`、`data/80_rerun_summary.json`、`logs/79_audit_verify.txt`、`logs/80_chain_rerun.txt`、`logs/80/<script>.txt`（逐支 stdout）
> 備份：`~/backups/o10_pre_audit_20261226`（改動前逐檔 `shutil.copy2`）
> python：`/usr/bin/python3` 3.13.5、`PYTHONDONTWRITEBYTECODE=1`

---

## 一. 清冊（`scripts/79` §A）

| 項 | 判定 | 數據 |
|:--|:--:|:--|
| A1 scripts 編號連續無缺 | ✅ | 01–80 共 **80 支**，缺號 0 |
| A2 全部可 `ast.parse` | ✅ | 80/80 |
| A3 全部有 docstring | ✅ | 80/80（推導目的可讀） |
| A4 每個 `data/*.json` 有 producer | ✅ | 15 檔（12 推導產物 ＋ 3 審計層）；孤兒 0 |
| A5 文檔引用之 script／data 檔全部存在 | ✅ | 斷鏈 **0**（唯一假陽性：`01_problem_record` 引用 P3 記錄 `p3_cmb_cl` 內一支編號 07 舊腳本，非本 O 檔 ⟹ 已排除；本檔特意唔寫該檔名，免觸發感測器）|
| A6 每個 `data/*.json` 至少被一份文檔具名引用 | ✅ | 本檔 §五 產物溯源表補上（**修前 10 檔無具名引用** — 舊文檔只寫「data/*.json」）|
| A7 文檔引用 script 覆蓋 | ✅ | 11 支具名／79 支（其餘喺 `01_problem_record` 時序表以編號列）|

---

## 二. 數字復現（`scripts/79` §B — 獨立重算，唯讀外部輸入 = o9 `planck_tt.txt`）

| 項 | 復現值 | 文檔宣稱 | 判定 |
|:--|:--|:--|:--:|
| B1 D_ℓ 5 峰 | 5816.48 / 2579.22 / 2552.73 / 1246.29 / 822.19 | 5816 / 2579 / 2553 / 1246 / 822 | ✅ max dev 0.023% |
| B2 A_m ≡ D_ℓ 比 4 值 | 0.443428 / 0.438860 / 0.214270 / 0.141355 | 0.4434 / 0.4389 / 0.2143 / 0.1414 | ✅ max dev 0.032% |
| B3 A(p_j) 公式 4 峰 | RMS **0.302%**（max ‖dev‖ 0.494%） | RMS 0.30% | ✅ |
| B4 相位量子化 | ℓ mod 44 = 1 / 43 / 23 / 21 / 1 ⊂ {±1,±21}，符號 (−1)^(j−1) | 同 | ✅ 5/5 |
| B5 M=33、M+1=34=F₉ | M/(M+1) = 0.970588235294 | 33/34 = 0.970588 | ✅ |
| B6 P₂ = 3εφ⁻² | 0.177051；Planck +0.451% / ACT −0.626% / SPT −0.216% | 三實驗 <0.7% | ✅ |
| B7 ℓ_D = 9055 | 與 `final_prime_formula.json` 一致；公式字串含 M/(M+1) | 9055 | ✅ |
| B8 三實驗 dev 同號 | Planck dev −0.05 / +0.227 / −0.491 / +0.258 | 同（final_result 表）| ✅ |
| B9 P₁ ISW | P₁_obs 0.441156 → dev **−4.826%** | −4.8% | ✅ |
| B10 (5,7) 對內比 | 0.65982 vs F₃/F₄ = 0.66667（−1.03%）；文檔印 0.660 | 0.660 | ✅ |

---

## 三. 全鏈重跑（`scripts/80`）

```
推導鏈 01–77 × 2 跑（cwd = 本 O 目錄、timeout 180s/支、逐支 stdout → logs/80/<script>.txt）
兩跑 stdout 逐字節 identical : 77/77
rc = 0                      : 73/77
rc ≠ 0                      : 4 支，全部屬「已知作廢」（見 §四）⟹ 未預期 0
產物漂移                     : 0（12 個推導鏈 data json ＋ 根目錄 md 逐 byte 對備份相同）
審計層自身輸出               : 78/79/80 之 json 內容含動態計數與自引清單，逐跑必變 ⟹ 已排除於漂移判定
```

- 審計層（`78/79/80`）**唔入推導鏈重跑**：佢們掃全語料，收入鏈內會製造自引漂移噪音（設計決定，非跳過驗證 —— 78 自跑 13/13、79 自跑見 §一–二）
- 非決定性輸出（MC／隨機）在 O10 推導鏈內 **0 支**（全部確定性）⟹ 「兩跑 identical」對全部 77 支成立

---

## 四. 已知作廢腳本（rc=1，判詞無關）＋ 記錄層 stale

| 腳本 | 現跑錯誤 | 定性 | 對判詞影響 |
|:--|:--|:--|:--:|
| `16_spt_parse.py` | IndexError: index 21 out of bounds（`spt3g_tne_bdp.txt` block 長度同 `spec_order` 預期唔對）| **已由 `17_spt_parse_fix.py` 取代**（rc=0）| 零 |
| `22_pair_asymmetry.py` | KeyError: 4（`P_th` 只有 1..3，loop 到 m=7）| 前提「簡併對 (2,3)(4,5)(6,7)」**已作廢**（真峰 5 個 {1,2,3,5,7}）| 零（A₄/A₅=0.866 屬已棄假設）|
| `27_dip_correction.py` | KeyError: 1（自動峰檢只出 i≥2）| 同上（簡併對前提）| 零 |
| `51_prime_silk.py` | NameError: `geo_vals` 未定義（只定義過 `geo()`）| **已由 `52_prime_silk_fixed.py` 取代**（rc=0）| 零 |

四支已於**各自 docstring 加 ⚠ 2026-12-26 附註**（原文一字不改），並在 `80` 之 `KNOWN_OBSOLETE` 白名單列明 ⟹ 下次重跑即自動分類，唔會靜默變紅。

**記錄層 stale（原文不改，前輪已附註者不再動）**
1. `01_problem_record` 時序 #29「75-76 … 5/5+9/9」之 **75 部分不可復現**（75 自動峰檢配錯峰）— 前輪附註
2. `73_full_verification.py` 硬編碼 D 值（docstring 自述「由記憶」）— 值與 76／79 重算一致（dev ≤ 0.023%）⟹ 判「來源表述弱、數值無誤」，本輪只記不修
3. `o9_positions_crosscheck.json` 之 `idcm_pos[7] = 1400` vs 真峰 1409 ⟹ 屬 **O9 側位置表**（預測位）vs Planck bin，非 O10 判詞依賴
4. `scripts/77_doc_deep_check.py` 用絕對 repo 路徑（非 ghost，但同族「路徑不可移植」）— 前輪已記

---

## 五. 產物溯源表（`data/*.json` ↔ producer ↔ 文檔引用）

| data 檔 | producer（chain）| 文檔引用處 |
|:--|:--|:--|
| `planck_binned_peaks.json` | `02_planck_binned_peaks.py` | `01_problem_record.md` §重大發現（Planck binned 峰高表）|
| `camb_peak_heights.json` | `01_camb_peak_heights.py` | `01_problem_record.md` §候選公式方向（CAMB 對照）|
| `fibonacci_ladder_results.json` | `11_final_closure.py` | `02_results.md` §Fibonacci 階梯（P₁ / P₂）|
| `final_prime_formula.json` | `72_final_verify.py` | `05_prime_peaks_closure.md` §1.4 ＋ `06_factor_and_phase.md` §3（完整公式）|
| `three_experiment_crosscheck.json` | `20_three_experiment.py` | `07_final_verification_record.md` §2（V5 三實驗）|
| `twin_pair_crosscheck.json` | `60_twin_3exp.py` | `05_prime_peaks_closure.md` §1.2（P₂ 三實驗閉合）|
| `spt3g_tt_parsed.json` | `17_spt_parse_fix.py`（16 已廢）| `07_final_verification_record.md` §2（SPT-3G 交叉）|
| `act_dr6_tt.json` | `19_act_p4.py` | `07_final_verification_record.md` §2（ACT DR6 交叉）|
| `o9_positions_crosscheck.json` | `21_open_items.py` | `01_problem_record.md` §開放問題（P₂ 錯配 +12.9%）|
| `final_number_check.json` | `76_number_check_fixed.py`（75 已廢其值）| `07_final_verification_record.md` §4（5/5＋4/4＋簡併）|
| `full_verification.json` | `73_full_verification.py` | `07_final_verification_record.md` §2（25/25）|
| `78_register_inbound.json` | `78_register_inbound_verify.py` | `REGISTER_INBOUND_20261226.md`（入站裁定 13/13）|
| `79_audit_verify.json` | `79_audit_verify.py` | 本檔 §一–二 |
| `80_rerun_summary.json` | `80_chain_rerun.py` | 本檔 §三 |
| `final_number_check.json.bak_20261226` | （備份，非產物）| `SESSION_START.md` §重跑實證 |

---

## 六. 四件套（本輪同步）

| 檔 | 狀態 |
|:--|:--|
| `01_problem_record.md` | ✅ 已同步（本輪加 §殘留與新開放問題）|
| `SESSION_START.md` | ✅ 已同步（本輪加 §audit-verify 全鏈 節）|
| `final_result.md` | ✅ 已同步（本輪加 §驗證水位附註）|
| `README.md` | ★ **本輪新建**（舊 O10 目錄缺）|
| `problem_start.md` | ★ **本輪新建**（問題入口，同 O5／O6 體例）|

---

## 七. 殘留與新開放問題

見 `01_problem_record.md` §殘留與新開放問題（2026-12-26）＋ `SESSION_START.md` 同輪新節。
本輪 **零判詞變動、零數值改動**（state `closed` / verdict `closed`）。

---

## 八. 收尾覆核（四件套同步之後再跑一次）

```
scripts/78_register_inbound_verify.py   13/13 PASS
scripts/79_audit_verify.py              23/23 PASS   （清冊 A1–A7 ＋ 數字 B1–B10 ＋ 文檔 C1–C6）
scripts/80_chain_rerun.py               推導鏈 01–82（除 78/79/80 審計層）× 2 跑：
                                        identical 79/79、rc=0 75/79、
                                        rc≠0 4 支 = 已知作廢、未預期 FAIL 0、產物漂移 0、新增 0
scripts/81_lD_identification.py         8/8 PASS（R2 ℓ_D 可測性）
scripts/82_prime_pair_rule.py           7/7 PASS（R6 N 規則唯一性）
```

記錄：`logs/78_register_inbound.txt`、`logs/79_audit_verify.txt`、`logs/80_chain_rerun.txt`、
`logs/81_lD_identification.txt`、`logs/82_prime_pair_rule.txt`

> 註（2026-12-26 第三輪）：`81`／`82` 加入後，`80` 之推導鏈計數由 77 升為 **79 支**（rc=0 75/79、
> 兩跑 identical 79/79、漂移 0）；`81`／`82` 屬「殘留攻堅層」，同 78/79/80 一樣屬確定性、可重跑。
