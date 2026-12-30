# O20 — Audit-Verify 全鏈（2026-12-26）

> 建立 2026-12-26（`date` 核：2026-12-26 16:18 HKT）· 新 dated 檔；**舊文檔原文零改動**（append-only 紀律）
> 範圍：腳本清冊、doc↔script↔data 雙向覆蓋、canon 數字對賬、時序／append-only、命名規格、產物一致性、全鏈兩輪重跑
> 機核：`scripts/10_audit_verify.py`（28/28）、`scripts/11_chain_rerun.py`（17/17）、`scripts/09_canonical_state.py`（54/54）、`scripts/98_independent_verify.py`（50/50）、`scripts/99_master_verify.py`（82/83）
> 產物：`data/09_canonical_state.json`、`data/10_audit_verify.json`、`data/11_chain_rerun.json`；log：`logs/09_canonical_state.txt`、`logs/10_audit_verify.txt`、`logs/11_chain_rerun.txt`、`logs/11/<script>_r{1,2}.txt`
> 備份（pre-patch）：`scripts/_bak/20261226/`（01、03）· `data/_bak_20261226/`（3 份階段快照）
> python：`/usr/bin/python3` 3.13.5、`PYTHONDONTWRITEBYTECODE=1`
> **本 session 全程禁 git**（多 agent 並行，待用戶統一 commit）⟹ 未跑任何 `git` 子命令；「未提交」以 mtime ＋ 改動清單表達

---

## 一、清冊（`scripts/10` §AA）

| 項 | 判定 | 數據 |
|:--|:--:|:--|
| AA1 腳本清冊 | ✅ | `scripts/[0-9][0-9]_*.py` = **12 支**（含審計支 10；排除 `_bak/`）|
| AA2 全部可 `ast.parse` | ✅ | 12/12 |
| AA3 全部有 docstring | ✅ | 12/12 |
| AA4 編號無重複、缺號 ⊆ 白名單 | ✅ | 缺號 = **{08}**（08 = 驗證記錄**文檔**，無獨立腳本，屬設計）|
| AA5 每個 `data/*.json` 有 producer | ✅ | 11/11 有；孤兒 0 |
| AA7 無一檔多 producer | ✅ | 一檔一支（防靜默覆寫）|
| AA6 每個推導 JSON 至少被一份文檔具名引用 | ✅ | 未引用 0（審計層 2 份排除，引用者 = 本檔）|

**producer 映射（一檔一支）**：`09_canonical_state.json` ← 09 · `b_lensing_peaks.json` ← 05 · `ee_structural_formula.json` ← 03 · `independent_verify_report.json` ← 98 · `master_verify_report.json` ← 99 · `phase_analysis.json` ← 06 · `phase_chiral_closure.json` ← 07 · `polarization_final.json` ← 04 · `polarization_peaks.json` ← 01 · `10_audit_verify.json` ← 10 · `11_chain_rerun.json` ← 11

---

## 二、覆蓋（`scripts/10` §BB）

| 項 | 判定 | 數據 |
|:--|:--:|:--|
| BB1 script→doc：每支推導腳本至少被一份文檔引用 | ✅ | 缺 0 |
| BB2 doc→script：文檔所引腳本編號全部存在 | ✅ | 斷鏈 **0** |
| DD5 推導文檔編號連續 | ✅ | `01`–`08` 共 8 份連續 |

**本輪補齊之文檔層（本輪前 O20 只有 `01`＋`02`＋四件套，無逐段推導文檔）**：

| 新文檔 | 補什麼 | 對應腳本 |
|:--|:--|:--|
| `problem_start.md` | 四件套新制之問題入口（狀態行／起始事實／缺口／閉合對照／驗證／殘留）| — |
| `03_ee_peak_detection.md` | 峰偵測、中點假設否證、raw EE 發現 | `01`、`02` |
| `04_ee_integer_ladder.md` | 整數階梯 n_int = F₆ + L₄(k−1) | `03`、`04` |
| `05_phase_chiral_closure.md` | 相位 φ(k) = 22 + Δ_chiral（含後驗誠實標記）| `06`、`07` |
| `06_te_pair_structure.md` | TE 成對結構（整數中心 vs ℓ-中點之分離）| `04`、`09` |
| `07_b_lensing_residual.md` | B lensing 🔴 殘留 | `05` |
| `08_independent_verification_record.md` | 三層核 ＋ 產物快照語義 | `98`、`99`、`09`、`10`、`11` |

每份固定七段：問題 → 前設（附來源）→ 推導步驟 → 數值（canon）→ 驗證 → 判詞與殘留 → 檔案索引（全路徑）。

---

## 三、canon 對賬（`scripts/10` §CC；`scripts/09` 54/54）

`data/09_canonical_state.json` 為**唯一 canon**（每次現算，由原始輸入重推）：

| 量 | canon |
|:--|:--|
| n_int(k) = F₆ + L₄(k−1) | 8 / 15 / 22 / 29 / 36 / 43 / 50 |
| 44·n_int | 352 / 660 / 968 / 1276 / 1584 / 1892 / 2200 |
| φ(k) | 43 / 28 / 23 / 24 / 26 / 32 / 38 |
| Δ_chiral(k) | 21 / 6 / 1 / 2 / 4 / 10 / 16（F₈，22−B²，B⁰，√B，B，2F₅，B²）|
| ℓ_E(k) | **395 / 688 / 991 / 1300 / 1610 / 1924 / 2238**（= CAMB raw EE，零殘差）|
| CAMB raw EE 重離子 | 140 |
| Planck binned EE | 392 / 698 / 1013 / 1310 / 1682 |
| SPT-3G EE150 | 674.41 / 974.47 / 1324.48 / 1624.48 / 1924.49 / 2224.49 |
| ACT DR6 EE | 998.5（50ℓ bin，僅單峰可解析）|
| TE 峰 | 310 / 468 / 596 / 749 / 914 / 1072 / 1220 / 1370 / 1537 / 1692 / 1996 / 2319 |
| TE 對內間距 | 158 / 153 / 158 / 150 / 155 / **323** |
| BB（lensed）| 887 / 1145 |

**CC 段**：8 份主文檔逐份核 canon token（final_result 7、README 7、problem_start 7、04 之 n_int 7、05 之 φ+Δ 14、03 之 Planck+CAMB 12、06 之間距 6、07 之 BB 2）—— **全部命中，缺 0**；05 之 7 個 Δ 代數身份字串全中。

---

## 四、時序與 append-only（`scripts/10` §DD）

| 項 | 判定 | 數據 |
|:--|:--:|:--|
| DD1 `SESSION_START.md` append 節**之前**原始段無推導後發現回溯污染 | ✅ | 掃 {Δ_chiral, F₆+L₄, 22+Δ, 395, 688, 991, 1300, 1610, 1924, 2238} = **0 命中** |
| DD2 原始啟動 prompt／常見坑仍在 | ✅ | `啟動 Prompt` ＋ `常見坑` 皆在 |
| DD3 `01_problem_record.md` 時序表步號連續 | ✅ | 9 行，步號 1–9 |
| DD4 時序表日期非遞減（無倒填）| ✅ | 全部 `2026-08-20` |
| DD5 文檔編號連續 | ✅ | 01–08 |

**append 位置**：`SESSION_START.md` 之審計節置於檔尾（原文 45 行不改）；`01_problem_record.md` 之 §索引／§Register／§審計輪更正 三段置於原文（74 行）之後。兩者皆 append-only。

---

## 五、命名規格（`scripts/10` §EE）

- 新建文檔（`03`–`08`、`problem_start`）**無新增單字母＋數字內部碼** ✅
- 白名單兩項（附理由）：`D1` = SPT-3G **D1** 數據集名（非內部碼）；`T1`–`T23` = `scripts/99` 內**既有**測試標籤（寫於本 session 較早輪，依「既有舊碼一律保留不改、只向後適用」保留；本輪文檔只作引用，未新立同形碼）。
- 本輪新立之殘留碼一律雙字母：`RE1`–`RE8`；更正碼 `CR1`–`CR3`；審計判據碼 `AA`/`BB`/`CC`/`DD`/`EE`/`FF`/`RR`/`RC`/`DR`。
- **閘抓到本輪自己嘅違例（記錄在案）**：初稿把新增開放項寫成 `X1`–`X3`（單字母＋數字），EE1 首跑即 FAIL 並指名 `problem_start.md`；已全改 `XX1`–`XX3`（含 `REGISTER_INBOUND` 兩處交叉引用），改後 28/28 全綠。⟹ 屬「閘有效」而非「文檔缺陷被遷就」：無放寬 ALLOW 白名單、無把該檔剔出掃描域。

---

## 六、全鏈重跑（`scripts/11` — 17/17 PASS）

```
鏈: 01, 02, 03, 04, 05, 06, 07, 09      （8 支）
排除（設計）: 98, 99（驗證層）, 10, 11（審計層自身，含動態計數 ⟹ 逐跑必變）
每支跑兩次（cwd = 本 O 目錄、timeout 900s/次、PYTHONDONTWRITEBYTECODE=1）
兩跑 stdout byte-identical : 8/8（sha256 前 16 位見 data/11_chain_rerun.json）
兩跑 rc == 0              : 8/8
產物漂移（全鏈第二輪 vs 第一輪）: 0（**7 份**推導產物 JSON 逐位相同；排除驗證層 2 份 ＋ 審計層 2 份）
RERUN RESULT: 17/17 PASS
```

