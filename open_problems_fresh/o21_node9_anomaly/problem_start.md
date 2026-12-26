# O21 — 問題起始狀態 (problem_start)

**狀態**: 🟢 已閉合（H1 透明框架成立；H2 拓撲 🔴 否；H3 前景 🔴 排除）
**PID**: v10.0/O21 ｜ **建立**: 2026-08-17 ｜ **最後同步**: 2026-12-26
**本檔性質**: 問題入口（四件套之一）。活文檔時序索引 → `01_problem_record.md`；完整推導 → `02_results.md` ＋ `03`–`07`；審計 → `08_audit_verify.md`。

---

## 一、問題陳述（原始）

節點 9（l=214.92°, b=-31.16°）喺 SMICA 4.17° 平滑下溫度 **-106.99 μK**，係全場第二冷節點（僅次冷斑節點 0 = -134.19 μK）。但佢嘅著色係 **熱色 (color=0)** — 因為 hop=1，`color = 1 − (hop mod 2) = 0`。

**點解一個 hop=1 節點（冷斑嘅直接鄰居）會係全場第二冷？係巧合、結構定前景？**

### 起始時嘅已知事實（2026-08-17，session 開始前）

| 量 | 值 | 來源 |
|:---|:---|:-----|
| Node 9 T（4.17° SMICA） | -106.99 μK | `o3_node_temperatures/data/node_temps.txt` |
| Node 0 T（冷斑） | -134.19 μK | 同上 |
| Node 9 色 | 0（熱） | `cmb_cold_spot/data/anchored_coloring.txt` |
| Node 9 BFS hop | 1（冷斑直接鄰居） | O3 BFS |
| Node 9 鄰居 | {0, 16, 33, 58} 全冷色 | O3 圖重建 |
| 節點 0↔9 角距 | 26.17° | O3 |
| 60 節點分佈 | mean −1.25, std 46.19 μK | O3 |
| 全場第二冷排名 | node 9（−107） | O3 |

**起始缺口**：
1. 節點 9 是否位於大尺度冷區（10° 平滑後仍冷？）
2. 節點 0↔9 幾何關係之意義（26.17° 分離、+75 μK 脊線）
3. NILC/Commander 是否同樣極冷（三地圖一致性）
4. 巧合 vs 結構 vs 前景 — 缺 bootstrap 極端值統計

---

## 二、閉合結果（對照起始缺口）

```
主判詞（10,000 GRF，SMICA 4.17° Cℓ 現算功率譜）:
  z = (T₉ − μ₂ₙₐ)/σ₂ₙₐ = (−106.99 + 86.09)/14.35 = −1.46σ   p = 8.2%
  10.0°: z = −0.65σ   p = 23.2%（Node 9 全場最冷 rank 1/60 仍不顯著）
  拓撲加分: P(hop=1 ∩ color=0 | T₂ₙₐ ≤ −107) = 7.7% ≈ 隨機 6.7% ⟹ 零增益
```

| 起始缺口 | 現判 | 判定來源 |
|:---|:---|:---|
| 1. 大尺度冷區？ | **是** — 10.0° 平滑下 rank 1/60（−90.3 μK），比冷斑（−68.8）更冷 | `04_bootstrap_10deg.md` 🟢 |
| 2. 0↔9 幾何 | **26.17° 分離**，1.0° 平滑下有 +78.3 μK 脊線 @ 13.3°（兩獨立冷結構之正常過渡） | `05_geodesic_profile.md` 🟢 |
| 3. 三地圖一致？ | **是** — SMICA −106.99 / NILC −107.21 / Commander −104.47 → spread **2.58%**，rank 3/60 三圖一致，corr ≥ 0.9951 | `06_cross_map_verify.md` 🟢🟢 |
| 4. 巧合／結構／前景 | **巧合（透明框架）** — H1 z=−1.46σ；H2 🔴 拓撲條件零增益；H3 🔴 三地圖一致排除前景 | `03`–`07` 全部 🟢 |

### 透明度框架（本輪理論增量）

```
A₅ 晶格 120 邊
  ├─ 32 條 frustration 邊（同色）→ 不透明 🟥｜拓撲信號載體
  │    └ 冷斑 node 0：−134.19 μK（全場最冷）
  │    └ ΔE=0 節點：振幅抑制 ~0 μK
  │    └ |ΔT| gap = 53.12 − 34.48 = 18.64 μK（p=0.0164 🟢🟢）
  └─ 88 條 normal 邊（異色）→ 透明 🟩｜CMB 穿過無拓撲調製
       └ Node 9（4 條 normal edge）：z=−1.46σ，p=8.2% ⟹ 高斯隨機
       └ Hop=1 集體：z=−0.56σ，p=0.28 ⟹ 高斯一致
       └ 7/7 hop 層 GRF p>0.05 ⟹ 全透明
```

