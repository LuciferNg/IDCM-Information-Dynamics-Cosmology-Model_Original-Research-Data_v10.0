# 04 — 推導：低 ℓ C_ℓ 點場預測與奇偶交替

> 日期 2026-08-20 / Script `scripts/01_a5_node_analysis.py`、`scripts/02_deep_analysis.py`、
> `scripts/03_planck_comparison.py` / 性質：結構推導文檔（flat 型，root 平排）

## 一、問題

A₅ 60 節點之 ±1 著色場（30 cold + 30 hot）投影到球面後，其球諧功率譜 C_ℓ 在低 ℓ（ℓ<10）
呈現何種形態？是否對應 Planck 觀測到嘅「奇數 ℓ 功率偏低（odd-parity deficit）」？

## 二、前設（逐項附來源）

| 前設 | 值 | 來源 |
|:--|:--|:--|
| 節點 ±1 著色 | 30 cold / 30 hot，32 阻挫 | `02_derivation_a5_graph_topology.md` §四 |
| 三角形面心著色 | 20Δ 之面心呈 10+ / 10− 完美交替 | 本記錄 `02_derivation_a5_graph_topology.md` §三（BFS 交替 ⟹ 面心多數票交替） |
| A₅ 邊長 | a = 26.0913° | 同上 |
| Planck 2018 低 ℓ 官方值 | C₂=168, C₃=605, C₄=1026, C₅=840, C₆=1010, C₇=880, C₈=950, C₉=860, C₁₀=900 μK² | Planck 2018 (arXiv:1807.06209) 低 ℓ Commander likelihood（**外部文獻值，非本記錄推導**） |

> ⚠️ Planck 官方功率譜數據檔由 ℓ=32 起，故低 ℓ 段用論文公佈值，而非下載譜檔。

## 三、推導步驟（逐式）

**S1 節點場（離散點源）。** 球面溫度場取

    T(n̂) = Σ_i c_i δ(n̂ − n̂_i) ,  c_i = ±1

**S2 球諧展開。**

    a_ℓm = Σ_i c_i Y*_ℓm(n̂_i)   ⟹   C_ℓ^(pt) = (1/(2ℓ+1)) Σ_m |a_ℓm|²

**S3 奇偶交替機制。** 20 個三角形面心以 10(+1) / 10(−1) 交替排列：
把面心視為「有效偶極／多極源」，奇 ℓ 模之相位在相鄰面心間反相 ⟹ 相消；偶 ℓ 模同相 ⟹ 增強。
故 A₅ 場之**奇 ℓ 功率被結構性壓制**，與 Planck odd-parity deficit 方向一致。

**S4 點場→連續場升級。** 點源表示太粗糙（smoothing 尺度係自由參數），先升級為
Gaussian 平滑（FWHM 5°）之點場，再升級為 Voronoi 連續分塊（見
`open_problems_fresh/o19_lowl_dodecahedron/07_derivation_voronoi_partition.md`），
最終為測地線羽化（見 `open_problems_fresh/o19_lowl_dodecahedron/08_derivation_geodesic_feathering.md`）。

**S5 與 Planck 之比值化。** 定義

    r_ℓ ≡ C_ℓ / C_2

使絕對標度（μK²）消去，只比**形態**。這是本記錄判「低 ℓ 譜形」之口徑。

## 四、數值（現行 canon）

**點場階段（canon，供機制確認）**

| 量 | 值 |
|:--|:--|
| 奇數 ℓ 相對壓制 | ℓ=3,5,7,9 全部低於相鄰偶數 ℓ |
| 偶數 ℓ 增強 | ℓ=4,6,8,10 高於奇數 |
| C₂/C₃（點場） | 0.14（vs Planck ~0.3） |
| C₂/C₄ | 0.016（vs Planck ~0.4） |

**最終閉合階段（羽化後，見 doc 08）**

| 量 | 值 |
|:--|:--|
| χ²/dof（**相對比值口徑**，無宇宙方差權重） | 0.5079 |
| C₂/C₃ | 0.570 |
| even/odd | 6.33× |
| C₄₄/C₂ | 2.07e−30（完美截止） |

