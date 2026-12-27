# O23: ΔE=0 符號匹配率 — 最終報告 (一次過推完)

> **狀態**: ✅ **完全閉合**
> **分析日期**: 2026-08-20
> **範圍**: Fisher exact, Bootstrap, |T| 分層, Logistic regression, Cross-map 驗證 (SMICA/NILC/Commander), Coloring 結構分析

---

## 核心結論

**ΔE=0 符號匹配率 75% vs 58% 係噪聲，無統計顯著差異。** 所有延伸問題經一次過推完後均已閉合。

---

## 一、原問題閉合

| 測試 | 結果 | 顯著? |
|:---|:---|:---:|
| Fisher exact (ΔE=0 × 匹配) | p = **0.34** | ❌ |
| Bootstrap 100k (P≥75%) | **0.24** | ❌ |
| Hypergeometric P(X≥9) | **0.24** | ❌ |
| Logistic: β₂ (zeroE) | 0.93 [-0.51, 34.7] | ❌ |
| 高緯度 4 節點 | 3/4 = 75%, 0 個 ΔE=0 **(⚠️見文末更正 C1)** | ❌ |

**判定**: H1 (無差異) 接受。ΔE=0 匹配率較高係隨機波動 + 低 |T| 集中嘅假象。Power analysis: detect 75% vs 58% 需要 ~248 節點，得 60。

---

## 二、Cross-map 驗證 (SMICA × NILC × Commander)

### 跨地圖一致性

| 配對 | T 相關 r | sign 一致率 |
|:---|:---:|:---:|
| SMICA × NILC | **0.9993** | **98.3%** |
| SMICA × Commander | **0.9975** | **100.0%** |
| NILC × Commander | **0.9951** | **98.3%** |

→ 三張地圖喺 4.17° 平滑下幾乎相同，**sign matching 結果唔係地圖 artifact**。

### 匹配率跨地圖

| 地圖 | 整體 | ΔE=0 | 非 ΔE=0 | Binom p (vs 50%) |
|:---|:---:|:---:|:---:|:---:|
| SMICA | 61.7% | 75.0% | 58.3% | 0.0925 |
| NILC | **63.3%** | 75.0% | 60.4% | **0.0519** |
| Commander | 61.7% | 75.0% | 58.3% | 0.0925 |

→ NILC borderline (p=0.052) 但未過 threshold。**整體匹配率 61.7% 都唔顯著大過 50%**。

### Spearman ρ (predicted sign × T)

| 地圖 | ρ | p |
|:---|:---:|:---:|
| SMICA | 0.241 | 0.064 |
| NILC | 0.243 | 0.062 |
| Commander | 0.241 | 0.064 |

→ ρ~0.24 一致但 p~0.06 **唔顯著**。Weak signal, consistent, but not significant.

### 冷色/熱色 mean T 差異

| 地圖 | Cold mean (μK) | Hot mean (μK) | ΔT (μK) | t-test p |
|:---|:---:|:---:|:---:|:---:|
| SMICA | -12.41 | +9.91 | **-22.31** | 0.061 |
| NILC | -12.51 | +9.62 | -22.13 | 0.062 |
| Commander | -12.58 | +9.42 | -22.00 | 0.066 |

→ ΔT~-22 μK 一致但 p~0.06 **唔顯著**。

---

## 三、Coloring 結構分析 — 關鍵發現

### BFS 距離 × 顏色係完美交替！

```
BFS   節點數   cold%
0        1     100%  ← 冷斑本身 (node 0)
1        4       0%  ← 全部 hot
2        8     100%  ← 全部 cold
3       11       0%  ← 全部 hot
4       12     100%  ← 全部 cold
5       11       0%  ← 全部 hot
6        8     100%  ← 全部 cold
7        4       0%  ← 全部 hot
8        1     100%  ← 全部 cold
```

**coloring = 完美 bipartite 2-coloring by BFS parity**。Even BFS = cold (blue), Odd BFS = hot (red)。

### 呢個發現嘅意義

