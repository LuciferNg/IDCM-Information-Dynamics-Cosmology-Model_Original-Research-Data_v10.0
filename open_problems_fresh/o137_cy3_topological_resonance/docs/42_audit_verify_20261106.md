# 42 — O137 全鏈 audit-verify 報告（2026-11-06）

> 觸發：調律者六點指令（全鏈一致 / 數字漂移斷鏈 / register handoff / 交付回送 / 傳播重算 / 未推完開放問題）。
> 範圍：O137 全部 82 scripts、43 docs、26 data、117+ logs。**寫入範圍限 O137 目錄 + register（跨 O 只 handoff/note）**。

## §0 四個數（全部本輪實跑）

```
L1    82/82 支 script 全跑完（934.7s，單線程 BLAS 鎖定）
      其中 22 支有 PASS/RESULT 行 → 17 支全綠；5 支誠實負結果（皆有文檔記錄，非回歸）
      1 支（18_gfan）❌ = gfan 整數溢出（docs/00 §gfan 已記，環境限制）
L2    16/16 PASS（scripts/l2_independent_verify.py；A: 66 之 114 項第一原理審計 + B: 13 項自算）
L3    15/15 PASS（scripts/l3_doc_claim_crosscheck.py；反向覆蓋 100.0%，ORPHAN 0）
audit 六項核對全跑（scripts/audit_chain_checks.py）＋斷鏈分類（823 → 60 → 全部歸類）
```

產物：`data/l1_rerun.json`、`data/l1_rerun_parsed.json`、`data/l2_independent_verify.json`、
`data/chain_audit.json`、`logs/L1/`（82 份）、`logs/l1_summary.txt`、`logs/l2_output.txt`、
`logs/l3_output.txt`、`logs/chain_audit.txt`。

---

## §1 L1 — 全鏈重跑（82 支）

驅動：`scripts/run_l1_all.py`（per-script timeout 900s，`OMP/OPENBLAS/MKL_NUM_THREADS=1`）。
逐支 log：`logs/L1/L1_<script>.txt`；摘要：`scripts/l1_summarize.py`。

**非全綠清單（5 + 1，全部屬已記錄之誠實負結果，非新回歸）**

| script | 報數 | FAIL 項 | 文檔記錄 |
|:---|:--:|:---|:---|
| 54_rh_chamber_measure | 7/8 | §1「RH 型為最大類」 | docs/18 §669、docs/01 §475（設計內負面：H1 否 / H3 成立 3.74%） |
| 59_cayley_a5_maxcut | 5/7 | 全部 4-正則 Cayley 圖下界 ≥ 88；下界=88 者恰為 RH | docs/18 §721（設計內證偽，反例即結論） |
| 63_mass_barrier_diagnosis | 5/6 | (F₅/2)^{g−1} bootstrap 2σ | docs/18 §791（p₃ = −59.42σ） |
| 71_gap_mori_cone | 22/24 | secondary cone pointed=False；sc.rays() TIMEOUT | docs/01 §587–589（原始結果，解釋 rays 受阻） |
| 74_fsr_qft_docking | 6/7 | ②-1 honest null | docs/40 §一（初探 6/7） |
| 18_gfan_discriminant_blind_test | — | gfan exit −6（整數溢出） | docs/00 §gfan（ℝ⁸⁰ 溢出） |

★ 60 支無 PASS 行（早期診斷型 script）全部 rc=0，輸出已存 log。

---

## §2 L2 — 獨立重算（16/16）

`scripts/l2_independent_verify.py`：
- **A**：以 subprocess 跑 `66_audit_independent_verification.py`（該檔由 2I 四元數、Molien、閉式定律、
  球面餘弦、阻挫下界獨立重算，零 import 任何推導 script）→ **114/114 PASS**。
