# O25 — 全鏈 audit-verify 報告（2026-12-26）

> **範圍**: A–F 六層（檔件／重跑／首原理／判詞／register／版式）
> **腳本**: `scripts/24_audit_verify.py`（總審計）、`scripts/25_number_drift_scan.py`（數字溯源）
> **結果**: **AUDIT RESULT 27/27 PASS**（rc=0）｜**數字溯源 untraceable = 0**｜生產支 PASS 總和 **277**（與原輪相同 ⟹ 零漂移）
> **log**: `logs/24_audit_verify_20261226.txt`、`logs/25_number_drift.json`（產物 `data/24_audit_verify.json`、`data/25_number_drift.json`）

---

## 〇、一句話

本輪為**零推導改動輪**：修 4 個 producer 輸出 bug（真斷鏈）、1 個文檔數字捨入錯（已附註更正）、1 個下游判詞降級（ΔE0，O52 VERDICT_C）、1 個路徑衛生遺留（`/tmp` → `data/`）；**全部判詞主線不變**（🟢 已閉合），全鏈 27/27 ＋ 277 PASS。

---

## 一、A 檔件層（7/7 PASS）

| check | 結果 |
|:--|:--|
| A1 編號連續 | **01–25 連續=True**；無編號前置基建支 `rebuild_cache_o3.py`（1 支，符合「非推導編號檔佔位」例外）|
| A2 docstring | 26 支全部有（缺 0）|
| A3 孤兒腳本 | 零文檔引用 = **0** |
| A4 斷鏈引用 | 引用不存在腳本 = **0**（外部工具 5 支白名單：`path_hygiene_scan.py`／`register.py` 等）|
| A5 data producer | 無主 data = **0**（13 個 JSON 全有 producer 或文檔引用）|
| A6 四件套＋入口 | `01_problem_record`／`SESSION_START`／`README`／`final_result`／`problem_start` 缺 **0** |
| A7 推導時序索引 | `01_problem_record.md` 含 22 步時序索引節 ✅ |

**scripts 實體 26 支**: 01–25 推導／驗證鏈 ＋ `rebuild_cache_o3.py`（前置基建）。

---

## 二、B 重跑層（2/2 PASS）

- **B1** 生產支 rc=0 → **rc≠0 = 0**（21 支重跑：01–23 除 `rebuild_cache_o3`／`24`／`25`）
- **B2** 6 支驗證支全部報 PASS 數 → 缺 0
- **生產支 PASS 總和 = 277**（04:167 ＋ 08:69 ＋ 11:9 ＋ 17:10 ＋ 22:7 ＋ 23:15）— **與原輪 277 完全一致**

> 重跑前置：`/tmp/cache_o3` 已由 WSL 清空 ⟹ 先跑 `rebuild_cache_o3.py` 重建 **30 檔** 至 `data/smooth_cache_o3/`（1504 s）。
> 重建後 4.17° SMICA node0 = **−134.19 μK**、node9 = **−106.99**；10° node9 = **−90.34** — 與歷史記錄**逐位一致**。

---

## 三、C 首原理層（8/8 PASS，不讀 producer 輸出）

| check | 獨立重算值 |
|:--|:--|
| C1 τ₁ = 2/3 = 44/66 | 0.666666666666667 = 0.666666666666667 |
| C2 τ₂ = 2×4.17 = 8.34 | vs 紀錄 8.3193，dev 0.25%（捨入後 0.19% 見 03）|
| C3 θ* 解析 = −b/2a | **6.1314** |
| C4 node9 座標 | ICRS (75.2682, −15.2120) → Gal **(214.92, −31.16)** |
| C5 冷區中心距離 | ↔node9 **18.89°**、↔冷斑 **37.67°** |
| C6 Eridanus 排除 | Szapudi **36.8°**、Kovács **29.0°**（皆 >20°）|
| C7 節點間距 | dmin **26.091° @60 對**、±0.5 內 **120 對**、1770 總對 |
| C8 l=3 冷軸最近 node23 | **9.47°** |

---

## 四、D 判詞層（5/5 PASS）

