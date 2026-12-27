# O21: 節點 9 極端 anomaly — 熱色但全場第二冷

> **來源**: O3 衍生 (o3_node_temperatures)
> **狀態**: 🟡 開放 — 未深入分析
> **建立**: 2026-08-17

## 問題陳述

節點 9 (RA=?, Dec=?, l=?, b=-31.2°) 喺 SMICA 4.17° 平滑下溫度 **-106.99 μK**, 係**全場第二冷節點** (僅次冷斑節點 0 = -134.19 μK)。

但佢嘅著色係 **熱色 (color=0)** — 因為 hop=1, 所以 `color = 1 - (hop % 2) = 0` (熱)。

**點解一個 hop=1 節點 (冷斑嘅直接鄰居) 會係全場第二冷?**

## 已知數據

| 量 | 值 |
|:---|:---|
| T (4.17° SMICA) | **-106.99 μK** |
| 色 | 熱 (0) |
| hop | 1 |
| b | -31.2° (高緯) |
| 排名 | 第二冷 (僅次節點 0) |

## 開放問題

1. 節點 9 係咪位於一個大尺度冷區? (10° 平滑下係咪仍然好冷?)
2. 節點 9 同冷斑 (節點 0) 嘅幾何關係係咩? 佢哋係咪形成「冷斑-鄰居」冷結構?
3. 節點 9 喺 NILC/Commander 係咪同樣極冷? (三地圖一致性)
4. 呢個係咪純粹巧合 (60 節點抽樣嘅極端值), 定係 A₅ 幾何→大尺度模式的結構?

## 方法

1. 三地圖 × 多尺度節點 9 溫度
2. 節點 9 附近區域結構 (同 node 45 分析對照)
3. 極端值統計: 60 節點中第二冷嘅隨機期望 (bootstrap)
4. 節點 0 ↔ 節點 9 幾何關係

## 假說

- H1 (巧合): 60 節點抽樣, 第二冷 -107 μK 唔算異常 (要 bootstrap 驗證)
- H2 (結構): 節點 9 同冷斑共享大尺度冷結構, hop=1 鄰居關係有物理意義
- H3 (前景): b=-31.2° 高緯但可能受殘餘前景影響

## 狀態

- [x] 三地圖 × 多尺度節點 9 ✅ (SMICA -106.99, NILC -107.21, Commander -104.47 → 2.58% spread 🟢🟢)
- [x] 附近區域結構 ✅ (+75 μK 脊線 @ 1.0°, 13.3°)
- [x] 極端值 bootstrap ✅ (z=-1.46σ, p=8.2%, 10,000 GRF)
- [x] 節點 0↔9 幾何 ✅ (26.17°, hop=1, 透明度框架)
- [x] 透明度框架延伸驗證 ✅ (15/15 驗證通過)

---

## 推導時序索引

按推導順序（每步 → 下一步），記錄每步之輸出檔同核對狀態：

| 序 | 日期 | 步驟 | 輸出檔 | 核對 |
|:---:|:---|:---|:---|:---:|
| 1 | 08-17 | O21 建立（O3 衍生: node 9 = 第二冷、熱色、hop=1） | SESSION_START.md, 01_problem_record.md | — |
| 2 | 08-20 20:59 | GRF bootstrap @ 4.17° (10,000): 第 2 冷分佈, z=-1.46σ, p=8.2%, P_joint=0.63% | data/bootstrap_results.json | ✅ 06 A1-A13 |
| 3 | 08-20 21:01 | GRF bootstrap @ 10.0° (10,000): Node 9 全場最冷 rank 1/60, z=-0.65σ, p=23.2% | data/bootstrap_10deg.json | ✅ 06 B1-B7 |
| 4 | 08-20 21:01 | 測地線剖面 node0→9 (Slerp 200 點): 1.0° 脊線 +78.3 μK @ 13.3° | data/geodesic_{1.0,3.0,4.17}deg.json | ✅ 06 F1-F4 |
| 5 | 08-20 21:40 | 下載 NILC/Commander (PLA) → 三地圖交叉驗證 @ 4.17°: spread 2.58% 🟢🟢, rank 3/60 一致 | data/cross_map_verified.json | ✅ 06 C1-C14 |
| 6 | 08-20 22:01 | 透明度框架: P1 Hop=1 高斯一致 (z=-0.56, p=0.28), P2 frust gap 18.64 μK (p=0.016), P3 7/7 hop 層透明 | data/transparency_verify.json | ✅ 06 D1-D10 |
| 7 | 08-20 22:16 | 記錄更新: 02_results.md 完整報告 + 01_problem_record.md 狀態更新 | 02_results.md, 01_problem_record.md | ✅ 06 E1-E16 |
| 8 | 08-20 | 幻覺檢查: 15/15 RAW 重算通過 | scripts/05_hallucination_check.py | ✅ 15/15 |
| 9 | 09-11 | repo 遷移 → BASE 路徑修正 (內容不變) + 文檔鏈核對 70/70 | scripts/06_doc_chain_verify.py | ✅ 70/70 |