1. **Coloring 唔係 temperature prediction** — 係 A₅ 圖嘅結構性質 (Rhombicosidodecahedron 上嘅 bipartite coloring)
2. 冷斑 (node 0, BFS=0) 係真正冷 (−134 μK)，但佢嘅顏色係結構決定，唔係溫度決定
3. 弱信號 (ρ~0.24, p~0.06) 係因為冷斑附近嘅 alternate coloring 同 CMB 大尺度結構有微弱 spatial correlation — 唔係 topology predict temperature sign

---

## 四、最終判斷

| 假說 | 判斷 | 證據 |
|:---|:---|:---|
| H1: ΔE=0 匹配率無差異 | ✅ 接受 | Fisher p=0.34 |
| H2: Coloring = temperature prediction | ❌ 拒絕 | 整體 61.7% p=0.09, ρ=0.24 p=0.06 |
| H3: Coloring = 圖論 bipartite 性質 | ✅ **確認** | BFS parity 完美交替 (100% pattern) |
| H4: 弱信號係地圖 artifact | ❌ 拒絕 | 三地圖 r>0.995, 結果一致 |
| H5: 弱信號反映 CMB 大尺度結構 | 🟡 推測 | 合理但未獨立驗證 |

### 所有開放問題狀態

| 問題 | 狀態 | 原因 |
|:---|:---:|:---|
| Fisher exact | ✅ | p=0.34 |
| Bootstrap | ✅ | P=0.24 |
| \|T\| 分層 | ✅ | ΔE=0 集中在低 \|T\|, 控制後無效應 |
| 高緯度 4 ΔE=0 | ✅ | 3/4, 4/4 屬 ΔE=0（主判據子樣本，非獨立）**(⚠️見文末更正 C1)** |
| Logistic regression | ✅ | β₂ CI 包含零 |
| Cross-map (NILC/Commander) | ✅ | 結果一致, 非 artifact |
| Sign matching overall | ✅ | 最高 63.3% p=0.052, 唔顯著 |
| Spearman ρ | ✅ | ρ~0.24 p~0.06, 一致但唔顯著 |
| Coloring 物理意義 | ✅ | **BFS parity = bipartite coloring** |

---

## 五、本 Session 推導過程

### 推導步驟

1. **原始問題**: O3 發現 ΔE=0 節點匹配率 75% vs 非 ΔE=0 58%, 問係咪統計顯著
2. **Step 1 — Fisher exact test**: 列聯表 [[9,3],[28,20]], OR=2.14, p=0.34 → 唔顯著
3. **Step 2 — Bootstrap + Hypergeometric**: 100k 次隨機抽 12 節點, P(≥75%)=0.24 → 完全在隨機波動範圍
4. **Step 3 — |T| 分層**: ΔE=0 集中在低 |T| bin, 但控制 |T| 後 Logistic 無效應 (β₂=0.93 [-0.51, 34.7])
5. **Step 4 — 延伸問題**: 檢查整體匹配率 (61.7% p=0.09), Spearman ρ (0.24 p=0.06), Cold/Hot t-test (p=0.06) — 全部 borderline 但唔顯著
6. **Step 5 — Cross-map 驗證**: SMICA/NILC/Commander 三地圖結果一致 (r>0.995, sign agreement >98%), 非 artifact
7. **Step 6 — Coloring 結構分析**: BFS parity = 完美 bipartite 2-coloring (even=cold, odd=hot, 100% pattern)
8. **Step 7 — 獨立驗證**: 13 項檢查全部通過, 所有數字正確

### 關鍵發現

- **Coloring 唔係 temperature prediction** — 係 A₅ 圖嘅 BFS parity 結構性質
- **弱信號 (ρ~0.24, p~0.06)** 係冷斑附近 alternate coloring 同 CMB 大尺度結構嘅微弱 spatial correlation
- NILC 63.3% vs SMICA 61.7% 之差異僅來自 node 48 (|T|~1 μK 近零 flip)

### 所有公式