- **B**：本檔自算 13 項 headline：Σγ(44)=90 EXACT、Σγ(88)=178、偶 90 / 奇 88、模式集 9 = N_gen²、
  Σmodes = 55 = F₁₀、奇模式 7 = (o−1)/2、輕子 {1,5,9} ≡ 1 mod 4、**L\* = 25.878636874°**（解
  A₃+2A₄+A₅ = 2π，ΣA = 360°）、D_quark 三式一致 = 1.0655278512659367、ζ_N(1) = (2N²+1)/12 = 322.75、
  對偶 csc·2sin ≡ 2。
- 首跑 2 FAIL 皆為**本檔 check 自身錯**（A2 regex 只認 `RESULT:`、B9 誤用 A_n = n·L）→ 已修，
  文檔值全部正確（`idcm-audit-verify` §7「先懷疑 check」實錄）。

---

## §3 L3 — 文檔 claim 交叉核對（15/15，反向覆蓋 100.0%）

`scripts/l3_doc_claim_crosscheck.py`：15 條 headline claim 逐條「重算 → grep 指定 doc → 比對」。
反向覆蓋：docs 內 459 個 4+ 位小數 token → data JSON ∪ L1 log ∪ logs 池，**ORPHAN 0**（100.0%）。

排除與豁免（逐項附理由，寫入 script）：
- **審計自身產物**（`l2_output.txt`/`l3_output.txt`/`chain_audit.txt`/`L1_run.log`）**排除** ——
  首版未排除而出現自我確認（ORPHAN 命中來自 L3 自己輸出）。
- ALLOW 白名單 14 項：跨 O 引用（O65 CKM 5 項、O140 √ε、O134 D(∞)）、精確分數（1/9）、
  表格捨入（Y12 特徵值 4 項）、同句即場衍生（0.1680%）。
- 首版「字串精確比對」產生 65 個假 ORPHAN（文檔捨入 vs log 全精度）→ 改**數值容差**比對
  （≥6 位 5e−4、其餘 5e−3）。

---

## §4 六項核對（`idcm-audit-verify` §3.1）

| # | 核對 | 結果 |
|:-:|:---|:---|
| ① | 腳本集對稱 | 磁碟 83 支（82 推導 + L2/L3/audit/runner）；docs 列出 79。差集已逐項歸類（見 §5） |
| ② | 逆向綁定 | headline 數字皆有 producer：L3 15/15 命中 + `data/*.json` 產者掃描；2 個 data 檔無產者（見 §5） |
| ③ | 路徑衛生 | `scripts/*.py` 掃 `/tmp`、`/var/tmp`、`.hermes/cache`、`scratch` → **0 命中**（讀寫皆 0）✅ |
| ④ | 產物綁定 | data 26 檔；宣告-檔案缺 20 條全屬**跨 O 讀取**（`cmb_cold_cold/a5_nodes.txt` 等，見 §5） |
| ⑤ | inline 幽靈推導 | 本輪新推導全部落碟（`run_l1_all.py`、`l1_summarize.py`、`l2_*`、`l3_*`、`audit_chain_checks.py`、`77`/`78`/`79`） |
| ⑥ | driver | **新建** `scripts/run_chain.sh`（dry-run 預設、`--execute` 真跑、自動 L1→L2→L3→audit、鎖單線程） |

---

## §5 斷鏈 / 孤兒 / 差集（全部歸類，無一遺漏）

### 5.1 腳本集差集

- **磁碟有、docs 未提（14）**：27/30/32/39/54/55/57/58/59/60/61/62/63/64 等 —— 屬後期輪次
  （R16–R19）腳本，docs/36 已整體記「scripts 54–65 為 R19 攻堅」，非孤立檔。
- **docs 提、磁碟無（10）**：全屬**跨 O 引用**（`02_frame_audit.py` = o4_renew、`09_healpix_simulation.py`
  = cmb_cold_spot 等）或**已明文廢棄**（`scripts/56`：docs/33 記「`eo()` 於 e=None 崩潰，已刪，
  改由 scripts/57 取代」）⟹ **非斷鏈**。

### 5.2 產物綁定

- **無產者 data（2）**：`cycle_lengths.json`（07 只寫 `cycle_lengths_v2.json` → 屬 v1 legacy）、
  `glsm_charges_68x73.npy`（無 script 寫入 → 早期產物）。**兩者皆為 legacy，非現行鏈輸入**。
