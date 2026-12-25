# O4 全鏈 audit-verify 總結（2026-11-05）

> 六任務執行結果。核心：**上游 orbit 身份錯誤 ⟹ O4 數學側核心結論不轉移**。
> 影響矩陣全文：`04_true_orbit_impact.md`

---

## 任務 1 — 未審計腳本 / 未檢查文檔全鏈驗證

### 發現的結構性缺陷（3 類）

| # | 缺陷 | 實測 | 修法 |
|:-:|:--|:--|:--|
| 1 | **舊 runner 只覆蓋 01–14** | `run_all_full.sh` SCRIPTS 陣列 14 支；15–21 共 **7 支從未被完整測試覆蓋** | 新增 `scripts/run_all_v3_full21.sh`（21 支，無 timeout） |
| 2 | **48 處硬編碼路徑全部斷鏈** | 17 處 `/tmp/{smica2,nilc,commander}.fits`（WSL 重啟即清）+ 31 處 `/home/wsl/Projects/IDCM/IDCM-v10.0/...`（舊鏡像，**實測不存在**）| `H01_path_fix.py`：注入 `_DT()/_MP()` helper、相對自身位置解析；**殘留 0** |
| 3 | `15_claim_verification.py` 用 `BASE` 變數指向 ghost tree（H01 regex 未覆蓋變數形式）| 首次 v3 跑 exit 1、20 項全 ❌ | 改 `BASE = os.path.normpath(...)`；修後 **20/20 PASS** |

### 路徑接入（唔複製 5.6 GB）

- `data/maps/{smica2,nilc,commander}.fits` → symlink 至 `main_problems/p14_global_routing_table/data/planck_pr3/`
- `data/a5_nodes.txt` → symlink 至 `main_problems/p4_cmb_cold_spot/data/`
- 驗證：SMICA nside 2048、dtype >f4、range −5755…7899 μK（K 單位，×1e6 = μK ✅）

---

## 任務 2 — 數字漂移及斷鏈檢查

### 斷鏈（已修）
`H01` 48 處，殘留 0。修前 13 支讀 map 之 script 全部無法執行（除 `/tmp` 檔手動存在時）。

### 漂移（內部一致，但對外無效）
`15_claim_verification.py` 修路徑後 **20/20 PASS** — 即文檔宣稱與 `data/` 輸出一致。
⚠️ **但內部一致 ≠ 對外有效**（skill `idcm-audit-verify` §0.00）：全部 20 項均建基於非真 orbit 之 60 點集，故「無幻覺」成立，「無錯誤」不成立。

### 受影響數字清單（跨 8 個文檔）

| 數字 | 出現文檔 | 真 orbit 值 |
|:--|:--|:--|
| 0.381966 / φ⁻² | 01, 03, final_result, README | **0.1577643** |
| 0.618034 / φ⁻¹ | 03, 05, 06, final_result, README | 0.3971956 |
| 阻挫 32 | 01, 03, 05, 07, README, SESSION_START | **24** |
| 26.09°（稱最近鄰） | final_result, SESSION_START | **第二近鄰**（真邊 19.4682°） |
| Rhombicosidodeca | 03 | **Truncated dodecahedron** |
| BFS [1,4,8,11,12,11,8,4,1] | 03, SESSION_START | **[1,3,4,6,8,10,8,10,6,3,1]** |
| rank 1/60 | 01, 03, 06, 07, final_result, README | **3/60** |
| ΔE=0 壓制 0.526 | 06, 07, final_result, README | **0.809（p=0.394，壓制消失）** |

---

## 任務 3 — Register O4 handoff 檢查

**O4 有 2 個未處理 incoming handoff**（兩者皆指控 orbit 身份）：

1. `2026-11-04T02:05:25` **O1/edge-length**（MR3/MR4）— δ3 4 群 vs 真單值 15.108516°；成因 `09_healpix_simulation.py` 用 (0,±1,±φ) 作 5-fold 軸
2. `2026-11-04T23:16:05` **P4** — 已由 `a5_nodes_true.txt` 取代；真圖 truncated dodecahedron；SMICA z −3.25σ→−0.77σ

