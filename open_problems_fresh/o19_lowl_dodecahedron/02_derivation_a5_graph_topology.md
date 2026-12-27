# 02 — 推導：A₅ 節點網絡圖構建與拓撲

> 日期 2026-08-20 / Script `scripts/01_a5_node_analysis.py` / 性質：結構推導文檔（flat 型，root 平排）

## 一、問題

Planck CMB 低 ℓ 異常（60° 尺度、奇偶缺失、四極-八極對齊、功率低）是否可由 IDCM 嘅 A₅ 節點網絡
（60 節點）解釋？第一步須先確定：該 60 節點集合嘅**圖結構**到底係乜——節點數、度數、邊數、
面結構、Euler 示性數、以及 ±1 著色嘅阻挫數。呢啲係後續所有推導（60° 身份、C_ℓ 譜、SO(3) 軸）
嘅**唯一輸入**，任何一項錯都會令下游全部靜默移位。

## 二、前設（逐項附來源）

| 前設 | 值 | 來源 |
|:--|:--|:--|
| A₅ 節點天球座標表 | 60 列 (RA, Dec) | `data/a5_nodes.txt`（由上游冷斑記錄之同名檔複製；正典版本 = 60 節點 true 檔，非選圖） |
| A₅ 群階 | \|A₅\| = 60 | 群論恆等式（A₅ = 最小非阿貝爾簡單群） |
| K_Chain 站點數 | N_d = 44 | IDCM O95（44 唯一性） |
| K_Tree 分支 | B = 4 → B² = 16 | IDCM K_Tree 結構（MERA branching factor） |
| 44 + 16 = 60 | 恆等式 | 算術；與 \|A₅\| 數值吻合 |

節點集合唔由群論生成，而係由上游冷斑記錄嘅天球座標表**給定**；本推導只核其拓撲後果。

## 三、推導步驟（逐式）

**S1 節點向量化。** 對每個節點 (α, δ)：

    v_i = (cos δ cos α, cos δ sin α, sin δ)

**S2 球面大圓距離。** 任兩節點之夾角：

    d_ij = arccos( v_i · v_j )   [度]

**S3 邊閾值（E-th gap 法）。** 將 C(60,2) = 1770 個距離升序排列為 d_(1) ≤ … ≤ d_(1770)，
期望邊數 E = 120（由 4-regular 圖推得：60×4/2 = 120）：

    θ = [ d_(E) + d_(E+1) ] / 2 ,  E = 120

**★ 此步曾用「最大 gap 法」而失敗**：gap 法只偵測到 4 條邊（因距離譜第一個 gap 唔在 120 處），
舊值 🔴 已作廢。現行 canon = E-th gap 法。

**S4 鄰接表。** A_ij = 1 ⟺ d_ij < θ。核 4-regular：∀i, deg(i) = 4。

**S5 Anchored 2-coloring。** 取節點 0 為冷斑位置，c(0) = +1；BFS 逐層交替：

    c(v) = −c(u)  ,  (u,v) ∈ E

**S6 阻挫邊。** Frustrated = {(u,v) ∈ E : c(u) = c(v)}。
（三角形面必然含至少一條同色邊 ⟹ 2-coloring 在 20 個三角形面上**必然**阻挫。）

**S7 面遍歷。** 對每個節點建局部切平面基 (e₁, e₂)：

    e₁ = normalize(−v_y, v_x, 0)      [v 非極點時]
    e₂ = v × e₁
    φ(u) = atan2( u·e₂ , u·e₁ )

鄰點按 φ 升序排成循環序；對每條有向邊 (u,v) 取「v 環上 u 之後嘅鄰點 w」得 nxt(u,v) = (v,w)，
沿 nxt 追蹤閉環 ⟹ 面。

**S8 Euler 核。** χ = V − E + F = 60 − 120 + 62 = 2 ⟹ 球面拓撲（非環面）。

## 四、數值（現行 canon）

| 量 | 值 | 來源 |
|:--|:--|:--|
| 節點數 V | 60 | `data/results.json` |
| 邊閾值 θ | 28.9225° | 同上 |
| 邊數 E | 120 | 同上 |
| 邊長 min / mean / max | 26.0913° / 26.1289° / 26.1664° | 同上 |
| 度數 | 全部 = 4（4-regular） | 同上 |
| 面：三角形 / 四邊形 / 五邊形 | 20 / 30 / 12 | 同上 |
| 面總數 F | 62 | 同上 |
| Euler χ | 2 | 同上 |
| 冷 (c=+1) / 熱 (c=−1) | 30 / 30 | 同上 |
| 阻挫邊 | 32 | 同上 |
| 冷斑 BFS 殼層 | 1-4-8-11-12-11-8-4-1（diameter 8） | 同上 |