**非決定性腳本**：本 O 推導鏈內 **0 支**（全部確定性；CAMB 參數固定）。MC／隨機 0 支。
**已知非跨輪不變項**（不入漂移判定）：`data/master_verify_report.json`、`data/independent_verify_report.json`（驗證層，本輪未重跑）；`data/10_audit_verify.json`、`data/11_chain_rerun.json`（審計層自含清單）。

### 6.1 全支 exit code（本輪最終現算）

| 腳本 | rc |
|:--|:--:|
| `01_polarization_peaks.py` | 0 |
| `02_raw_ee_analysis.py` | 0 |
| `03_ee_structural_formula.py` | 0 |
| `04_final_closure.py` | 0 |
| `05_b_lensing.py` | 0 |
| `06_phase_analysis.py` | 0 |
| `07_chiral_phase_closure.py` | 0 |
| `09_canonical_state.py` | 0 |
| `10_audit_verify.py` | 0 |
| `98_independent_verify.py` | 0 |
| `99_master_verify.py` | 0（內部 82/83，唯一 FAIL = TE 第 6 對高 ℓ，屬**已知 🟡**，腳本不以此 exit 1）|

### 6.2 三層核水位（本輪現算）

| 層 | 腳本 | 水位 |
|:--|:--|:--|
| canon | `09_canonical_state.py` | **54/54** |
| 獨立重推 | `98_independent_verify.py` | **50/50** |
| 主驗證 | `99_master_verify.py` | **82/83**（已知 🟡）＋ 文檔核對 30/30 |
| 審計 | `10_audit_verify.py` | **28/28** |
| 重跑 | `11_chain_rerun.py` | **17/17** |

### 6.3 遲到背景通知核對（同族歸一列，累計）

本輪期間 `scripts/11_chain_rerun.py` 共觸發 **4 次**背景執行（同一族：每次皆為我修閘後之迭代）。按紀律「**雜湊先行定身份、只核不重跑**」，以產物鍵集／DR1 判據特徵定身份，**未重跑任何一次**：

| 背景 id | 閘版本 | 產物覆蓋 | 結果 | 處置 |
|:--|:--|:--:|:--:|:--|
| `proc_7f470462c661` | v1（DR1 = 本輪前後比對）| 1 份 | **16/17**，DR1 FAIL | **已被取代**；FAIL 根因 = 判據缺陷（腳本被我同輪改過），非真漂移 ⟹ 記 §7.2 v1 |
| `proc_030267729a97` | v3（DR1 = 兩趟全鏈；glob 窄）| 1 份 | 17/17 PASS | 中間態 |
| `proc_5f01eb6883d7` | v3（同上）| 1 份 | 17/17 PASS | 中間態 |
| `proc_a54dc09d1b21` | **v4（glob 闊）** | **7 份** | **17/17 PASS** | **現行水位（磁碟命中）** |

**累計**：4 次執行 = 3 PASS（17/17）＋ 1 次 FAIL（16/17，v1 判據，已取代）。
**磁碟身份核（不重跑）**：`data/11_chain_rerun.json` → `total=17, passed=17`、`DR1 present`、無 FAIL；`logs/11_chain_rerun.txt`（26 行）→ 尾段含 7 份產物快照 ＋ `RERUN RESULT: 17/17 PASS` ⟹ 現行 = v4，與 §六 表一致。
**判詞影響**：零（三次 PASS 之 stdout hash 逐支相同：`c4700dbf…`/`d88be7cf…`/`ef98ea14…`/`63234d0d…`/`02097d3d…`/`638059af…`/`b00329ee…`/`b9ba49fc…`）。

---

## 七、本輪發現與更正（判詞影響：零）

### 7.1 記錄層／腳本層真實缺陷（已修，pre-patch 備份）

| 碼 | 缺陷 | 修法 | 影響 |
|:--|:--|:--|:--|
| CR1 | `scripts/01` raw EE 偵測 `min_height=10`（int）高於 raw EE D_ℓ 全譜極大 ≈5.95 μK² ⟹ 首輪「raw EE 空集」係**偵測器缺陷**，唔係無峰 | 改 σ=2／height=0.01／distance=20 | 偵測層；判詞不變 |
| CR2 | `scripts/03` Planck 段 (a) σ=2＋只掃 `[50:]`＋height=1 ⟹ 只得假峰 ℓ=178；(b) `peaks_p + 50` 把**行索引**當 ℓ（binned 每行 Δℓ=5）⟹ index→ℓ 映射錯 | 改 σ=1／全 range／height=0.5 ＋ `planck_ee_ell[p]` 映射 | 修後輸出 392/698/1013/1310/1682（與 04/98/99 一致）|
| CR2b | 同支之聲學階梯檢查含入 ℓ=140 重離子峰（n_int=3）⟹「步長」印成 5、7 項 n_pred 全 🔴 **假陽性** | 先排除 ℓ≤150 再驗 | 修後印「步長 = 7 = L₄ ✅」「k=1..7 全 ✅」|
| CR3 | `scripts/04` 產物 `closure_summary.phase_formula` 原字面「有待閉合 🔴」屬**階段 4 快照**，被誤讀成現行水位 | producer 內加 `stage` 標籤，原字面保留（歷史不改）| 產物語義；判詞不變 |

### 7.2 審計層自身判據缺陷（本輪四次迭代，全部屬判據口徑，非文檔缺陷）

| 版 | 缺陷 | 修法 |
|:-:|:--|:--|
| v1 | AA4 要求「編號無缺號」⟹ 08 缺號（設計）誤報 | 改「無重複 ＋ 缺號 ⊆ 白名單」；另 10 曾因排除出 SCRIPTS 而報缺號 ⟹ 改由 `SCRIPTS_ALL` 取編號 |
| v1 | AA5 producer 判據只認**雙引號** `"w"`，而本 O 各支一律用單引號 `'w'` ⟹ 全支假孤兒 | 改接受單／雙引號 |
| v2 | producer 判據用 `open\([^()]*?"檔名"` ⟹ 被 `os.path.join(` 內層括號擋死，全支零 producer（假孤兒反向）| 改**逐行**判定：同一行含 `open(`＋檔名＋寫模式 |
| v1 | AA6 把審計層產物（`10`/`11` JSON）也要求被推導文檔引用 ⟹ 假 FAIL | 明列 `AUDIT_LAYER_PRODUCTS` 並 print 排除清單（登記，非放寬）|
| v1 | DR1 以「本輪開始前 vs 後」比對 ⟹ 本輪改過腳本即判漂移 | 改「全鏈第一輪 vs 第二輪」（第三趟重跑全鏈）比對 |
| v4 | DR1 之產物 glob 只認 `[0-9][0-9]_*.json` ⟹ 只比對 1 份 canon 檔（覆蓋缺口 9 份中 8 份）| 改 glob 全部 `data/*.json`，僅排除驗證／審計層（現比對 **7 份**）|

⚠ 上述五次修正後 **28/28 ＋ 17/17 全綠**；並無為過閘而改任何數值或判詞。

### 7.3 產物語義（階段快照 vs canon）

`data/*.json` 分兩類，**唔可混用**；明細表見 `08_independent_verification_record.md` §四。摘要：

- 現行（canon）：`data/09_canonical_state.json`
- 階段快照（歷史）：`polarization_peaks.json`（CR1 修正前 `camb_raw_ee_peaks` 為 `[]`；**修正後已重跑** = [140,395,688,991,1300,1610,1924,2238]，修正前版留 `data/_bak_20261226/`）、`ee_structural_formula.json`（Planck 段已修 detector，重跑後 = [392,698,1013,1310,1682]）、`polarization_final.json`（帶 `stage`）、`phase_analysis.json`（含已否證候選 `44−F_{k+2}`）、`b_lensing_peaks.json`
- 驗證層：`master_verify_report.json`、`independent_verify_report.json`
- 審計層：`10_audit_verify.json`、`11_chain_rerun.json`

---

## 八、下游影響（③／⑥）

| 項 | 判定 |
|:--|:--|
| 本 O 內部下游 | 受 CR1–CR3 影響者僅**偵測器輸出**與**產物語義**；EE 公式、φ、TE、B 之數值**零改動** ⟹ 下游零重算 |
| 跨記錄下游 | 本 O 無已登記下游（register `handed_off` = 0，`problem_start` 下游欄 = 無）。上游 stale 指向（o83／o246／o110）以 handoff 通報，**不改對方檔**（詳 `REGISTER_INBOUND_20261226.md` §二–§四）|
| 版本隔離 | 本輪只讀 v10.0 樹內檔案；**零 v11.0 引用** |

---

## 九、遺留／知識項

| # | 項 | 狀態 |
|:-:|:--|:--|
| KB1 | `T1`–`T23`（`scripts/99` 測試標籤）為單字母＋數字，屬**既有**碼，依「只向後適用」保留 | ⚪ 已登記（本檔 §五）|
| KB2 | `data/polarization_peaks.json` 之 `camb_raw_ee_peaks`：CR1 修正前為 `[]`，修正後重跑 = 8 峰 | 🟢 已重生成（非遺留）|
| KB3 | 階段 4 產物之 `phase_formula` 原字面「有待閉合 🔴」保留 | ⚪ 同上（已加 `stage`）|
| KB4 | 本輪新增 6 份推導文檔 ＋ `problem_start.md` ＋ 本檔 ＋ `REGISTER_INBOUND` ＝ **9 份 md**；scripts ＋4（09/10/11 ＋ 無）；data ＋3 | 🟢 已同氣計入清冊 |

