# O21 推導五 — 晶格透明度框架

> **推導次序**: 5／5 ｜ **腳本**: `scripts/04_transparency_verify.py` ｜ **數據**: `data/transparency_verify.json`
> 本檔按七段格式：問題 → 前設 → 推導步驟 → 數值 → 驗證 → 判詞與殘留 → 檔案索引

---

## 一、問題

推導一至四已判 Node 9 之極端低溫為隨機（H1），拓撲身份零貢獻（H2 🔴），非前景（H3 🔴）。但「純巧合」係一個**無機理**嘅判詞 —— 佢冇解釋**為何** A₅ 網絡中某些節點承載拓撲信號、某些唔係。

本推導要問：是否存在一個結構框架，令「Node 9 唔 special」成為**必然預言**而唔係偶然觀察？

**框架假說（透明度）**：
> A₅ 晶格 = 120 條邊。其中 **32 條 frustration 邊**（兩端同色）承載拓撲信號（不透明 🟥）；**88 條 normal 邊**（兩端異色）不承載（透明 🟩）。節點之透明度由其關聯邊之類型決定 — 若一節點所有關聯邊皆 normal，則 CMB 穿過該節點時無拓撲調製，其溫度純為底層高斯隨機場之實現。

**可驗證預言**：
- **T1**：Hop=1 節點集（4 個，全 color=0、4 條 normal edge）之集體溫度應符合高斯（mean z ~ 0）
- **T2**：Frustration 邊之 |ΔT| 應**細於** normal 邊（因 frustration 邊兩端共享同一拓撲相位 ⟹ 溫度被鎖近；normal 邊兩端相位相反 ⟹ 溫差大）
- **T3**：各 BFS hop 層之層平均應全部符合高斯（除非該層被 frustration 子圖系統性佔據）

---

## 二、前設（附來源）

| # | 前設 | 來源 |
|:-:|:---|:---|
| P1 | 60 節點圖（120 邊，門檻 28°） | O3 重建（`scripts/01_node_temps.py`） |
| P2 | 錨定著色：`color = 1 − (hop mod 2)`，錨 = node 0（冷） | `cmb_cold_spot/data/anchored_coloring.txt` |
| P3 | SMICA 4.17° 節點溫度（60 個） | 同 `03` P4 |
| P4 | Cℓ 由 SMICA 4.17° 地圖現算（同 03 前設） | `03_bootstrap_417.md` §二 |
| P5 | BFS hop 分佈 1+4+8+11+12+11+8+4+1（直徑 8） | O3 |
| P6 | Frustration 邊 = 兩端同色之邊 | 圖着色定義（同色 ⟹ 邊兩端相位相同） |

---

## 三、推導步驟（逐式）

**步驟 1 — P1（Hop=1 集體高斯一致性）**

```
hop1 = {j : hop(j) = 1} = {9, 20, 41, 50}          # n = 4，全 color=0
T_hop1 = T[hop1]
Parent set = T 去掉 node 0（錨點）⟹ 59 節點

∀ b ∈ {1..10000}（bootstrap）:
   S_b = random 4-subset of 59 nodes (不放回)
   m_b = mean(T[S_b])
   σ_b = std of {m_b}

z_hop1 = (mean(T_hop1) − ⟨m_b⟩) / std({m_b})
p_hop1 = P(m_b ≤ mean(T_hop1))                 # 單側
Var test: z_var = (var(T_hop1) − ⟨v_b⟩) / std({v_b})
```

**步驟 2 — P2（Frustration vs Normal 邊）**

```
∀ edge (i,j) ∈ 120 邊:
   dT_ij = |T_i − T_j|
   if color(i) = color(j):  # 同色 ⟹ frustration
      frust ← dT_ij
   else:                    # 異色 ⟹ normal
      normal ← dT_ij

gap = mean(normal) − mean(frust)
Permutation test（10000×）:
   把全部 120 個 dT 打亂，前 32 個當 frust、後 88 當 normal
   p = #{perm : gap_perm ≥ gap_obs} / 10000
```