**獨立核實**（`H02`，唔引用他人數字）：真圖 degree={3}/edges=90 ✅ 吻合；node0 角距 9.0e-6°。

---

## 任務 4 — Handoff 交付 / 回送

已發出 **7 條 handoff**（全部 `ref = o4_renew/04_true_orbit_impact.md`）：

| 方向 | 內容 |
|:--|:--|
| → O1/edge-length | 回執：指控成立 + O4 側全鏈裁決 |
| → P4 | 回執：獨立重算確認 + 精確 charpoly（未引用 P4 數字）|
| → O3, O5, O7, O137, O223 | 下游通知：若用舊 60 點之位置/最近鄰/圖結構/阻挫，結論須重評 |

register 驗證：**HARD DRIFT 0、chain 新增斷點 0**。

---

## 任務 5 — 交付後下游影響重算

### O4 內部（已重算 + 文檔修正）

`H02/H04/H05` 三支重算 + `H06` 對 7 個文檔 append-only 註記（原文不動）：

| 文檔 | 註記內容 |
|:--|:--|
| 01_problem_record | 裁決摘要 + 時序索引 #25–30 |
| 03_complete_record | 解答表 6 項受影響 |
| 04_open_issues | O4-1..O4-8 性質變更 + 新增 O4-9..O4-13 |
| 06_fatal_finding | 距離衰減改「三重否證」（觀測+理論） |
| README | 狀態 🟡 → 🔴 數學側 |
| final_result | 結論修訂 |
| SESSION_START | 前置資料修正 + ghost-tree 已處理 |

### O4 以外（只 handoff，零寫入）
O3 / O5 / O7 / O137 / O223 — 見任務 4。本 session **未寫任何 O4 以外檔案**（外部只建 symlink 指向，唯讀）。

---

## 任務 6 — 開放問題整理

### 原 O4-1..O4-8 狀態變更
- **O4-1**（λ₂=φ⁻² 解析證明）🔴 **性質改變**：唔再係證明缺口，而係前提錯
- **O4-2**（波主模機制）🔴 底層 λ₂ 變 ⟹ 三機制對比全部重做
- **O4-3**（d=1 低估）🔴 degree 3 ⟹ d=1 鄰居由 4 個變 3 個
- **O4-4**（截斷點 d=2）🔴 真圖 11 層，原 3 級框架無對應
- **O4-7**（隨機 4-regular 對照）→ 改 3-regular
- **O4-8**（A₅⊗K_Chain 張量）🟡 不受影響
- **O4-5, O4-6** 🟡 → 併入新問題

### 新增 O4-9..O4-13

| # | 問題 | 狀態 |
|:-:|:--|:--|
| O4-9 | 真 λ₂ = 0.1577643（x⁴−10x³+31x²−30x+4 最小根）有無 IDCM 算子身份？須結構推導，**禁 φ 凑數/事後反解** | 🔴 |
| O4-10 | 真圖譜含 φ²=3.618034 與 2−φ=1.381966（x²−5x+5, mult 4 各）— φ 由「λ₂ 主模」變「中階模」，有無物理對應 | 🔴 |
| O4-11 | 真圖 λ_max = 5（mult 11）、λ = 3（mult 10）= F₅ / N_gen — 整數模結構來源 | 🟡 |
| O4-12 | 冷斑 rank 1/60→3/60、z −3.134→−2.763：觀測顯著性跌破 3σ，O4 觀測主張整體降級 | 🔴 |
| O4-13 | ΔE=0 壓制（0.526/p=0.017）真 orbit 下消失（0.809/p=0.394）；06/07「SMICA 特定」結論是否仍成立 | 🔴 |

---

## 精確 charpoly（可供後續重推，唔係 φ 凑數）

真 orbit truncated dodecahedron（3-regular，60v/90e）Laplacian：

```
x · (x−5)^11 · (x−3)^10 · (x²−5x+2)^5 · (x²−5x+3)^4 · (x²−5x+5)^4 · (x⁴−10x³+31x²−30x+4)^3
```