| check | 結果 |
|:--|:--|
| D1 `final_result` 狀態 | 🟢 已閉合（含「ΔE0 子命題 🔴 下游 O52 判否」）|
| D2 ISW→l=3 修正指針 | `05`／`06` 修正註記 ＋ `07`／`08` 判詞均在場 |
| D3 撤回值帶標記 | 冷區中心 τ 已改判 **τ≫33°**（非 K_tree）|
| D4 Eridanus 判否入四件套 | 在場 |
| D5 `problem_start` 狀態一致 | 🟢 |

---

## 五、E register 層（2/2 PASS）

| check | 結果 |
|:--|:--|
| E1 register 狀態非 open | **state=closed / verdict=closed**（本輪 `close` 動作，原 `state_source=inferred` 之 `open` 與文檔閉合矛盾已消除）|
| E2 `check` 對 O25 零漂移 | O25 相關 drift 行 = **0** |

---

## 六、F 版式層（3/3 PASS）

- F1 `final_result.md` **22 行**（≤25 閘）
- F2 `README.md` 含 `scripts/` 與 `final_result` 索引
- F3 `README` 狀態 emoji 🟢

---

## 七、數字溯源（`25_number_drift_scan.py`）

```
唯一 token 數: 426
可溯源（data 命中）: 354
白名單豁免: 44（逐條附理由，可審）
無溯源: 0  →  PASS
```

白名單五類（每條附理由，見 `data/25_number_drift.json`）：
1. **arXiv id**（8 條，外部文獻識別碼）
2. **恆等式衍生**（附式，如 `8.34 = 2×4.17`、`9.34 = 15.11/φ`、`42.9 = BIC 差`）
3. **尺度設定常數**（`SCALES`：0.5/1.5/4.17/10.0 等）
4. **上游／下游引用值**（O5 p=0.018、O21 p=0.0164、O52 p=0.036/0.055/0.057/0.99、O1 尺度 15.11、O21 z=−1.46）
5. **審計層手算／已更正 token**（C 層重算值、已附 🔧 更正註之 `65.4`、節號 `8.1`）

---

## 八、本輪發現與修正（4 類）

### 8.1 真斷鏈：4 個 producer 輸出 bug（已修，重跑逐位一致）

| # | 腳本 | 原 bug | 修正 | 驗證 |
|:-:|:--|:--|:--|:--|
| 1 | `10_discriminant_tests.py` | `T3_ring.node9_ring_diff` / `node0_ring_diff` **寫死 `None`**（明明算咗 `diff` 唔存）⟹ 文檔「+35.25 μK, z=+2.43σ」無 data 承載 | 加 `ring_store` 存 diff／z／disc20／ring20_30 | 重跑 **+35.2493 / z=+2.4319**（文檔 +35.25 / +2.43 ✅）|
| 2 | `02_decay_and_structure.py` | Welch t/p **只 print 唔存** | 加 `welch_per_scale`（含 t／p／t_hi／p_hi／樣本數）| hi_p 0.0816/0.0893/0.1227/0.1965 = 文檔 0.082/0.089/0.123/0.196 ✅ |
| 3 | `02_decay_and_structure.py` | 冷斑衰減擬合（`02_results §3`）**完全無 producer** | 加 `coldspot_decay_fit` | 重跑 **T₀ = −203.5·e^(−θ/10.25°) + 4.9, R²=0.9664**（文檔 −203.5/10.25/4.9/0.966 ✅）|
| 4 | `06_large_scale_extend.py` | node9 區域 z（10/15/20°）**只 print 唔存** | 加 `node9_region_z`（含 mean／z／random 統計／seed）| 重跑 −2.56／−2.32／−1.89σ（文檔一致 ✅）|

補充（同輪）：
- `02`：加 `r2` per model、`spread_pct_per_scale`
- `13`：加 `crossmap_15deg`（NILC −56.13／Commander −55.49）
- `16`：加 `progressive_removal_20deg`（−55.49→−55.16→−30.32→−17.14→−7.89→**−2.12**→−1.42）

