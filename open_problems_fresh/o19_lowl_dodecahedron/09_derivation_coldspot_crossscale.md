# 09 — 推導：冷斑與低 ℓ 異常之跨尺度同源

> 日期 2026-08-20 / Script `scripts/01_a5_node_analysis.py`、`scripts/02_deep_analysis.py` /
> 性質：結構推導文檔（flat 型，root 平排）

## 一、問題

已知冷斑（Cold Spot）尺度約 ℓ ≈ 44（上游冷斑記錄已閉合）。本主題之 60° 異常對應 ℓ=3。
兩者相差約 15 倍 ℓ，是否可由**同一 A₅ 晶格**之不同尺度表現解釋（即「同源」）？
抑或只是兩個獨立嘅幾何巧合？

## 二、前設（逐項附來源）

| 前設 | 值 | 來源 |
|:--|:--|:--|
| 冷斑位置（ICRS） | (RA, Dec) = (48.2999°, −20.4373°) | `data/a5_nodes.txt` 節點 0；上游冷斑記錄（`p4_cmb_cold_spot`） |
| 冷斑位置（Galactic） | (l, b) = (209.0°, −57.0°) | astropy frame 轉換 |
| 冷斑節點索引 | A₅ 節點 0 | 同上 |
| 冷斑尺度 ℓ | 44 | 上游冷斑記錄（已閉合） |
| A₅ 邊長 | a = 26.0913° | `open_problems_fresh/o19_lowl_dodecahedron/02_derivation_a5_graph_topology.md` §四 |
| K_Chain 站點數 | N_d = 44 | **O95（44 唯一性，已 closed）**；88 = 2N_d |

> ★ **標籤更正（本輪審計）**：舊文檔／舊 log 寫「ℓ≈44 = 2N_d」係**誤植**。
> O95 已證 N_d = 44、88 = 2N_d ⟹ 正確寫法為 **ℓ = 44 = N_d（1×N_d）**，非 2N_d。
> 數值（44）無誤，只係標籤名寫錯（同族：S=65 被寫成 F₁₁=89 之型）。
> 見 `open_problems_fresh/o19_lowl_dodecahedron/10_audit_verify_20261226.md` §三 標籤更正。

## 三、推導步驟（逐式）

**S1 冷斑所對應之角尺度。** 由 ℓ ↔ 角尺度標準對應：

    θ_cs = 180° / ℓ_cs = 180° / 44 = 4.0909°

**S2 節點尺度（A₅ 自身之最小長度尺度）。** 以「圓周 a 對應半徑」之測地定義：

    r_node = a / 2π = 26.0913° / 2π = 4.1526°

**S3 兩尺度之比。**

    θ_cs / r_node = 4.0909 / 4.1526 = 0.9851   （差 1.49%）
    對應 ℓ = 180° / 4.1526° = 43.35 ≈ 44

**S4 跨尺度機制。** 同一晶格之兩個尺度：

    ℓ ≈ 44  ←  單個節點之影響半徑 r_node = a/2π（微觀尺度）
    ℓ ≈ 3   ←  20 個三角形面之集體相干（宏觀尺度，面角 60°）
    比值  44/3 ≈ 15  ←  a/2π 與 60° 之幾何比

**S5 冷斑節點之圖論指紋。** 冷斑節點應為「普通」節點（不特殊化），才支持「同源」而非「特意選點」：

    deg(節點 0) = 4   （與全體一致）
    對蹠點最近節點 = 節點 57，距離 5.3401°
    BFS 殼層 = 1-4-8-11-12-11-8-4-1（diameter 8）
    ⚠ 需核：對蹠點距離 5.34° 若不為 0，則球面 60 節點集合**非中心對稱**
    （正多面體之對蹠映射不封閉，因 60 個節點之對蹠不落在集合內）。

## 四、數值（現行 canon）