次數和 1+11+10+10+8+8+12 = **60** ✅
- λ₂ = 0.1577643 → 四次因式最小根（**非 φ 族**；φ⁻² rel 1.42、φ⁻⁴ rel 7.5e-2 全部 miss）
- λ₅ = 0.4384472 = **(5−√17)/2**（x²−5x+2，PSLQ dps=120 rel 6.6e-120）
- 0.6972244 = **(5−√13)/2**（x²−5x+3）
- **2−φ = 1.3819660, φ² = 3.6180340**（x²−5x+5，各 mult 4）★
- λ_max = 5、λ = 3（整數）

---

## 檔案

- `o4_renew/04_true_orbit_impact.md` — 影響矩陣（逐項裁決）
- `o4_renew/05_audit_summary.md` — 本文
- `o4_renew/scripts/H01..H06` — 路徑修復 / 重算 / PSLQ / charpoly / 文檔註記
- `o4_renew/data/H02_true_orbit.json`, `H04_lambda2_pslq.json`, `H05_spectrum_identity.json`
- `o4_fib_motivation/scripts/run_all_v3_full21.sh` — 全 21 支 runner
- `o4_fib_motivation/data/full_test_results_v3.txt` — v3 完整輸出
- 備份：`o4_fib_motivation/audit_backup_20261105_003017/`（22 data + 9 md + 全部 scripts）
---

## 附錄 A — 完整測試實測結果（2026-11-05）

### A.1 `o4_fib_motivation` runner v3（全 21 支，`data/full_test_results_v3.txt`）

```
完成: 17 PASS, 4 FAIL
FAIL: 15_claim_verification (BASE 舊鏡像) / 17_laplacian_mode_check (rc=137 SIGKILL,
      與 H08 並行搶資源) / 18_obs_structure_scan (BASE) / 19_node0_control (BASE,
      patch 時進程已啟動跑舊版)
```

四支 FAIL 全部**非邏輯缺陷**：15/18/19 係 `BASE` 變數形式舊鏡像路徑（H01 regex 只覆蓋字面路徑），17 係並行資源競爭被 SIGKILL。
修後以 `scripts/run_v3b_fixups.sh` 串行補跑 → `data/full_test_results_v3b_fixups.txt`。

單支預驗：`15_claim_verification.py` 修後 **20/20 PASS**（`data/claim_verification.txt` 已寫）。

### A.2 `o4_renew` 全部 scripts（`data/H08_renew_rerun.txt`）

```
完成: 14 PASS, 0 FAIL
```

覆蓋 **全部 14 支**：A01 / B01 / C01 (1078s) / C02 / D01 (864s) / D02 (462s) / D03 (136s) / D04 (4s) / E01 / F01 / F02 / F03 / G01 / G02 —
H07 路徑參數化（16 處）後全部可執行。

> ⚠️ 記錄更正（2026-11-05）：`H08_run_renew_all.sh` 的 SCRIPTS 陣列多列了一個**從未存在**的 `D05_summary.py`；
> runner 內 `[ -f ]` 檢查已正確報「-- 缺檔」並跳過，故實跑 14 支 = 目錄全部 14 支，覆蓋率 100%，
> 非漏跑。本節原稿誤將 D05 寫入「覆蓋」清單，此處更正（append-only：原句保留於 git 歷史）。

### A.3 路徑修復總計

| 範圍 | 處數 | 工具 |
|:--|:--|:--|
| `o4_fib_motivation/scripts` | 48（20 支 scripts） | `H01_path_fix.py` |
| `o4_renew/scripts` | 16（9 支 scripts） | `H07_path_fix_renew.py` |
| 額外（`BASE` 變數形式） | 5 支（15/18/19/20/21 + 15 補丁） | 手動 patch + `.pre-basefix` 備份 |
| **合計** | **64 處 / 29 支 scripts** | 殘留 **0** |

### A.4 symlink 接入（唯讀外部，唔複製 5.6 GB）

`o4_fib_motivation/data/maps/{smica2,nilc,commander}.fits`、`o4_renew/data/maps/*` → `main_problems/p14_global_routing_table/data/planck_pr3/`
`data/a5_nodes.txt`、`data/a5_nodes_true.txt` → `main_problems/p4_cmb_cold_spot/data/`

### A.5 補跑結果（`data/full_test_results_v3b_fixups.txt`）

