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