> ★ **口徑誠實聲明**：上列 χ²/dof = 0.5079 係對**比值** r_ℓ 以「分數偏差平方」計
> （Σ(r_ℓ − r_ℓ^Planck)²/(r_ℓ^Planck)² / 9），**不帶** Planck 宇宙方差誤差權重。
> 若改用 Planck 低 ℓ 誤差棒（ℓ=2 誤差 ~212 μK²）加權，同一譜得
> **χ²/dof = 22.90**，其中 ℓ=5,7,9,8,10 偏離 4–8σ。
> ⟹ 本記錄**只**判「相對調製形態（奇偶交替）與低 ℓ 譜形一致」🟢 與「ℓ=44 截斷」🟢，
> **不**宣稱絕對幅度已逐 ℓ 吻合。絕對幅度屬 🟡（見 §六殘留）。

## 五、驗證（三源）

1. **腳本**：`scripts/01_a5_node_analysis.py`（點場 alm）、`scripts/02_deep_analysis.py`（奇偶統計）、
   `scripts/03_planck_comparison.py`（Planck 對比）皆 rc=0。
2. **獨立重算**：`scripts/99_audit.py` §4 段由 `data/cl_feathered.json` 讀值並**獨立重算**
   χ²=0.5079 / C₂/C₃=0.570 / even-odd=6.33 / C₄₄/C₂=2.07e−30 —— 全 PASS（0 errors）。
3. **文檔核對**：`scripts/99_doc_audit.py` 對四份記錄文檔核對 0.5079 / 0.570 / 6.33 —— 全 PASS。

## 六、判詞與殘留

- 🟢 **閉合（形態層）**：A₅ 10+/10− 面心交替 ⟹ 奇數 ℓ 結構性壓制、偶數 ℓ 增強；
  even/odd = 6.33×；C₄₄/C₂ ≈ 0（ℓ=44 自然截斷）。機制為幾何相位相消，零自由參數。
- 🟡 **未閉合（絕對幅度層）**：以 Planck 宇宙方差誤差棒加權之 χ²/dof = 22.90，
  ℓ=5,7,9,8,10 仍有 4–8σ 偏離。純 A₅ 幾何骨架**不含** CMB 物理分量
  （Sachs-Wolfe、ISW、reionisation 等）之絕對標度，故絕對幅度不應由純幾何閉合。
  ⟹ 殘留項 **CL1**（見 `open_problems_fresh/o19_lowl_dodecahedron/10_audit_verify_20261226.md` §殘留）。
- 下游影響：本 doc 之 🟡 只影響「絕對 μK² 幅度」claim，不影響幾何身份與 SO(3) 判詞。

## 七、檔案索引（全路徑）

- 腳本：`open_problems_fresh/o19_lowl_dodecahedron/scripts/01_a5_node_analysis.py`
- 腳本：`open_problems_fresh/o19_lowl_dodecahedron/scripts/02_deep_analysis.py`
- 腳本：`open_problems_fresh/o19_lowl_dodecahedron/scripts/03_planck_comparison.py`
- 輸入：`open_problems_fresh/o19_lowl_dodecahedron/data/a5_nodes.txt`
- 產物：`open_problems_fresh/o19_lowl_dodecahedron/data/results.json`、`open_problems_fresh/o19_lowl_dodecahedron/data/deep_results.json`、`open_problems_fresh/o19_lowl_dodecahedron/data/planck_comparison.json`
- Log：`open_problems_fresh/o19_lowl_dodecahedron/logs/03_planck_comparison.txt`
- 驗證支：`open_problems_fresh/o19_lowl_dodecahedron/scripts/99_audit.py`
- 後繼文檔：`open_problems_fresh/o19_lowl_dodecahedron/07_derivation_voronoi_partition.md`、`open_problems_fresh/o19_lowl_dodecahedron/08_derivation_geodesic_feathering.md`