```
補跑完成: 4 PASS, 0 FAIL — 2026-11-05 02:03
  15_claim_verification      PASS (0s)    [原 FAIL: BASE 舊鏡像]
  17_laplacian_mode_check    PASS (96s)   [原 FAIL rc=137: 並行 SIGKILL, 獨立跑正常]
  18_obs_structure_scan      PASS (325s)  [原 FAIL: BASE 舊鏡像]
  19_node0_control           PASS (772s)  [原 FAIL: patch 時跑舊版]
```

### A.6 ★ 最終測試總帳

| Runner | 範圍 | 結果 |
|:--|:--|:--|
| v3（`run_all_v3_full21.sh`） | o4_fib_motivation 01–21 | 17 PASS / 4 FAIL |
| v3b（`run_v3b_fixups.sh`） | 上述 4 支修正版 | **4 PASS / 0 FAIL** |
| **合計** | **21 支** | **21/21 PASS** |
| H08（`H08_run_renew_all.sh`） | o4_renew A01–G02 | **14/14 PASS** |

**結論：O4 全鏈 35 支 scripts（21 + 14）路徑修復後 100% 可執行。**
全部 4 個 v3 FAIL 皆證實為路徑或並行資源問題，**冇任何邏輯缺陷** —
即 O4 內部計算鏈完整；失效純粹在**上游輸入身份**（非真 orbit），見 §任務 5。

---

## 附錄 B — H04 PSLQ 與 H05 charpoly 之優先級（方法學記錄）

H04（PSLQ，dps=120）對 λ₂ 給出 **deg-3** 整係數關係，但係數達 10²⁹ 級；同一個特徵值（mult 3，即 λ₂≡λ₃）
兩次查詢竟得出**兩組完全不同**的「deg-3 minimal」係數：

```
λ₂ : +481341900906819896627112130307x³ + 25772445869136153275651807286x² + … − 50460235134676217742711012928 = 0
λ₃ : +505956754721467295232739485993x³ − 147551788564389927024815502631x² − … + 96418899796601014300357782514 = 0
```

同一數不可能有兩個不同 minimal polynomial ⟹ **deg-3 結果係 numerical artifact**（PSLQ 在係數爆炸區找到近似關係）。

**判準（往後沿用）**：
1. PSLQ 結果若係數 > 10¹² ⟹ 視為 artifact，唔可以引用為結構身份
2. 同一特徵值兩次結果不一致 ⟹ 直接判 artifact
3. 結構身份一律以**整係數 charpoly 精確因式分解**為準（H05：λ₂ ∈ x⁴−10x³+31x²−30x+4）

H04 仍然有效之結果（係數細、可交叉驗證）：λ₅ = (5−√17)/2（x²−5x+2）、λ_max = 5（x−5）、0.6972244 = (5−√13)/2（x²−5x+3）——全部與 H05 charpoly 因式一致。

## 附錄 C — 真 orbit λ₂ 誘餌封鎖（禁區）

H05 掃描已註冊常數族，λ₂ 最接近者為 **(5−√22)/2 = 0.1547921200882852227**，
但絕對差 0.0029722、**rel = 1.884e-02（1.9%）**，且真 minpoly 為 **deg 4**（x⁴−10x³+31x²−30x+4）而誘餌為 **deg 2**。

⟹ **λ₂ ≠ (5−√22)/2**。此 1.9% 接近度係典型誘餌：λ₂ 係四次代數數，任何 deg ≤ 2 表達式在結構上不可能等於它。
**列入禁區**：不得以「(5−√22)/2 差 1.9%」形式宣稱 λ₂ 有二次封閉式，亦不得據此作 φ/√k 族推導。

### 雙路徑互證（可信度）

H05 對 13 個 distinct 特徵值同時跑 charpoly 因式 + PSLQ（係數限 10⁶）：
**12/13 給出細係數 minpoly 且與 charpoly 因式完全吻合**（唯一例外為 λ ≈ 10⁻¹⁰¹ 的數值零模，即真 0 模）。
兩條獨立路徑（符號因式分解 vs 高精度數值 PSLQ）互證，真 orbit 譜身份可以採信。