---

## 十、commit 狀態（本輪已解禁 git；實錄見末節）

本輪改動清單（全部在 `open_problems_fresh/o20_eb_polarization/` 內；**無本目錄以外任何寫入**）：

- 新增：`problem_start.md`、`03_ee_peak_detection.md`、`04_ee_integer_ladder.md`、`05_phase_chiral_closure.md`、`06_te_pair_structure.md`、`07_b_lensing_residual.md`、`08_independent_verification_record.md`、`AUDIT_VERIFY_20261226.md`、`REGISTER_INBOUND_20261226.md`
- 新增腳本：`scripts/09_canonical_state.py`、`scripts/10_audit_verify.py`、`scripts/11_chain_rerun.py`
- 新增產物／日誌：`data/09_canonical_state.json`、`data/10_audit_verify.json`、`data/11_chain_rerun.json`、`logs/`（4 檔 ＋ `logs/11/` 16 檔）
- 修改（含備份）：`scripts/01`（CR1）、`scripts/03`（CR2）、`scripts/04`（CR3）；`README.md`、`final_result.md`（四件套同步）、`SESSION_START.md`（append 審計節）、`01_problem_record.md`（append 三段）
- 備份：`scripts/_bak/20261226/`、`data/_bak_20261226/`

**commit 實錄（2026-12-26 14:34:40Z）** —— 用戶指示「commit O20 並同步至GitHub」⟹ 本輪解禁 git：

| 項 | 值 |
|:--|:--|
| SHA | `ed103bc1e5755bf5769be328f0ce61fe02759b8f` |
| parent | `2fa24d2e`（= O19）|
| 檔案 | **49 檔**（+6,102 / −70）|
| 範圍 | 全部 `open_problems_fresh/o20_eb_polarization/`；**越界 0** |
| push | `2fa24d2e..ed103bc1  master -> master` |
| 三方 SHA | LOCAL = ORIGIN = LSREM = `ed103bc1` ✅ |
| 分支頭 API 回讀 | `branches/master.sha` = `ed103bc1`，含本 commit 訊息 ＋ 時間 `2026-12-26T14:34:40Z` |
| O20 工作樹殘留 | **0**；他人改動（370 `??` / 10 `D` / 321 `M`）完全未受影響 |

**pre-commit「register gate」攔截 ＋ 逃生記錄**：首次 commit 被 hook 以 `HARD DRIFT 19`（STATUS-DRIFT 1／REF-MISSING 16／BLOCK-DRIFT 2／NO-BLOCK 761／SEED-DISAGREE 62）**拒絕**。核：`register.py check | grep -c O20` = **0** ⟹ 19 項全部屬其他主題（`O78` register=closed vs README=open；`M4`／`O140`／`O142` 之 ref 指向其他 agent 正在寫、尚未落盤之 doc）。以已登記逃生口 `REGISTER_GATE_ALLOW_DRIFT=1` 重跑，並把原因寫入 commit body —— **非**用 `--no-verify` 靜默繞過。
**API 註記**：`/commits/<sha>` 端點對本新 commit 回 422（GitHub 索引延遲），而 `/branches/master`、`git ls-remote`、本地 ref 三者皆為 `ed103bc1` ⟹ 以上述三者為權威。

---

## 十一、殘留攻堅輪審計（2026-12-26 第二輪，append-only）

> 觸發：用戶指示「繼續推殘留」。範圍：`problem_start.md` §四 全部未閉項（RE1–RE5、RE7）。**未執行任何 git 命令**（用戶未指示）。

### 11.1 新增清冊

| 類 | 檔 | 對應殘留 |
|:--|:--|:--|
| 腳本 | `scripts/12_te_pair_structure.py` | RE1、RE2 |
| 腳本 | `scripts/13_ee_amplitude.py` | RE4 |
| 腳本 | `scripts/14_phase_generating_form.py` | RE7（族掃密度）|
| 腳本 | `scripts/15_bb_lensing_structure.py` | RE3 |
| 腳本 | `scripts/16_external_precision.py` | RE5 |
| 產物 | `data/12_te_pair_structure.json` · `13_ee_amplitude.json` · `14_phase_generating_form.json` · `15_bb_lensing_structure.json` · `16_external_precision.json` | 同上 |
| 文檔 | `09_te_pair_closure.md` · `10_ee_amplitude_nogo.md` · `11_phase_generating_nogo.md` · `12_bb_lensing_nogo.md` · `13_external_precision.md` | 同上 |

### 11.2 水位變化（逐項現算）

| 支 | 前 | 後 | 說明 |
|:--|:--:|:--:|:--|
| `09_canonical_state.py` | 54/54 | **72/72** | 新增 §I–M 共 18 項（II1–II5、II3b、JJ1–JJ3、KK1–KK3、LL1–LL3、MM1–MM3）|
| `98_independent_verify.py` | 50/50 | **60/60** | 新增 CV6–CV13（不 import 12–16 任何代碼，獨立由 CAMB raw ＋ o9 data 重算）|
| `99_master_verify.py` | 82/83（🔴 FAILURES）| **81/81 全綠** | TE 段判據改為 ±77（原「中點配對」判據錯，見 CR4）；檢查數 83→81 係因舊段 12 條配對檢查被 14 條結構檢查取代 |
| `10_audit_verify.py` | 28/28 | **28/28** | AA/BB/CC/DD/EE/FF 全 PASS（新 5 支＋5 產物＋5 文檔全部納入掃描域，0 孤兒 0 斷鏈）|
| `11_chain_rerun.py` | 17/17（8 支）| **27/27**（13 支）| 鏈加 12–16；兩跑 stdout byte-identical、7+5 份產物零漂移 |

### 11.3 判據缺陷更正（全部屬**判據**，非公式）

| 碼 | 支 | 缺陷 | 修 |
|:--|:--|:--|:--|
| CR4 | `99` | 「\|D\| 平滑取峰 → 兩兩配對 → 中點 = 44·n_int」⟹ 第 6 對必然錯配（中點 2158 vs 1892，Δ=266），長期報 FAIL | 改 ±44·L₄/4 = ±77 判據 |
| CR5 | `16` | 「最高 bin ÷ bin 半寬」當峰位誤差 ⟹ Planck χ²/dof = 12.98（假張力）| 加權拋物線擬合（σ_ℓ 由協方差給）⟹ 1.11；兩版並列留檔 |
| CR6 | `09` | §M 局部變數 `sp` 覆蓋 §G 之 `te_pair_spacing` ⟹ canon JSON 該欄變 float，審計 CC `TypeError` | 改名 `spk`；canon 重跑 72/72 |
| CR7 | 文檔 | 舊判詞需降級／撤回（見下）| 新文檔載現行判，原文不改 |

### 11.4 判詞變更（附撤回）

| 項 | 舊 | 新 | 依據 |
|:--|:--|:--|:--|
| RE1 TE 成對 | 🟡 前 5 對 | 🟢 **閉**（±77，14/14；間距 154）| `scripts/12` |
| RE2 第 6 對 323 | 🟡 未解 | 🟢 **閉（偵測器缺陷）** | ℓ=2169 弱極值 \|D\|=0.0306 |
| RE3 B lensing | 🔴 開放（44n+r 猜式）| 🔴 **closed-no-go**；**44n+r 與「正三角形面剪切算符」撤回** | unlensed BB ≡ 0；FWHM 8.6×ℓ_sync；除法算式同義反覆 |
| RE4 EE 幅度 | 🔴 未開始 | 🔴 **closed-no-go** | R² 0.744／0.966（後者仍 1 自由參數）|
| RE5 外部精度 | 🟡 待數據 | 🟡 **一致但受限**；早前「12.98 張力」**撤回** | χ²/dof 1.11／0.53；s = 1.00028／1.00080 |
| RE7 Δ 生成式 | 🟡 開放 | 🔴 **closed-no-go**；右翼幾何 k=6 **否證** | 族掃 N=4955，百分位 52–97%；和律 32.3% |

### 11.5 新增殘留

RE9（±77 之 |dev| ≤ 16 來源）· RE10（σ = 666.67 之身份）· **RE11（n_int = 8+7(k−1) 之鏈／樹推導 —— 本輪最重要）**· RE12（BB 需 O83 透鏡核）· RE13（k ≥ 5 精度需細 bin）

### 11.6 誠實記錄：本輪自己踩過的兩個坑

1. `scripts/09` 手性判據一度寫成「7/7 左 max 右 min」，實測 6/7 —— 因 k=6、7 之左翼極值 \|D\| = 0.102、0.031 μK²（TE 過零處，符號無意義）。已改判「\|D\| > 0.5 之 5 峰全部成立 ＋ 記錄弱峰」。**唔可以**用 7/7 措辭。
2. RE5 首版把 bin 半寬當峰位誤差，得出「Planck 3σ 張力」——若未自我更正，會發一個假 finding。已按判據更正程序記 CR5。

**本輪範圍**：只寫 `open_problems_fresh/o20_eb_polarization/` 內檔案；未跑 git；未刪任何舊檔（舊判詞一律以新文檔覆蓋語義，原文保留）。

