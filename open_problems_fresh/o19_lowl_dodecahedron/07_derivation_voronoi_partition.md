# 07 — 推導：Voronoi 連續分塊（點場→連續場升級）

> 日期 2026-08-20 / Script `scripts/04_voronoi_closure.py`、`scripts/05_final_closure.py` /
> 性質：結構推導文檔（flat 型，root 平排）

## 一、問題

`04_derivation_cl_pointfield.md` 之離散點場（60 個 δ 源）令 C_ℓ 由平滑尺度（自由參數）主導。
要得零參數之連續場，需把球面按 A₅ 節點切成胞元（Voronoi），使溫度場為±1 之**分段常數**，
其唯一長度尺度即節點間距。

## 二、前設（逐項附來源）

| 前設 | 值 | 來源 |
|:--|:--|:--|
| 60 節點 ±1 著色 | 30 cold / 30 hot | `open_problems_fresh/o19_lowl_dodecahedron/02_derivation_a5_graph_topology.md` §四 |
| A₅ 邊長 | a = 26.0913° | 同上 |
| HEALPix 解析度 | nside = 64 / 128 / 256 / 512 | 掃描 |
| Planck 2018 低 ℓ 比值 | ℓ=2..10 之 C_ℓ/C₂ | 外部文獻（arXiv:1807.06209） |

## 三、推導步驟（逐式）

**S1 球面 Voronoi 胞元。** 對每個節點 n̂_i，其胞元

    Ω_i = { x ∈ S² : d(x, n̂_i) ≤ d(x, n̂_j) ∀j ≠ i }

胞元邊界為節點對之中垂大圓。此即斜二十面體之**球面 Voronoi 對偶**（62 胞元 ⇔ 62 面）。

**S2 HEALPix 像素分類。** 對每個像素中心 p̂，取最近節點：

    i*(p̂) = argmin_i d(p̂, n̂_i)        （k-d tree 最近鄰，非球面多邊形面積法）
    T(p̂) = c_{i*(p̂)} ∈ {+1, −1}

**★ 首版用球面多邊形面積法而失敗**（面積計算不穩定，exit 1）⟹ 舊法 🔴 已作廢，現行 canon
= k-d tree 最近鄰。

**S3 球諧分解與譜。**

    a_ℓm = ∫ T(n̂) Y*_ℓm(n̂) dΩ  →  C_ℓ = (1/(2ℓ+1)) Σ_m |a_ℓm|²

**S4 帶限濾波（Gaussian in ℓ）。**

    w(ℓ) = exp( −ℓ(ℓ+1) / (2 ℓ₀²) )
    a_ℓm → w(ℓ) a_ℓm

**★ 此步引入自由參數 ℓ₀** —— 掃描 ℓ₀ ∈ {2,3,…,30} 取 χ² 最小者。見 §六判詞。

**S5 判據。** 對 r_ℓ = C_ℓ/C₂ 計分數偏差平方平均：

    χ²/dof = (1/9) Σ_{ℓ=2}^{10} [ (r_ℓ − r_ℓ^Planck) / r_ℓ^Planck ]²

## 四、數值（現行 canon）

**Voronoi raw（無 ℓ-濾波）**

| 量 | nside=64 | 128 | 256 | 512 |
|:--|:--|:--|:--|:--|
| C₂/C₃ | 0.290 | 0.280 | 0.282 | 0.283 |
| even/odd | 9.04 | 9.08 | 9.07 | 9.07 |
| χ²/dof | 39.91 | 43.15 | 42.20 | 42.07 |

**Voronoi + 帶限濾波（ℓ₀ 掃描；`data/cl_final_voronoi.json`）**

| ℓ₀ | χ²/dof | C₂/C₃ | even/odd |
|:--|:--|:--|:--|
| 3 | 0.6525 | 0.549 | 3.16 |
| **4** | **0.4836** | **0.410** | **4.95** |
| 5 | 0.6596 | 0.358 | 6.35 |
| 6 | 1.6573 | 0.333 | 7.24 |
| 8 | 6.2379 | 0.310 | 8.12 |
| 10 | 12.2210 | 0.299 | 8.49 |

20 三角形面心法（對照）：C₂/C₃ 高達 10⁵ 級（因 10+/10− 完美對稱使 C₃→0），
χ² 雖低但比值無意義 ⟹ 該法只可作「奇偶相消」之機制證據，不可作定量譜。

| 量 | 值 | 來源 |
|:--|:--|:--|
| Voronoi raw C₂/C₃ | 0.282（nside=256） | `data/cl_final_voronoi.json` |
| Voronoi raw even/odd | 9.07 | 同上 |
| 最佳 ℓ₀（此階段） | 4 | 同上 |
| 該點 χ²/dof | 0.4836 | 同上 |

> 舊值 🔴 已作廢：球面多邊形面積法（exit 1）、以及「ℓ₀=4 為結構值」之讀法（見 §六）。

## 五、驗證（三源）

1. **腳本**：`scripts/04_voronoi_closure.py`、`scripts/05_final_closure.py` 皆 rc=0。
2. **獨立重算**：`scripts/99_audit.py` 由 `data/cl_feathered.json` 重算譜統計（0 errors）。
3. **解析度穩健性**：nside 64→512 之間 C₂/C₃ 由 0.290 變 0.283（Δ=2.4%）、
   even/odd 由 9.04 變 9.07 ⟹ 譜統計對 HEALPix 解析度**穩健**（收斂）。

## 六、判詞與殘留

- 🟢 **閉合（機制層）**：球面 Voronoi 分塊給出**零自由參數**之連續 ±1 場，其 C₂/C₃ = 0.282
  （Planck ~0.3）、even/odd = 9.07 ⟹ 印證 A₅ 晶格之奇偶相消機制在連續場極限下仍成立。
  譜統計對 nside 穩健（Δ<3%）。
- 🔴 **不閉合（定量層）**：本文之 ℓ₀ 為**掃描擬合參數**，非結構導出 ⟹ 任何以 ℓ₀ 為自由參數
  之 χ² 改善都**不算**零參數閉合。詳見
  `open_problems_fresh/o19_lowl_dodecahedron/08_derivation_geodesic_feathering.md` §六。
- 殘留 **VN1**：Voronoi 邊界為硬切換，必然產生 Gibbs 振盪（高 ℓ 過量功率）；
  以 ℓ-窗壓制即引入 ℓ₀ 自由參數。此為本 doc → doc 08 之動機。

## 七、檔案索引（全路徑）

- 腳本：`open_problems_fresh/o19_lowl_dodecahedron/scripts/04_voronoi_closure.py`
- 腳本：`open_problems_fresh/o19_lowl_dodecahedron/scripts/05_final_closure.py`
- 輸入：`open_problems_fresh/o19_lowl_dodecahedron/data/a5_nodes.txt`
- 產物：`open_problems_fresh/o19_lowl_dodecahedron/data/voronoi_map.npy`、`open_problems_fresh/o19_lowl_dodecahedron/data/cl_final_voronoi.json`、`open_problems_fresh/o19_lowl_dodecahedron/data/cl_final.json`
- Log：`open_problems_fresh/o19_lowl_dodecahedron/logs/04_voronoi_closure.txt`、`open_problems_fresh/o19_lowl_dodecahedron/logs/05_final_closure.txt`
- 驗證支：`open_problems_fresh/o19_lowl_dodecahedron/scripts/99_audit.py`
- 後繼文檔：`open_problems_fresh/o19_lowl_dodecahedron/08_derivation_geodesic_feathering.md`