完整譜（13 distinct）：0, 0.1577643×3, 0.4384472=(5−√17)/2×5, 0.6972244=(5−√13)/2×4,
1.3819660=(5−√5)/2=2−φ×4, 1.4930581(x⁴)×3, 3.0×10, 3.5069419(x⁴)×3,
3.6180340=(5+√5)/2=φ²×4, 4.3027756=(5+√13)/2×4, 4.5615528=(5+√17)/2×5, 4.8422357(x⁴)×3, 5.0×11

### A.7 v3 逐支耗時（供日後 timeout / 併發規劃）

| script | 耗時 | script | 耗時 |
|:--|--:|:--|--:|
| 01_bfs_fit | 43s | 12_final_verify | 84s |
| 02_group_word | 0s | 13_open_issues | 78s |
| 03_kchain | 0s | 14_d1_layer | **442s** |
| 04_frustration | 44s | 15_claim_verification | 0s（修後）|
| 05_synthesis | 44s | 16_decay_rate_check | **296s** |
| 06_mechanism5 | 0s | 17_laplacian_mode_check | 96s（獨立）/ 65s→Killed（並行）|
| 07_verify | 51s | 18_obs_structure_scan | 325s（補跑）|
| 08_wave_decay | 0s | 19_node0_control | 772s（補跑）|
| 09_spectrum | 0s | 20_cross_map_structure | **593s** |
| 10_spectrum_closure | 0s | 21_highlat_deltaE0_cross | **423s** |
| 11_vertex_transitive | 0s | — | — |

**規律**：耗時完全由「讀 nside 2048 map + 多 FWHM 平滑」支配（0s ↔ 59s–772s 兩個量級）。
dmesg/journal 無 OOM 記錄，但 bash 報 `Killed`（SIGKILL）⟹ 137 係**並行記憶體/資源競爭**，非 script 缺陷。

**執行紀律（本輪實證）**：兩支以上 map-heavy script **不可並行**。
本輪 v3 與 H08 同時跑 → 17 被 SIGKILL、其餘 map-heavy 支耗時翻倍（14: 442s vs 原 12:17 批次之同支更快）。
正確做法：串行（`run_v3b_fixups.sh` 正是串行，4/4 PASS）。

---

## ★★ 2026-12-26 撤回 2026-11-05 真 orbit 審計（append-only 第二層更正）

> **本節撤回上方「2026-11-05 上游身份審計」全節之裁決。** 原文保留不動（append-only）。
> 依據：register handoff P4 ×3（2026-11-05 02:06 撤回 / 10:24 / 22:30）、O3 回執 ×3（12-05）、
> O137 回執（11-06）；本 O 獨立驗證 `H09_verify_p4_retraction.py`（未引用 P4 數字）。

### 一、獨立核實（H09）

| 點集 | A₅ 不變性偏差 | 判定 |
|:--|--:|:--|
| `a5_nodes.txt`（正典） | **0.000097°** | ✅ A₅ 精確 orbit |
| `a5_nodes_true.txt` | **21.403570°**（鏡像共軛群同值） | ❌ **不是任何 A₅ orbit** |

- 我測 0.000097° / 21.403570° 與 P4 稱 0.0001° / 21.4036° 吻合（獨立路徑：矩陣閉包建 60 元素 A₅ 群）
- `a5_nodes.txt`：degree 4、120 邊、NN 26.091319–26.091382°、spread 0.29%（= chiral 2.6722° 簽名）、與 O137 `a5_nodes_unit.npy` max **8.538e-7°**
- `a5_nodes_true.txt`：NN 19.4682° 單值僅 30 條（degree 1 at NN threshold）；其「90 邊」係 30@19.4682 + 60@26.0914 混合、非等邊

### 二、撤回清單（11-05 裁決全部作廢）