**最終判決**: Node 9 位於 A₅ 晶格透明區域（4 條 normal edge）— 其 -106.99 μK 為 CMB 穿過透明晶格之正常隨機漲落（H1 透明度框架 🟢），非拓撲產物（H2 🔴）、非前景（H3 🔴，三地圖一致）。

---

## 文檔 ↔ 腳本 ↔ 判詞對照表

> 本節於 2026-12-26 收尾輪 append（append-only，上文原文未改）。
> 推導文檔編號按**推導次序**，`scripts/NN` 按**寫作時序**，兩者刻意唔綁死 ⟹ 必須有此對照表。

| 推導次序 | 推導文檔 | 腳本（寫作時序） | 數據產物 | 判詞 |
|:---:|:---|:---|:---|:---|
| 1 | `03_bootstrap_417.md` | `scripts/01_bootstrap_node9.py` | `data/bootstrap_results.json` | z = −1.456σ（p=8.2%）不顯著 ⟹ H2 🔴 |
| 2 | `04_bootstrap_10deg.md` | `scripts/02_full_analysis.py`（Phase 2） | `data/bootstrap_10deg.json` | z = −0.650σ（p=23.2%）不顯著 ⟹ 同 4.17° |
| 3 | `05_geodesic_profile.md` | `scripts/02_full_analysis.py`（Phase 3） | `data/geodesic_{1.0,3.0,4.17}deg.json` | +78.3 μK 脊線 @1.0°/13.3° ⟹ 兩獨立冷結構 |
| 4 | `06_cross_map_verify.md` | `scripts/03_cross_map_verify.py` | `data/cross_map_verified.json` | spread 2.58% 🟢🟢 ⟹ H3 🔴 排除前景 |
| 5 | `07_transparency_framework.md` | `scripts/04_transparency_verify.py` | `data/transparency_verify.json` | frust gap 18.64 μK（p=0.0164）⟹ 透明框架 🟢 |
| 6 | `09_geodesic_10deg.md` | `scripts/08_geodesic_10deg.py` | `data/geodesic_10.0deg.json` | 四尺度 ℓ_peak 釘死（≤1.31°）⟹ 幾何波腹 🟢（QA3 收） |
| 7 | `10_nonplanck_verify.md` | `scripts/09_nonplanck_verify.py` | `data/nonplanck_verify.json` ＋ `data/maps/wmap_ilc_9yr_v5.fits` | WMAP rank 3=3、r=0.9860 ⟹ H3 🔴 完全否證 🟢（QA6 收） |
| 8 | `11_transparency_blind_test.md` | `scripts/10_transparency_blind_test.py` | `data/transparency_blind_test.json` | WMAP 樣本外 gap +19.432（差 4.2%）、ρ=0.9520 ⟹ 框架非 Planck-only 後驗 🟢（QA4 收） |
| 9 | `12_node0_lift_source.md` | `scripts/11_node0_lift_source.py` | `data/node0_lift_source.json` | 卷積半群律 max\|Δ\|=0.0000 μK（60/60）⟹ +65.36 μK 抬升純幾何 🟢；脊線假設 🔴 否證（QA8 收） |
| 總合 | `02_results.md` | —（第一輪總合報告） | — | 五步結果總表 ＋ 假說判決 |
| 核對 | `05_hallucination_check.py` 15/15 · `06_doc_chain_verify.py` 70/70 | — | — | RAW 獨立重算全綠 |
| 審計 | `08_audit_verify.md` | `scripts/07_audit_verify.py` | — | A–F 六層全鏈一致 |

**註**：`02_results.md` 為第一輪（2026-08-20）之總合報告，內容涵蓋全部五步結果；`03`–`07` 為 2026-12-26 收尾輪按七段格式（問題→前設→推導步驟→數值→驗證→判詞與殘留→檔案索引）細分之逐步推導文檔。**兩者數值逐位一致**（見 `08_audit_verify.md` C 段首原理重算）。
