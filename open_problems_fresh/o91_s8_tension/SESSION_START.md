# O91 — SESSION START (O169 修正交回專用, 2026-09-15 建立)

---

## ⚠️ O169 修正點 (2026-09-15) — 待本 O 重驗

**修正點** (上游 O169):

- 伸長定律 `E = 1 + 2φ⁻¹ℓ` **已證偽** (DESI DR2 D_M×6 排除 4.88σ) → `E(ℓ) = ℓ + 1.11911398` (= ⟨γ⟩_odd/2·ℓ + 1/⟨v_g⟩_{1..22}); `δ(ℓ) = −φ⁻³(ℓ−1/2)`, `C = 1−2φ⁻¹ = −(√5−2)`

**問題** (本 O 受影響點):

- `scripts/03_distance_effect.py:6,41`, `scripts/04_cmb_normalization.py:73,78`
- `scripts/07_s8_resolution.py:28`, `scripts/08_final_argument.py:21,69,79-80`, `scripts/09_final_verification.py:47`, `scripts/10_pantheon_verify.py:9,36`
- `docs/04_restart.md:19`
- 全部 scripts: `C_DELAY = −0.1697` → 新 δ 形
- S8 距離效應重算; CMB normalization 重算 (ℓ* 附近 E 由 7.245 → 6.171)

**狀態**: [ ] 未重驗
> 只加註, 未改本 O 結論檔 (01_problem_record.md / docs/ / final_result.md); 重驗後由本 O 自行寫入。


---

## ★ 全樹路徑衛生審計註記（2026-10-02，append-only）

> 由 skill `script-chain-reproducibility` 全鏈核對器（`path_hygiene_scan.py`）全樹掃描建立——
> **2026-10-02 首次**。**本節唔改動上方任何內容。**
>
> ⚠️ 本節係**工具層審計**（產物路徑衛生），**唔屬本 O 推導**；亦冇對本 O 任何結論作出判定。
> 完整報告：`path_hygiene_audit_20261002/REPORT.md`

### 〇. 一句話

本目錄命中 **3 個 ghost-tree call site**。

### 一. 命中清單

#### ⚠️ ghost tree 依赖

| # | 檔案:行 | 讀取目標（ghost tree 內）|
|:--|:--|:--|
| 1 | `o91_s8_tension/scripts/10_pantheon_verify.py:54` | `open_problems_fresh/o76_z_redshift_translation/data/pantheon/Pantheon+SH0ES.dat` |
| 2 | `o91_s8_tension/scripts/10_pantheon_verify.py:58` | `open_problems_fresh/o76_z_redshift_translation/data/pantheon/Pantheon+SH0ES.dat` |
| 3 | `o91_s8_tension/scripts/10_pantheon_verify.py:68` | `open_problems_fresh/o76_z_redshift_translation/data/pantheon/Pantheon+SH0ES_STAT+SYS.cov` |

### 二. 處置（別 O 執行；本節只記移交）

```
⚠️ ghost tree 依赖：3 個 call site 讀 `/home/wsl/Projects/IDCM/IDCM-v10.0/`。
   ① 把所需檔搬入本 O `data/`（或記明「唯讀外部輸入」）
   ② `BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))` ＋ 相對路徑
   ③ 風險（已量化）：ghost tree 係 2026-09-08 副本（全樹 288K）。全樹 301 個 call site 分類：
      ① 69 個目標仍存在（讀嘅係**陳舊副本**）；② 231 個目標已失踪但同相對路徑在 repo 存在
      （⟹ **改一行即可，零資料損失**）；③ 1 個 repo 內完全冇。逐 O 對照表 → 同報告目錄 `ghost_dispatch.md`
```

> ⚠️ 依據 `idcm-closeout` §8.1：跨 O 問題**只登記移交，唔准就地修**。本節由**外部審計**寫入，
> 本 O 之 session **有權刪去或改寫本節**（上方內容不受影響）——但如果決定保留，
> 請在 GATE / 下輪 round doc 裏明文記下「已接納 / 已處理」。

---

## §N 狀態快照補正（append-only，2026-12-17）

> 上方 §「O169 修正點 (2026-09-15)」狀態由 `[ ] 未重驗` → **[x] 已重驗**。
> 本節為狀態快照補正，上方內容一字不改。

### 現行狀態

**狀態**: 🟡 部分閉合 —— 幾何閉合；σ₈ 絕對值 / ΔS8 未閉合。

### 檢查總數（本輪）
```
L1  scripts/11 20/20 ｜ scripts/12 7/7 ｜ scripts/13 4/4
L2  l2_independent_verify 30/30（恆等式差 0.0）
L3  l3_doc_crosscheck 45/45（含負控制 N1/N2）
```

### 與第 1 輪快照之落差（逐項）

