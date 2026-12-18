# 晶體應力問題 — 研究記錄 (UHECR 主體)

> ⚠️ **驗證修正附註 2026-11-12**（P12→P5 register handoff 2026-11-07 吸收 + 本 O re-audit `scripts/20`）:
> ① 混向 Fisher「2.66σ」**撤回**（post-hoc 選尾，無單一假設）→ empirical p=.0314（1.86σ）
> ② 能量加權 Fisher「3.99σ」**撤回**（χ²_w 用 df=12 錯配）→ empirical p=.0162（2.14σ）
> ③ Fisher4「3.43σ」naive 數值正確（重算 3.31σ）但**無半徑 LEE** → 族寬（4 目錄×12 半徑）p=.0178（**2.10σ**）
> ④ Fisher5「4.69σ」同缺 LEE → 同族 **2.10σ**；**DESI 3.0° 事前指定 p_exact=1.47e-5（4.18σ）= 最強獨立腿**
> ⑤ 數據鏈無漂移（obs 88/134/140 @4.5° 精確 = reverify）
> 詳：`docs/10_audit_verify_20261112.md` + `../p12_uhecrs/docs/08_script_chain_audit.md`。原文保留（記錄當時認知）。

## 文檔資訊

| 項目 | 內容 |
|:----|:-----|
| **框架** | IDCM v10.0 (共震點宇宙學) |
| **研究問題** | 宇宙晶體嘅應力釋放現象：超高能宇宙射線 (UHECRs)（小紅點已獨立 — 見 §3）|
| **日期** | 2026-08-16 (開題) / 2026-09-13 (LRD 分家) |
| **狀態** | 🟢 GZK=Nyquist 閉合 (2.18%)；🟢 Oh-My-God 上限閉合 (1.08%)；🟢 Auger 各向異性 (3.99σ)；🟢 星系團節點真空 (3.43σ) |
| **位置** | `main_problems/p5_crystal_stress/` |

---

## 1. 核心假設

> **宇宙 = 離散晶體網格。晶格應力集中喺幾何缺陷（節點、阻挫邊），應力釋放就係宇宙觀測到嘅極端現象來源。**

### 1.1 子問題分佈（2026-09-13 分家後）

| 子問題 | 狀態 | 位置 |
|:-------|:----:|:-----|
| **UHECR** (E>10¹⁹ eV) | 🟢 本記錄主體 | 本文件 §2 |
| **小紅點** (LRD, z=4-9 緻密天體) | 🟢 已獨立項目 | `main_problems/p11_little_red_dots/`（2026-09-13 由 crystal_stress 分出，唔再合併）|

### 1.2 關鍵結構常數

| 常數 | 值 | 公式 |
|:----|:--:|:-----|
| φ | 1.61803398875 | (1+√5)/2 |
| φ⁻¹ | 0.61803398875 | φ-1 |
| ε | 0.1545084972 | φ⁻¹/4 |
| κ | 0.0625 | 1/16 |
| N_d | 44 | K_Chain 維度 |
| L | 53/8 | MERA 深度 |
| L_P | 1.616×10⁻³⁵ m | Planck 長度 |
| R_H | 4129.94 Mpc | c/H₀ (IDCM) |
| λ_sync | 294.88 Mpc | 2πR_H/88 |
| BAO | 147.44 Mpc | λ_sync/2 |

---

## 2. UHECR：晶格應力釋放推導

### 2.1 能量來源：拓撲阻挫重聯

晶體宇宙嘅應力集中喺 32 條阻挫邊（同色相連，能量無法完美抵消）同 60 個 A₅ 節點。當 K_Chain 模態發生相位滑動、或阻挫邊為求更低能量態而「斷裂重聯」（snapping & reconnection），釋放嘅係宏觀拓撲張力 — 唔需要極端天體加速器。

### 2.2 GZK 截斷 = Nyquist 截斷 🟢 (2.18%)

**推導：** 晶格能承載嘅最細波長 = 44 步黃金層級：

```
λ_min = L_P × φ^44 = 2.535×10⁻²⁶ m
E_GZK = hc/λ_min = 4.891×10¹⁹ eV
```

**觀測對比：** 文獻 GZK ≈ 5×10¹⁹ eV → **偏差 2.18%**，零自由參數。