| 11-05 所寫之「死亡項」 | 撤回後之正確狀態 |
|:--|:--|
| λ₂ = φ⁻² 死（真 λ₂ = 0.1577643） | ❌ 撤回 — **λ₂ = φ⁻² = 0.381966011250 有效**（8.33e-16，正典 RID）|
| ω₂ = φ⁻¹ 死 | ❌ 撤回 — **ω₂ = φ⁻¹ = 0.618033988750 有效** |
| BFS [1,4,8,11,12,11,8,4,1] 死 | ❌ 撤回 — **原 profile 有效**（正典 degree 4）|
| 阻挫 32 → 24 | ❌ 撤回 — **阻挫 32 有效** |
| 26.09° 係第二近鄰 | ❌ 撤回 — **26.09° 係最近鄰**（spread 0.29%）|
| 冷斑 rank 1/60 → 3/60 | ❌ 撤回 — **rank 1/60 有效** |
| node0 z −3.134 → −2.763 | ❌ 撤回 — **−3.134 有效** |
| ΔE=0 壓制 0.526 → 0.809 | ❌ 撤回 — **0.526 (p=0.0174) 有效** |
| 精確 charpoly x·(x−5)¹¹·(x−3)¹⁰·… | ⚠️ **只對 `a5_nodes_true` 所誘導之圖有效**，非 IDCM 正典圖之譜（不可標為真圖譜）|

### 三、仍然有效（不受撤回影響）

1. **11-05 路徑修復** — `H01_path_fix.py`（48 處）+ `H07_path_fix_renew.py`（16 處）+ `BASE` 變數 5 支 = **64 處 / 29 支**，殘留 0。與 orbit 無關，繼續有效
2. **Runner v3/v3b + H08** — 35/35 PASS（v3 17 + v3b 4 + H08 14）。與 orbit 無關，繼續有效
3. **F₅ = 150 μK = 5ε⁵/8×T_cmb** — 本來就零 orbit 依賴，一直有效
4. **冷斑位置 (209°, −57°)** — 一直有效
5. **A₅ 特徵標 χ₃(5A)=φ、χ₃(5B)=1−φ、Σdim²=60** — 一直有效
6. **06_fatal_finding 之觀測否證（BIC 33.5 < 34.8、單點驅動、SMICA 特定）** — 用 `a5_nodes.txt`（正典）計，**不受影響，繼續有效**；但「三重否證（加上理論 λ₂≠φ⁻²）」一層撤回，回到**雙重否證**
7. `H04/H05` 之 λ₅=(5−√17)/2 等 — 只屬 `a5_nodes_true` 圖，**不可引用為正典結構**

### 四、教訓

- **上游 handoff 唔可以當已確認輸入**：11-04 兩條 handoff（O1 + P4）互相印證、數字自洽，本 O 仍應先做 §0.00 身份閘（A₅ 不變性）才重算。若當時做咗，21.4036° 會即時否決整個分支
- 判據成本極低：**A₅ 不變性 = 建 60 元素群 + 一次最近點距離掃描**（<1 秒）
- 已被撤回之推導不得再引用；本節取代 11-05 全節

---

## ★★ 2026-12-26 register 推送處理（待承接 5 → 0）

### 入向賬目（`register.py status --pid O4`，實測）

```
incoming (10 addressed to O4, 待承接 5)  →  處理後: 待承接 0（10 條全部 [已回應]）
```

| # | ts | 來源 | 內容 | 處置 |
|:-:|:--|:--|:--|:--|
| 1 | 11-04 02:05 | O1/edge-length | a5_nodes 非真 A5 orbit (MR3/MR4) | 早已回執（11-05）|
| 2 | 11-04 23:16 | P4 | 同上 + a5_nodes_true | 早已回執（11-05）|
| 3 | 11-05 02:06 | P4 | **撤回 11-04 判斷**（a5_nodes = RID+chiral 2.6722°）| 已由 H09/H10 處理 |
| 4 | 11-05 10:24 | P4 | 回執：你嘅確認針對 a5_nodes_true | ★ receipt |
| 5 | 11-05 22:30 | P4 | 回執兼更正：a5_nodes_true A5 偏差 21.4036° | ★ receipt |
| 6 | 11-06 17:58 | O137 | 回執：O137 結論零影響、不重評 | 已回應 |
| 7-9 | 12-05/06 | O3 ×3 | 回執：O3 不採用 O4 11-05 數字 | ★ receipt（1 條收束 3 條）|
| 10 | 12-19 04:31 | O72 | D3/D4：H01 無 dry-run、H06 需路徑守衛 | ★ receipt + 已實作 |

### 本輪實質處理

