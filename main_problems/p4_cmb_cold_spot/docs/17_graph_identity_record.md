> ## 🔴🔴 二次更正（2026-11-05）— 下方「降級標記」本身亦錯
> 該降級標記稱「真圖 = truncated dodecahedron、a5_nodes 非真 A₅ orbit」——**已撤回**。
> `data/a5_nodes.txt` = **Rhombicosidodecahedron**（60v/120e/62f, degree 4, NN 26.091319° 單值），
> 與 O137 `a5_nodes_unit.npy` 逐點相同（max 角差 8.5e−7°）。
> `a5_nodes_true.txt`（90 邊, degree 3）＝ 換錯圖產物，非 IDCM 選圖。
> ⟹ 「真圖 = truncated dodecahedron」及其衍生結論全部作廢。見 `docs/34`、`docs/51`。

# 60 節點圖身份 — 最終判定記錄

> ## ⚠️ 降級標記（2026-11-04，append-only）
>
> 本檔所用 `data/a5_nodes.txt` 已證**非真 A₅ orbit**（錯 5-fold 軸；δ3 有 4 群）。
> 真 orbit = `data/a5_nodes_true.txt`；真圖 = **truncated dodecahedron**（60v/90e/32f = 20Δ+12十邊形，degree 3），
> **唔係** Rhombicosidodecahedron（60v/120e/62f）。
> 因此本檔任何建基於「120 邊 / degree 4 / 20Δ+30□+12⬠ / 阻挫 32 / z=−3.25σ / 錨點 0 唯一」
> 之結論，均須以 `docs/27_true_orbit_audit.md` + `docs/30_rebuild_results.md` 為準。
> 原文保留作歷史（append-only 紀律）。


## 文檔資訊

| 項目 | 內容 |
|:----|:------|
| **框架** | IDCM v10.0 (共震點宇宙學) |
| **問題** | 60 個 A₅ 軌道節點嘅圖係咩結構? |
| **日期** | 2026-08-16 |
| **狀態** | 🟢 圖結構完全確認 |

---

## 1. 距離直方圖分析 (scripts/15_edge_histogram.py)

60 節點全部兩兩角距離 (1770 對):

| 距離 | 計數 | 意義 |
|:----|:----:|:-----|
| **26.09°** | 120 | 邊 (degree 4 確認) |
| 31.68° | 30 | 第二層 |
| 42.1°/42.97° | 60 | 對角線 |
| 48.6° | 60 | ... |

**邊長 = 26.09° 精確** (有 26.0913° ×24 + 26.0914° ×36 + 26.1663° ×20 + 26.1664° ×40 微細分裂)

## 2. 圖結構 (scripts/14_graph_identity.py, 16_pentagon_faces.py, 18_face_verification.py)

閾值 28° (26.09 同 31.68 之間):

```
V = 60, E = 120, 度數 = 4 (全部)
面遍歷驗證 (18_face_verification.py):
  三角形 (3-環): 20 個 ✅
  正方形 (4-環): 30 個 ✅
  五邊形 (5-環): 12 個 ✅ (面遍歷正確方法)
  Euler: V - E + F = 60 - 120 + 62 = 2 ✅ 完美球面!
  邊: 60 Δ-□ + 60 ⬠-□ (冇其他) ✅
```

**✅ 100% 確認: Rhombicosidodecahedron (小斜方截半二十面體)**

> **註:** 之前「5-環: 72 個 (弦=0 只有 1 個)」係環序 bug 嘅結果（sorted tuple 失去環序，chordless 測試無效）。正確方法係面遍歷演算法（每頂點鄰居極角排序 + 有向邊追蹤）。

## 3. 判定

**60 節點圖 = Rhombicosidodecahedron (小斜方截半二十面體)** — A₅ 群自然幾何實體

- 20 三角形 + 30 正方形 + 12 五邊形 = 62 面
- 阿基米德立體之一, 60 頂點 degree-4
- 每頂點配置: 1Δ + 2□ + 1⬠
- 呢個正正係 A₅ 群嘅完全對稱實現

**幾何阻挫嘅來源:** 圖有奇數環 (三角形 girth 3 + 五邊形) → 必然唔係二分圖 → 錨定著色必然有同色邊 = 阻挫。阻挫飽和: 32 = 20Δ + 12⬠ = 奇面數量。

## 4. 精確圖錨定著色 (scripts/17_exact_graph_coloring.py)

```
冷: 30, 熱: 30 ✅ 完美平衡
阻挫邊: 32 (16 冷-冷 + 16 熱-熱)
冷斑 4 個鄰居: 全部熱 ✅
阻挫涉及 52/60 節點
阻挫 component: 20 個
阻挫飽和: 32 = 20Δ×1 + 12⬠×1 (每奇面啱啱 1 條) ✅
```

**可證偽預測 (精確):** 32 條阻挫邊位置喺 `data/frustration_edges.txt`

## 5. 與 Gemini 對話嘅關係

Gemini 建議機制三 (C60 圖幾何阻挫) — **部分正確**:
- ✅ 圖有奇數環 → 唔係二分圖 → 必然有阻挫
- ❌ 但圖唔係 C60 (degree 3) — 係 Rhombicosidodecahedron (degree-4)
- ✅ Gemini Euler 論證完全正確: F = 62 = 20Δ + 30□ + 12⬠
- ✅ 阻挫邊 = 32 = 奇面數量 = 基態能量下界 (可觀測預測)

---

*文檔: 60 節點圖身份最終判定*
*日期: 2026-08-16*