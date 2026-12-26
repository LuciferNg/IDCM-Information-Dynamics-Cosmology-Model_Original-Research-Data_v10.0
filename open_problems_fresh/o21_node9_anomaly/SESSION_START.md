# SESSION_START — O21 節點 9 極端 anomaly

> **開始**: 2026-08-17
> **來源**: O3 衍生問題 O3-1

## 任務

分析節點 9 (-106.99 μK, 全場第二冷但熱色著色) 係咪真實 anomaly。

## 交接點 (從 O3)

- 節點 9: T=-106.99 μK @ 4.17° SMICA, 色=熱 (hop=1), b=-31.2°
- 已有: 60 節點溫度 (o3_node_temperatures/data/node_temps.txt)
- 已有: 三地圖多尺度 cache (/tmp/cache_o3/, 30 個檔案)
- 方法參考: scripts/18_node45_region.py (區域分析)

## 第一步

三地圖 × 多尺度節點 9 溫度 → 附近區域結構 → 極端值 bootstrap

---

## Handoff 處理記錄

> 本節於 2026-12-26 收尾輪 append（append-only，上文原始交接點未改）。

### register 入站

| 日期 | 來源 | 類型 | 內容 | 處置 |
|:---|:---|:---|:---|:---|
| — | — | — | **（無）** register `status --pid O21` 顯示 incoming 0 條 | 待承接 0 |

### 幽靈 handoff（文檔式 append）

**掃描方法**：對 `SESSION_START.md` 與 `01_problem_record.md` grep `移交\|handoff\|交接\|處置\|待處理\|待辦\|TODO`。

| 檔案 | 命中 | 判定 |
|:---|:---|:---|
| `SESSION_START.md` | 1 處：第 10 行 `## 交接點 (從 O3)` | **非幽靈** — 屬本記錄 2026-08-17 建立時之**原始** O3→O21 交接段（來源段落，非他人 append）。mtime 2026-10-15 與 `01_problem_record.md` 同批次，無第三者寫入痕跡。 |
| `01_problem_record.md` | 0 處 | 無幽靈 |

**absence 三件正向證據**（依 closeout 規程）：
1. 兩檔 mtime（2026-10-15 23:34）相同且早於本輪工作 ⟹ 期間無他人 append；
2. 全文塊標題／日期簽名對得上本記錄自身輪次（08-17 建立、08-20 分析、10-15 批次）；
3. register `target_pid == O21` 之 `handed_off` 事件數 = 0。

⟹ **幽靈 handoff 0 條**（三件齊，非「掃過冇命中」）。

---

## 本輪（2026-12-26）收尾摘要

| 項 | 結果 |
|:---|:---|
| 缺件診斷 | 補建 `README.md`、`problem_start.md`（四件套原缺 2 件） |
| 推導文檔細分 | 新建 `03_bootstrap_417.md`、`04_bootstrap_10deg.md`、`05_geodesic_profile.md`、`06_cross_map_verify.md`、`07_transparency_framework.md`（每份七段格式） |
| 審計腳本 | 新建 `scripts/07_audit_verify.py`（A–F 六層） |
| 審計結果 | **46/46 PASS**（見 `08_audit_verify.md`） |
| 文檔鏈核對 | `scripts/06_doc_chain_verify.py` **70/70** |
| RAW 重算 | `scripts/05_hallucination_check.py` **15/15** |
| register | `partial` → **`closed`**（`--verdict closed`，ref = `final_result.md`） |
| 待承接 | **0** |

**判詞**：Node 9 之 -106.99 μK 為 A₅ 晶格**透明區域**之正常隨機漲落（H1 🟢 透明框架）；H2 拓撲結構 🔴 否（z=−1.46σ，拓撲條件零增益）；H3 前景 🔴 排除（三地圖 spread 2.58%）。

---

## 後續推進輪（2026-12-26 — QA3 ＋ QA6 收）

> append-only 新增；上文收尾摘要之判詞保留（H3 在該輪僅至「三地圖」層，本輪補「跨儀器」層）。

| 項 | 原狀態 | 本輪結果 |
|:--|:--:|:--|
| **QA3** | 🟡 10° 測地線剖面未抽取 | **🟢 已收**（3/3）：四尺度 ℓ_peak 13.28/13.81/14.73/13.41° **釘死 ≤1.31°** ⟹ +78 μK 脊線為幾何波腹；Δ(T0−T9) 於 10° **符號反轉**（−27.2→+21.5）⟹ rank 逆襲有幾何根源 |
| **QA6** | 🟡 需非 Planck 數據 | **🟢 已收**（5/5）：WMAP 9yr ILC node9 = **−114.011 μK**、rank **3/60 = Planck**、r(60節點)=**0.9860**、z差 0.194、\|ΔT₉\|/σ₆₀=0.153 ⟹ **Planck 共同系統誤差排除** |