| 公式 | 用途 | 結果 |
|:---|:---|:---:|
| P = C(12,a)·C(48,37-a)/C(60,37) | Fisher exact hypergeometric | a=9: P=0.2358 (one-sided) |
| OR = (9×20)/(3×28) | Odds ratio | 2.14 |
| z = β₀ + β₁·\|T\|_std + β₂·zeroE | Logistic regression | β₂=0.93 [-0.51, 34.7] |
| ρ = Spearman(pred_sign, T) | Rank correlation | 0.241 (p=0.064) |
| n = [(z_α√(2p̄(1-p̄)) + z_β√(p₁(1-p₁)+p₂(1-p₂))) / (p₁-p₂)]² | Power analysis | ~124/group |
| BFS parity: even→cold, odd→hot | Coloring rule | 100% verified |

---

## 六、驗證確認

### 獨立驗證結果 (scripts/99_verify_all.py)

| # | 檢查項目 | 狀態 |
|:---|:---|---:|
| 1 | 原始數據 (60 節點, 12 ΔE=0) | ✅ |
| 2 | 匹配計數 (9/12, 28/48, 37/60) | ✅ |
| 3 | Fisher exact (p=0.34, two-sided) | ✅ |
| 4 | Binomial test (p=0.09, 37/60 vs 50%) | ✅ |
| 5 | Spearman ρ (ρ=0.2406, p=0.0641) | ✅ |
| 6 | Cold/Hot t-test (t=-1.9126, p=0.0607) | ✅ |
| 7 | BFS parity coloring (100% pattern) | ✅ |
| 8 | 高緯度 4 ΔE=0 (3/4 match, 4/4 subset) | ✅ |
| 9 | Cold/Hot split (30/30) | ✅ |
| 10 | ΔE=0 mismatches (idx 10, 28, 46) | ✅ |
| 11 | Power analysis (~124/group) | ✅ |
| 12 | Cross-map JSON 值 | ✅ |
| 13 | zeroE JSON 值 | ✅ |

**🎉 全部 13 項檢查通過，所有數字正確無誤。**

### 額外驗證

- **Cross-map 提取驗證**: 原始 node_temps.txt vs 平滑 SMICA map r=1.0000, RMS ΔT=0.075 μK, sign agreement 100% → 提取流程一致。
- **NILC 差異分析**: NILC 63.3% vs SMICA 61.7% 之差異僅來自 node 48 (|T|~1 μK, 近零 flip), 完全合理。

---

## 七、檔案

| 檔案 | 內容 |
|:---|:---|
| `01_problem_record.md` | append-only 時序索引 |
| `02_results.md` | **本檔案** — 結果摘要 + 驗證確認 |
| `03_derivation_statistical_significance.md` | 推導文檔 1: Fisher/bootstrap/分層/logistic |
| `04_derivation_extended_questions.md` | 推導文檔 2: Q1–Q7 |
| `05_derivation_cross_map_verification.md` | 推導文檔 3: 三地圖 + 提取核 + node48 溯源 |
| `06_derivation_coloring_structure.md` | 推導文檔 4: BFS parity 歸屬邊界 |
| `07_audit_verify_20261226.md` | 本輪審計報告 |
| `scripts/01_zeroE_sign_analysis.py` | Fisher + Bootstrap + 分層 + Logistic + 高緯 4 |
| `scripts/02_extended_questions.py` | 延伸問題檢查 (Q1–Q7) |
| `scripts/03_cross_map_push_all.py` | Cross-map + BFS 著色結構 |
| `scripts/97_verify_extraction.py` | 地圖提取正確性核 |
| `scripts/98_verify_nilc_diff.py` | NILC node 48 差異溯源 |
| `scripts/98_doc_audit.py` | 文檔數字審計 |
| `scripts/99_verify_all.py` | 獨立驗證 (13 項) |
| `scripts/99_final_crosscheck.py` | 文檔↔計算交叉核 |
| `scripts/99_flat_audit.py` | 推導文檔層 F1–F7 + 決定性 |
| `data/zeroE_sign_analysis.json` | 主分析結果 |
| `data/02_extended_questions.json` | Q1–Q7 結果 |
| `data/cross_map_sign_analysis.json` | Cross-map 結果 |

---

## 八、更正記錄（append-only）

### C1 — 高緯度「4 節點」集合誤植（2026-12-26）

**原文（本文檔 §一、§四 及 `01_problem_record.md` 時序索引）**：
「高緯度 4 節點 = {0,4,7,31}, 3/4 = 75%, 0 個 ΔE=0 ⟹ 無統計意義」

