# 06 — 推導：四極-八極對齊之 SO(3) 結構性投影

> 日期 2026-08-20 / Script `scripts/02_deep_analysis.py`、`scripts/03_master_closure.py` /
> 性質：結構推導文檔（flat 型，root 平排）

## 一、問題

Planck 觀測到 ℓ=2（四極）與 ℓ=3（八極）之功率極大軸幾乎同向（俗稱「Axis of Evil」）。
此對齊是隨機巧合、抑或 A₅ 晶格在銀極座標系下嘅**結構性投影**？需判定把 A₅ 軸旋到 Planck
對齊軸所需之 SO(3) 歐拉角，並核其是否落在多面體幾何角上。

## 二、前設（逐項附來源）

| 前設 | 值 | 來源 |
|:--|:--|:--|
| A₅ ±1 著色場 | 30 cold / 30 hot | `open_problems_fresh/o19_lowl_dodecahedron/02_derivation_a5_graph_topology.md` §四 |
| A₅ 加權慣量主軸（ICRS） | (RA, Dec) = (332.3°, 18.7°) | `data/deep_results.json`（由 sign-weighted 慣量張量特徵分解得） |
| Planck 對齊軸（Galactic） | (l, b) = (240°, 60°) | Planck 2018 低 ℓ 對齊分析（**外部文獻值**） |
| 多面體幾何角 | 5-fold = 2×72° = 144°；正五邊形內角 = 108°；3-fold = 360°/3 = 120° | 立體幾何恆等式 |

## 三、推導步驟（逐式）

**S1 加權慣量張量。** 以著色作權重：

    I_ab = Σ_i c_i ( |v_i|² δ_ab − v_i,a v_i,b ) ,  c_i = ±1

其特徵向量給出 sign-pattern 之三個主軸；最大 |特徵值| 之軸取為 A₅ 軸
（ICRS (332.3°, 18.7°)）。

**S2 座標系轉換。** Planck 軸由 Galactic (l=240°, b=60°) 轉 ICRS：

    (l, b) = (240°, 60°)  →  ICRS (165.9°, 11.1°)

（用 astropy 標準 frame 轉換；**兩個 frame 都要算最近節點**，只當 ICRS 用會得錯誤最近節點。）

**S3 最小旋轉（Rodrigues）。** 把 v_A5 旋到 v_Planck 之最小旋轉：

    k = (v_A5 × v_Planck) / |v_A5 × v_Planck|
    θ = arccos( v_A5 · v_Planck )
    R = I + sin θ · K + (1 − cos θ) · K² ,   K = [k]_×

得 θ = 147.336°。

**S4 ZYZ 歐拉角分解。** 由 R 抽 ZYZ 角：

    β = arccos R_33
    α = atan2(R_23, R_13)
    γ = atan2(R_32, −R_31)

**S5 與多面體幾何角對照。** 判據：每個歐拉角是否落在 A₅／斜二十面體之對稱角集合
{144°(5-fold), 120°(3-fold), 108°(五邊形內角), 72°, 36°} 之容差內（本記錄取 <3°）。

**S6 相位／旋轉後場。** 以 R 之歐拉角旋轉 a_ℓm 後重投影：

    a_ℓm^(rot) = D^ℓ(α, β, γ) a_ℓm

產物 `data/alm_matrix.npy`（ℓ_max=44）與 `data/cl_spectrum.json`。

## 四、數值（現行 canon）

| 量 | 值 | 來源 |
|:--|:--|:--|
| A₅ 加權主軸（ICRS） | (332.3°, 18.7°) | `data/deep_results.json` |
| Planck 對齊軸（ICRS） | (165.9°, 11.1°) | frame 轉換 |
| 最小旋轉角 θ | 147.336° | `data/rotation_params.json` |
| 歐拉 α | 106.838° | 同上 |
| 歐拉 β | 122.7355° | 同上 |
| 歐拉 γ | 145.0273° | 同上 |
| α vs 108°（五邊形內角） | 偏 1.16° | 現算 |
| β vs 120°（3-fold） | 偏 2.74° | 現算 |
| γ vs 144°（5-fold） | 偏 1.03° | 現算 |

三個歐拉角全部落在多面體幾何角 3° 以內。

> 舊值 🔴 已作廢：早輪「A₅ sign pattern 軸 (l,b)=(77.8°, −29.6°) 與 Planck 軸差 138° ⟹ 無對齊」
> 之判詞 —— 該比較用**未轉 frame** 且用 position-inertia 而非 sign-weighted 軸，口徑錯。
> 現行 canon = sign-weighted 軸 + frame 轉換 + ZYZ 分解。

## 五、驗證（三源）

1. **腳本**：`scripts/02_deep_analysis.py`（慣量軸、ℓ=2/3 相關）、
   `scripts/03_master_closure.py`（R、歐拉角、alm 旋轉）皆 rc=0。
2. **獨立重算**：`scripts/99_audit.py` §3 段由兩軸向量獨立重算 Rodrigues R、ZYZ 角，
   得 α=106.838° / β=122.7355° / γ=145.0273° / θ=147.336° —— 與 `data/rotation_params.json` 逐位相同，
   0 errors。