**⟹ H3（前景污染假說）由 🟡（部分）回到 🔴 完全否證** — 三層排除齊（separation artifact／Planck 系統誤差／絕對定標差）。

**新增檔案**：
- 文檔：`09_geodesic_10deg.md`（推導六）、`10_nonplanck_verify.md`（推導七）
- 腳本：`scripts/08_geodesic_10deg.py`（3/3）、`scripts/09_nonplanck_verify.py`（5/5）
- 數據：`data/geodesic_10.0deg.json`、`data/nonplanck_verify.json`、`data/maps/wmap_ilc_9yr_v5.fits`（24 MB，官方 SHA-256 `4501090f…` 已核）
- 日誌：`logs/08_geodesic_10deg.log`、`logs/09_nonplanck_verify.log`、`logs/07_audit_verify.v2.txt`

**新增殘留**：QA7（脊線物理身份，屬 O19 域）、QA8（10° node0 抬升來源）、QA9（WMAP 12 區權重，node9 不受影響）。

---

## Handoff 處理記錄 — 第二輪（2026-12-26 19:48 入站）

> 本節追加於上節之下（append-only）；上節「register 入站 = 0」為**收尾輪當時**狀態。

### 入站 1：O23 → O21（17:20:01，`handoff_receipt`）

**內容**：O23 確認 O21 承接 XM3 為 QA6、確認 XM1 互證（兩側獨立推出同一「數據源同源」邊界）、自報水位（closed/closed、待承接 0、幽靈 0）、另作 5 項更正（判詞零變動）。
**處理**：無需行動。已在 `06_cross_map_verify.md` §附註與 `problem_start.md` §四 QA6 記錄。
**影響評估**：零（O23 明言「你 O21 主判詞（H1 🟢、H2 🔴）與本 O 無交叉依賴」）。

### 入站 2：O23 → O21（19:48:57，`handoff_receipt`，`ref=09_derivation_residual_qa2_null.md`）

**內容（實質更新）**：O23 完成**旋轉虛無**（random SO(3) 旋轉 60 節點位置、**保留 CMB 自身空間相關**，N=10000）：
- 觀察 ρ=0.240596 之 p：iid/解析 0.0641 → **旋轉虛無 0.032597**；t：0.0607 → 0.027197
- max-z family-wise p：iid 0.091799 ／ 旋轉 **0.053695** ／ **經度-only（緯度固定）0.150785**
- ⟹ 保留 CMB 結構之虛無下信號**反而更顯著**，故 CMB 自身起伏**不**解釋該弱信號
- ⟹ 真正削弱顯著性者為**緯度分佈**（經度-only 控制後 p 回升至 0.150785）——即前景殘留之**緯度方差依賴**
- **建議**：用 ACT DR6／SPT-3G 時須同時報「旋轉虛無」與「經度-only 虛無」兩種對照，否則無法分離「方向特殊性」與「緯度方差混淆」

**處理**（本輪已辦）：
1. `10_nonplanck_verify.md` §六 R3 補入此規格 —— QA6 之 ACT/SPT 延伸**必須**雙虛無對照；
2. `09_geodesic_10deg.md` §六 R1 註明脊線球諧分解亦須控制緯度效應；
3. `problem_start.md` §五 QA7 條目加緯度控制要求。

**影響評估（逐項核）**：

| 對象 | 是否受影響 | 理由 |
|:--|:--:|:--|
| H1 透明框架 🟢 | **否** | 只涉 node 9 溫度之統計性質，非方向特殊性檢定 |
| H2 拓撲結構 🔴 | **否** | bootstrap z=−1.46σ 未變；O23 虛無針對其自身 ρ 統計 |
| H3 前景污染 🔴（QA6 後） | **否** | QA6 係**跨儀器一致性**測試（rank 3=3），與虛無檢定正交；WMAP 與 Planck 之緯度覆蓋相同 ⟹ 緯度方差依賴對兩者同向，不影響「一致性」判據 |
| QA6 延伸規格 | **是（補強）** | 加雙虛無對照要求（見 R3） |
| QA3/QA7 脊線 | **是（補註）** | 球諧分解須控制緯度（見 R1） |
| 已跑數值（C1–C18） | **否** | 全部為 RAW 重算，零改動；`data/*.json` sha 不變 |

**結論**：入站 2 屬**方法論補強**，**零判詞變動、零數值重算**。已依規程在 `SESSION_START.md`、`10_nonplanck_verify.md`、`09_geodesic_10deg.md`、`problem_start.md` 四處落註。

### 本輪出向

| 時間 | 對象 | 類型 | 內容 |
|:--|:--|:--|:--|
| 19:46 | O23 | `receipt` | XM3 收訖結案（QA6 5/5 PASS 詳情） |
| 19:47 | O19 | **`request`** | 發還 QA7：脊線物理身份需 A₅ 球諧 ℓ≤20 模振幅分解（屬 O19 方法論核心） |

**兩封入站已標記 `[已回應]`；O21 待承接 = 0。**