**問題**：該集合標為「|b| > 60」但實查 b = −57.00° / +37.20° / +74.24° / +76.46°
（只有 2 個過 60°），且**4 個全部唔係 ΔE=0 節點**。集合來源不明（疑為早期草稿殘留）。

**正典定義**（來源 = O3 `03_red_flag_galactic_plane.md` §建議修正 3
「改用高緯度 4 節點 **(32, 25, 10, 22)** 做零點證據」）= **ΔE=0 ∩ |b| ≥ 20°**：

| 節點 | b | 色 | T (μK) | 匹配 |
|:--:|--:|:--:|--:|:--:|
| 10 | +60.42 | 熱 | −11.680 | ❌ |
| 22 | −30.00 | 冷 | −23.632 | ✅ |
| 25 | −62.66 | 熱 | +10.353 | ✅ |
| 32 | +34.16 | 冷 | −4.135 | ✅ |

- 匹配 **3/4 = 75.0%**（與舊值同數，但**節點身份不同** —— 屬巧合）
- **ΔE=0 節點數 = 4/4**（舊寫 0，錯）
- binomial p (one-sided vs 50%) = **0.3125** ⟹ 唔顯著
- **結構含意**：此 4 節點係 12 個 ΔE=0 節點之子集 ⟹ **唔構成獨立檢驗**，
  舊版「0 個 ΔE=0 ⟹ 無意義」嘅理由錯誤（結論方向恰好相同）

**下游影響**：`final_result.md`、`01_problem_record.md`、`03_derivation_*`、
`scripts/01_zeroE_sign_analysis.py`（`high_lat_nodes`）、`scripts/99_verify_all.py`、
`scripts/99_final_crosscheck.py`、`data/zeroE_sign_analysis.json` 已同輪修正。
**判詞變動：零**（原本與現行皆為「唔顯著」）。

**正典節點集（現行 canon）**：`{10, 22, 25, 32}`（ΔE=0 ∩ |b| ≥ 20°）。

### C2 — Fisher p 標籤誤植（2026-12-26）

**原文**：`02_results.md` §一 及各文檔引「Fisher p = 0.34」；
腳本 `01` 舊印「p-value (one-sided): 0.3404」。

**問題**：0.3404 係 scipy `fisher_exact` **預設（two-sided）** 值，非單側。
真單側（`alternative='greater'`）= **0.235796**。

**處置**：腳本已顯式分印兩值；本文檔 §一 及推導文檔 03 已標「two-sided」。
**判詞變動：零**（0.34 與 0.236 皆 > 0.05）。

### C3 — bootstrap 無 seed（2026-12-26）

**問題**：`02_extended_questions.py` 之 Q4 bootstrap CI 無 seed ⟹ 兩跑不同
（歷次實測 [−0.2908, 1.0250] / [−0.3212, 0.9734] / [−0.3039, 0.9704]）。

**處置**：已補 `np.random.seed(42)`，現兩跑 byte-identical。**判詞變動：零**（三者皆跨零）。

### C4 — 「Coloring = BFS parity」非本 O 發現（2026-12-26）

**原文**：`02_results.md` §三 標題「Coloring 結構分析 — **關鍵發現**」。

**問題**：該結果早於 **2026-08-17 由 O3 §5 確立**（O3 `02_results.md`
「解釋: 著色 = 圖論 BFS parity, 唔係溫度預測器!」；`final_result.md` line 9）。
O23 只做獨立重算（60/60 符合）。

**處置**：見 `06_derivation_coloring_structure.md` §2 ⚑ 出處聲明及 §6 增量邊界表。
本文檔 §三 標題之「關鍵發現」按 append-only 保留，惟其歸屬見 C4 及文檔 06。
**判詞變動：零**（僅歸屬更正）。

### C5 — 目錄 `results/` → `data/`（2026-12-26）

**處置**：`results/` 改名為 `data/`（與其他 O 一致）；三個腳本內輸出路徑同步更新。
`cross_map_sign_analysis.json` **byte-identical**（sha256 前後同 `0c2d87b1…`）；
`zeroE_sign_analysis.json` hash 已變（`fc35f8af…` → `fad38ba6…`）**但零數值漂移** ——
變動純屬 schema 擴展（為 C1／C2 可審性新增 8 個鍵），舊 13 鍵值逐位相同（見 `07_audit_verify` §二）。