- **宣告缺檔（20 條）**：全屬跨 O 讀取路徑（`cmb_cold_spot/data/a5_nodes.txt`、o53 polytopes 等），
  script 內以 `ROOT / "cmb_cold_spot/..."` 形式指向上游，**檔案實際存在於上游 O**。

### 5.3 斷鏈（O137 內）— 完整分類，全部歸類、無遺漏

首跑 823 個「不解析 token」→ 加「編號前綴補齊」（`docs/39` → `39_*.md`）與範圍寫法過濾後 **76**；
再分類如下：

| 類 | 數量 | 處置 |
|:---|:--:|:---|
| **真路徑錯（已修）** | 2 | `docs/01` L60、`docs/02` L90 `docs/02_direction1_roadmap.md` → `docs/03_direction1_roadmap.md`（實檔）；屬 pointer，非歷史 claim，就地修 |
| 跨 O 引用（合法，只讀） | 26 | `cmb_cold_spot/*`、`o4_renew/*`、`o53/*`、`O2/P4 docs/*`、`O209 docs/10`、v9 `cy3_topological_operator.md`、`o219/*` 等 |
| 本報告自身描述（glob/通配） | 17 | `docs/42` 內 `logs/L1/L1_<script>.txt`、`data/*.json`、`scripts/*.py` 等 —— 係敘述產物形狀，非引用 |
| 已明文廢棄 | 1 | `scripts/56`：docs/33 §7「`eo()` 於 e=None 崩潰，已刪，改由 scripts/57 取代」 |
| 範圍簡寫（非單檔） | 4 | `logs/58–62_output.txt`、`logs/67–72_output.txt`、`docs/01-13`、`scripts/14-15` |
| **scratch 備份引用（記錄層缺陷）** | 4 | `docs/01` L446/L530、`docs/18` L980/L1107 引用 `/home/wsl/.hermes/cache/scratch/*.md` 備份 —— scratch 24h 自動 prune ⟹ 永久失效。**記錄為缺陷；本輪不改**（歷史記錄，append-only） |
| **SESSION_START 內命名偏差（不可變快照）** | 5 | `docs/01_derivation_chain.md`（實為 `02_derivation_chain.md`）、`docs/02_direction1_roadmap.md`（實為 03）、`docs/03_derivation_audit.md`、`open_problems_fresh/README.md`（需 `../`）—— **SESSION_START 係第 1 輪不可變快照，只記錄不修**（依 skill §3 T3） |
| 其他（命令列語法、跨 O 檔名） | 17 | `gfan _secondaryfan < gfan_points_input.txt`（命令寫法）、`o219_pt_mode_index_premise/...` 等 |

★ **修法紀律**：pointer 類就地修（不影響歷史語義）；歷史記錄／不可變快照類**只記錄**。

---

## §6 幀 bug 傳播（本輪最重要 finding）

**發現途徑**：O2 於 2026-11-06 18:12 回執指正 docs/41 §2 三個角距係錯幀。

**S1 定位**：`scripts/78` 把冷斑 galactic (209°,−57°) 直接當 ICRS 用，同 `a5_nodes_unit.npy`（ICRS）
比角距 —— 重犯 O136 script 33 之軸偏 bug（本 O docs/27 §23/§189 早已記錄該 bug，docs/27 §145 亦已寫
「冷斑軸到最近節點 **0°**」）。

**S2 掃描**：全 82 script 掃「用天空座標做比較目標」者 → 36、37、38、39、67、70、78 七支；
其中 38/39 已換幀；36/37 **有**同一 bug（axis 由 galactic 直接建）；67/70 只引用 O209 框架，無天空比較。

**S3 分類**：36（診斷打印 + Legendre 動差 axis）、37（選擇律 axis）屬 **B 類（參與計算）**，但兩者
主要結論皆 **axis-invariant**（37 自帶 1000 軸檢定；36 verdict 用 h(l)=0 群論判準 + 隨機軸對照）。

**S4 量化影響（實測 diff，修前 vs 修後 log）**：

