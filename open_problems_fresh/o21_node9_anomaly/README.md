# O21 — 節點 9 極端 anomaly（熱色但全場第二冷）

> **狀態**: 🟢 已閉合 | **PID**: O21 | **建立**: 2026-08-17 | **最後同步**: 2026-12-26
> **來源**: O3 衍生（o3_node_temperatures）

---

## 一句話結論

Node 9（l=214.92°, b=-31.16°, hop=1, color=0）位於 A₅ 晶格**透明區域**（4 條 normal bichromatic edge）— 其 -106.99 μK（4.17° SMICA）為 CMB 穿過透明晶格之正常隨機漲落，**非拓撲產物**、**非前景**。

---

## 核心判決

| 假說 | 判決 | 關鍵證據 |
|:--|:--:|:--|
| H1 巧合（透明框架） | 🟩 成立 | 4.17° z=-1.46σ (p=8.2%)；10.0° z=-0.65σ (p=23.2%)；frustration gap 18.64 μK (p=0.0164) |
| H2 拓撲結構 | 🔴 不支持 | 條件概率 7.7% ≈ 隨機 6.7%（拓撲條件零增益） |
| H3 前景污染 | 🔴 排除 | **三層**：① 三地圖 spread 2.58% 🟢🟢 ② **WMAP 非 Planck 跨儀器 rank 3=3、r=0.9860** 🟢🟢 ③ 絕對定標差 0.153σ₆₀ |

**透明度框架**: 32 條 frustration 邊 = 不透明（拓撲信號載體, |ΔT| gap 18.64 μK, p=0.0164）；88 條 normal 邊 = 透明（高斯隨機, 7/7 hop 層 GRF 全透明 p>0.05）。

---

## 檔案索引

**四件套 + 推導文檔**

| 檔案 | 職責 |
|:---|:---|
| `problem_start.md` | 問題入口（原始陳述 + 閉合對照） |
| `SESSION_START.md` | Session 啟動交接 |
| `README.md` | 本文件 — 指引頁 |
| `final_result.md` | 結論摘要（≤25 行） |
| `01_problem_record.md` | append-only 時序索引 |
| `02_results.md` | 完整分析報告（第一輪總合） |
| `03_bootstrap_417.md` | 推導一：4.17° GRF bootstrap |
| `04_bootstrap_10deg.md` | 推導二：10.0° GRF bootstrap |
| `05_geodesic_profile.md` | 推導三：節點 0→9 測地線剖面 |
| `06_cross_map_verify.md` | 推導四：三地圖交叉驗證 |
| `07_transparency_framework.md` | 推導五：晶格透明度框架 |
| `08_audit_verify.md` | 全鏈審計報告 |
| `09_geodesic_10deg.md` | 推導六：10.0° 測地線剖面（QA3，四尺度） |
| `10_nonplanck_verify.md` | 推導七：非 Planck 獨立驗證（QA6，WMAP） |

**腳本（`scripts/`）**

| 腳本 | 職責 | PASS |
|:---|:---|:---:|
| `scripts/01_bootstrap_node9.py` | 4.17° GRF × 10,000 | — |
| `scripts/02_full_analysis.py` | 10.0° GRF + 測地線剖面 | — |
| `scripts/03_cross_map_verify.py` | SMICA × NILC × Commander @ 4.17° | — |
| `scripts/04_transparency_verify.py` | 透明度框架 P1–P4 | — |
| `scripts/05_hallucination_check.py` | RAW 獨立重算 15 項 | **15/15** ✅ |
| `scripts/06_doc_chain_verify.py` | 文檔推導鏈 70 項 | **70/70** ✅ |
| `scripts/07_audit_verify.py` | 全鏈審計 A–F 六層 | **55/55** ✅（見 `08_audit_verify.md`） |
| `scripts/08_geodesic_10deg.py` | 10.0° 測地線剖面（四尺度） | **3/3** ✅ |
| `scripts/09_nonplanck_verify.py` | WMAP 非 Planck 跨儀器驗證 | **5/5** ✅ |

