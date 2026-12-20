# O85 — scripts 清冊（manifest）

> **建立**: 2026-10-24（Layer-2c 收尾） | **規模**: **27 支正典腳本**（`scripts/[0-9][0-9]_*.py`）
> **全鏈水位**: **496/496 PASS** | **data 產物**: 27 JSON | **logs**: 25 支
> **本檔 append-only**：新增支以「更新節」逐支補列，禁改原表

## 一、逐支清冊（編號 / 腳本 / 檢查 / log / 對應文檔）

| # | 腳本 | checks | log | 對應文檔 |
|:-:|:--|:--:|:--:|:--|
| 01 | `01_breaking_path_classification.py` | 17/17 | ✅ | docs/01 |
| 02 | `02_q6_global_vs_gauge.py` | 18/18 | ✅ | docs/02 |
| 03 | `03_breaking_chain.py` | 18/18 | ✅ | docs/03 |
| 04 | `04_mass_spectrum.py` | 14/14 | ✅ | docs/04 |
| 05 | `05_fermion_reps.py` | 22/22 | ✅ | docs/05 |
| 06 | `06_scale.py` | 14/14 | ✅ | docs/06 |
| 07 | `07_y_combination.py` | 15/15 | ✅ | docs/07 |
| 08 | `08_vl_mass.py` | 14/14 | ✅ | docs/08 |
| 09 | `09_u1_scale_ladder.py` | 11/11 | ✅ | docs/09 |
| 10 | `10_vl_assignment.py` | 17/17 | ✅ | docs/10 |
| 11 | `11_rep_consistency.py` | 14/14 | ✅ | docs/11 |
| 12 | `12_yi_assignment.py` | 17/17 | ✅ | docs/12 |
| 13 | `13_yi_observational.py` | 11/11 | ✅ | docs/13 |
| 14 | `14_singlet_mode.py` | 13/13 | ✅ | docs/14 |
| 15 | `15_uniqueness.py` | 8/8 | ✅ | docs/15 |
| 16 | `16_audit_independent.py` | 38/38 | ✅ | docs/23 |
| 17 | `17_doc_crosscheck.py` | 8/8 | ✅ | （審計工具／無專屬 doc） |
| 18 | `18_vl_scale.py` | 9/9 | ✅ | docs/16 |
| 19 | `19_singlet_mode_interpretation.py` | 16/16 | ✅ | docs/17 |
| 20 | `20_vl_yukawa_o86.py` | 19/19 | ✅ | docs/18 |
| 21 | `21_sm_geometric_overlap.py` | 15/15 | ✅ | docs/19 |
| 22 | `22_lambda_identity.py` | 16/16 | ✅ | docs/20, docs/23 |
| 23 | `23_xy_bl_charge.py` | 31/31 | ✅ | docs/21, docs/23 |
| 24 | `24_channel_split_identifiability.py` | 21/21 | ✅ | docs/22, docs/23 |
| 25 | `25_audit_new_round.py` | 56/56 | ✅ | docs/23 |
| 26 | `26_audit_docs16_19.py` | 30/30 | ❌ | docs/16 |
| 27 | `27_number_drift_scan.py` | 14/14 | ❌ | docs/09 |

## 二、分組

| 類 | 支數 | 範圍 | 說明 |
|:--|:--:|:--|:--|
| **L1 正典推導** | 20 | 01–20 | 破缺鏈 → 費米子/異常 → 標度 → Y 組合 → VL → y_i 唯一性 → U(1) 階梯 → 觀察收窄 |
| **攻關輪** | 4 | 21–22, 26–27 | 21 S(m) 判定 / 22 Λ 身份 / 26 Layer-2c docs/16–19 審計 / 27 全 docs 漂移掃描 |
| **Handoff 回應** | 2 | 23–24 | 23 X/Y B−L（覆 O88）/ 24 channel 可辨識性（覆 M4） |
| **Layer-2 審計** | 2 | 16–17 | 16 獨立重算（docs/01–15）/ 17 doc crosscheck + 檔案集完整性 |
| **Layer-2b 審計** | 1 | 25 | 覆 docs/20–22 + scripts/22–24 |

## 三、缺口誠實聲明

- ✅ **無 oneoff／probes 遺漏**：本記錄 `scripts/` 內所有探針皆已升為正典支；備份檔置 `scripts/oneoff/probes_o85/`（唔入 L1 glob）
- ✅ **每支自寫 log**：`logs/NN_*.out` 27 支齊（腳本自身 stdout 重定向，driver 不雙寫）
- ⚠️ **`scripts/21` 之 data 產物為 2026-10-24 補寫**：原支只印 stdout（無 json），由 `scripts/27` A1 閘發現「doc 宣稱 15/15 而無機器可核 data」⟹ 補寫逐 check 記錄；**結論未變（15/15）**
- ⚠️ **runtime 大檔**：本記錄無（所有 data 均 < 100 KB）

## 四、data / logs 命名鐵律

- data stem **必須** == script basename（`scripts/NN_slug.py` ⟹ `data/NN_slug.json`）⟹ 防孤兒 json
- log 命名 == script basename `.out`（`logs/NN_slug.out`）
- 所有 data JSON 頂層具 `total`／`passed`／`failed`＋`checks[]`（每項 `pass`）⟹ 令下游審計可機器核