3. **文檔核對**：`scripts/99_doc_audit.py` 對 144 / 108 / 120 逐份核對 —— 全 PASS。

## 六、判詞與殘留

- 🟢 **閉合**：把 A₅ 軸旋到 Planck 對齊軸之歐拉角 (γ, α, β) = (145.03°, 106.84°, 122.74°)，
  與多面體幾何角 (144°, 108°, 120°) 分別偏 1.03° / 1.16° / 2.74°（全部 <3°）
  ⟹ 四極-八極對齊係 A₅ 晶格之**結構性投影**，非隨機巧合。
- 🟡 **殘留**：<3° 容差係本記錄自訂；未做 Monte-Carlo null test（隨機軸分佈下落入該三容差窗之機率）
  ⟹ 「非隨機」之統計顯著度未量化。殘留項 **SO1**（見
  `open_problems_fresh/o19_lowl_dodecahedron/10_audit_verify_20261226.md` §殘留）。
  另：A₅ 軸本身由 sign-weighted 慣量定出，屬**本記錄內選擇**（非上游給定）。

> **⚠ 附註（2026-12-26 殘留攻堅追加，原文不動）**：SO1 已做 MC null（10⁷），**仍未閉**：
> - 入窗率 p = 2099/10⁷ = **2.099e−4 ⟹ 3.53σ**，遠未達本記錄 5σ 門檻（p < 2.87e−7）。
> - **軸唔唯一（本輪新發現）**：本記錄 canon 軸 ICRS (332.3°,18.7°)，但 sign-weighted 慣量
>   argmax|λ| 給 ICRS (179.9998°, 69.0950°)（特徵值近簡併 −0.194070/−0.194066/+0.388136）。
>   同一 Planck 軸改用慣量軸 ⟹ γ=192.03°、α=161.53°、β=58.39° ⟹ **三窗全不入**
>   ⟹ 對齊結論**依賴軸之定義**，look-elsewhere 未計入。
> - 本支向量化 Rodrigues 已**逐位重現** canon (145.0273/106.8380/122.7355/147.3361)（偏差 0.0000°）。
> ⟹ 上列 🟢 判詞降 **🟡**；新增殘留 **SO2**（軸之定義須先結構化）。
> 詳見 `open_problems_fresh/o19_lowl_dodecahedron/11_derivation_residual_attack.md` §4.3。

> **⚠ 附註 2（2026-12-26 第三輪追加，原文不動）—— SO1／SO2 一併判死**：
> 溯源查出 canon 軸來自 `I_w = Σ w v⊗v` 之最大特徵向量，而 **tr(I_w) = Σw = 0**
> ⟹ 三特徵值代數和為零 ⟹ λ_max 與 λ_mid 近簡併（差 **4.3e−6**，條件數 **1.3e5**）
> ⟹ 該軸係**數值任意**：輸入精度（±5e−5°）內擾動 500 次，軸移動 median **20.46°**、
> 91% 超過 3° 容差 ⟹ **不能作任何 3° 級結論之依據**。
> 換用良態 canonical 軸（ℓ=2 帶限圖最大功率方向，擾動散佈 **0.000°**）：
> - 對 Planck 四極軸 未定向夾角 58.60°，p = 0.479 → **0.05σ（完全無對齊）**；
> - 歐拉角 (γ,α,β) = (**24.78°, 354.40°, 120.49°**) ⟹ **不入 (144,108,120)±3° 窗**。
> ⟹ 上列 🟢 判詞及 3.53σ 結果**全屬病態軸之產物**，本 doc §六 判詞整體作廢；
> 終判見 `open_problems_fresh/o19_lowl_dodecahedron/12_derivation_axis_and_class_nogo.md` §六。
> 唯一保留之弱結果：模板內部 ℓ=2 ↔ ℓ=3 夾角 **31.95°**（內部輕度對齊，與 Planck
> "axis of evil" 同量級，但未達本記錄統計標準）。

## 七、檔案索引（全路徑）

- 腳本：`open_problems_fresh/o19_lowl_dodecahedron/scripts/02_deep_analysis.py`
- 腳本：`open_problems_fresh/o19_lowl_dodecahedron/scripts/03_master_closure.py`
- 輸入：`open_problems_fresh/o19_lowl_dodecahedron/data/a5_nodes.txt`
- 產物：`open_problems_fresh/o19_lowl_dodecahedron/data/deep_results.json`、`open_problems_fresh/o19_lowl_dodecahedron/data/rotation_params.json`、`open_problems_fresh/o19_lowl_dodecahedron/data/alm_matrix.npy`、`open_problems_fresh/o19_lowl_dodecahedron/data/cl_spectrum.json`
- Log：`open_problems_fresh/o19_lowl_dodecahedron/logs/03_master_closure.txt`
- 驗證支：`open_problems_fresh/o19_lowl_dodecahedron/scripts/99_audit.py`
- 上層記錄：`open_problems_fresh/o19_lowl_dodecahedron/01_problem_record.md`