**數據（`data/`）**

| 檔案 | 內容 | 生產者 |
|:---|:---|:---|
| `data/bootstrap_results.json` | 4.17° bootstrap 統計 | `scripts/01` |
| `data/bootstrap_10deg.json` | 10.0° bootstrap 統計 | `scripts/02` |
| `data/cross_map.json` | 首輪 cross-map（已被 `cross_map_verified.json` 取代，保留作歷史） | `scripts/02` |
| `data/cross_map_verified.json` | 三地圖交叉驗證（現行 canon） | `scripts/03` |
| `data/geodesic_profiles.json` | 首輪測地線剖面（已被 `geodesic_*.deg.json` 取代，保留作歷史） | `scripts/01` |
| `data/geodesic_1.0deg.json` | 1.0° 測地線剖面 | `scripts/02` |
| `data/geodesic_3.0deg.json` | 3.0° 測地線剖面 | `scripts/02` |
| `data/geodesic_4.17deg.json` | 4.17° 測地線剖面 | `scripts/02` |
| `data/transparency_verify.json` | 透明度框架 P1–P4 結果 | `scripts/04` |
| `data/geodesic_10.0deg.json` | 10.0° 測地線剖面 ＋ 四尺度對比 | `scripts/08` |
| `data/nonplanck_verify.json` | WMAP 跨儀器驗證（含 60 節點雙圖值） | `scripts/09` |
| `data/maps/wmap_ilc_9yr_v5.fits` | WMAP 9yr ILC 原始圖（24 MB，官方 SHA 已核） | 下載（LAMBDA DR5） |

**審計日誌（`logs/`）**

| 檔案 | 內容 |
|:---|:---|
| `logs/07_audit_verify.{run1,run2,v2}.txt` | 三跑日誌（run1=run2 **byte-identical**；v2 為 QA3/QA6 後 55/55） |
| `logs/_data_sha_run{1,2}.txt` | `data/*.json` 兩跑 sha256（零漂移證據） |
| `logs/{08_geodesic_10deg,09_nonplanck_verify}.log` | QA3／QA6 執行日誌 |

---

## 重跑指令

```bash
cd open_problems_fresh/o21_node9_anomaly

# 核心重算（需 4.17°/10.0° 平滑 cache，見下）
/usr/bin/python3 scripts/01_bootstrap_node9.py   # ~13 s (10,000 GRF)
/usr/bin/python3 scripts/02_full_analysis.py     # ~15 s
/usr/bin/python3 scripts/03_cross_map_verify.py  # ~5 min (2×2 GB smoothing)

# 延伸（QA3 / QA6）
/usr/bin/python3 scripts/04_transparency_verify.py  # ~15 s
/usr/bin/python3 scripts/08_geodesic_10deg.py       # ~90 s (4×201 MB)
/usr/bin/python3 scripts/09_nonplanck_verify.py     # ~30 s (WMAP 24 MB)

# 核對 + 審計（期望值在右）
/usr/bin/python3 scripts/05_hallucination_check.py  # 15/15
/usr/bin/python3 scripts/06_doc_chain_verify.py     # 70/70
/usr/bin/python3 scripts/07_audit_verify.py         # 55/55
```

**輸入依賴**（唯讀，不屬本目錄）：
- `cmb_cold_spot/data/{a5_nodes.txt,anchored_coloring.txt}` — 60 節點 ICRS 座標／錨定著色
- `o3_node_temperatures/data/node_temps.txt` — 4.17° 節點溫度
- `o5_catalog_compare/data/smooth_cache/smica2_smooth{0.5,1.0,3.0,4.17,10.0}.fits`、`{nilc2,commander}_smooth4.17.fits`
- `/tmp/{nilc,commander}.fits`（symlink → `o2_hot_spot_levels/data/maps/`）

## 依賴

```
O3 (60 節點溫度) → O21 (node 9 anomaly) → O26 (node 57 區域)
                       ↘ 透明度框架 → 可供 O22/O23 (反極點 / ΔE=0) 參考
```