---

## 十二、第三輪審計：階梯起源（RE11，append-only）

> 觸發：用戶「繼續」。範圍：`problem_start.md` §四 之 RE11（最重要殘留）＋ RE9。**未執行任何 git 命令。**

### 12.1 新增

- 腳本 `scripts/17_ladder_origin.py`（RE11 四閘：dof 帳／命名密度／鏈譜窗選擇／聲學標度；RE9 偏差結構）
- 產物 `data/17_ladder_origin.json`
- 文檔 `14_ladder_origin.md`

### 12.2 結果

| 閘 | 判 | 關鍵數字 |
|:--|:--:|:--|
| RA dof 帳 | ✅ | a₀ − d = 1 精確 ⟹ 梯子 = {1+d·k}；**dof 2→1** |
| RB 命名密度 | 🔴 | hits(8) = 5、hits(7) = 4；控制組 t=1..20 中位 = 5 ⟹ 命名零選擇力 |
| RC 鏈譜選擇 | 🔴 | mod-44／mod-88 之 7 窗 × 5 功能量，最極端百分位 **13.6%**（純計數效應）⟹ **路線封閉** |
| RE 聲學標度 | ✅ | ℓ_A = π/θ_s = **301.729**（CAMB `thetastar` = 1.041198）；ℓ_A/44 = **6.8575** ⟹ round = **7** = 實測 d；量化誤差 **+2.08%**；EE 實測間距均 307.17 vs 308（**−0.27%**）|
| RD 偏差結構 | 🔴 | mid − ℓ_E 散度 7.41；最佳候選（零修正）RMS **7.21** ⟹ 無代數結構 |

**判詞**：RE11 由「裸整數 7，無來源」→ 🟡 **「d = round(ℓ_A/ℓ_sync)，即聲學標度量化到 44-格」**；新增殘留 **RE14**（`+1` 偏移與取整規則）。

### 12.3 水位變化

| 支 | 前 | 後 |
|:--|:--:|:--:|
| `09_canonical_state.py` | 72/72 | **76/76**（新增 NN1–NN4）|
| `98_independent_verify.py` | 60/60 | **63/63**（新增 CV14–CV16）|
| `10_audit_verify.py` | 28/28 | **28/28**（EE1 掃描域加 `14_ladder_origin.md`）|
| `11_chain_rerun.py` | 27/27（13 支）| **14 支 ×2 跑**（加 `17`）|

### 12.4 判據更正（本輪）

| 碼 | 支 | 缺陷 | 修 |
|:--|:--|:--|:--|
| CR9 | `scripts/17` 之假設 | 「階梯由鏈 Laplacian 譜選出」被否（13.6%）| 記為封閉路線，改走聲學標度 |
| CR10 | `scripts/98` C4 | 掃整份 `SESSION_START.md` 搵推導後發現 ⟹ 與 append-only 衝突 | 只核 append 標記前原文段（同 DD1 口徑）|

### 12.5 CR8 符號更正（跨記錄）

canonical 來源：`main_problems/p3_cmb_cl/final_result.md` 第 33–35／59 行 ⟹ **ℓ_sync = 44 = N_d；88 = 2N_d**。
本 O 四份文檔（`SESSION_START.md`／`02_complete_record.md`／`04_ee_integer_ladder.md`／`problem_start.md`）之「44 = 2N_d」已 append 附註更正；原文保留；腳本常數無誤。

---

## 十三、第三輪下半審計：RE14 窗條件（append-only）

> 觸發：用戶「繼續」（續 §十二）。範圍：RE14（`14_ladder_origin.md` 之殘留）。**未執行任何 git 命令。**

### 13.1 新增

- 腳本 `scripts/18_ladder_window.py` · 產物 `data/18_ladder_window.json` · log `logs/18_ladder_window.txt`
- 文檔 `15_ladder_window.md`

### 13.2 結果

| 閘 | 判 | 數字 |
|:--|:--:|:--|
| 生成式族全掃（F1–F4 × c = 0..4）| ✅ | `⌊k·r⌋+2` ＝ `⌈k·r⌉+1` ＝ `7k+1`（3 個等價方案）；`round(k·r)+c` **全滅** |
| 窗反解 | ✅ | `7−1/k ≤ r < 7`，最緊 k=7 ⟹ **r ∈ [48/7, 7) ⟺ ℓ_A ∈ [301.714, 308)** |
| 邊距 | ⚠️ 刀刃 | 現值 ℓ_A = 301.7286 ⟹ 距下緣 +0.0143 = **+0.16σ**（σ(ℓ_A) = 0.0899）|
| 失效模式 | ✅ | ℓ_A < 301.714 ⟹ n_int(7) = 49 ⟹ **ℓ_E(7) = 2194**；r → 7 ⟹ 2282 |
| 檢定可用性 | ⚠️ | Planck EE 可靠峰止於 ℓ = 1682 ⟹ k=7 未測；CAMB 之 k=7 循環 ⟹ 刀刃**維持未測** |

### 13.3 水位

| 支 | 前 | 後 |
|:--|:--:|:--:|
| `09_canonical_state.py` | 76/76 | **81/81**（＋OO1–OO5）|
| `98_independent_verify.py` | 63/63 | **66/66**（＋CV17–CV19）|
| `10_audit_verify.py` | 28/28 | **28/28**（CR11 修後）|
| `11_chain_rerun.py` | 14 支 | **15 支**（＋`18`）|

### 13.4 判據更正

| 碼 | 支 | 缺陷 | 修 |
|:--|:--|:--|:--|
| CR11 | `10` EE1 | `CMB-S4` 判為內部碼 `S4`（**假陽性**）| 掃描前消毒 `EXT_TOKENS`（CMB-S4／SPT-3G／ACT-DR6 等）；掃描域不減 |
| CR12 | `98` CV17 | `math` 以 `_m` 匯入且 `_m` 後被覆寫為 str ⟹ AttributeError | 改 `int(_r·k)`（r>0 ⟹ ≡⌊⌋），零 import 依賴 |

### 13.5 判詞

RE14 由「`+1` 偏移 ＋ 取整規則（2 項）」→ **單項殘留：加法常數 `c = 2`（≡ `+1`）之來源**。
新增**可證偽預言**：`ℓ_A ∈ [301.714, 308)`；失效模式 `ℓ_E(7) = 2194`（現行 2238），需 EE 高 ℓ 精確峰位方可裁決（SPT-3G／ACT-DR6／CMB-S4），**非本輪可決**。

---

## 十四、第三輪末審計：RE13／RE9（append-only）

> 觸發：用戶「繼續」（續 §十三）。**未執行任何 git 命令。**

### 14.1 新增
- 腳本 `scripts/19_re13_re9_subbin.py` · 產物 `data/19_re13_re9_subbin.json` · log `logs/19_re13_re9_subbin.txt`
- 文檔 `16_re13_re9_closure.md`（含 §七 CR14 追加）

### 14.2 結果

| 閘 | 判 | 數字 |
|:--|:--:|:--|
| RA1 sub-bin 有效 | ✅ | σ_ℓ 細於 bin 寬（k=3: 6.36 vs Δℓ/√12 = 2.60＋量化）|
| RA2 k ≥ 5 可判 | ✅ | k=5 σ_tot = **7.12** ≤ 11 |
| RA3 EE 三峰相容 | ✅ | χ²/dof = 2.21，p = 0.084（邊緣；k=3 之 +2.29σ 為主）|
| RB1 中心優於 null | 🔴 | p = **0.056**（邊緣，未達 95%）|
| RB2 漂移不可靠 | ✅ | 探測器1 ρ=+0.786 vs 探測器2 ρ=+0.429，\|Δρ\|=0.357 |
| RB3/RB4 間距 = 154 | ✅ | 153.0（−0.65%）／155.4（+0.9%）|

### 14.3 水位

| 支 | 前 | 後 |
|:--|:--:|:--:|
| `09_canonical_state.py` | 81/81 | **86/86**（＋PP1–PP5）|
| `98_independent_verify.py` | 66/66 | **69/69**（＋CV20–CV22）|
| `10_audit_verify.py` | 28/28 | **28/28** |
| `11_chain_rerun.py` | 15 支 | **16 支**（＋`19`）|

### 14.4 更正（本節最重要）

| 碼 | 內容 |
|:--|:--|
| CR13 | **範疇錯**：RE9 之偏差係「IDCM vs CAMB 理論」，非觀測 ⟹ v1 之 χ²/σ = 9.42 撤回，改 null-model |
| CR14 | **同輪自我推翻**：k 漂移（ρ=+0.786）係探測器依賴 ⟹ 撤回；穩健部分僅「間距 154」與「中心 16% 格寬」|
| CR15 | `98` glob `startswith("o9")` 誤中 `o99_light_ontology`；`res`/`results` 名不符 |

### 14.5 判詞
RE13 🟡（k=5 已判 ✅；k≥6 需 σ_ℓ ≤ 11 且 ℓ_max ≥ 2300）；RE9 🟡（近似律；漂移撤回）；新增 **RE15**（pair 配對歧義）。

---

## 十五、第三輪末（續）審計：RE15 去配對化（append-only）

> 觸發：用戶「繼續」（續 §十四）。**未執行任何 git 命令。**