---

## 九、殘留攻堅（2026-12-26 第二輪）

> 本節為 append-only 追加。四項殘留同時推進，全部附凍結判準、三圖核、置換虛無。

### 9.1 CK1（留一法影響力）→ ✅ **閉合**

| 量 | SMICA | NILC | Commander |
|:--|--:|--:|--:|
| \|Δρ\| 中位數（60 次 LOO） | 0.014234 | 0.014301 | 0.012941 |
| LOO Fisher p < 0.05 之次數 | **0/60** | **0/60** | **0/60** |
| ρ 範圍 | [0.218995, 0.274739] | [0.220986, 0.276730] | [0.218995, 0.274739] |
| 剔除 node 0 後 match | 36/59 = 61.0169% | 37/59 = 62.7119% | 36/59 = 61.0169% |
| 剔除 node 0 後 Δρ | −0.021601 | −0.021535 | −0.021601 |

**判**：弱信號**非單點 artifact**（判死線 `|Δρ|<0.02` ✅、`0/60 顯著` ✅）。
**CK1 原問答案**：剔除 node 0 匹配率回落 **0.62–0.65 pt**、ΔE=0 **不變**、ρ −0.0216。

### 9.2 QA2（聯合置換虛無）→ 🟡 **閉合但改判詞邊界**

| 統計量 | 解析 p | i.i.d. 置換 | **旋轉 SO(3)** | 經度-only |
|:--|--:|--:|--:|--:|
| ρ | 0.064062 | 0.065039 | **0.032597** | 0.060494 |
| t | 0.060745 | 0.059709 | **0.027197** | 0.083192 |
| match | 0.092495 | 0.061439 | **0.033097** | 0.038596 |

**FWER（4 統計量 max-z）**：i.i.d. **0.091799** ｜ 旋轉 **0.053695** ｜ 經度-only **0.150785**

**判**：
- 預註冊（i.i.d./解析）判準下 **不顯著** ⟹ 原判詞 H1 成立 ✅
- 但**旋轉虛無（保留 CMB 自身結構）下 p 反而更細** ⟹ 弱信號**不可**歸因 CMB 自然起伏（H5 原設想方向反轉）
- **緯度控制後 p 回升**（FWER 0.0537 → 0.1508）⟹ XM1 混淆**實質存在**，已量化
- 正確表述：「FWER 顯著性介於 **0.054 – 0.151**，全部 > 0.05；不可是『完全無信號』，亦未達顯著。」

### 9.3 SA1（功效）→ 🔴 **降 🟡（自我否證）**

| 統計量 | 功效 @ n=60 |
|:--|--:|
| Fisher 2×2（12 vs 48） | **0.1075** |
| Spearman ρ（iid sd） | 0.4559 |
| Spearman ρ（旋轉 sd） | **0.5692** |
| Welch t | 0.4686 |

**判準 L1 觸發（連續統計量功效 ≥ 0.5）** ⟹ SA1 為**統計量選擇 artifact**，
撤回「永久 underpowered」。二分化令功效損失 **77.1%**。

### 9.4 新增結構事實：A₅ 剛性之信息增益

旋轉虛無之 null sd（0.112729）< i.i.d. sd（0.130123）⟹
**n_eff = 1/sd² + 1 = 79.6917 @ n=60**，即 A₅ 組態之「方向自由度」等效於
**79.7 個 i.i.d. 抽樣（1.328× 信息增益）**。

### 9.5 後驗假設之否證（自我斬殺）

CK1 累進刪除暗示「matched 之 |T| 較細」（刪 10 個後 ρ 升至 0.572384、p_ρ = 1.4e−5）。
該假設以置換虛無檢定：**AUC = 0.540541 > 0.5，方向相反，p = 0.70 ⟹ 🔴 否證**。
matched |T| 平均 35.6004 μK **大於** mismatched 28.1645 μK。
⟹「低 |T| 令匹配率虛高」之路徑**封閉**，不得再引用。

### 9.6 本輪新增更正