| 量 | 值 | 來源 |
|:--|:--|:--|
| 冷斑 ICRS | (48.2999°, −20.4373°) | `data/results.json` |
| 冷斑 Galactic | (209.0°, −57.0°) | 同上 |
| θ_cs = 180/44 | 4.0909° | 現算 |
| r_node = a/2π | 4.1526° | 現算 |
| θ_cs / r_node | 0.9851（差 1.49%） | 現算 |
| ℓ(r_node) | 43.35 ≈ 44 | 現算 |
| 冷斑節點度數 | 4 | `data/results.json` |
| 冷斑在阻挫邊上 | False | 同上 |
| 對蹠點最近節點 | 57（距離 5.3401°） | 同上 |
| 冷斑 BFS 殼層 | 1-4-8-11-12-11-8-4-1 | 同上 |
| ℓ=44 之結構身份 | **N_d**（非 2N_d） | O95 |

## 五、驗證（三源）

1. **腳本**：`scripts/01_a5_node_analysis.py`（冷斑 BFS、對蹠、座標）與
   `scripts/02_deep_analysis.py`（跨尺度連接）皆 rc=0。
2. **獨立重算**：`scripts/99_audit.py` §1 段獨立重算冷斑 RA/Dec、BFS 殼層、diameter 8、
   對蹠距離 5.3401°、以及「ℓ=44 = N_d」（Nd=44）—— 全 PASS（0 errors）。
3. **frame 雙核**：冷斑 Galactic (209, −57) 若當 ICRS 用會得「最近節點 47，距 13.48°」；
   正確 frame 轉換後得「節點 0，距 0.0000°」⟹ 0.0000° 者為正典。

## 六、判詞與殘留

- 🟢 **閉合（尺度對應層）**：冷斑 ℓ = 44 = **N_d**（O95 已閉合之結構數），
  與 A₅ 節點影響半徑 r_node = a/2π = 4.1526°（ℓ=43.35）相差 1.49%
  ⟹ 冷斑尺度 = 單個 A₅ 節點尺度，身份為結構數而非湊數。
  冷斑節點為普通節點（deg=4、非阻挫邊）⟹ 無特意選點。
- 🟡 **未閉合（「同源」之嚴格性）**：
  - **CS1** 「r_node = a/2π」係**定義選擇**（圓周↔半徑之測地對應），未由 A₅ 群結構導出；
    ℓ ↔ θ 之 180/θ 對應亦為標準近似（非精確球諧本徵關係）。
    故 1.49% 之吻合**不足以**宣稱「結構強制」。
  - **CS2** 60°（ℓ=3）與 a/2π（ℓ=44）之 15 倍比值未導出 —— 只觀察到
    「同一晶格兩個尺度」，未證兩者由同一生成機制產生。
  - **CS3** A₅ 60 節點集合**非中心對稱**（對蹠最近點距 5.34° ≠ 0），
    對「全域封閉宇宙」類解釋構成張力（若宇宙為斜二十面體投影，對蹠應有對應結構）。
- 下游影響：CS1–CS3 只影響「同源」措辭強度，不影響幾何身份（doc 03）與拓撲（doc 02）。

## 七、檔案索引（全路徑）

- 腳本：`open_problems_fresh/o19_lowl_dodecahedron/scripts/01_a5_node_analysis.py`
- 腳本：`open_problems_fresh/o19_lowl_dodecahedron/scripts/02_deep_analysis.py`
- 輸入：`open_problems_fresh/o19_lowl_dodecahedron/data/a5_nodes.txt`
- 產物：`open_problems_fresh/o19_lowl_dodecahedron/data/results.json`、`open_problems_fresh/o19_lowl_dodecahedron/data/deep_results.json`
- Log：`open_problems_fresh/o19_lowl_dodecahedron/logs/01_a5_node_analysis.txt`、`open_problems_fresh/o19_lowl_dodecahedron/logs/02_deep_analysis.txt`
- 驗證支：`open_problems_fresh/o19_lowl_dodecahedron/scripts/99_audit.py`
- 上游記錄：`open_problems_fresh/p4_cmb_cold_spot`（冷斑）、O95（N_d=44 唯一性）
- 上層記錄：`open_problems_fresh/o19_lowl_dodecahedron/01_problem_record.md`