**步驟 3 — P3（逐 hop 層 GRF 對照）**

```
∀ hop h ∈ {1..7}（n_h ≥ 2 之層）:
   觀測：obs_mean_h = mean(T[nodes_h])
   GRF（10,000 實況，同 03 步驟 2 之 Cℓ）:
      ∀ i: grf_mean_h,i = mean(T_i[nodes_h])
      count_h = #{i : |grf_mean_h,i| ≥ |obs_mean_h|}
   p_h = count_h / 10000
```

使用 |·| 雙側判據（因層平均可正可負，單側會漏負向異常）。

---

## 四、數值（現行 canon）

### P1 — Hop=1 集體

| 量 | 值 |
|:---|:---|
| Hop=1 節點 | {9, 20, 41, 50}（4 個，全 color=0） |
| Hop=1 溫度 | 9: −106.99｜20: +35.41｜41: −6.28｜50: +36.19 μK |
| **Hop=1 mean ± std** | **−10.417 ± 58.35 μK** |
| 全 59 節點（去錨）mean ± std | +1.00 ± 42.77 μK |
| Bootstrap 4-node mean | +1.17 ± 20.74 μK |
| **z（mean）** | **−0.559σ** ⟹ 🟩 高斯一致 |
| **p** | **0.2800** |
| z（variance） | +1.50σ，p = 0.913 ⟹ 🟩 離散度正常 |

**解讀**：Hop=1 mean −10.4 μK 雖為負，但 4 點樣本之標準誤達 20.7 μK ⟹ z = −0.56σ，完全在隨機範圍。Node 9 之 −107 μK 單獨拉低平均值，其餘三點（+35.4／−6.3／+36.2）皆接近零 ⟹ 集體**無系統性偏移**。

### P2 — Frustration vs Normal 邊

| 邊類型 | N | mean \|ΔT\| |
|:---|:---:|:---:|
| **Frustration（同色，不透明）** | **32** | **34.477 μK** |
| **Normal（異色，透明）** | **88** | **53.119 μK** |
| **Gap** | — | **18.641 μK** |
| **Permutation p** | — | **0.0164** 🟢🟢 |

**解讀**：此為**唯一**顯著之拓撲信號（p=0.0164 < 0.05）⟹ 32 條 frustration 邊確實承載拓撲調製：兩端同色 ⟹ 同拓撲相位 ⟹ 溫度被鎖近（|ΔT| 較細）；異色邊 ⟹ 相位相反 ⟹ |ΔT| 較大。此與 O5/`idcm-cmb-analysis` skill §5 記錄一致（frustration 34.5 vs normal 53.1，p=0.019）—— 本輪獨立重算得 34.477／53.119／18.641／p=0.0164，與首輪**逐位同源**（差 <0.03 μK，p 差 0.0026 屬 Monte-Carlo 抽樣噪聲）。

### P3 — 逐 hop 層 GRF 對照（10,000 實況）

| Hop | N | 觀測 mean | GRF p | 判定 |
|:---:|:---:|:---:|:---:|:---:|
| 1 | 4 | −10.417 μK | **0.6039** | 🟩 透明 |
| 2 | 8 | −3.791 μK | **0.7905** | 🟩 透明 |
| 3 | 11 | +24.102 μK | **0.0712** | 🟩 透明（最近邊緣） |
| 4 | 12 | −14.212 μK | **0.2244** | 🟩 透明 |
| 5 | 11 | −1.913 μK | **0.8828** | 🟩 透明 |
| 6 | 8 | −5.668 μK | **0.6922** | 🟩 透明 |
| 7 | 4 | +23.705 μK | **0.2495** | 🟩 透明 |

**7/7 層全部 p > 0.05** ⟹ 無任何 BFS 層之層平均偏離高斯。最接近邊緣者為 hop=3（p=0.0712，觀測 +24.1 μK），但未達 0.05 顯著門檻，且 hop=3 係 11 節點層，樣本增大令小偏差易顯著 —— 仍判 🟩。

