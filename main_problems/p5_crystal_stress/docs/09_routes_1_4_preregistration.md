# 路線 1 + 4 預註冊 (2026-10-17)

> ⚠️ **驗證修正附註 2026-11-12**（P12→P5 register handoff 2026-11-07 吸收 + 本 O re-audit `scripts/20`）:
> ① 混向 Fisher「2.66σ」**撤回**（post-hoc 選尾，無單一假設）→ empirical p=.0314（1.86σ）
> ② 能量加權 Fisher「3.99σ」**撤回**（χ²_w 用 df=12 錯配）→ empirical p=.0162（2.14σ）
> ③ Fisher4「3.43σ」naive 數值正確（重算 3.31σ）但**無半徑 LEE** → 族寬（4 目錄×12 半徑）p=.0178（**2.10σ**）
> ④ Fisher5「4.69σ」同缺 LEE → 同族 **2.10σ**；**DESI 3.0° 事前指定 p_exact=1.47e-5（4.18σ）= 最強獨立腿**
> ⑤ 數據鏈無漂移（obs 88/134/140 @4.5° 精確 = reverify）
> 詳：`docs/10_audit_verify_20261112.md` + `../p12_uhecrs/docs/08_script_chain_audit.md`。原文保留（記錄當時認知）。

> 本文件記錄剩餘兩條路線嘅**預註冊**：測試規格已凍結、等外部數據。
> 全部由既有結構推導 (零新常數)；冇執行所需數據之前唔會動手。

---

## 路線 1 — CMB 偏振宇稱違反: edge-band 預註冊 ✅

**預言** (p12 data/polarization_parity.json): 偏振旋轉 ~**1e-5 rad**,
局限喺 32 條阻挫邊 ±2.0° 帶 (Ising 位元 / 相位滑移邊界, O7)。

**證偽條件**: edge bands 冇偏振異常 (旋轉統計 = control) ⟹ 證偽。

### 預註冊產物 (scripts/19_edge_band_prereg.py)

| 項 | 值 |
|:---|:---|
| 邊源 | `../p4_cmb_cold_spot/data/frustration_edges.txt` (32 邊, 端點 RA/Dec 已知) |
| 網格 | Nside=128 (~0.46°/px), **凍結** |
| band 半徑 | **r_band = 2.0°** (凍結; 對應節點核心真空最佳尺度 ~2.5°) |
| control | 離所有邊/節點 > 5°, area-matched (seed 20261017, 抽至同 band 面積) |
| band 覆蓋 | **8.73% 天空** = 17,162 px; 每邊 ~112.5 deg² |
| ML 發現 | ★ **32 條阻挫邊全部等長 26.09°** (規則 A5 結構) |
| 檔 | `data/edge_band_mask_20261017.json` (規格+端點) + `.npz` (band/control mask) |

### 敏感度 / 狀態
- CMB-S4 0.01° ≈ 1.7e-4 rad — 預言 1e-5 rad 需 32 邊 stacking (p12 json).
- 現有 Planck 偏振數據 noise 遠超預言 ⇒ 而家執行只會得 noise 主導 null (道德上唔算測試).
- 🔴 **等 CMB-S4 (2029+) / SO (2027+) — mask 已凍結, 數據到埗即測**.

---

## 路線 4 — Euclid 寬場 60 節點位置檢驗 🔴

> 原「待裁決」歸屬問題 (P5 vs cold-spot O-series): 60 節點 = A5 crystal nodes,
> 係 **P5 核心物件** → 本路線歸屬 P5；cold-spot O-series lineage 以 cross-ref 註記。
> 最終確認留用戶。

### 目標
60 A₅ 節點位置嘅星系團核心真空 (同 DESI 5th 一樣嘅檢驗) — **目標 5σ** (Euclid 星系團目錄)。

### 數據時間線 (2026-10-17 調查)
- **Euclid Q1 (2025-03)**: ~98 deg² — 太細, 覆蓋唔到 60 節點統計
- **Euclid DR1 Foundation: 2026-11-12** (還有 ~4 週)
- Euclid DR1 Complete: mid-2027; DR4: 2029-03

### 測試規格 (預註冊, script 17 machinery 直接重用)
1. 輸入: Euclid DR1 cluster catalog (RA/Dec; Q1 已示範 cluster workflow)
2. null: **scramble RA, keep dec** (footprint-safe — Euclid 亦係部分天區)
3. radii 掃描 2.5-8.5° (同 DESI), best z / clamp p
4. Fisher 合併: 5 目錄 + Euclid → **Fisher6** (target >5σ)
5. 對照: DESI CluMPR (2026-10-17 已做) + 4 舊目錄

### 狀態
🔴 等 Euclid DR1 (2026-11-12) — 規格就緒, 數據到埗即跑 (script 17 同款)。

> ⚠️ **2026-11-14 更新（DR1 已發佈，但不足）**: DR1-Foundation 於 11-12 發佈（1,900 deg²、~900M 星系），
> 但 **1,900/41,253 = 4.61% 天空 ⟹ 60 節點期望只有 2.76 個 (P(0)=6.3%)** ⇒ **全 60 節點聲稱不可測**。
> 里程碑改：**DR1 Complete (2027-06-16，高階 clustering)** / **DR4 wide (14,000 deg² → E[nodes]=20.4)**；
> DR1-F 只可做**單節點 pilot**（4.5° cap ≈ 3.0e7 星系；測 2.7% deficit @5σ 只需 34,294 星系）— 等目錄載入（IRSA 稱數週）。
> 首日存取實測：TAP 表存在但 TOP 2 query 90–120s timeout；async job >2min → abort。
> 詳 `docs/11_residual_20261114.md`。

---

## 總結 (2026-10-17 全部路線狀態)

| 路線 | 狀態 | 下一步 |
|:---|:---|:---|
| 1 CMB 偏振宇稱 | ✅ 預註冊 (mask 凍結) | 🔴 CMB-S4/SO 數據 |
| 2 DESI 第 5 重 | ✅ 已執行 (Fisher5=4.69σ) | — |
| 3 盲測 | ✅ 第一輪 (P0-P2 全中, N<20) | 🔴 AugerPrime N≥20 |
| 4 Euclid 60 節點 | ✅ 預註冊 (規格凍結) | 🟡 DR1 已到但不足 (4.61% sky → 2.76 節點); 等 DR1 Complete/DR4 |
| P9′ 節點源模型 | 🔴 | 🔴 AugerPrime >5σ (2035) |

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