1. **H09 獨立核實**（未引用 P4 數字）：矩陣閉包建 60 元素 A₅ 群 →
   `a5_nodes.txt` 不變性 **0.000097°** ✅ / `a5_nodes_true.txt` **21.403570°** ❌（鏡像共軛群同值）
2. **H10 撤回**：10 份文檔 append-only 第二層更正（o4_fib_motivation 7 + o4_renew 3）
3. **下游更正**：O1/edge-length、O3、O5、O7、O137、O223 共 6 條 `--receipt` 通知（內容前提錯）
4. **O72 建議實作**：
   - `H01_path_fix.py`：加 `--apply`（預設 dry-run）+ 目標範圍確認（realpath 必須 `o4_fib_motivation/scripts` 結尾，否則 return 2）
   - `H06_doc_append_notes.py`：加 realpath 必須 `o4_fib_motivation` 結尾之守衛
   - `H07_path_fix_renew.py`：同步 dry-run 預設
   - 實測：無旗標跑 → 全 0 處 + scripts mtime 零變動 ✅

### 撤回後 O4 狀態（回歸 11-05 之前）

- 有效：λ₂ = φ⁻² = 0.381966011250（8.33e-16）｜ω₂ = φ⁻¹｜BFS [1,4,8,11,12,11,8,4,1]｜阻挫 32｜26.09° 最近鄰｜rank 1/60｜z −3.134｜ΔE=0 0.526 (p=0.0174)｜F₅ = 150 μK
- 撤回：11-05 全節裁決 + `a5_nodes_true` 圖之 charpoly 與 λ₂ = 0.1577643（只對該非 orbit 點集有效）
- 不變：11-05 路徑修復 64 處｜runner 35/35 PASS｜06_fatal_finding 觀測否證（回到**雙重否證**，非三重）

### register 驗證

`待承接 0`｜`chain: 新增斷點 0`｜`HARD DRIFT 19`（全部非 O4：REF-MISSING 16 = M4/O140/O142/O148/O216；BLOCK-DRIFT 2 = o265/o266；STATUS-DRIFT 1 = O78）⟹ **O4 側零 drift**

### 2026-12-26 補：舊方法 handoff 清理（SESSION_START / problem_record 檢查）

| 檢查項 | 結果 |
|:--|:--|
| `SESSION_START.md` 內 handoff 提及 | 全部屬 11-05 / 12-26 已處理（無懸空）|
| `01_problem_record.md` 內 handoff 提及 | 同上；時序索引 1–32 完整 |
| §二「處置（別 O 執行；本節只記移交）」（2026-10-02 路徑衛生審計，文檔式、非 register）| **已處理** — 11-05 H01 修 48 處；SESSION_START §「ghost-tree 路徑問題：已處理」明文「已接納/已處理」（符該節要求）|
| register 中 from O4 舊方法（`handed_off`）| 11-05 00:50 共 **7 條**（P4/O3/O5/O7/O137/O1-edge/O223）|
| 其中致對方 pending | **O223 1 條**（O223 待承接 6 含此條）→ **已 withdraw**（`handoff_withdrawn`），O223 待承接 **6 → 5**，該條由 inc 移除 |
| O1/edge-length | 標 [回覆]（O1 11-04 曾發 handoff 給 O4）⟹ 唔計 pending |
| 其他 5 條 | 對方已收束（P4 02:06 / O3 12-05 / O5 12-25 / O7 12-25 / O137 11-06）|
| O5/O7 新 receipt（12-25） | 均「終端回執、無需再回」；O5 結論不受影響、O7 從未改動 |
| O4 側 | incoming 12 條 **待承接 0**；from O4 事件全部有 ref（結論/alias 除外）|

**教訓**：`handed_off`（舊方法）會令對方欠回覆；`handoff_receipt` 唔會。已撤回之舊通知應以 `withdraw` 收束（唔係再發 receipt），才清得對方 pending。

---

## ★★★ 2026-12-26 第三層更正：a5_nodes_true 係 A₅ orbit（H11 orientation-free）

> 依據 O1/edge-length 回執（2026-12-25T20:03）。**本節只更正 H09/H10 之措辭，核心結論不變。**
> 獨立驗證：`H11_orbit_identity_orientation_free.py`（求 X 自身 SO(3) 旋轉對稱群 G_X）。