**上游**: O3（60 節點溫度 + BFS/著色）、O5（首輪 node-9 確認，`NODE9_ANALYSIS.md`）
**下游**: O26（node 57 區域，同為 O3 閉環審計）；透明度框架可供 O22（反極點溫度）／O23（ΔE=0 符號）參考

---

## 三、驗證與文檔（最新 2026-12-26）

- 驗證：`scripts/05_hallucination_check.py` **15/15**（RAW 獨立重算，不讀腳本輸出）· `scripts/06_doc_chain_verify.py` **70/70**（文檔推導鏈逐項核對：A 13 + B 7 + C 14 + D 10 + E 16 + F 4）
- 審計：`08_audit_verify.md`（檔件／腳本重跑／首原理／判詞指針／register／版式 六層）
- 結果全文：`final_result.md` · `02_results.md` · `03_bootstrap_417.md` · `04_bootstrap_10deg.md` · `05_geodesic_profile.md` · `06_cross_map_verify.md` · `07_transparency_framework.md`
- 輸入 provenance（唯讀外部）：Planck PR3 SMICA/NILC/Commander I-maps（PLA `COM_CMB_IQU-*-2048-R3.00-full.fits`）；`o5_catalog_compare/data/smooth_cache/` 4.17°/10.0° 平滑版本；Cℓ 由 SMICA 4.17° 地圖 `hp.anafast` 現算（非 CAMB 代入）
- register：`v10.0/O21` `state=partial`／`verdict=partial`（2026-08-17 登記），入站 **0**、出向 **0**，**待承接 0**
- 四件套：`problem_start.md`（本檔）· `SESSION_START.md` · `README.md` · `final_result.md`（＋ `01_problem_record.md` 時序索引）

---

## 四、殘留現況（2026-12-26 審計輪後）

| # | 項 | 判定 | 歸屬 |
|:-:|:--|:--|:--|
| QA1 | register `state=partial` 與文檔 🟢 已閉合不一致 ⟹ 需 `close --verdict closed` 同步 | 🔴 待同步 | 本 O（行政） |
| QA2 | `02_results.md` §待辦 段仍列「NILC/Commander 未生成」「10° 測地線未做」— 前者已由 `03_cross_map_verify.py` 完成；後者屬 10° 測地線剖面（未做，非主判詞依賴） | ⚪ 歷史段（append-only 不改原文，已於本檔更正） | 本 O |
| QA3 | 10.0° 尺度之 node0→9 測地線剖面未抽取（1.0°／3.0°／4.17° 已有） | 🟡 可選延伸，不影響主判詞 | 本 O |
| QA4 | 透明度框架之預言力未做獨立預測檢（如「hop=1 節點集體應符合高斯」已在 P1 檢過；未做**事前**預註冊盲測） | 🟡 後驗性質，已誠實標記 | 本 O |
| QA5 | 殘留 `data/cross_map.json` 與 `data/geodesic_profiles.json` 屬首輪快照，已被現行 canon 取代（`cross_map_verified.json`／`geodesic_*.deg.json`） | ⚪ 歷史快照，`README.md` 已標示 | 本 O |
| **QA6** | **【承接 O23 XM3】** 三地圖（SMICA/NILC/Commander）雖屬獨立 component-separation **算法**，但同源 **Planck 數據集** ⟹ 共同系統誤差不可排除。需以**非 Planck** 數據（WMAP／SPT-3G／ACT DR6）獨立重驗 node 9 之 −107 μK | 🟡 **新開放**（方法邊界，主判詞不受影響） | **本 O**（O23 文檔明列「屬 O19／O21 域」） |

**QA6 詳細邊界聲明**（見 `06_cross_map_verify.md` §附註 — 方法邊界）：
- 可排除：component-separation 算法 artifact ✅（三方法 spread 2.58%）
- 不可排除：Planck 儀器共同系統誤差（頻段校準／beam／mask／gain）⚪ —— 三圖相關 0.995+ 本身即其表徵
- 主判詞（H1 透明框架 🟢 / H2 拓撲 🔴）不受影響：兩者皆為 node 9 溫度之統計性質判定，與數據源獨立性無關

**QA6 推進路徑（下輪首選）**：ACT DR6 或 SPT-3G 之 90/150 GHz 圖 → 同一 4.17° 平滑 → 抽 node 9 → 比較是否仍為 −107 μK 量級。若一致 ⟹ Planck 系統誤差排除；若不一致 ⟹ 需重估 H3。

報告：`02_results.md` §開放問題、`08_audit_verify.md` §五

---
*建立於 2026-08-17（O3 衍生）｜本輪同步 2026-12-26*