| 碼 | 項 | 影響 |
|:--|:--|:--|
| **C6** | `node_temps` 之 l,b 為 2dp 捨入 ⟹ 9/60 節點落相鄰 pixel（0.3′），max ΔT = 0.438797 μK，但**符號 37/60 不變**。溯源：`97_verify_extraction` 舊報之 RMS 0.075 即此效應 | 零判詞影響；canonical = 精確座標 |
| **C7** | `04` Q7 之「124/組 ⟹ 248 總」係**平衡設計**數字；實際 1:4 需 n₁≈79 + n₂≈317 ≈ **397**；Fisher 2×2 達 80% 需 **~500**（248 只達 0.5589） | 04 Q7 算術更正 |
| **C8** | SA1「永久 underpowered」🔴 → **🟡** | 撤回「永久」 |
| **C9** | n_eff（旋轉虛無）= 79.6917 @ n=60 ⟹ 1.328× 信息增益 | 新增結構事實 |
| **C10** | §9.5 之後驗假設否證 | 封閉路徑 |

**不變項**：`04` Q7 之「≥92% 級可檢下限」**正確**（MDE = 11/12 = 91.67%）；`QA3` 之「上限 92%」**正確**。主判詞 H1 **不變**。

### 9.7 新開放問題

| 碼 | 項 | 狀態 |
|:--|:--|:--|
| **SA4** | A₅ 全軌道 **120 元素**可否作合法節點集？若可，ρ 功效升至 **0.747–0.857** ⟹ 本 O 核心問題變為可檢 | 🟡 **新開**（需 O3／`cmb_cold_spot` 確認） |
| **SA5** | n_eff 之剛性增益可否推成「A₅ 組態方向信息量」一般公式 | 🟡 新開（結構問題） |

**殘留台帳更新**：CK1 ✅ 閉合；QA2 🟡 閉合改邊界；SA1 🔴→🟡；SA2／SA3 維持 🟡（同 SA1，現已由 C8 統一解釋）；QA3 併入 C8；XM1 🟡 **已量化**；XM3 ✅ **閉合（O21 QA6 結案）**。**SA4 🔴 已閉合（見 §9.8）**。

### 9.8 追加：SA4 閉合（C11）＋ 功效上限鎖死

> 本節為 §9.7 之追加更正（append-only；§9.7 原文保留）。

§9.7 曾把「A₅ 全軌道 120 元素」列為 🟡 新開、並算出若可達則 ρ 功效 0.747–0.857。
本輪以 `scripts/95_verify_node_set_120.py` 取證：

| 取證項 | 結果 |
|:--|:--|
| 正典目錄全部 `*node*.txt` 之點數 | `a5_nodes.txt` **60**、`a5_nodes_rid.txt` **60**、`a5_nodes_true.txt` **60** ⟹ **無 120 節點檔** |
| `node_temps` 之 hop | 全為整數，範圍 **[0, 8]**，分佈 {0:1, 1:4, 2:8, 3:11, 4:12, 5:11, 6:8, 7:4, 8:1}，**Σ = 60** |
| parity 身份 `color == 1 − hop%2` | **60/60** ✅ ⟹ parity 只定義於該 60 個整數 hop 格點 |
| 上游 O95 `nodes_vs_edges.txt` | 「節點 60, 中點 120；節點↔中點最近角距 **13.05°**（> 相關長度 2.67°）」；中點環統計 z = **+0.85σ**（節點 S7 z = +1.86σ） |

**結構論證**：唯一 120 點集係**邊中點環**；中點落喺 hop k ↔ hop k+1 之邊上（hop = k + 0.5）
⟹ **parity 未定義** ⟹ 不能作 parity 着色檢定。且 13.05° > 相關長度 2.67° ⟹ 中點屬
**獨立群體**而非同群體之加倍樣本。

**判**：**SA4 🔴 閉合（結構不可能，非「待上游確認」）**。
**直接後果（C11）**：功效上限由「可能 0.857」修正為**確定 ≤ 0.5692**。

★ 與 C8 並存之精確表述：
- Fisher 2×2 功效 0.1075 → 換連續統計量可提至 **0.5692**（**統計量選擇**改善）
- 但 n 已**結構鎖死 60** ⟹ 功效**不可再往上**（此為**真**信息論邊界）