**多面體身份**：V=60, E=120, F=62 = 20Δ+30□+12⬠, 4-regular ⟹ **斜二十面體
（Rhombicosidodecahedron）**，為 Archimedean 立體，頂點遞移（vertex-transitive）。

> ⚠️ 舊值 🔴 已作廢：`histogram_threshold` gap 法（只檢出 4 條邊）已由 E-th gap 法取代。

## 五、驗證（三源）

1. **腳本**：`scripts/01_a5_node_analysis.py` rc=0（log `logs/01_a5_node_analysis.txt`）。
2. **獨立重算**：`scripts/99_verify.py` 逐項重算（23/23 通過，log `logs/99_verify.txt`）；
   `scripts/99_audit.py` 再獨立重算（0 errors，log `logs/99_audit.txt`）。
3. **結構自洽**：4-regular + V=60 ⟹ E = 120（手算 60×4/2）；Euler χ=2 與球面一致；
   阻挫 32 = 20Δ + 12⬠（三角形與五邊形各貢獻恰一條同色邊，四邊形 0）。

## 六、判詞與殘留

- 🟢 **閉合**：A₅ 60 節點圖 = 斜二十面體，V=60 / E=120 / F=62（20Δ+30□+12⬠）/ 4-regular / χ=2 /
  30 cold + 30 hot / 32 阻挫邊 —— 全部由 E-th gap 法唯一確定，無自由參數。
- 🟡 **殘留**：節點天球座標表為**上游給定**（非本記錄導出）。若上游換圖，本推導全部數值須重算
  （屬上游域，本記錄只發 handoff，不代其處理）。
- 無新的內部殘留。

> **⚠ 附註（2026-12-26 殘留攻堅追加，原文不動）**：上列身份判詞宜加「**近似**」限定。
> `scripts/10_residual_cs_theorems.py` 量得 99 條邊之展開為
> min 26.0913° / mean 26.128863° / max 26.1664° = **0.288% 展開**
> ⟹ 節點集係 Archimedean 立體之 **~0.3% 近似**（因 `data/a5_nodes.txt` 只 4 位小數），
> 非精確立體。正確措辭：「**近似**斜二十面體（邊長展開 0.288%）」。V/E/F/χ/著色/阻挫等
> 拓撲量不受此影響（拓撲對微小擾動穩健）。詳見
> `open_problems_fresh/o19_lowl_dodecahedron/11_derivation_residual_attack.md` §4.6。

## 七、檔案索引（全路徑）

- 腳本：`open_problems_fresh/o19_lowl_dodecahedron/scripts/01_a5_node_analysis.py`
- 輸入：`open_problems_fresh/o19_lowl_dodecahedron/data/a5_nodes.txt`
- 產物：`open_problems_fresh/o19_lowl_dodecahedron/data/results.json`
- Log：`open_problems_fresh/o19_lowl_dodecahedron/logs/01_a5_node_analysis.txt`
- 驗證支：`open_problems_fresh/o19_lowl_dodecahedron/scripts/99_verify.py`、`open_problems_fresh/o19_lowl_dodecahedron/scripts/99_audit.py`
- 上層記錄：`open_problems_fresh/o19_lowl_dodecahedron/01_problem_record.md`

---

## 附註（2026-12-27 第六輪 append；上文不動）—— 身份判詞重判

`17_derivation_up1_a5_orbit_identity.md`（`scripts/19`、`scripts/20`）以**框架無關**判據
（節點集自身之轉動對稱群）得：

| 層 | 判 |
|:--|:--|
| 群層 | ✅ 節點集 = **單一 A₅ 軌道**（置換去重 \|Sym\| = **60**、階分佈 **{1,15,20,24}**、封閉、殘差 **0.0002°**）；A₅ 另可由 ℚ(√5) 之 120 個單位四元數精確構造 |
| 組合層 | ✅ 與 rhombicosidodecahedron 骨架同型（60 頂點／度 4／120 邊） |
| **度量層** | 🔴 **原「= Rhombicosidodecahedron」降為「≈」**：精確等邊軌道存在，但需 seed 偏離冷斑方向 **1.9120°**；實測邊長離散 **0.2874%**（26.091319–26.166418°） |

⟹ 節點集係 A₅ 軌道之**一般位置取樣**（seed = 冷斑方向），近似但唔等於均勻立體。
「斜二十面體／Rhombicosidodecahedron」只可作組合／近似身份，**不可作精確身份**。