| 項 | 修前 | 修後 | 結論有無變 |
|:---|:---|:---|:---|
| 36 節點到冷斑軸 min | 13.4767° (#47) | **0.0000° (#0)** | 診斷值變；verdict 全部不變（h=0 / 可非零 逐行相同） |
| 36 Legendre s_cold | 錯幀值 | 換幀值 | 判準（s_rand / h(l)）不變 |
| 37 模式集 (tol 1e-4) | [1,2,3,4,5,7,9,11,13] | 同 | **不變** |
| 37 (B) 軸無關 | 🔴 否（18 集/1000 軸） | 同（18 集） | **不變**（原已非全軸無關） |
| 37 (E) 冷斑軸到最近節點 | 13.4767 級 | **0.0000°** | 一致 docs/27 §145 |

**S5 傳播（本 O 內全部處理；跨 O 只 handoff）**：

| 檔 | 動作 |
|:---|:---|
| `docs/41 §6` | 新增幀更正附註（原文不動）：F5 = node #0（0.0000°）、F6 9.0328°、F7 8.2472°；主裁定不變且更強（F5 係錨點＝輸入，故 GLS 6.25σ 仍屬定點上限） |
| `docs/01` §位置預言行 | 加修正附註（13.48°/8.34°/16.56° → 錯幀；正解見上） |
| `scripts/36`、`scripts/37` | 加 astropy 換幀（保留 fallback 示警）；重跑 diff 驗證 verdict 不變 |
| `scripts/78` | **保留為歷史**（錯幀證據），新增 `scripts/79_o2_node_position_frame_fixed.py` 為裁定依據 |
| 跨 O | O2 回執（register note + handoff），**未改 O2 任何檔** |

**方法層教訓（已寫入 docs/41 §6）**：跨幀比較前 pin 每個數據集嘅幀（`a5_nodes*` = ICRS，冷斑/熱斑
慣用 galactic）；凡「A₅ 節點 vs 天空位置」必須經 `SkyCoord(...).icrs`，並以 **F5 → 0.0000°** 作正控制。

---

## §7 四件套同步

| 檔 | 狀態 |
|:---|:---|
| `01_problem_record.md` | 本輪 append（§§2026-11-06 段）＋幀修正附註；state=open 與 register 一致 |
| `SESSION_START.md` | 未改（第 1 輪不可變快照 + 既有 append-only 段） |
| `final_result.md` | 未改（其 headline 數字經 L3 15/15 核實無漂移） |
| `README.md`（O137 行） | 未改（狀態 🟡/open 與 register 一致；README 屬 O137 外，未授權不動） |

---

## §8 未推完開放問題（點 6 交付；依 docs/01 §未閉合表 ＋ 後續輪次狀態校正）

| # | 開放問題 | 現況 | 歸屬 / 觸發器 |
|:-:|:---|:---|:---|
| 1 | **L 類內選擇充分性**（為何 {1,7,33}，其他奇模式唔係） | 🔴 有線索（模式集已由 A₅ 幾何唯一決定；「為何此 9 個」= 選擇律已閉，「為何 L 類內再選」未閉） | 與 O209 指派裁定掛鉤 |
| 2 | **n=20 (τ) 幾何來源** | 🟡 部分 → **實質已答負面**：O209 \|Δm\| 提案 [3,5,13] 0/14 命中（docs/36 §1.3）；τ 用 n=1 於 γ 升序授權 | O209 |
| 3 | **n=33 雙重費米子**（L=44 與 L=4 皆滿足） | 🟡 部分；n=33 不在模式保護集 {1,2,3,4,5,7,9,11,13} ⟹ 幾何排除 | O137 自身（低優先） |
| 4 | **Mori cone generators / discriminant 盲測** | 🔴 計算資源：secondary cone non-pointed（71 §3）、sc.rays() TIMEOUT、gfan ℝ⁸⁰ 溢出 | 等計算方法；O70 已作部分裁決 |
| 5 | **P_f 數值 (3.6/15.5/37) 完整 CY₃ 推導** | 🟢 2/3（O54 + docs/19）；C_t 仍靠 Higgs VEV | O54 |
| 6 | **色荷纏繞 Δn_color** | ✅ **已由 O216 閉合**（色數 3 = B−1 = N_gen；Δn_color 繞數 no-go，3∤88） | O216（closed） |
| 7 | **D_quark 幾何推導** | ✅ **已閉合**（R21：scripts/73 12/12，截斷階 = ε 代數階 deg2 + N_d 因式 + 唯一性） | O137 R21 |
| 8 | **CKM 剩餘**（Wolfenstein A、δ_CP、ν flavor↔mass） | 🟡 A/λ 已由 γ₆ 級聯（O65 18/18）；δ_CP 與 ν 映射仍開 | O65 |

**外部 pending（非本 O 可推）**：O209 最終裁定（γ 升序 vs \|Δm\|）、O67 反粒子扇區評估
（O206 docs/44 §3 已處理同源線索）。

**本輪新增／更新**：F6/F7 位置無結構預言（docs/41 §6，位置屬觀測輸入）；ER1 邊長比 1.002875
= 結構上不可零參數推（docs/41 §3）。

---

## §9 水位更新

| 檔案 | 變更 |
|:---|:---|
| scripts/ | +`run_l1_all.py`、`l1_summarize.py`、`l2_independent_verify.py`、`l3_doc_claim_crosscheck.py`、`audit_chain_checks.py`、`run_chain.sh`、`79_o2_node_position_frame_fixed.py`；`36`/`37` 幀修正 |
| data/ | +`l1_rerun.json`、`l1_rerun_parsed.json`、`l2_independent_verify.json`、`chain_audit.json` |
| logs/ | +`L1/`（82）、`l1_summary.txt`、`l2_output.txt`、`l3_output.txt`、`chain_audit.txt`、`preframe_baseline/` |
| docs/ | +`42`（本檔）、`41 §6`（幀更正）、`01`（修正附註 + 2026-11-06 段）、`02`（178 交叉引用附註） |
---

## §10 追加（同日 21:xx）— 承接 O2 第二條 claim 與收尾

### 10.1 O2 (17:58) 「242 離散骨架點」claim 獨立核實 14/14 PASS

`scripts/80_skeleton_coverage_f6f7.py`（log `logs/80_output.txt`）：由 `data/a5_nodes_unit.npy`
自立重建（唔採 O2 數字）：V=60、E=120、度數全 4；三角 20 + 四邊 30 + 五邊 12 = F 62（Euler 2）；
骨架 242 點；節點–邊中點 min 13.0457°、節點–面心 min 15.1085°、節點–節點 26.0913°；
**F6 = 4.9990° [edge-mid(20,55)]、F7 = 6.8614° [tri-center(18,22,51)]**、F5 = node#0（0.00000895° = 0.03″）。
⟹ 與 O2 逐位一致；其升级（frame 定死 ≠ 位置預言，離散 orbit 只覆蓋 242 點）**成立**。

### 10.2 ★ 新結構發現：四邊面系統性非平面（扭曲軌道量化）

```
三角面 共面偏差 1.7e−7（完美）  五邊面 1e−7（完美）
四邊面 30 個：偏差**全部 2.879e−02**（均勻 ⟹ 系統性，非噪音）
邊長 26.0913°–26.1664°（σ 0.038°）
```
⟹ 數據集係「RID + 2.6722° 偏轉」扭曲軌道，**非完美 Archimedean 立體**；
A₅ 對稱保護三角／五邊面之平面性，四邊面被扭成非平面四邊形。
**下游影響 = 0**：全 scripts grep「面心/face_center」只命中 `scripts/80` 自身。

### 10.3 scripts/78 加 DEPRECATED 橫幅

錯幀版（galactic 當 ICRS）保留為歷史證據，但檔頭加 🔴 橫幅 + 執行時打印警示，
避免日後 L1 重跑者誤引 13.4767/8.3445/16.5562。正解 = `scripts/79`。

### 10.4 register 轉寫更正

MCP 橋把「骨架」寫成「髁架」（2 處）；已 append 更正附註（原文不動），並將硬規則寫入
skill `register-handoff-handling`：**長中文 note 一律用 terminal 直呼 `register.py note`**，
MCP `tool_call` 只用於短英文／ID 類。

### 10.5 收尾後重跑（防新漂移）

```
L3   15/15 PASS，反向覆蓋 100.0%，ORPHAN 0（docs/41 §7 新增數字全部可追至 logs/80_output.txt）
audit 斷鏈 90：新增全屬 docs/41 §7 之跨 O 引用（O2 docs/12、P4 docs/62/27/34）與 docs/42
      自身描述性 glob ⟹ **無新真斷鏈**
```

### 10.6 水位追加

| 檔案 | 內容 |
|:---|:---|
| `scripts/80_skeleton_coverage_f6f7.py` + `logs/80_output.txt` | 骨架核實（14/14） |
| `scripts/78` | DEPRECATED 橫幅 + `logs/78_output.txt` 重跑 |
| `docs/41` | §7（242 點核實 + 扭曲發現 + 傳播核查） |
| `docs/42` | §10（本節） |

---

## §11 非本 O 問題發還（2026-11-06，register handoff ×6）

依「非本 O 範圍只能 handoff」紀律，逐項定目標 O（先查 `register.py status` 確認可接收狀態），
**未改任何他 O 檔案**；全部經 CLI 直呼 `register.py handoff`（避免 MCP 漢字轉寫）。

| # | 項目 | 目標 O | 狀態 | 發還內容要點 |
|:-:|:---|:---|:---|:---|
| 1 | **W-field 連續解之極值位置預言** | **O86** | partial | 離散骨架 242 點全不覆蓋 F6/F7 ⟹ 位置預言只可能出自 L_W 連續解；要求判 (a) 連續解有無可判定極值、(b) 手性絕對方向能否決定落點、(c) no-go 則給結構理由 |
| 2 | **γ升序 vs \|Δm\| 最終裁定**（催覆，前條 10-09 未覆） | **O209** | partial | 附本輪新證據：L 類內選擇仍 🔴、n=20 於 \|Δm\| 提案 0/14、node#0 錨點定性；要求明文裁決與對 O233/O137 之影響 |
| 3 | **p9 A3 反粒子／手性扇區**（催覆，前條 10-09 未覆） | **O67** | open | Galois closure vs O206 譜內鏡像之身份判定；並告知位置問題已結案（不影響定向/落點之層級區分） |
| 4 | **Mori cone generators / discriminant 盲測** | **O58** | open | 計算阻塞三項實測：secondary cone pointed=False、rays 求取 TIMEOUT、gfan ℝ⁸⁰ 溢出；要求由其 PALP 構造直接產出 rays 與整數不變量 |
| 5 | **P_f 3.6/15.5/37 完整 CY₃ 推導** | **O57** | open | 第三項仍靠 C_t 外部輸入；附扭曲軌道量化結果（四邊面偏差 2.879e−02）供其投影機制使用 |
| 6 | **CKM/PMNS 剩餘（δ_CP、ν 映射）** | **O149** | partial | O65 已閉；附 O137 結構輸入（保護集、γ_n、n·L≡44 mod 88）與 O123 之 J_PMNS<0 相容性查核要求 |

**留在本 O（非 handoff，屬 O137 自身）**：n=33 雙重費米子（已由模式保護集幾何排除）、
模式保護集自身完備性、扭曲軌道量化、幀守則。

### 11.1 發還過程兩項記錄污染（已更正）

1. MCP `tool_call` 把「骨架」轉成「髁架」（2 處）⟹ append 更正附註 + 硬規則入 skill。
2. `--note` 用雙引號時，內含反引號 `` `sc.rays()` `` 被 shell 命令替換吞掉（方法名消失）
   ⟹ append 更正附註補回；硬規則（單引號包裹、note 內禁反引號）入 skill `register-handoff-handling`。

register 複核：HARD DRIFT 0 / REF-MISSING 0 / BLOCK-DRIFT 0。