### 8.2 文檔數字漂移：1 處捨入錯（已附註更正，原文保留）

- **`08_final_synthesis.md`** l=3 冷極 `(160.3°, +65.4°)` → data 實際 `b = 65.3457°`，取 1 位小數應為 **+65.3°**
- 處置：該表下方加 🔧 更正註（0.05° 捨入方向錯，非數據分歧；b>+60° 門檻與 T=−30.8 μK 結論不受影響）
- 其餘 7 個極點捨入全部正確

### 8.3 下游判詞降級：ΔE0 子命題（O52 VERDICT_C）

見 `REGISTER_INBOUND_20261226.md §3.1`。三處文檔已降級（`02_results §2`、`03_supplement §4`、四件套 ΔE0 行）；**純判詞層變動、零數值改動 ⟹ 下游零重算**。

### 8.4 路徑衛生遺留（2026-10-02 幽靈交接）

`/tmp/cache_o3` → `data/smooth_cache_o3/`；raw 讀取 → `data/raw_maps/`（3 個相對 symlink）。共 7 支腳本同步改，`/tmp` 寫入點 **0**。詳 `SESSION_START.md` 該節下方「✅ 處理狀況」。

---

## 九、污染剔除（失敗 session）

| session | 性質 | 殘留判定 |
|:--|:--|:--|
| `20260821_074120_83ecf337` | 403 額度不足中斷（`non_retryable_client_error`）| 寫過 `scripts/01_scale_spectrum.py`（13 100 B）＋ `scripts/02_plots.py`（9 197 B）。**現行 `01` 為 8 504 B 之後續重寫版**（查無 symlink／`o5_catalog_compare` 邏輯）；`02_plots.py` **已不存在** ⟹ **scripts 層污染 0** |
| `20260821_075401_a62aa309` | 同上（只做偵察 ＋ SMICA cache symlink）| 無檔案寫入 ⟹ **污染 0** |

**判定方式**：內容掃描（`search_files` 對 `symlink|o5_catalog_compare|02_plots` = 0 命中），**非** mtime（本 repo mtime 為搬移時間，不可靠）。

---

## 十、本輪新增／修改檔清單

| 類 | 檔 |
|:--|:--|
| 新建 | `problem_start.md`、`README.md`、`AUDIT_VERIFY_20261226.md`（本檔）、`REGISTER_INBOUND_20261226.md`、`scripts/24_audit_verify.py`、`scripts/25_number_drift_scan.py`、`data/24_audit_verify.json`、`data/25_number_drift.json`、`data/raw_maps/`（3 symlink）、`data/smooth_cache_o3/`（30 fits）、`logs/`（15 個）|
| 修改（producer bug）| `scripts/02_decay_and_structure.py`、`scripts/06_large_scale_extend.py`、`scripts/10_discriminant_tests.py`、`scripts/13_node9_synthesis.py`、`scripts/16_mode_decomposition.py` |
| 修改（路徑衛生）| `scripts/01_scale_spectrum.py`、`scripts/02`、`scripts/04_verify.py`、`scripts/05_node9_dominance.py`、`scripts/06`、`scripts/21_tau_confirm.py`、`scripts/rebuild_cache_o3.py` |
| 修改（判詞／註記）| `02_results.md`、`03_supplement_large_scale.md`、`08_final_synthesis.md`、`09_verification.md`、`01_problem_record.md`、`final_result.md`、`problem_start.md`、`README.md`、`SESSION_START.md` |
| 未改動（下游依賴保護）| `data/smooth_cache_large/`（15 檔，O52 依賴）— **零改動** |

---

## 十一、殘留（本輪後）

見 `problem_start.md §四`：R1 τ₂ 尺度依賴 🟡、R2 τ₁ 結構導出 🟡、R3 ΔE0 θ* ⚫ 自動消解、R4 #47 前景 🟡、R5 l=3 零對齊結構含義 🟡、E1–E3 外部數據 🔴（非本 O 未完成）。

**本 O 內部可解殘留 = 4 項（R1／R2／R4／R5，全部 🟡）**；無 🔴 內部項。