| 點集 | \|G_X\| | 旋轉角逐數分佈 | 判定 |
|:--|--:|:--|:--|
| `a5_nodes.txt` | **60** | 0°×1, 72°×12, 120°×20, 144°×12, 180°×15 | ✅ A₅ orbit（正典 RID）|
| `a5_nodes_true.txt` | **60** | 同上（完全一致）| ✅ **A₅ orbit（另一 orientation）** |

**更正**：
- H09 之 21.403570° = 對「a5_nodes 所屬同一 orientation 群 G」之不變性偏差 ⟹ 只證明「唔係同一個 A₅ orientation 嘅 orbit」，
  **唔係**「不是任何 A₅ orbit」。H10 及各文檔內「❌ 不是任何 A₅ orbit」一律讀作「❌ 唔係正典 orientation」。
- `a5_nodes_true` 係 P4 以冷斑方向作 seed 之**另一 A₅ orbit**（自對稱群同為 60 階 A₅），但**非 IDCM 選圖**。

**不變之核心裁決**（撤回 11-05 審計）：
- 正典 = `a5_nodes.txt` = RID（degree 4 / 120 邊 / NN 26.0913–26.1664° / spread 0.29%）；P4 11-05 02:06 撤回成立
- `a5_nodes_true` 非 IDCM 選圖 ⟹ 11-05 依佢之 λ₂=0.1577643 等數字仍只對該圖有效
- λ₂ = φ⁻² = 0.381966011250（8.33e-16）等原結論**全部復活有效**

---

## 附錄 D — data 檔索引（2026-12-26 補：全部 data 檔均已記錄）

| data 檔 | 產生者 | 內容 |
|:--|:--|:--|
| `G01_o4_derivation.txt` | G01 | O4 推導鏈 17/17 獨立重算 |
| `G02_o4_docs.txt` | G02 | O4 文檔核對 39/39 |
| `H02_true_orbit.txt` | H02 | a5_nodes_true 六項重算（歷史，已撤回）|
| `H02_true_orbit.json` | H02 | 同上 (JSON) |
| `H03_lambda2_identity.json` | H03 | λ₂ 常數族掃描（全不中）|
| `H09_p4_retraction_verify.json` | H09 | A₅ 不變性 0.000097° / 21.403570° |
| `H11_orbit_orientation_free.json` | H11 | orientation-free 對稱群 |G_X| = 60 / 60 |
| `H12`（無 data，只 append 文檔）| H12 | 第三層更正 10 份 |
| `audit_v4_master.txt` | run_audit_v4.sh | 本輪（12-26）全跑輸出 |

---

## ★ 2026-12-26 audit-verify v4 全跑（本輪）

`run_audit_v4.sh`（串行）；輸出 `data/audit_v4_master.txt`、`data/H08_renew_rerun.txt`。

```
o4_fib_motivation 01–21 : 21 PASS / 0 FAIL
o4_renew A01–G02        : 14 PASS / 0 FAIL
H09 + H11 重跑          : 2 PASS
合計                    : 37 PASS / 0 FAIL
```

- 上一輪（11-05）4 個 FAIL 全部消失：15/18/19 = BASE 修後 ✅；17 = 串行後 ✅
- `15_claim_verification` **20/20 通過**
- `G02` 文檔核對：✅ 198；❌ 4 = 刻意測「唔成立」之事實（前 5 層非單調 ×3、node 0 非 ΔE=0 ×1），非測試失敗
- `G01` 數字：λ₂=0.381966011250 / ω₂=0.618033988750 / RMS=30.00 / A5=150.00 / node0=−134.2 / d1d0=0.344 / BIC 33.5 vs 34.8 / p_all=0.058 / p_ex=0.282 / ΔE0=0.526 p=0.0174 — 與文檔全對
- `H09`：0.000097° / 21.403570°（同前）｜`H11`：|G_X| = 60 / 60

**本輪修正（12-26）**：H12 第三層更正（10 檔）、`problem_start.md` 新建、H08 runner 去 D05、
SESSION_START 檔結構註記、o4_renew data 索引（附錄 D）、owner 回復 P4、O1/P4 receipt。
**零新增 FAIL、零新斷鏈。**
