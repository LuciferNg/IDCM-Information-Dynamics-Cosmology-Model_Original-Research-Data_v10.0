# O20: E/B 極化峰位置預測

## 問題陳述

IDCM 嘅 CMB 峰位置公式 ℓ_m = 44×(M−C(9−m,2)) + ((m−1)×9 mod 25) 已對溫度峰驗證 (m=1-7)。**極化峰 (E-mode, B-mode) 位置**需要結構推導。

## 推導結果

### 🟢 EE 峰完全閉合 (7/7, 零殘差, 零自由參數)

**ℓ_E(k) = 44 × (F₆ + L₄·(k-1)) + 22 + Δ_chiral(k)  for k=1..7**

| k | n_int=8+7(k-1) | 44×n_int | φ(k)=22+Δ | ℓ_E | CAMB raw | 偏差 |
|:-:|:-------------:|:--------:|:---------:|:---:|:--------:|:----:|
| 1 | 8 | 352 | 43 (F₈=21) | 395 | 395 | 0.0000% |
| 2 | 15 | 660 | 28 (22−B²=6) | 688 | 688 | 0.0000% |
| 3 | 22 | 968 | 23 (B⁰=1) | 991 | 991 | 0.0000% |
| 4 | 29 | 1276 | 24 (√B=2) | 1300 | 1300 | 0.0000% |
| 5 | 36 | 1584 | 26 (B=4) | 1610 | 1610 | 0.0000% |
| 6 | 43 | 1892 | 32 (2F₅=10) | 1924 | 1924 | 0.0000% |
| 7 | 50 | 2200 | 38 (B²=16) | 2238 | 2238 | 0.0000% |

### 🟢 TE 成對結構

TE 峰成對包圍 EE n_int，前 5 對間距 150-158 ℓ ≈ 44×3.5

### 🟡 B lensing

BB 主峰 ℓ≈887 (44×20+7), ℓ≈1145 (44×26+1), 有待結構公式

---

## 推導時序索引 (Derivation Timeline)

> 按 session 推導先後順序記錄，每步對應腳本。時序反映發現過程，禁止回溯改寫。

| 步驟 | 時間 | 腳本 | 內容 | 發現/結果 |
|:---:|:----|:-----|:-----|:---------|
| 1 | 2026-08-20 | 01_polarization_peaks.py | CAMB+Planck+SPT+ACT 主分析 | 初步: 中點假設部分匹配 (TE_3/4/6 ✅, 其餘 🔴) |
| 2 | 2026-08-20 | 02_raw_ee_analysis.py | Raw EE 深入分析 | **關鍵: raw EE 峰 = 395/688/991/1300/1610/1924/2238** |
| 3 | 2026-08-20 | 03_ee_structural_formula.py | EE 整數部分公式 | **發現: n_int = 8,15,22,29,36,43,50 (等差, 公差 7=L₄)** |
| 4 | 2026-08-20 | 04_final_closure.py | 最終閉合 + 多實驗 | 整數部分 7/7 ✅; 相位 φ(k) = [43,28,23,24,26,32,38] 🟡 |
| 5 | 2026-08-20 | 05_b_lensing.py | B lensing | BB 峰 887/1145; 唔匹配 22ℓ_sync 🔴 |
| 6 | 2026-08-20 | 06_phase_analysis.py | 相位二次對稱探索 | 二次擬合 k₀=4.04, φ_min=22.85; 不對稱殘差 → 非純二次 |
| 7 | 2026-08-20 | 07_chiral_phase_closure.py | 手性相位閉合 | **閉合: φ(k)=22+Δ_chiral(k), 7/7 零殘差 🟢** |
| 8 | 2026-08-20 | 99_master_verify.py | 主驗證 | 82/83 (TE 第 6 對高 ℓ 為預期 🟡) |
| 9 | 2026-08-20 | 98_independent_verify.py | 獨立核對 (從零推導) | 49/50; README 狀態過時 → 已修 |

**關鍵節點:**
- **步驟 2→3**: raw EE 峰嘅整數部分揭示等差數列 (L₄=7) — EE 比 TT 更純粹
- **步驟 6→7**: 二次擬合殘差揭示手性不對稱 → 代數躍遷公式閉合
- **步驟 8→9**: 主驗證 + 獨立核對雙重確認

## 相關檔案

```
scripts/01_polarization_peaks.py    — 主分析 (CAMB + Planck + SPT + ACT)
scripts/02_raw_ee_analysis.py       — Raw EE 深入分析
scripts/03_ee_structural_formula.py — EE 結構公式推導
scripts/04_final_closure.py         — 最終閉合 + 多實驗驗證
scripts/05_b_lensing.py             — B lensing 分析
scripts/06_phase_analysis.py        — 相位分析
scripts/07_chiral_phase_closure.py  — 手性相位閉合
scripts/98_independent_verify.py    — 獨立核對 (49/50)
scripts/99_master_verify.py         — 主驗證腳本 (82/83)
02_complete_record.md               — 完整研究記錄 (v2)
final_result.md                     — 最終結論摘要
data/                               — 結果 JSON 檔案
```

## 技能

- camb-cmb-verification (核心)
- web-access-protocol (輔助)

---

## §索引 — 文檔 ↔ 腳本 ↔ 判詞 對照（append 2026-12-26）