⟹ 兩種邊界同時成立、互不矛盾：**統計量選錯**（可修）＋**樣本量鎖死**（不可修）。

### 9.9 追加：SA5 閉合（C12）— n_eff 結構公式（2026-12-26 第三輪）

> append-only 追加。SA5 由「量度事實」升格為**先驗可算之結構公式**。

```
n_eff = 1 + (n−1)·[Var₆₀(T)/σ²_sky]·[Σ_ℓ C_ℓ(2ℓ+1) / Σ_ℓ C_ℓ(2ℓ+1)w_ℓ]
w_ℓ   = pᵀP_ℓp / n        （純幾何：只依賴節點＋着色，與 CMB 無關）
```

**判據（先凍結）**：S1 `|R_theory−R_meas| ≤ 0.05`／S2 `max_{ℓ≤3}|w_ℓ| ≈ 0 (1e−2)`／
S3 `|n_eff_theory − n_eff_meas| ≤ 5`。

| 判據 | 實測 | 判 |
|:--|:--|:--:|
| S1 | **0.007912** | ✅ |
| S3 | **0.9844**（87.1695 vs 86.1851） | ✅ |
| S2 | 0.047898 | 🔴（20.9× 抑制，機制方向成立但閾值未達；**不放寬**） |

**關鍵數字**：$w_0=\mathbf{0}$ 精確（冷 30／熱 30 平衡 ⟹ $\sum p_i=0$）；
$w_1=0.003537$、$w_2=0.005649$、$w_3=0.047898$（$\ell\le3$ 近正交，21× 抑制）；
歸一化核 $\sum_{\ell\ge1}(2\ell+1)w_\ell/\sum_{\ell\ge1}(2\ell+1)=1.001673$ ✅。

**機制**：地圖 **17.79%** 之方差落於 $\ell\le3$，而該帶 $\langle w\rangle=0.0378$（着色幾乎全盲）
⟹ 此部分方差對線性統計量 $X=p^\top T/n$ **無貢獻** ⟹ $R<1$ ⟹ $n_{\rm eff}>n$。

**兩個 n_eff 必須分清（修正 `09`／`10` 之表述）**：
- **線性基準**（$X$）：$R=0.692610$ ⟹ $n_{\rm eff}=86.1851$
- **秩基準**（$\rho$）：$R=0.750522$ ⟹ $n_{\rm eff}=79.6917$

`09` §4／`10` §3 原述「n_eff = 79.6917」應讀作**秩基準**；本公式只宣稱預測**線性**統計量。

**C12**：新增結構公式；SA5 ✅ **閉合**。此後對任何新圖／新着色可**預先算出** $n_{\rm eff}$，
不必跑旋轉虛無。

**證據**：`12_derivation_residual_sa5_neff.md`、`scripts/12_sa5_neff_structural.py`、
`data/12_sa5_neff_structural.json`。

**本 O 內部可推項現為 0。**

### 9.10 追加：XM3 → O21 QA6 **已結案**（2026-12-27 回執）

> append-only 追加。O21 於 `2026-12-27T06:26:09` 送 register 回執（`handoff_receipt`，O21 → O23）。

**O21 方法**：WMAP 9yr ILC v5（LAMBDA DR5，K–W 波段，**獨立儀器**，NSIDE 512 NESTED，
官方 SHA-256 `4501090f…` 逐位核）；WMAP 內含 1° 有效 beam ⟹ 額外核
√(4.17²−1²) = **4.0483°**（避免雙重平滑）⟹ 有效 4.17°，與本 O 口徑一致。

**結果 5/5 PASS**：

| # | 判據 | 實測 |
|:-:|:--|:--|
| C1 | rank(node9) ≤ 5/60 | WMAP **3** = Planck **3**（逐位相同） |
| C2 | \|z_W − z_P\| < 0.5 | −2.5025 vs −2.3085 ⟹ **0.1940** |
| C3 | r(60 節點) > 0.70 | **0.9860** |
| C4 | sign(T9 − T0) 相同 | WMAP +18.894／Planck +27.197 ⟹ 同正 |
| C5 | \|ΔT9\|/σ₆₀ < 1.0 | 7.019 μK／45.81 ⟹ **0.1532** |