**物理意義：** 超過 E_GZK 嘅應力釋放，波長短過晶格最細承載尺度，無法穩定傳播 — 同 z≈17 Nyquist cutoff 同一物理（離散網格固有極限）。

### 2.3 Oh-My-God 上限閉合 🟢 (1.08%)

**推導：** 單一拓撲激發最多凝聚 4φ 個「GZK 單位」：

```
E_max = 4φ × E_GZK = 3.166×10²⁰ eV
```

**觀測對比：** Oh-My-God 粒子 = 3.2×10²⁰ eV (Fly's Eye 1991) → **偏差 1.08%**。

**結構意義：** 4φ = (φ³-φ⁻³)×φ = MERA 分支因子 × φ。呢個係應力釋放嘅絕對能量上限。

### 2.4 能量尺度總結

| 能量 | IDCM 預測 | 觀測 | 偏差 | 狀態 |
|:-----|:---------|:-----|:----:|:----:|
| GZK | 4.891×10¹⁹ eV | 5×10¹⁹ eV | 2.18% | 🟢 |
| E_max (Oh-My-God) | 3.166×10²⁰ eV | 3.2×10²⁰ eV | 1.08% | 🟢 |

**兩個獨立觀測錨點同時命中，零自由參數。** 呢個係 GZK 問題嘅結構閉合。

### 2.5 到達方向各向異性 🟢 (Auger 聯合檢驗 3.99σ)

**預測：** UHECR 到達方向應集中喺 60 個 A₅ 節點（±8°）或 32 條阻挫邊投影（±5°）。

> ⚠️ **驗證修正附註 2026-11-12（P12 docs/07, scripts 24/25）**: 「32 條阻挫邊投影（±5°）」方向預言**已否證**
> — 修正幾何後全部能量層 p>0.09（條件化 edge-only p=.325/.677）；邊帶無獨立訊號。節點 ±8° 腿維持（但注意 §2.5 統計更正）。
> 原文保留（記錄當時認知）。

**Auger Open Data 正式檢驗（109 事件, E≥46 EeV, 6 精細能量層）：**

| 能量層 | N | Obs <8° | MC | 偏差 |
|:------|:-:|:-------:|:--:|:----:|
| 46-60 EeV | 6 | 0% | 29% | ↓ 避開 |
| 60-80 EeV | 8 | 0% | 29% | ↓ 避開 |
| 80-100 EeV | 59 | **45.8%** | 29% | **↑ p=0.005** 🟢 |
| 100-130 EeV | 27 | 33.3% | 29% | ↑ |
| 130-150 EeV | 5 | 40% | 29% | ↑ |
| 150-200 EeV | 4 | **75%** | 29% | **↑ 顯著** 🟢 |

**統計合併：** Fisher 6 bins p=0.0040 (2.66σ)；**能量加權 Fisher p=0.000033 (3.99σ)** 🟢🟢

**物理：** 低能量粒子被散射（睇唔到晶格），高能量粒子直接追蹤晶格結構 — 晶格效應隨能量放大，同 GZK=Nyquist 一致。

### 2.6 星系團節點核心真空 🟢 (3.43σ)

4 目錄（PSZ1/PSZ2/MCXC/Abell）Fisher 合併 3.43σ：星系團避開節點核心 — 同 LRD 聚集形成雙重對稱性分裂（3.6σ，詳見 little_red_dots 項目）。

---

## 3. 小紅點 — 已獨立 (2026-09-13 分家)

> **⚠️ 2026-09-13 起，小紅點 (LRD) 已分出做獨立項目，本記錄唔再包含其推導。**
> 完整內容（問題記錄 + 時序索引 + 13 個 records + 10 個 scripts + 獨立核對 50/50 + master 45/45）：
> **`main_problems/p11_little_red_dots/`**

---

## 4. 已確認發現 (UHECR 主體, 2026-08-16)

1. **GZK = Nyquist 閉合** — E_GZK = hc/(L_P·φ⁴⁴) = 4.891×10¹⁹ eV (2.18% vs 觀測)
2. **Oh-My-God 上限閉合** — E_max = 4φ·E_GZK = 3.166×10²⁰ eV (1.08% vs 觀測)
3. **E_max/E_GZK = 4φ = 6.472** — 結構比 vs 觀測 6.40 (1.1%)
4. **Auger 各向異性** — 能量加權 Fisher **3.99σ**（6 能量層，高能段全線 over MC）🟢
5. **星系團節點核心真空** — 4 目錄 Fisher **3.43σ**（PSZ1/PSZ2/MCXC/Abell）🟢
6. **雙重對稱性分裂** — 星系團避開↔LRD 聚集，Fisher 合併 **3.6σ** 🟢🟢（LRD 側見 little_red_dots）
7. **拍頻不可觀測性** — T_beat = 3330× 宇宙年齡，靜態效應 ✅

> LRD 側發現（質量閉合、N(z)、紅化、環境、投影、RG 流、E_strain 全譜量化等）全部記錄喺
> `main_problems/p11_little_red_dots/records/`。

## 5. 開放問題 (UHECR 主體)

| 問題 | 優先級 | 狀態 | 需要嘅數據 |
|:-----|:------:|:----:|:----------|
| Auger 各向異性聯合檢驗 | 高 | 🟡 **撤回**（3.99σ df 錯配; 更正 2.14σ; LEE 未過, 2026-11-12） | 已公開數據 (109 events) |
| 星系團節點核心真空 | 高 | 🟡 **LEE 後 2.10σ**（Fisher4/5）; **DESI 3.0° 4.18σ 事前指定** = 最強獨立腿 | 已公開數據 (PSZ1/PSZ2/MCXC/Abell/CluMPR) |
| 路線 1: CMB 偏振宇稱違反 | 中 | ✅ **已預註冊** (32 邊 edge-band mask 凍結, docs/09) | CMB-S4 / SO 偏振數據 |
| 路線 2: DESI 星系團確認 | 中 | ✅ **已執行 2026-10-17** (CluMPR 5th; LEE 2.10σ / DESI 4.18σ; ⚠ 非 DR2 光譜, docs/08) | — |
| 路線 3: 盲測 | 中 | ✅ **第一輪 2026-10-17** (P0-P2 全中, N=4<20; 功效表已修正, docs/08) | AugerPrime N≥20 |
| 路線 4: Euclid 60 節點 | 中 | 🟡 **DR1-F 已發佈 (11-12) 但只 4.61% 天空** → E[nodes]=2.76; 里程碑改 DR1 Complete/DR4 (docs/11) | 目錄載入 / DR1 Complete 2027-06 |
| 雙重對稱 3.6σ 組合值 | 中 | ✅ **已結算 LEE 後 2.44σ** (scripts/23) | — |
| P9′: 節點級 UHECR 源模型 | 高 | 🟡 等 AugerPrime (>5σ, 2035) | AugerPrime |
| UHECR-晶格殘餘開放問題 | — | → 全部 LRD 側已移交 little_red_dots | — |

## 6. 檔案清單 (2026-09-27 重驗後)

| 檔案 | 內容 |
|:-----|:-----|
| `01_problem_record.md` | 本文件 — UHECR 主體 + 分家指標 |
| `docs/04_master_summary.md` | 晶體應力 master 總結（含 LRD 章節 — 歷史保留，指向獨立項目）|
| `docs/06_gemini_insight_analysis.md` | Gemini 外部對照分析 |
| `docs/07_o169_correction_reverify.md` | O169 伸長律修正點重驗 (#17) |
| `docs/08_routes_2_3_execution.md` | 路線 2+3 執行記錄 (2026-10-17) |
| `docs/09_routes_1_4_preregistration.md` | 路線 1+4 預註冊 (2026-10-17) |
| `scripts/00_master_verification.py` | 舊綜合驗證 T1-T45（08-16 版；uhecrs 分拆後已不可直接運行，歷史保留，不修改）|
| `scripts/01_doc_consistency_check.py` | 舊文檔一致性檢查（指向舊 records/ 佈局；歷史保留，不修改）|
| `scripts/10_reverify_energy.py` | **重驗**: UHECR 能量尺度 (8/8) |
| `scripts/11_reverify_anisotropy.py` | **重驗**: Auger 各向異性 (全部一致) |
| `scripts/12_reverify_cluster_vacuum.py` | **重驗**: 星系團節點真空 (4 目錄重新下載，全部一致) |
| `scripts/13_reverify_lrd_spectral.py` | **重驗**: 譜結構 + LRD 標度 (18/18) |
| `scripts/14_reverify_predictions.py` | **重驗**: 偏振/GRB/盲測 (7/9 — 盲測功效表不自洽 🟡) |
| `scripts/15_reverify_all.py` | **重驗主控** (一鍵跑晒) |
| `scripts/16_reverify_doc_consistency.py` | **重驗**: 文檔一致性 (docs/) |
| `scripts/17_desi_dr2_vacuum.py` | **執行**: DESI 第 5 重 (2026-10-17; Phase A/B/C, Fisher5) |
| `scripts/18_blind_test_execute.py` | **執行**: 盲測第一輪 + 功效修正 (2026-10-17) |
| `scripts/19_edge_band_prereg.py` | **執行**: 路線 1 edge-band 預註冊 (2026-10-17) |
| `scripts/20_reaudit_statistics.py` | **審計**: P12 handoff 驗收 + 統計構造 re-audit + LEE (2026-11-12) |
| `scripts/21_run_chain.py` | **驅動器**: 全鏈覆蓋 (00/01 歷史排除; 2026-11-12) |
| `scripts/l2_independent_verify.py` | **L2**: 獨立重推導 (§2.4; 8/8) |
| `scripts/l3_doc_crosscheck.py` | **L3**: 文檔交叉核 (§2.4; 12/12) |
| `docs/10_audit_verify_20261112.md` | audit-verify 報告 (2026-11-12) |
| `docs/11_residual_20261114.md` | 殘留攻堅: Euclid DR1 路線 4 + 雙重對稱重算 (2026-11-14) |
| `scripts/22_euclid_dr1_route4.py` | Euclid DR1 footprint/功率判定 (2026-11-14) |
| `scripts/23_dual_symmetry_recompute.py` | 雙重對稱 Fisher 精確重算 (2026-11-14) |
| `final_result.md` | 結論摘要 (RESULT_TEMPLATE 格式) |

> `records/` 已於 2026-09-27 更名為 `docs/`。
> UHECR 詳細檔案（scripts 01-21、data/、records/）已於 2026-09-27 分拆為獨立項目
> `main_problems/p12_uhecrs/`；LRD 已於 2026-09-13 分拆為 `main_problems/p11_little_red_dots/`。

---

## 7. 推導時序索引 (2026-09-13 重寫 — crystal_stress 主體)

### 階段 A — 初版推導 (2026-08-16)

| 序 | script | 產出 | 內容 | 結果 |
|:-:|:-------|:-----|:-----|:----:|
| A1 | 01-02 | 01 §2.2-2.3 | GZK=Nyquist 閉合 2.18% + Oh-My-God 1.08% | 🟢 |
| A2 | 03-07, 21 | 01 §2.5 | Auger 各向異性 6 能量層, 能量加權 3.99σ | 🟢🟢 |
| A3 | 10-17 | 01 §2.6 | 星系團節點核心真空 4 目錄 3.43σ | 🟢 |
| A4 | (routing) | 01 §2.5 | 雙重對稱性分裂 3.6σ (星系團避開 ↔ LRD 聚集) | 🟢🟢 |

### 階段 B — 小紅點定量八輪 (2026-09-09) → 已獨立

> B1-B11 全部 LRD 推導（scripts 11-20, records 05-13）已移交
> **`../p11_little_red_dots/records/01_problem_record.md`** §一 時序索引。

### 階段 C — 收尾審計 (2026-09-09~13)

| 序 | script | 產出 | 內容 | 結果 |
|:-:|:-------|:-----|:-----|:----:|
| C1 | 00_master_verification | 04 §驗證 | 綜合驗證 T1-T45 | **45/45 PASS** |
| C2 | (LRD 獨立核對) | little_red_dots 01 | 獨立核對 records 02-13 | **50/50 PASS** (LRD 項目) |
| C3 | — | 本文件 §7 | 2026-09-13 分家: LRD 獨立, 本記錄重寫為 UHECR 主體 | ✅ |

### 階段 D — 全量重驗 (2026-09-27)

| 序 | script | 產出 | 內容 | 結果 |
|:-:|:-------|:-----|:-----|:----:|
| D1 | 10_reverify_energy | 01_problem_record.md §2.1-2.4 | 能量尺度重算 (GZK/E_max/ratio/敏感度) | **8/8** 🟢 |
| D2 | 11_reverify_anisotropy | 01_problem_record.md §2.5 | Auger 109 事件 6 層 MC + Fisher | **全部一致** 🟢 |
| D3 | 12_reverify_cluster_vacuum | 01_problem_record.md §2.6 | 4 目錄 (重新下載) 真空掃描 + Fisher4 | **全部一致** 🟢 |
| D4 | 13_reverify_lrd_spectral | docs/04 LRD 段 | γ 譜 / η / C / M₄M₀ / RG / E_strain | **18/18** 🟢 |
| D5 | 14_reverify_predictions | docs/03 §7 | 偏振 α / GRB / 盲測功效 | **7/9** 🟡 (盲測功效表不自洽) |
| D6 | 02_o169_correction_reverify | docs/07 | O169 伸長律修正 (#17) | **6/6** 🟢 |
| D7 | 15_reverify_all | 主控 | 一鍵跑晒 | 5/6 劇本全綠 |

> 重驗期間: `records/` → `docs/` 更名；UHECR 分拆為 `uhecrs/` 獨立項目；舊 scripts 00/01 保持原狀 (歷史)。

**時序完整性聲明：** UHECR 主體推導（2026-08-16）保持原狀冇改寫；小紅點部分 2026-09-13 分家
（§3/§4-8~12/§6 改為指標，原推導內容喺 little_red_dots 項目完整保留）；2026-09-27 全量重驗
（階段 D）只加新 script + 新 doc，冇回溯污染舊結論；舊結論數字全部經重算確認一致。

### 階段 E — 路線 2+3 執行 + 路線 1/4 預註冊 (2026-10-17)

| 序 | script | 產出 | 內容 | 結果 |
|:-:|:-------|:-----|:-----|:----:|
| E1 | 17_desi_dr2_vacuum | docs/08 | DESI 第 5 重 (CluMPR 2024, 298,487 團; Phase A/B/C) | Fisher5 naive 4.69σ |
| E2 | 18_blind_test_execute | docs/08 | 盲測第一輪 (4×E>150 EeV) + 功效表修正 | P0-P2 全中, N=4<20 |
| E3 | 19_edge_band_prereg | docs/09 | 32 阻挫邊 edge-band mask 凍結 (Nside 128, r=2.0°) | ✅ 8.73% 天空; 邊等長 26.09° |

### 階段 F — audit-verify (2026-11-12)

| 序 | script | 產出 | 內容 | 結果 |
|:-:|:-------|:-----|:-----|:----:|
| F1 | 20_reaudit_statistics | docs/10 + data/reaudit_statistics_20261112.json | P12 handoff 逐條驗收 + 原配置復現 + LEE | ✅ 全條證實 (1.86/2.14σ; LEE 2.10σ; DESI 4.18σ) |
| F2 | 21_run_chain | data/run_chain_summary.json | 全鏈 driver (修 15 覆蓋 gap) | 見 §10 |

> 2026-11-12: P12 全鏈審計 handoff (11-07) 吸納 — 8 份文檔 append 修正附註；統計構造撤回 (2.66/3.99σ)；
> Fisher4/5 LEE 後 2.10σ；DESI 3.0° 4.18σ 最強獨立腿。原文保留，詳 docs/10。

---

## ⚠️ 重驗註記 (2026-09-27) — 全量重算

> 因資料夾兩個月未更新，在 IDCM v10.0 框架下重新驗證本文件所有公式。
> 新劇本: `scripts/10-15_reverify_*.py`（舊 scripts 00/01 保持不變）。主控 `scripts/15_reverify_all.py`。

### 逐條裁決

| § | 公式/結果 | 文檔值 | 重算 | 裁決 |
|:-:|:---------|:-------|:-----|:----:|
| 1.2 | 結構常數 φ/φ⁻¹/ε/κ | — | 一致 | 🟢 |
| 2.2 | E_GZK = hc/(L_P·φ⁴⁴) | 4.891e19 eV (2.18%) | 4.8910e19 (2.18%) | 🟢 一致 |
| 2.3 | E_max = 4φ·E_GZK | 3.166e20 eV (1.08%) | 3.1655e20 (1.08%) | 🟢 一致 |
| 2.4 | E_max/E_GZK = 4φ | 6.472136 | 6.472136 | 🟢 一致 |
| 2.4 | 指數 44 唯一命中 | ±0.5 步 23%+ | 最優=44 | 🟢 一致 |
| 2.5 | Auger 6 層 Fisher | p=0.00395 (2.66σ) | p=0.003953 (2.656σ) | 🟢 一致 |
| 2.5 | 能量加權 Fisher | p=0.000033 (3.99σ) | p=3.269e-5 (3.99σ) | 🟡 可重現但方法 ad hoc (見下) |
| 2.6 | 4 目錄真空 Fisher | p=0.0003 (3.43σ) | p=0.000300 (3.43σ) | 🟢 一致 |

### 需要修正/標註之點

1. **§2.5「能量加權 Fisher 3.99σ」方法學 🟡** — 舊法 (script 21) 用 w_i=√(E_mid/E_min) 加權 −2Σw·ln p，再以 χ²(2k) 取 p，**加權 Fisher 非標準統計量**，df 選擇係 ad hoc。數值可精確重現，但 3.99σ 應標為「方法依賴」而非硬結果。標準 Fisher (2.66σ) 為保守可信值。

2. **§6/§7 路徑過時** — `records/` → `docs/`；`uhecrs/` 已分拆為獨立項目（本文件所引 UHECR 數據/腳本現喺 `main_problems/p12_uhecrs/`）。已於 §6/§7 更正。

3. **檔案清單驗證數** — 舊 §6 列 `scripts/00_master_verification.py` (45/45)，與 `final_result.md` 舊寫 37/37 不一致；已統一為 45/45。

### 已修正
- §6 檔案清單: docs/ 更名 + 重驗 scripts 加入 + uhecrs 分拆註明
- §7 時序索引: 新增「階段 D — 全量重驗 (2026-09-27)」
- §2.5 加方法學 🟡 註 (見上)

*重驗 · IDCM v10.0 · 2026-09-27*

---

## ⚠️ 統計修正附註（2026-11-12，audit-verify）

> 本文件所引 2.66σ／3.99σ／3.43σ／Fisher4／Fisher5 之數值，按 P12 全鏈審計（2026-11-07）＋ P5 re-audit
> `scripts/20_reaudit_statistics.py`（`data/reaudit_statistics_20261112.json`）修正如下：

| 原引 | 狀態 | 正確值（本 O 重算） | P12 審計 |
|:--|:--|:--|:--|
| 「Fisher 2.66σ」混向合併 | 🔴 撤回 | empirical p=.0314（z=1.86σ, 8°） | .0308（1.87σ） |
| 「能量加權 Fisher 3.99σ」 | 🔴 撤回（df 錯配） | empirical p=.0162（z=2.14σ, 8°） | .0152（2.17σ） |
| 「Fisher4 3.43σ」 | 🟡 LEE 後降級 | naive 3.31σ；族寬 p=.0178（**2.10σ**） | 3.451σ；2.33σ |
| 「Fisher5 4.69σ」 | 🟡 LEE 後降級 | naive 5.04σ；同族 **2.10σ** | 5.153σ；2.33σ |
| DESI 3.0°（事前指定） | 🟢 最強獨立腿 | p_exact=1.47e-5（**4.18σ**） | 1.242e-5（4.22σ） |
| obs 88/134/140 @4.5° | 🟢 無漂移 | 精確一致 | 一致 |

- 統計構造原因：① 每 bin 按觀測方向選尾（p_hi/p_lo）→ 合併式無單一假設；② 加權 χ² 之和 null 非 χ²₁₂；
  ③ 各目錄 12 半徑取最顯著 → 未校正 look-elsewhere。全部 MC noise 內與 P12 審計獨立吻合。
- 受影響下游：P11（LRD「3.43σ / 雙重對稱」）— P12 已於 2026-11-07 handoff（register 有記錄），非本 O 處理。
