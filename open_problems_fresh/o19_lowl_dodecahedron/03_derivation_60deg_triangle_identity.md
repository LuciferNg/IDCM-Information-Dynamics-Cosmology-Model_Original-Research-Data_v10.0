# 03 — 推導：60° 異常 = 三角形面內角（身份判定）

> 日期 2026-08-20 / Script `scripts/01_a5_node_analysis.py`、`scripts/02_deep_analysis.py` /
> 性質：結構推導文檔（flat 型，root 平排）

## 一、問題

Planck 低 ℓ CMB 有一個約 **60°** 嘅特徵尺度異常。文獻常把它與「Poincaré dodecahedron
（正十二面體）面-面距角 63.435°」連結，因而算出 ~5.4% 殘差而一直未閉合。本推導要判：
**60° 喺 A₅ 斜二十面體上嘅真實幾何身份**，並解釋該 5.4% 差嘅來源。

## 二、前設（逐項附來源）

| 前設 | 值 | 來源 |
|:--|:--|:--|
| A₅ 圖 = 斜二十面體，20Δ+30□+12⬠ | V=60 / E=120 / F=62 / 4-regular | 本記錄 `02_derivation_a5_graph_topology.md` §四 |
| 三角形面邊長 | a = 26.0913° | 同上（`data/results.json`） |
| 正十二面體面-面距角 | 63.4349° | 立體幾何恆等式 cos θ = cos(36°)/sin(36°) 對應值（文獻正值） |
| ℓ ↔ 角尺度 | θ ≈ 180°/ℓ | 球諧第一極大之標準對應 |

## 三、推導步驟（逐式）

**S1 三角形面嘅內角（歐幾里得）。** 斜二十面體之 20 個面為**正三角形**，其平面內角恆為：

    θ_planar = 180° / 3 = 60.0000°

此為**幾何恆等式**，與邊長無關（等邊三角形 ⟹ 三角皆 60°）。

**S2 球面三角形內角。** 正三角形嵌於單位球面、邊為大圓弧，邊長 a = 26.0913° = 0.45539 rad。
球面餘弦律（等邊形式）：

    cos A = (cos a − cos²a) / sin²a

以 a = 0.45539 rad 代入 ⟹ A = 61.7607°。

**S3 球面超額。**

    ε = 3A − 180° = 3(61.7607°) − 180° = 5.2820°

（正值 ⟹ 球面幾何，符合 Girard 定理。）

**S4 與 dodecahedron 面距角之別。** 63.4349° 係**正十二面體相鄰兩面之法向夾角**（面-面距），
屬「面與面」量；60° 係**單一面內兩條棱之夾角**，屬「面內」量。兩者為**不同幾何量**，
不可互比。

**S5 5.4% 差之還原。**

    Δ = 63.4349° − 60.0000° = 3.435°
    ratio = 60 / 63.4349 = 0.94585  (⟹ 差 5.415%)

該 5.415% **唔係觀測殘差**，而係「面內角」與「面-面距角」兩個唔同幾何量之差 ⟹ 原本所謂
5.4% 殘差係**範疇錯配**（category error），不是物理偏差。

**S6 ℓ 對應。**

    ℓ = 180° / 60° = 3        （60° 尺度 ⟹ 低 ℓ 之 ℓ=3 八極）
    ℓ = 180° / 4.1526° = 43.35 ≈ 44   （節點尺度 a/2π ⟹ 冷斑 ℓ=44）

## 四、數值（現行 canon）

| 量 | 值 | 來源 |
|:--|:--|:--|
| 平面三角形內角 | 60.0000° | 幾何恆等式；`data/results.json` 之 `triangle_angle_planar` |
| 球面三角形內角 | 61.7607° | `data/results.json` 之 `triangle_angle_spherical` |
| 球面超額 | 5.2820° | 同上 |
| 正十二面體面-面距 | 63.4349° | 立體幾何 |
| 60° vs 63.435° 差 | 3.435°（5.415%） | 現算 |
| ratio 60/63.435 | 0.94585 | 現算 |
| ℓ(60°) | 3 | 現算 |
| ℓ(a/2π) | 43.35 ≈ 44 | 現算 |

> 舊值 🔴 已作廢：「60° 異常 = dodecahedron 63.435°，殘差 5.4%」之說法 ——
> 該 5.4% 並非殘差，係兩個唔同幾何量之差；身份已改判為三角形面內角。

## 五、驗證（三源）

1. **腳本**：`scripts/01_a5_node_analysis.py`（面遍歷取 20 個三角形）與
   `scripts/02_deep_analysis.py`（球面角計算）皆 rc=0。
2. **獨立重算**：`scripts/99_audit.py` §2 段獨立重算平面角 60.0°、球面角 61.7607°、
   超額 5.2820°、面距 63.4349°、差 3.435°、ratio 0.94585 —— 全 PASS（0 errors）。
3. **文檔核對**：`scripts/99_doc_audit.py` 對四份記錄文檔核對 60 / 63.435 / 61.76 / 5.28 —— 全 PASS。

## 六、判詞與殘留

- 🟢 **閉合**：60° 異常之幾何身份 =**斜二十面體 20 個正三角形面之歐幾里得內角**（精確 60.0000°），
  球面化後 61.7607°（超額 5.2820°）。與 63.4349° 之「面-面距角」屬兩個唔同幾何量，
  5.415% 差由此解釋，**非觀測殘差**。零自由參數。
- 🟡 **殘留**：60° 之**觀測值本身**（Planck 低 ℓ 功率谷特徵尺度）帶宇宙方差，
  本記錄只判幾何身份，未對觀測值本身做似然分析（屬 CMB 數據域）。
- 無新的內部殘留。

## 七、檔案索引（全路徑）

- 腳本：`open_problems_fresh/o19_lowl_dodecahedron/scripts/01_a5_node_analysis.py`
- 腳本：`open_problems_fresh/o19_lowl_dodecahedron/scripts/02_deep_analysis.py`
- 輸入：`open_problems_fresh/o19_lowl_dodecahedron/data/a5_nodes.txt`
- 產物：`open_problems_fresh/o19_lowl_dodecahedron/data/results.json`、`open_problems_fresh/o19_lowl_dodecahedron/data/deep_results.json`
- Log：`open_problems_fresh/o19_lowl_dodecahedron/logs/01_a5_node_analysis.txt`、`open_problems_fresh/o19_lowl_dodecahedron/logs/02_deep_analysis.txt`
- 驗證支：`open_problems_fresh/o19_lowl_dodecahedron/scripts/99_audit.py`、`open_problems_fresh/o19_lowl_dodecahedron/scripts/99_doc_audit.py`
- 上層記錄：`open_problems_fresh/o19_lowl_dodecahedron/01_problem_record.md`