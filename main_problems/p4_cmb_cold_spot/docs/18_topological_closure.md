> ## 🔴🔴 二次更正（2026-11-05）— 前一層降級標記本身亦錯
> 2026-11-04 之降級標記稱「真圖 = truncated dodecahedron、a5_nodes 非真 A₅ orbit」——**此判斷已撤回**。
> 實測：`data/a5_nodes.txt` = **Rhombicosidodecahedron**（60v/120e/62f, degree 4, χ=2, NN 26.091319° 單值），
> 且與 O137 `data/a5_nodes_unit.npy` **逐點相同**。`a5_nodes_true.txt`（truncated dodecahedron, 90 邊, degree 3）
> 係「以冷斑方向作 A₅ 種子」所得之 orbit，**非 IDCM 選圖**，屬換錯圖之產物。
> ⟹ 本檔中「真圖 = truncated dodecahedron」及其衍生結論全部作廢。
> 權威修正：`docs/34_rid_correction.md`、`docs/51_audit_20261105.md`。

# 冷斑 60 節點圖 — 完全拓撲閉合記錄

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
| **問題** | 60 節點 A₅ 圖嘅完整拓撲身份 + 阻挫物理 |
| **日期** | 2026-08-16 |
| **狀態** | 🟢 完全閉合 (Euler + 阻挫飽和 + 雙峰預測) |

---

## 1. 面遍歷驗證 (scripts/18_face_verification.py)

用標準多面體面遍歷演算法（每頂點鄰居極角排序 + 有向邊追蹤）:

```
V = 60, E = 120, degree = 4
面: 三角形 20 + 正方形 30 + 五邊形 12 = 62
Euler: V - E + F = 60 - 120 + 62 = 2 ✅ 完美球面!
面-邊總數 = 240 = 2E ✅
邊類型: 60 Δ-□ + 60 ⬠-□ (冇其他) ✅
```

**✅ 100% 確認: Rhombicosidodecahedron (小斜方截半二十面體)**
之前嘅「1 個 chordless 5-環」係環序 bug（sorted tuple 失去環序，chordless 測試無效）— 面遍歷演算法先係正確方法。

## 2. 阻挫飽和 (Gemini Euler 論證驗證)

錨定著色（冷斑 = 冷）後:

| 面類型 | 每面同色邊 | 數量 | 總阻挫 |
|:------|:--------:|:----:|:-----:|
| 三角形 (奇環) | 1 (強制) | 20 | 20 |
| 正方形 (偶環) | 0 或 2 | 14×0 + 16×2 | 32 |
| 五邊形 (奇環) | 1 (強制) | 12 | 12 |
| **面阻挫總和** | | | **64** |

**每條阻挫邊屬 2 個面 → 獨特阻挫邊 = 64/2 = 32** ✅

**決定性公式:**
```
32 = 20Δ + 12⬠ = 奇數環面數量
```

每個奇面（三角形/五邊形）喺 2-著色下**強制**最少 1 條同色邊，而我哋嘅錨定著色**完全飽和**（每奇面啱啱 1 條）→ 呢個就係 Gemini 講嘅 **基態能量下界 (Ground State Energy Bound)** — 冷熱網絡以最低能量配置存在！

**32 = 2⁵** 亦係 20Δ + 12⬠ 嘅巧合總和 — 結構意義待 Gemini P8 回應。

## 3. P9 可證偽預測: 溫度梯度雙峰 (scripts/19_bimodal_gradient.py)

| 模型 | 阻挫邊 \|ΔT\| | 正常邊 \|ΔT\| | 分離度 |
|:----|:---:|:---:|:---:|
| IDCM 純結構 | 0 | 300 μK | 3×10⁸σ |
| IDCM + 噪聲 (SNR=5) | 22 μK | 308 μK | **17.3σ** |
| ΛCDM 高斯 | 24.5 μK | 30 μK | 0.38σ |

**ΛCDM 高斯場完全冇雙峰 (0.38σ)；IDCM 有 17σ+ 可分離雙峰** — 呢個係獨特、可證偽、可直接用 Planck SMICA 數據檢驗嘅預測！

### 檢驗方法
1. 下載 Planck SMICA 平滑地圖
2. 喺 60 節點座標讀取溫度
3. 計算 120 條邊嘅 |ΔT|
4. 畫直方圖: 應該見 32/120 = 26.7% 低值 + 88/120 高值 雙峰
5. ΛCDM: 單峰高斯

## 4. 新檔案

```
scripts/18_face_verification.py   # 面遍歷完整驗證
scripts/19_bimodal_gradient.py    # 雙峰預測模擬
data/faces.txt                    # 62 個面 + 阻挫資料
data/bimodal_gradient.txt         # 120 邊雙峰數據
```

---

*文檔: 冷斑 60 節點圖完全拓撲閉合*
*日期: 2026-08-16*
*狀態: 🟢 Rhombicosidodecahedron 確認 + 阻挫飽和 + 雙峰預測*