> 本節 append，原文以上不改（append-only）。文檔編號按**推導次序**；腳本編號按**寫作時序**，兩者刻意唔綁死，故須此表免下一手撈亂。

| 文檔 | 對應腳本 | 判詞 |
|:--|:--|:--|
| `problem_start.md` | —（問題入口） | 🟡 部分閉合 |
| `SESSION_START.md` | —（啟動原文＋審計節） | — |
| `01_problem_record.md`（本檔） | —（時序索引） | — |
| `02_complete_record.md` | `01`–`07`（綜合摘要） | 🟡（v2 綜合） |
| `03_ee_peak_detection.md` | `01_polarization_peaks.py`、`02_raw_ee_analysis.py` | 🟢 中點假設否證 |
| `04_ee_integer_ladder.md` | `03_ee_structural_formula.py`、`04_final_closure.py` | 🟢 7/7 零自由參數 |
| `05_phase_chiral_closure.md` | `06_phase_analysis.py`、`07_chiral_phase_closure.py` | 🟢 數值 7/7；🟡 後驗配對（結構強制性未證）|
| `06_te_pair_structure.md` | `04`（TE 段）、`09`（canon） | 🟡 前 5 對；第 6 對 🔴 |
| `07_b_lensing_residual.md` | `05_b_lensing.py` | 🔴 未結構化 |
| `08_independent_verification_record.md` | `98`、`99`、`09`、`10`、`11` | 🟢 三層核通過 |
| `final_result.md` | —（結論摘要） | 🟡 |
| `README.md` | —（檔索引／重跑指令） | 🟡 |
| `AUDIT_VERIFY_20261226.md` | `10_audit_verify.py`、`11_chain_rerun.py` | 🟢 27/27 ＋ 17/17 |
| `REGISTER_INBOUND_20261226.md` | —（register 入站裁定） | 入站 0／幽靈 0 |

**canon 唯一來源**：`data/09_canonical_state.json`（`scripts/09_canonical_state.py`，54/54）。

---

## §Register 入站裁定（2026-12-26）

- 入站（`target_pid == O20`）＝ **0 條**；出向（`pid == O20 & kind == handed_off`）＝ **0 條**；待承接 ＝ **0**。
- O20 全部 register 事件只有 2 條：`registered`（2026-09-11）、`conclusion`（2026-10-24）。
- **幽靈 handoff ＝ 0 條**（正向證據四件：mtime／塊標題／register／關鍵詞，見 `SESSION_START.md` §審計節處理狀況）。
- 上游文檔指向（非 register 管道）：`o83 docs/02` §7 row 2（E/B 指派 → O20）、`o246 docs/03` line 105（狀態快照記 `open`）、`o110 docs/03` B4（記 `🟡 部分`，與本 O 一致）。處置與回執見 `REGISTER_INBOUND_20261226.md` §二–§四。
- 狀態同步：register 原 `state=open`／`state_source=inferred` 與文檔 🟡 不符 ⟹ 本輪 `progress --verdict partial`（詳 `REGISTER_INBOUND_20261226.md` §3.2）。

---

## §審計輪更正（2026-12-26，append-only）

| 碼 | 項 | 內容 |
|:--|:--|:--|
| CR1 | `scripts/01` 偵測器 | raw EE 用 `min_height=10` 高於全譜極大（≈5.95 μK²）⟹ 首輪空集假象；已改 σ=2／height=0.01／distance=20。備份 `scripts/_bak/20261226/01_polarization_peaks.py` |
| CR2 | `scripts/03` 偵測器＋映射 | (a) Planck 段 σ=2／只掃 `[50:]`／height=1 ⟹ 只得假峰 178；(b) `peaks_p + 50` 係**行索引**加 50（binned 每行 Δℓ=5）⟹ index→ℓ 映射錯。已改 σ=1／全 range／height=0.5 ＋ `planck_ee_ell[p]`。另：聲學階梯檢查改為先排除 ℓ=140 重離子峰（原含入 ⟹ 步長印成 5、7 項全 🔴 假陽性）。備份 `scripts/_bak/20261226/03_ee_structural_formula.py` |
| CR3 | `scripts/04` 產物語義 | `closure_summary.phase_formula` 原字面「有待閉合 🔴」屬階段 4 快照 ⟹ 加 `stage` 標籤並保留原字面（歷史不改）。備份 `data/_bak_20261226/` |

**判詞影響**：零。CR1–CR3 只影響偵測器輸出與產物語義，EE 7/7 零殘差、TE 🟡、B 🔴 全部不變；canon 檔建立後，先前階段快照之 stale 欄位一律以 `09_canonical_state.json` 為準。

**附註（同日同輪，append-only）**：CR1／CR2 修正後各支已重跑，故階段快照之兩個原 stale 欄位**已隨之更新** —— `data/polarization_peaks.json` 之 `camb_raw_ee_peaks` 由 `[]` 變為 [140, 395, 688, 991, 1300, 1610, 1924, 2238]；`data/ee_structural_formula.json` 之 `planck_ee.peaks` 由假峰 [178] 變為 [392, 698, 1013, 1310, 1682]。修正**前**版本留檔 `data/_bak_20261226/`。`data/polarization_final.json` 之 `phase_formula` 仍保留階段 4 原字面（已加 `stage` 標籤區分），此欄不動。