### 15.1 新增
- 腳本 `scripts/20_re15_lattice_alignment.py` · 產物 `data/20_re15_lattice_alignment.json` · log `logs/20_re15_lattice_alignment.txt`
- 文檔 `17_re15_lattice_alignment.md`

### 15.2 結果

| 閘 | 判 | 數字 |
|:--|:--:|:--|
| RL1 方法 sanity | ✅ | δ̄(ℓ_E, ℓ_E) = 0.00 |
| RL2 相位檢定內在界限 | ✅ | null δ̄ 均值 38.31 vs \|Δ\| 均值 38.50（0.24%）⟹ p 下界 0.0835 |
| RL3 精度 | ✅ | **δ̄ = 6.43** ≤ 11（四分之一格；δ_med 6.50）|
| RL4 ±77 vs ℓ_A/4 | ✅ | 6.43 vs 6.51（不可分辨）|
| RL5 ±77 vs ±0 | ✅ | 6.43 vs 77.71（0/14 落半格）|
| RL6 間距匹配 | ✅ | lattice 153.62 vs 極值 153.46 = **+0.10%** |
| 覆蓋 | — | 命中半格 **14/14**、四分之一格 13/14 |

### 15.3 水位

| 支 | 前 | 後 |
|:--|:--:|:--:|
| `09_canonical_state.py` | 86/86 | **90/90**（＋QQ1–QQ4）|
| `98_independent_verify.py` | 69/69 | **71/71**（＋CV23–CV24；獨立重算 δ̄ = 6.43、間距比 1.0010）|
| `10_audit_verify.py` | 28/28 | **28/28** |
| `11_chain_rerun.py` | 16 支 | **17 支**（＋`20`）|

### 15.4 更正

| 碼 | 內容 |
|:--|:--|
| CR16 | **方法論界限（新立）**：梳狀 lattice 之相位 null 均值 ≈ \|Δ\| 均值 ⟹ p 下界 = δ̄/77，**相位檢定本質無法達 5σ**。判據改為精度 ＋ 間距匹配。 |
| CR17 | RE15 由 🟡 → 🟢：去配對化後配對歧義消失；δ̄ = 6.43、14/14 半格。 |

### 15.5 判詞
RE9／RE15 = 🟢 **±77 為真結構律（精度 6.43 = 8.3% 格寬；間距 +0.10%）**，惟「相位顯著性」不可用 p 值表述（CR16）；殘留 = ±77 與 ℓ_A/4 不可分辨（併入 RE13）。

---

## 十六、第三輪末（續二）審計：RE14 收尾（append-only）

> 觸發：用戶「繼續」（續 §十五）。**未執行任何 git 命令。**

### 16.1 新增
- 腳本 `scripts/21_re14_acoustic_phase.py` · 產物 `data/21_re14_acoustic_phase.json` · log `logs/21_re14_acoustic_phase.txt`
- 文檔 `18_re14_acoustic_phase.md`

### 16.2 結果

| 閘 | 判 | 數字 |
|:--|:--:|:--|
| RR1 canon 相位 ≡ CAMB 相位 | ✅ | 0.3303 vs 0.3725（Δ 0.042）|
| RR2 反推 c → 2 | ✅ | **2.054 → 2**（canon c = 2）|
| RR3 逐 k c 為常數 | ✅ | [2.58 … 2.10]，散度 **0.160** |
| RR4 EE − TT ≈ +0.5 | ✅ | **+0.530**（反相 ✓）|

### 16.3 水位

| 支 | 前 | 後 |
|:--|:--:|:--:|
| `09_canonical_state.py` | 90/90 | **94/94**（＋RR1–RR4）|
| `98_independent_verify.py` | 71/71 | **73/73**（＋CV25–CV26；獨立得相位 0.3729、c = 2.057）|
| `10_audit_verify.py` | 28/28 | **28/28** |
| `11_chain_rerun.py` | 17 支 | **18 支**（＋`21`）|

### 16.4 更正

| 碼 | 內容 |
|:--|:--|
| CR18 | **欄位錯**：CAMB total 欄序 `0=TT,1=EE,2=BB,3=TE`；首版 col 2（BB）當 EE ⟹ 「EE 峰」2 個（1849.3／2102.0）實為 BB 透鏡峰。已修，首版數字作廢。 |
| CR19 | **提醒**：canon ℓ_E 係對 Planck 觀測峰擬合，CAMB 峰系統高 +25.4→+4.5 ⟹ CAMB 峰**不可**當 canon 驗證，只可作相位獨立來源。 |

### 16.5 判詞
RE14 = 🟢 **重新分類閉合**：`c = 2` 係 EE 聲學相位（0.372 ℓ_A）量化到 44-格之整數部分；鏈結構只供間距（r = ℓ_A/ℓ_sync）。殘留僅 RE13（k ≥ 6 精度）、RE10（幅度擬合值）、RE12（BB 需 O83）。

---

## 十七、第四輪審計：RE10 ＋ CR20（CAMB D_ℓ 單位錯）（append-only）

> 觸發：用戶「繼續推」。**未執行任何 git 命令。**

### 17.1 新增
- 腳本 `scripts/22_re10_amplitude_envelope.py` · 產物 `data/22_re10_amplitude_envelope.json` · log `logs/22_re10_amplitude_envelope.txt`
- 文檔 `19_re10_amplitude_envelope.md`

### 17.2 CR20：單位錯（本節最重要）

`CAMB get_cmb_power_spectra(CMB_unit="muK")` 預設 `raw_cl=False` ⟹ **已回 D_ℓ**。
`19(B2)／20／21／22` 及 `98` CV 塊再乘 ℓ(ℓ+1)/2π ⟹ 多一個平滑遞增因子（影響極值／峰位 5–10 喺高 ℓ）。
`01–04／12／13／15／99` 用 `raw_cl=True`（回 C_ℓ）⟹ 乘法正確、未受影響。
**修正後全部重跑**；98 之 CV 塊同修。

### 17.3 判詞反轉（CR21／CR22）

| 項 | 錯版 | 正版 |
|:--|--:|--:|
| 兩探測器 ρ₂ | +0.429（Δρ 0.357 ⟹ 撤回漂移）| **+0.786（Δρ 0.000 ⟹ 漂移成立）** |
| RE15 δ̄ / δ_med | 6.43 / 6.50 | **6.93 / 5.00** |
| RE15 命中 ≤11 / ≤22 | 13/14 / 14/14 | **11/14 / 14/14** |
| 間距比 | +0.10% | **−0.55%** |
| RE14 CAMB 相位 / 反推 c | 0.3725 / 2.054 | **0.3213 / 1.703** |
| RE14 逐 k c 散度 | 0.160 | **0.070** |
| EE − TT | +0.530 | **+0.604** |
| canon vs CAMB EE 峰 | 差 +25.4→+4.5（CR19）| **差 ≤ 8.8（0.4%）⟹ 獨立印證** |
| RE10 σ | 🔴 餘 1 自由參數 | 🟢 **ΛCDM 阻尼寬度**（CAMB 647.88 vs DATA 666.57，2.80%；R² 0.9698）|

**CR14 與 CR19 均撤回。** 教訓：自我否證亦需舉證 —— 撤回前先核撤回者自身。

### 17.4 水位

| 支 | 前 | 後 |
|:--|:--:|:--:|
| `09_canonical_state.py` | 94/94 | **98/98**（PP5 改回；＋SS1–SS4）|
| `98_independent_verify.py` | 73/73 | **73/73**（CV21 改回；CV23/24/25/26 重算：δ̄ 6.93、間距比 0.9945、相位 0.3213、c 1.703、ρ +0.786）|
| `10_audit_verify.py` | 28/28 | **28/28** |
| `11_chain_rerun.py` | 18 支 | **19 支**（＋`22`）|

---

## 十八、第四輪（續）審計：RE9 漂移診斷（append-only）

> 觸發：用戶「繼續」。**未執行任何 git 命令。**

### 18.1 新增
- 腳本 `scripts/23_re9_drift_diagnosis.py` · 產物 `data/23_re9_drift_diagnosis.json` · log `logs/23_re9_drift_diagnosis.txt`
- 文檔 `20_re9_drift_diagnosis.md`

### 18.2 結果

| 閘 | 判 | 數字 |
|:--|:--:|:--|
| SA `b_TE > b_lat` | ✅ | 155.211 ± 0.707 vs 153.615（**+2.3σ**）|
| 候選相容 | ✅ | **PR1 = 2(b_TE − b_lat) = +3.191** vs 實測 s = +2.679 ± 1.171（**0.4σ**）|
| 相位解釋排除 | ✅ | PR4 = 0 距 **2.3σ** |
| SC 漂移顯著 | 🔴 | OLS p = **0.071**（Spearman p = 0.036）⟹ 邊緣，已誠實標註 |
| 佐證 | — | pair 間距均 151.57（−1.58% vs 154）；`b_EE` = 306.464（canon 308 −0.5%）|

### 18.3 水位

| 支 | 前 | 後 |
|:--|:--:|:--:|
| `09_canonical_state.py` | 98/98 | **102/102**（＋TT1–TT4）|
| `98_independent_verify.py` | 73/73 | **75/75**（＋CV27–CV28；獨立得 b_TE 155.211±0.707、PR1 +3.19、s +2.679±1.171）|
| `10_audit_verify.py` | 28/28 | **28/28**（CR23 修後）|
| `11_chain_rerun.py` | 19 支 | **20 支**（＋`23`）|