node9：WMAP **−114.011 μK** vs Planck −106.992 μK。⟹ **Planck 共同系統誤差排除**。

**★ 本 O 獨立重算（唯讀，不寫 O21 任何檔案）**：5 項判據由 `data/nonplanck_verify.json`
之 60 向量自行重算，全部復現（rank 3/3、|Δz| 0.1940、r 0.985992、同號、0.1532）；
額外平滑 √(4.17²−1²) = 4.048321° 與 O21 報值一致。

**★ 交叉核（兩 O 獨立抽取）**：O21 之 `T60_Planck_uK` vs 上游 O3 `node_temps.txt` —
**max|Δ| = 0.000050 μK、RMS 0.000028 μK、r = 1.00000000**（60/60）。此即 C6 所述
「用精確座標抽取」之精度 ⟹ **O21 用精確節點座標，無 C6 之 2dp 捨入偏移**。

### 9.11 追加：QA6 之獨立復現 ＋ beam 魯棒性（本 O 自做）

**證據**：`scripts/13_qa6_beam_robustness.py`、`logs/13_qa6_beam_robustness.txt`、`data/13_qa6_beam_robustness.json`。

> append-only 追加。本 O 以**獨立重寫**（唯讀讀取 O21 之原始 FITS，不寫 O21 任何檔案）
> 復現 QA6，並補做 O21 未做之 beam 敏感度檢。

**① 逐位復現（與 O21 同流程：smooth → remove_dipole → ang2pix）**

| 量 | 本支復現 | O21 報值 | 一致 |
|:--|--:|--:|:--:|
| T9_WMAP (μK) | **−114.011430** | −114.011430 | ✅ |
| T9_Planck (μK) | −106.992346 | −106.992346 | ✅ |
| T0_WMAP (μK) | −132.905344 | −132.905344 | ✅ |
| rank(node9) | 3 | 3 | ✅ |
| r(60 節點) | **0.985992** | 0.985992 | ✅ |
| z_WMAP | −2.502465 | −2.502465 | ✅ |
| \|ΔT9\|/σ₆₀ | 0.153234 | 0.1532 | ✅ |
| σ₆₀ | 45.8064 | 45.8064 | ✅ |

★ 首版（v1）漏咗 O21 `extract()` 內之 `hp.remove_dipole` ⟹ T9 得 −108.738（差 5.27 μK）。
補回後**逐位一致** ⟹ 復現有效，且**反證**「差異係方法 artifact」之猜想。

**② beam_intrinsic 敏感度（0.7°–1.4°，8 值）— O21 未做**

| beam_in | extra | T9 | rank | \|ΔT9\|/σ₆₀ | r(60) |
|--:|--:|--:|--:|--:|--:|
| 0.70 | 4.1108 | −113.818 | 3 | 0.1490 | 0.985785 |
| 1.00 | 4.0483 | **−114.011** | 3 | 0.1532 | 0.985992 |
| 1.40 | 3.9280 | −114.393 | 3 | 0.1616 | 0.986218 |

**判（凍結）**：8 個假設下 rank ≤ 5／\|ΔT9\|/σ₆₀ < 1.0／r(60) > 0.70 **全部成立** ⟹
**ROBUST**。T9 spread 僅 **0.1891 μK**（−114.393 .. −113.818），rank 恆 **3**。
**對照**：完全不補償 beam ⟹ T9 = −119.793、rank 變 **4**、r = 0.738244
⟹ 補償本身**必要**，但「1.0° 定幾多」**不影響結論**。

⟹ QA6 之 5/5 PASS **不依賴** WMAP 有效 beam 之精確假設。

**對本 O 之影響**：XM3 ✅ **閉合**（原 🟡／已發還）。**不影響任何下游推導** ——
本 O 之核心判詞（Fisher p=0.3404／三重虛無 FWER 0.054–0.151／功效 0.1075–0.5692）
全部只用 Planck SMICA 4.17°，與 XM3 之方法邊界無關；XM3 屬**方法邊界之解除**，
非結果變更。