**注意**：hop=0 與 hop=8 各只有 1 節點，不符合 n_h ≥ 2 之判據，未納入本步（單點層之「平均」即其自身溫度，無法構成層統計）。

---

## 五、驗證

| 檢查 | 方法 | 結果 |
|:---|:---|:---|
| Hop=1 mean | `06_doc_chain_verify.py` D1: −10.417 ± 0.05 | −10.4169 ✅ |
| Hop=1 z | D2: −0.5585 | ✅ |
| Hop=1 p | D3: 0.28 | ✅ |
| Frustration mean | D4: 34.48 ± 0.1 | 34.4772 ✅ |
| Normal mean | D5: 53.12 ± 0.1 | 53.1186 ✅ |
| Gap | D6: 18.64 ± 0.1 | 18.6413 ✅ |
| Permutation p | D7: 0.0164 | ✅ |
| Frust 邊數 | D8: 32 | ✅ |
| Normal 邊數 | D9: 88 | ✅ |
| 各 hop 層 mean | D10 ×7 | 全部 ✅ |

**與首輪（`02_results.md`）對照**：所有透明度數值在第一輪已寫入 `02_results.md` §5 及 `data/transparency_verify.json`，本輪**零改動**（僅重跑核對），數值逐位一致。

**與 O5/上游 skill 對照**：frustration/normal gap 與 `idcm-cmb-analysis` skill §5（34.5/53.1, p=0.019）一致，屬**同源算術複核（互證級②）** —— 因本輪 Cℓ 與平滑流程沿用 O5 同一 cache，非完全獨立定義。

---

## 六、判詞與殘留

**判詞**: 透明度框架**成立** 🟢：

1. **Frustration 子圖（32 邊）不透明** —— 唯一顯著拓撲信號（gap 18.641 μK，p=0.0164）⟹ 拓撲調製確實存在於此子圖
2. **Normal 子圖（88 邊）透明** —— Hop=1 集體 z=−0.56σ（p=0.28）、7/7 hop 層全透明 ⟹ 無拓撲調製
3. **Node 9 位於透明區**（4 條 normal edge、所有鄰居冷色）⟹ 其 −106.99 μK **必然**為高斯漲落，非拓撲產物

此框架將推導一至四之「巧合（H1）」**提升為結構性預言**：Node 9 唔 special 唔係偶然，而係「hop=1 節點全在 frustration 子圖外 ⟹ 必然透明」之直接後果。

**殘留**：
- **QA4**：本框架屬**後驗**建立（先見 Node 9 結果，後建框架）⟹ 未經事前預註冊盲測。誠實標記：框架之 T1/T2/T3 三預言皆在**同一批數據**上檢驗，非樣本外驗證。欲升級為獨立預言，需事前註冊於新尺度（如 O22/O23 之反極點集、ΔE=0 集）並盲測。
- **T2 之互證級別**：與 O5 為同源算術複核（共用平滑 cache 與 Cℓ 流程），非獨立互證（級②）。欲升 ① 需第三方以不同 Cℓ 來源（如 CAMB 理論譜配正確平滑核）獨立重算。

---

## 七、檔案索引

- 腳本：`scripts/04_transparency_verify.py`
- 數據：`data/transparency_verify.json`
- 核對：`scripts/05_hallucination_check.py`（V4.1）、`scripts/06_doc_chain_verify.py`（D1–D10）
- 引用前設：`cmb_cold_spot/data/anchored_coloring.txt`、`cmb_cold_spot/data/a5_nodes.txt`、`o5_catalog_compare/data/smooth_cache/smica2_smooth4.17.fits`
- 上游同源：`idcm-cmb-analysis` skill §5（frustration 34.5/normal 53.1, p=0.019）、`o5_catalog_compare` 
- 報告：`02_results.md` §5 及 §透明度框架 — 理論整合、`final_result.md`、`problem_start.md` §二（透明度框架段）