### 18.4 更正
| 碼 | 內容 |
|:--|:--|
| CR23 | 候選名 `P1–P5` 違反單字母＋數字禁令 ⟹ EE1 抓出 ⟹ 改 `PR1–PR5`（JSON key 同步）|

### 18.5 判詞
RE9 漂移 = 🟢 **已診斷**（間距不匹配累積：TE 極值梳 155.2 vs 晶格 153.6）；**相位解釋排除**；新增 **RE16**（TE 梳 vs EE 梳步距差 1.3% 之來源）。

---

## 十九、第四輪（續二）審計：RE16 收尾（append-only）

> 觸發：用戶「繼續」。**未執行任何 git 命令。**

### 19.1 新增
- 腳本 `scripts/24_re16_acoustic_period.py` · 產物 `data/24_re16_acoustic_period.json` · log `logs/24_re16_acoustic_period.txt`
- 文檔 `21_re16_acoustic_period.md`

### 19.2 結果

| 閘 | 判 | 數字 |
|:--|:--:|:--|
| RC2 兩梳 Hilbert 週期一致 | ✅ | P_EE 312.47 vs P_TE 313.55（**0.35%**）|
| RC3 包絡位移存在 | ✅ | 峰偵測 vs 週期：EE −2.18%、TE −1.48% |
| RC4 相位漂移解釋跨度 | ✅ | ℓ_A(6+Δφ) = **1834.00** = 實測 1834.00（**0.000%**）|
| RC5 φ 有漂移 | ✅ | Δφ = **+0.0783**（φ: 0.309 → 0.387）|
| RC1a/b Hilbert 絕對週期 ≈ ℓ_A | 🔴 | 310–315 vs 301.73 ⟹ **方法偏差**（σ 依賴，CR25）|

### 19.3 水位

| 支 | 前 | 後 |
|:--|:--:|:--:|
| `09_canonical_state.py` | 102/102 | **106/106**（＋UU1–UU4）|
| `98_independent_verify.py` | 75/75 | **77/77**（＋CV29–CV30；獨立 Δφ +0.0783、跨度 1834.00 = 1834.00）|
| `10_audit_verify.py` | 28/28 | **28/28**（CR24 修後）|
| `11_chain_rerun.py` | 20 支 | **21 支**（＋`24`）|

### 19.4 更正
| 碼 | 內容 |
|:--|:--|
| CR24 | 候選名 `C1–C5` 單字母 ⟹ EE1 抓出 ⟹ 改 `RC1–RC5` |
| CR25 | Hilbert 絕對週期受 σ 偏差 ⟹ 只作同週期比對，不作絕對量 |

### 19.5 判詞
RE16 🟢 **閉**（兩機制：包絡位移 ＋ 相位漂移）；殘留只剩 🟡 RE13（k=6/7 數據受限）與 🟡 RE12（BB 需 O83）。

---

## 二十、第五輪審計：高 ℓ EE 數據 ＋ RE13 收尾（append-only）

> 觸發：用戶問「最新觀察數據是否已達 2300」。**未執行任何 git 命令。**

### 20.1 答案
**已遠過。** ACT DR6 2025 EE 至 ℓ = 8319；SPT-3G D1 2025 至 ℓ = 3974；SPTpol 至 7499（皆帶 σ）。原限制只係本地檔（Planck binned，ℓ_max = 1988）。

### 20.2 新增
- 公開原始數據（LAMBDA）：`data/raw/EE_data_2026feb.dat`、`TE_data_2026feb.dat`（36 KB 各）、`act_dr6_binning_20.tar.gz`（15 MB → `data/raw/act_b20/`，18 MB，**大檔入 `.gitignore`**）
- 腳本 `scripts/25_re13_highell.py`、`scripts/26_re13_act_dr6_b20.py`
- 產物 `data/25_re13_highell.json`、`data/26_re13_act_dr6_b20.json`
- 文檔 `22_re13_high_ell_act_dr6.md`

### 20.3 結果

| 數據 | Δℓ | σ_tot | 判 |
|:--|--:|--:|:--|
| SPT-3G D1 2025 | 50 | ≈ 14.5 | 🔴 不可判（量化底 14.4）；k=6 −0.54σ、k=7 −1.78σ 相容 |
| ACT DR6 binning_50 | 50 | ≈ 14.5 | 同上（k=2..5 相容；兩實驗一致 \|z\| ≤ 0.39）|
| **ACT DR6 binning_20** | **21** | k=7 **8.66** ✅／k=6 14.82 🔴 | **k=7 已判**：dev −12.04 = **−1.39σ**；χ²/dof **0.44**（p 0.850）|

判別力：排除「移一格 ±44」於 k=2,3,4,5,7 達 **3.7–6.5σ**；k=6 只 2.5σ。
±77 vs ℓ_A/4 = 75.43 仍需 σ_ℓ ≲ 1.5 ⟹ **RE17 新開**。

### 20.4 水位

| 支 | 前 | 後 |
|:--|:--:|:--:|
| `09_canonical_state.py` | 106/106 | **110/110**（＋VV1–VV4）|
| `98_independent_verify.py` | 77/77 | **79/79**（＋CV31–CV32；獨立得 k=7 頂點 2225.96 ± 8.66）|
| `10_audit_verify.py` | 28/28 | **28/28** |
| `11_chain_rerun.py` | 21 支 | **23 支**（＋`25`、`26`）|

### 20.5 更正
| 碼 | 內容 |
|:--|:--|
| CR26 | `25` 之窗由固定 ±110 改為「最近 5 bin（最遠 ≤ 3.2Δℓ）」——因 Δℓ = 50 時固定窗只餘 4 點 |
| — | `98` 之 CV31 路徑初版用雙層 dirname ⟹ 檔案找不到 ⟹ 修正為單層 |

---

## 二十一、第五輪（續）審計：RE17 共享偏移 ＋ RE18（append-only）

> 觸發：用戶「繼續」。**未執行任何 git 命令。**

### 21.1 新增
- 腳本 `scripts/27_re17_offset.py` · 產物 `data/27_re17_offset.json` · log `logs/27_re17_offset.txt`
- 文檔 `23_re17_offset.md`

### 21.2 結果

| 量 | 值 |
|:--|:--|
| TE 共享偏移 d（統計）| **76.034 ± 0.703** |
| z(77) / z(75.43) | −1.37σ / +0.86σ ⟹ **兩者皆相容（未判別）** |
| 常數模型 χ²/dof | **7.23**（dof 10）⟹ inflate ×2.69 ⟹ σ_d = 1.889 ⟹ z(77) −0.51σ、z(75.43) +0.32σ |
| 保守版（含 Δℓ/√12）| d = 73.346 ± 2.237（z −1.63σ / −0.93σ）|
| EE 共享偏移 δ | **+1.331 ± 1.538**（+0.87σ）⟹ canon 位置無需整體移 |

### 21.3 新發現 RE18
**±77 常數律喺 ACT DR6 精度下散度超噪 2.69×**（χ²/dof 7.23；逐點 dev 達 −4.39σ、+4.00σ、+3.29σ、+3.00σ）。
兩解釋未分：(a) 物理近似（與 `20_re9_drift_diagnosis.md` 之間距不匹配一致）(b) 估計器偏差（Δℓ=21 下拋物線對非對稱極值）。
**判別法（下一步）**：三獨立 TE 譜（ACT b20／ACT b50／SPT-3G D1）同 k 比 dev —— 偏差隨 Δℓ 變 ⟹ 估計器；不變 ⟹ 物理。

### 21.4 水位

| 支 | 前 | 後 |
|:--|:--:|:--:|
| `09_canonical_state.py` | 110/110 | **114/114**（＋WW1–WW4）|
| `98_independent_verify.py` | 79/79 | **80/80**（＋CV33；獨立 d = 76.045 ± 0.703）|
| `10_audit_verify.py` | 28/28 | **28/28** |
| `11_chain_rerun.py` | 23 支 | **24 支**（＋`27`）|

### 21.5 判詞
RE17 🟡（未判別；需 σ_d ≲ 0.4）；**RE18 🟡 新開**（常數律散度超噪，判別法已定）。

---

## 二十二、第六輪審計：RE18 判別（append-only）

> 觸發：用戶「好」。**未執行任何 git 命令。**

### 22.1 新增
- 腳本 `scripts/28_re18_discrimination.py` · 產物 `data/28_re18_discrimination.json` · log 同名 `.txt`
- 文檔 `24_re18_discrimination.md`

### 22.2 三測試

| 測試 | 結果 | 判 |
|:--|:--|:--|
| TS1 估計器矩陣（5 估計器，同一 ACT b20 TE）| χ²/dof = 7.23／20.62／12.28／5.39／42.16 | ✅ 排除估計器偏差 |
| TS0 局部擬合噪聲檢定 | 局部 χ²/dof = **1.01** | ✅ 排除 σ 低估 |
| TS2 跨譜（5 譜，Δℓ 21／30／50）| 101 對比、一致 71（70%）；平均差 −2.2…+2.9 無 Δℓ 趨勢 | ✅ 再排除估計器 |
| TS3 穩定位（4/11）| d = **77.477 ± 1.039**、χ²/dof = **9.65** | ✅ 散度非雜訊 |