| 項 | 快照當時 | 現值 | 依據 |
|:---|:---------|:-----|:-----|
| 距離律 E(ℓ) | `1 + 2φ⁻¹ℓ`（+ `C_DELAY=−0.1697`） | `ℓ + 1.1191139820348`（`C = −φ⁻³ = −0.23606798`） | O169 / `docs/06` |
| 光度距離 | `(1+z)^{1−n/p}·D_A` | `(1+z)·D_A`（α = 0） | O76 重裁決 |
| `E(ℓ*)` @ z=1100 | 7.2449862 | **6.1714133588** | `scripts/11` §D |
| Pantheon+ IDCM χ² | 2006.8 | **1989.8935** | `scripts/12` |
| Pantheon+ ΛCDM χ² | 2001.8 | **2001.7890** | `scripts/12` |
| Δ = χ²_ΛCDM − χ²_IDCM | **−5.1**（IDCM 負） | **+11.8955**（IDCM 勝） | `scripts/12` |
| z=0.5–0.7 bin 殘差 | IDCM −0.0050 / ΛCDM −0.0424 | IDCM +0.01562 / ΛCDM −0.04243 | `scripts/12` §7 |
| D_A 比 z=0.2–0.8 | +14% … +76% | **+22.1% … +77.4%** | `scripts/13` §1 |
| Nyquist `D_A/πR` | 0.9990（δ 調出，非獨立） | **0.96322871** | `scripts/11` §E3 |
| S8 張力歸屬 | 🟢 核心閉合（升格） | **🟡 結構論證**（ΔS8 從未合法計算） | `docs/06` §4.3 |
| 四件套 | 缺 `final_result.md`、`README.md` | **已補建** | 見水位 |
| L2 / L3 / audit | 無 | **已建**（30/30、45/45、`99_audit_verify`） | `01_problem_record` §R2.6 |

### 下一手第一動作鏈
1. 讀 `final_result.md`（現行結論 + 否證清單）
2. 需重算任何距離相關數字 ⟹ 用 `E(ℓ) = ℓ + 1.1191139820348`、`D_L = (1+z)D_A`，
   **禁**用 `1+2φ⁻¹ℓ` 或 `C_DELAY = −0.1697`
3. σ₈ 定量 ⟹ 移交 O92（需先建 IDCM P(k)）；勿重推 `final_result.md` §🔴 清單內六條路線
4. 收尾前重跑：`l2_independent_verify.py` → `l3_doc_crosscheck.py` → `99_audit_verify.py`

---

## §N+1 狀態快照補正（append-only，2026-12-17 round 3）

**狀態**: 🟡 部分閉合（未變；但依據已由「sub-grid 缺口」改為「絕對歸一化缺口」）

### 檢查總數（round 3 後）
```
L1  11:20/20 ｜ 12:7/7 ｜ 13:4/4 ｜ 14:12/12 ｜ 15:9/10（具名例外）
L2  l2_independent_verify 34/34 ｜ L3  l3_doc_crosscheck 58/58
```

### 與 §N 快照之落差（逐項）

| 項 | §N 快照 | 現值 | 依據 |
|:---|:--------|:-----|:-----|
| σ₈ 障礙之歸因 | sub-grid 網格（gap 17.4×） | **絕對歸一化**（gap 8.5168×，僅需 1.5452 層） | `docs/07` §1 |
| k 波數 convention | `πn/R_world`（缺 2π） | `2πn/R_world = π/Δs = 0.06694048 Mpc⁻¹` | `scripts/14` A1 |
| 範疇合法方差候選 | — | σ₈ = 0.494413（兩窗外） | `scripts/14` E |
| 歸一化候選族 | — | N_search = 83；窗內值集 1 vs 隨機期望 1.81／1.70 | `scripts/14` E |
| 「IDCM 勝 ΛCDM」 | 未限定基準 | **僅對 Planck 固定參數**；對 best-fit 輸 0.9014 | `scripts/15` C |
| 參數經濟性 | — | ΔAIC +3.0986、ΔBIC +13.9766 | `scripts/15` C |
| 高 z 殘差 | 來源未知 | 系統性 +0.10429（截尾 +0.10596，差 2.3%） | `scripts/15` B |
| jackknife | 未做 | 6/7；剔除 [0,0.1) ⟹ Δ = −8.574 反轉 | `scripts/15` E |

### 下一手第一動作鏈
1. 讀 `final_result.md`（現行結論）與 `docs/07`（round 3 權威）
2. 任何距離計算 ⟹ `E(ℓ) = ℓ + 1.1191139820348`、`D_L = (1+z)D_A`
3. 任何 k 計算 ⟹ `k = 2πn/R_world`（**禁** `πn/R` 或 `n/R`）
4. σ₈ 絕對值 ⟹ 已判 no-go（需 1 外部輸入）；勿重推 `final_result.md` §🔴 清單
5. 收尾前重跑：`l2_independent_verify.py` → `l3_doc_crosscheck.py` → `99_audit_verify.py`