**判詞：RE18 🟢 閉 —— (a) 物理**：±77 只係近似律，殘差真實（RMS 10–13 = 25–30% 格寬）。
**副作用**：穩定位 d = 77.477 ± 1.039 ⟹ z(77) +0.46σ、z(75.43) +1.97σ —— RE17 仍未判別，但傾向 77。

### 22.3 水位

| 支 | 前 | 後 |
|:--|:--:|:--:|
| `09_canonical_state.py` | 114/114 | **118/118**（＋XX1–XX4）|
| `98_independent_verify.py` | 80/80 | **81/81**（＋CV34；獨立局部 χ²/dof = 1.10）|
| `10_audit_verify.py` | 28/28 | **28/28**（CR29 修後）|
| `11_chain_rerun.py` | 24 支 | **25 支**（＋`28`）|

### 22.4 更正
| 碼 | 內容 |
|:--|:--|
| CR27 | XS3 高斯估計器失敗（局部 χ²/dof 8.57）⟹ 首版污染估計器散度度量 ⟹ 剔除 |
| CR28 | ±77 標為 **🟡 近似律**（殘差已量化），不可作精確結構律；殘差 k-結構本 O 內未推 |
| CR29 | 文檔 24 用 E1–E5／T0–T3 單字母 ⟹ EE1 抓出 ⟹ 改 XS1–XS5／TS0–TS3 |

---

## 二十三、第七輪審計：RE19 ＋ **CR30 撤回 RE18**（append-only）

> 觸發：用戶「繼續」。**未執行任何 git 命令。**

### 23.1 新增
- 腳本 `scripts/29_re19_te_structure.py` · 產物 `data/29_re19_te_structure.json` · log 同名 `.txt`
- 文檔 `25_re19_te_structure.md`；`24_re18_discrimination.md` 末尾 append 附註（原文不動）

### 23.2 ★ CR30 —— 上一輪判詞撤回
```
譜間 χ²/dof（4 支獨立 TE 譜同位置）：中位 3.47、均值 4.43、最大 12.90
⟹ 各實驗分歧遠超 σ_stat ⟹ σ_stat 只係「內部誤差」
⟹ RE18 §二 TS1 之「五估計器皆超噪 ⟹ 估計器排除」不成立（同一數據、同一模型族）
⟹ RE18 §三 TS0 之「局部 χ²/dof = 1.01 ⟹ 噪聲排除」只排除每-bin σ 低估
⟹ RE18 判詞「(a) 物理」**撤回**，改判 🟡 重開（物理 vs 模型系統未分）
```

### 23.3 RE19 結果

| 膨脹版模型 | χ²/dof |
|:--|--:|
| M0 常數 | 104.23 |
| M1 線性漂移 | 116.73 |
| M2 側別 | 100.36 |
| M3 漂移+側別 | 112.84 |
| M4 漂移+側別+交互 | **35.50** |

```
最低 35.50 ⟹ 無任何低階 k-結構 ⟹ 殘差屬非結構性波浪（振幅 ~10 ℓ = 格寬 23%）
膨脹 M1：a = 73.405 ± 0.439、s = −0.609 ± 0.296（s 與 s_EE = +2.679 反號，z = −3.75σ）
交叉核 ACT b20（11 位置）：a = 75.385 ± 0.723、s = −2.597 ± 0.677、χ²/dof = 6.40
```

### 23.4 水位

| 支 | 前 | 後 |
|:--|:--:|:--:|
| `09_canonical_state.py` | 118/118 | **122/122**（＋YY1–YY4）|
| `98_independent_verify.py` | 81/81 | **82/82**（＋CV35；獨立譜間中位 3.47）|
| `10_audit_verify.py` | 28/28 | **28/28** |
| `11_chain_rerun.py` | 25 支 | **26 支**（＋`29`）|

### 23.5 判詞
**RE18 🟡 重開**（CR30）· **RE19 🟡 新開**（無低階結構）· RE17 🟡（σ 不可信）· RE12 🟡（需 O83）· 其餘 🟢。

---

## 二十四、第八輪審計：RE20 ΛCDM 自身 d(k) ＋ **CR31 canon 降級**（append-only）

> 觸發：用戶「繼續」。**未執行任何 git 命令。**

### 24.1 新增
- 腳本 `scripts/30_re20_lcdm_dk.py`（事前宣告）、`scripts/31_re20b_weighted.py`（**POST-HOC**）
- 產物 `data/30_re20_lcdm_dk.json`、`data/31_re20b_weighted.json`；log 同名 `.txt`
- 文檔 `26_re20_lcdm_dk.md`

### 24.2 事前一輪（無權重）

| 閘 | 判 | 值 |
|:--|:--:|:--|
| PA ΛCDM d(k) 非定值 | ✅ | σ = **10.81**（均值 74.59、範圍 [52.18, 89.44]）|
| PB 無權 r ≥ 0.5 | 🔴 | **+0.351** |
| PC RMS 改善 ≥ 2× | 🔴 | 13.17 → 13.06（1.0×）|
| PD 均值 ∈ [74, 78] | ✅ | 74.59 |

⟹ 無權重判唔到：被 σ = 12–25 之高 k 側點主導（k6hi σ 24.7、k7hi σ 19.3、k7lo σ 12.2）。

### 24.3 POST-HOC 加權

```
χ²(d_obs − 77)     = 54.9 / 10 ⟹ 5.49
χ²(d_obs − d_CAMB) = 18.4 / 10 ⟹ 1.84
改善 2.98× ；加權 r = +0.868 ；σ ≤ 5 子集（n=7）RMS 5.69 → 3.26
QA/QB/QC/QD 四閘全 PASS
```

### 24.4 判詞
- **RE19 🟢 閉**：波浪 = ΛCDM 自身 d(k)
- **RE18 🟢 閉**：散度來源識別（非「物理 vs 模型系統」二分）
- **RE17 解散**：常數之爭係假問題
- **CR31**：canon `ℓ_TE = ℓ_E ± 77` 降級為 **🟡 ΛCDM 平均值（74.59）之四捨五入**，非 IDCM 獨立結構預言
- **RE21 新開**：若保留 TE 峰律，須導出 d(k) 之 k-依賴（IDCM 結構量）

### 24.5 水位

| 支 | 前 | 後 |
|:--|:--:|:--:|
| `09_canonical_state.py` | 122/122 | **126/126**（＋ZZ1–ZZ4）|
| `98_independent_verify.py` | 82/82 | **84/84**（＋CV36–CV37；獨立 χ² 改善 2.98×、d(k) σ 10.81）|
| `10_audit_verify.py` | 28/28 | **28/28** |
| `11_chain_rerun.py` | 26 支 | **28 支**（＋`30`、`31`）|

### 24.6 更正
| 碼 | 內容 |
|:--|:--|
| CR31 | canon ±77 降級（見 24.4）|
| CR32 | `31` 初版把輸出檔名綁在變數 `OUTF` ⟹ audit AA5 報「無 producer」⟹ 改為 `open(os.path.join(OUT, "31_...json"), "w")` 同行 |
| CR33 | `98` 缺 `import json`（CV36 用 json.load） ⟹ 補 import |

---

## 二十五、第九輪審計：RE21 no-go ＋ **CR34 canon 撤回**（append-only）

> 觸發：用戶「繼續推」。**未執行任何 git 命令。**

### 25.1 新增
- 腳本 `scripts/32_re21_derive_dk.py` · 產物 `data/32_re21_derive_dk.json` · log 同名 `.txt`
- 文檔 `27_re21_derive_dk_no_go.md`

### 25.2 結果

| 閘 | 判 | 值 |
|:--|:--:|:--|
| AB1 d_CAMB mod 44 不聚簇 | ✅ | Rayleigh **p = 0.229**（R 0.387、Z 1.50）|
| AB2 d_obs mod 44 不聚簇 | ✅ | **p = 0.630**（R 0.219）|
| AB3 \|corr(d_CAMB, Δ_EE)\| < 0.5 | ✅ | **−0.277** |
| AB4 verdict | ✅ | **no-go** |

```
mod 44 範圍 [1.44, 41.61] ⟹ 均勻鋪滿 0–44 ⟹ 44-格量化表達唔到 d(k) 之 k-依賴
Δ(k) = [+1, +2, +4, +10, +16]（k=3..7）與 d_CAMB 無關
```

### 25.3 判詞
**RE21 🟢 閉 —— no-go**。**CR34**：canon `ℓ_TE = ℓ_E ± 77` **撤回**（CR31 降級 + 本支 no-go ⟹ 無替代路徑）。
O20 之 TE 內容只保留 RE15 之近似對齊（δ̄ 6.43、14/14 半格、間距 +0.10%）。
仍然成立：EE 階梯、EE 聲學相位 c=2、ℓ_A 量化。

### 25.4 水位

| 支 | 前 | 後 |
|:--|:--:|:--:|
| `09_canonical_state.py` | 126/126 | **130/130**（＋AB1–AB4）|
| `98_independent_verify.py` | 84/84 | **85/85**（＋CV38；獨立 R 0.387、p 0.224）|
| `10_audit_verify.py` | 28/28 | **28/28** |
| `11_chain_rerun.py` | 28 支 | **29 支**（＋`32`）|

---

## 二十六、第十輪審計：O83 入站處理（append-only，2026-12-30）

> 觸發：用戶「檢查並處理 handoff」。**未執行任何 git 命令。**

### 26.1 入站賬目（`register.py status --pid O20`，2026-12-30 18:53）

| # | ts | 來源 | 內容 | 狀態 |
|:-:|:--|:--|:--|:--|
| 1 | 17:26:54 | O83 | 收 12-26 回報；O20 七 base 全部 ≡22 (mod 44) ⟹ 落 A3′ 奇模扇區 | `[回覆]` |
| 2 | 17:26:55 | O83 | 問題：候選對映上限 1914、第 7 峰 2222 超出；問半整數位移與顯式式 | 待承接 |
| 3 | 18:29:45 | O83 | 自查補件：ℓ_n = 44(n+½) = 22(2n+1)，n = 0..43 | 待承接 |
| 4 | 18:29:45 | O83 | ★A3″：請 O20 定 (a) n 無上限 抑或 (b) 第 7 峰屬外推 | 待承接 |

幽靈 handoff（文檔式 append）：關鍵詞掃 `SESSION_START.md`／`01_problem_record.md` = **0 命中** ⟹ 幽靈 **0 條**。

### 26.2 機核（`scripts/33_o83_cross_check.py`，AD1–AD6 全 PASS）

```
AD1 ℓ_E − Δ = 44·n_int + 22         7/7 精確
AD2 n_int = ⌊k·r⌋ + 2               [8,15,22,29,36,43,50]（r = 6.857468）
AD3 O83 ℓ_n = 22(2n+1)              復現 base 7/7 逐位相同
AD4 越界 2222 − 1914 = 308           = 44×7（恰好 1 個階梯步）
AD5 γ_(87−n) = γ_n（60 位精度）       88 模 / 44 相異；γ_50 = γ_37
AD6 k=7 已觀測（ACT DR6 b20）         頂點 2225.96 ± 8.66（dev −12.04 = −1.39σ）
```

### 26.3 裁定

- **A3′（O83）對映確認**（O20 側無異議）：ℓ_n = 44(n+½) = 22(2n+1)，n = n_int = ⌊k·r⌋+2 ⟹ 峰之 mode 索引 n ≡ 1 (mod 7)，步長 L₄ = 7
- **A3″ 裁定 (a)**：扇區索引 n **無上限** —— 奇模扇區 88 模、γ_(87−n) = γ_n ⟹ 44 個相異本徵值；「44 奇模」係相異值數，非 n 之上限；n = 50 合法（退化伴 n = 37）
- **否決 (b)**：第 7 峰非外推（ACT DR6 b20 已量到，σ = 8.66 ≤ 11）
- **提醒**：n_int 之絕對值含 Boltzmann 聲學相位（+2 = c = 2，RE14）；環結構量只有步長 L₄ = 7 與半節點 22 ⟹ O83 宜只用 n mod 7 之對齊
- **更正 O83 過時註**：其「Planck EE 止 1988 ⟹ 不可由觀測判」已由 O20 第五輪（ACT DR6 b20）解除

### 26.4 水位

| 支 | 前 | 後 |
|:--|:--:|:--:|
| `09_canonical_state.py` | 130/130 | **136/136**（＋AD1–AD6）|
| `98_independent_verify.py` | 85/85 | **86/86**（＋CV39 獨立 88 模/44 相異）|
| `10_audit_verify.py` | 28/28 | **28/28**（CR35 修後）|
| `11_chain_rerun.py` | 29 支 | **30 支**（＋`33`）|

### 26.5 更正
| 碼 | 內容 |
|:--|:--|
| CR35 | EE1 把 O83 殘留碼 `A3`／`A6` 判成本 O 內部碼 ⟹ 加入 `EXT_TOKENS` 消毒（同 CR11 對 CMB-S4 之處理）|

---

## 二十七、第十一輪審計：RE12 BB 觀測錨（append-only，2026-12-30）

> 觸發：用戶「整理並繼續 RE12」。**未執行任何 git 命令。**

### 27.1 新增
- 腳本 `scripts/34_re12_bb_template_fit.py` · 產物 `data/34_re12_bb_template_fit.json` · log 同名 `.txt`
- 文檔 `29_re12_bb_lensing_anchor.md`

### 27.2 方法與結果

```
BB per-bin SNR 只有 1–3 ⟹ 峰位逐 bin 判唔到 ⟹ 模板擬合（ℓ ∈ [600,2500]，90 bin）
model = A · T(ℓ − δ)，T = CAMB lensed BB（按 ACT b20 centres Δℓ = 21 分箱）

BB ：A_lens = 0.9472 ± 0.2618（z vs 1 = −0.20σ）；δ = +120.0（掃描邊界，未受約束）；σ_δ = 461 ℓ；χ²/dof 0.86
EE ：A = 1.0019 ± 0.0031；δ = +0.0 ± 0.5；χ²/dof 1.33（對照：機器正確）
穩健性（ℓ ∈ [600,2000]）：A = 0.9492 ± 0.2645、χ²/dof 0.94
```

### 27.3 判詞
**RE12 🟡 → 🟢 O20 側完備（B 半結構化屬 O83）**：
- 觀測錨已定：A_lens = 0.947 ± 0.262；σ_δ ≳ 400 ℓ
- 判別力上界：σ_δ ≈ 10.5 格 ⟹ **BB 唔可以作為 44-格階梯判別器**（要 σ_δ ≤ 44 需 SNR ×~10 ⟹ CMB-S4 級）
- 剩餘唯一可結構化部分＝透鏡核（C_ℓ^{φφ}）⟹ O83 域

### 27.4 水位

| 支 | 前 | 後 |
|:--|:--:|:--:|
| `09_canonical_state.py` | 136/136 | **141/141**（＋AE1–AE5）|
| `98_independent_verify.py` | 86/86 | **87/87**（＋CV40；獨立 A_lens = 0.9620 ± 0.2669）|
| `10_audit_verify.py` | 28/28 | **28/28** |
| `11_chain_rerun.py` | 30 支 | **31 支**（＋`34`）|

### 27.5 更正
| 碼 | 內容 |
|:--|:--|
| CR36 | δ 最佳值落掃描邊界、χ² 對 δ 平坦 ⟹ δ 未受約束；σ_δ = 461 係指示值，正寫「σ_δ ≳ 400 ℓ」|

---

## 二十八、第十二輪審計：全鏈對賬（append-only，2026-12-30）

> 觸發：用戶七項指令。**未執行任何 git 命令。**

### 28.1 水位（全部現算）

| 支 | 值 |
|:--|:--|
| `09_canonical_state.py` | **145/145**（＋AD 節 GF1–GF4）|
| `98_independent_verify.py` | **88/88**（＋CV41 四件套水位獨立核）|
| `99_master_verify.py` | **81/81** ＋ 文檔 30/30 |
| `10_audit_verify.py` | **28/28**（新文檔 30 已入掃描域）|
| `35_fourpiece_sweep.py` | **11/11**（本輪新立）|
| `11_chain_rerun.py` | **36 支 ×2 跑** |

### 28.2 捉到並修好之漂移（DF1–DF6）

| 碼 | 缺陷 | 修法 |
|:--|:--|:--|
| DF1 | README canon 寫 **76/76** | → 141/141（現 145/145）|
| DF2 | final_result `09` canon **94/94** | → 141/141（現 145/145）|
| DF3 | problem_start 產物 canon **72/72** | → 141/141（現 145/145）|
| DF4 | 三件套全鏈 **31 支**（實際 35，＋本輪 `35` ⇒ 36）| → **36 支** |
| DF5 | ±77 判詞 3 處（final_result／problem_start ×2／SESSION_START）仍 🟢 | 逐行加 **撤回**標記 |
| DF6 | README 重跑指令只列到 `17` | → 一鍵 `11_chain_rerun.py` |

### 28.3 三向對賬
腳本 36（缺號 08 = 設計）· data 編號 27 ＋ 非編號快照 8 · docs 30 —— **孤兒 0、斷鏈 0**。

### 28.4 register／幽靈
incoming 5（全 O83）· **待承接 0** · 「發還」全庫 51 條涉 O20 = **0** · 幽靈 handoff **0**。

### 28.5 handoff 影響
O83 五條 ＝ 對映確認／索引上限／採納確認 ⟹ **零下游數值改動**，無需重算、無需跨主題 handoff。

### 28.6 更正
| 碼 | 內容 |
|:--|:--|
| CR37 | 本輪文檔用 `D1`–`D6` 被 EE1 抓 ⟹ 改 **DF1–DF6**（同型錯第四次，已入 01 記錄）|

### 28.7 附註（append-only）—— 中間輪 DR1 FAIL ＋ 09↔35 循環

- `proc_d0f8d9b1cf65` 一輪 **62/63**：`DR1` 報 `35_fourpiece_sweep.json` 兩跑 hash 不同 ⟹ 因該輪兩跑之間本人正在改四件套
  （DF1–DF6 修正），sweep 讀四件套文字 ⟹ 產物隨文字變。**非漂移**；其後兩輪 **65/65 PASS**（DR1 綠）。
- **09↔35 循環依賴**：09 讀 sweep json（GF1–GF4），sweep 讀 canon json（GA1／GA2）。鏈序 09→…→35 ⟹ canon 讀上一輪 sweep。
  已達不動點（09 145/145、35 11/11、11 65/65；另 `35`→`09` 順序單跑亦 145/145）。
  ⚠️ 交付前須 `35` → `09` 順序各跑一次確認（防 canon 遲一輪反映）。
