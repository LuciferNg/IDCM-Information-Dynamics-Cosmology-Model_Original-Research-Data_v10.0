# P12 SESSION_START — UHECR 超高能宇宙射線（晶體應力釋放詳情）

<!-- registry
pid:     P12
title:   UHECR 超高能宇宙射線（晶體應力釋放詳情）
state:   open
verdict: -
flags:   -
owner:   P12
created: 2026-10-05
updated: 2026-10-20
prereq:  O7, O110, O121, O173
source:  遷移自 open_problems_fresh/crystal_stress/uhecrs（2026-09-27 分拆；register 2026-10-05）
-->

> **Session**: 2026-10-18（結構重整 session——非研究攻堅）
> **狀態**: 🔴 開放（register 權威；主體閉合屬 P5）｜**階段閉合 2026-10-20**（內部推項清零，剩等數據）｜**審計 2026-11-07**（2 項統計構造撤回）
> **來源**: P5 crystal_stress SESSION_START（2026-10-17）交接建議 → 本 session
> **前置**: O7, O110, O121, O173
> **位置**: `main_problems/p12_uhecrs/`

---

## 一、接手起點

P12 = UHECR 詳情目錄（2026-09-27 由 P5 分拆）。之前未入 git（untracked），結構唔合慣例（得 records/，冇 root 四檔）。
本 session（2026-10-18）已完成：records/→docs/、root 建 README / 01_problem_record / SESSION_START / final_result、
register 同步（O7/O110/O121/O173 交接 + P12_REF_FIX 翻譯層）、git 提交。研究內容本身未開工。

P5 交接建議（2026-10-17, docs/08）：**CluMPR 3.0° p 改 Gaussian 估計 + 更密 inner grid** 係「確認性」工作，
已 clamp 保守報導，唔影響 4.69σ 結論——屬可選，非緊急。

## 二、先做嘅第一步

```
1. 已讀 docs/03_uhecrs_record.md（主記錄）+ docs/05_psz1_vacuum_result.md（真空 3.43σ）——結論齊
2. 若開研究攻堅：先讀 P5 docs/08_routes_2_3_execution.md + scripts/17-19（路線 2+3 執行記錄），
   再做 CluMPR 3.0° Gaussian p 重估（scripts/17 同款管線）
3. register 狀態以 problem_register 為準；docs 改動後跑 idcm_problem_find reindex
```

## 三、已知陷阱

```
⚠️ 結構已變（2026-10-18）：records/ 已搬去 docs/；舊 ref 指向 records/ 由 P12_REF_FIX 翻譯層承接，
   唔好再開 records/（會製造新 REF-MISSING）
⚠️ data/ 同 stdout 一致性：任何重跑後 json 數字對唔上要修正（唔准留矛盾）
⚠️ 跨 O 引用數字核歸一化：本目錄結論（2.18% / 1.08% / 3.43σ / 3.99σ / 4.69σ）以 P5 docs/08 為最新權威
⚠️ 時序潔癖：新發現只可 append，唔准改 docs/03/05 舊結論
⚠️ 全譜缺口屬 O110，唔好喺 P12 內扮閉合低能段
```

## 四、關鍵數字

| 量 | 值 | 出處 |
|:---|:---|:-----|
| λ_min（晶格承載極限） | L_P·φ⁴⁴ = 2.535×10⁻²⁶ m | docs/03 §2.1 |
| E_GZK = hc/λ_min | 4.891×10¹⁹ eV（GZK 偏差 2.18%） | docs/03 §2.2 |
| E_max = 4φ·E_GZK | 3.166×10²⁰ eV（OMG 上限 1.08%） | docs/03 §2.3 |
| 證偽線 | >316.6 EeV 確認事件 → IDCM 錯 | docs/03 §3 |
| Auger 各向異性（109 events） | Fisher 2.66σ / 能量加權 3.99σ | docs/03 §4.3 |
| 節點核心真空（4 目錄） | Fisher4 p=0.0003 = 3.43σ | docs/05 |
| DESI 第 5 重（P5, 10-17） | Fisher5 = 4.69σ；2.0° z=7.72σ | P5 docs/08 |
| 盲測功效 | N_for_5σ = 53（雙比例） | P5 docs/08 |
| A₅ 節點 | 60 個（±8°）｜阻挫邊：32 條（±5°） | docs/03 §4.1 |

## 五、交接 / 依賴

```
- 前置: O7（阻挫邊重聯機制）→ O173（應變能池）→ O121（返池 f_UHECR=0.8028）→ O110（全譜缺口）
- 移交出: P5（主體閉合 45/45 + 路線 1/4 預註冊）；P14（相位滑移 = 寫入端）
- 範圍警告: LRD → P11；低能段全譜 → O110；偏振 mask 技術規格 → P5（10-17 已凍結）
```

---

> ⚠️ **本檔係起手式快照，唔係狀態權威。**
> 當前狀態以 register 為準；生命週期事件以 `problem_register/` 為準。

---

## 2026-10-18 — 路線 2 精化攻堅（本 session）

**任務**: P5 交接建議 — CluMPR 3.0° p 改 Gaussian 估計 + 更密 inner grid。**已執行**。

- `scripts/22_desi_inner_grid_gaussian.py`（N_MC=6000, 352s）：radii 1.0–3.5 step 0.25 +
  4.0/4.5/5.0 對照；Gaussianity KS 全過（p∈[0.28,0.80]）；真空核氹 1.0°→2.0° 升
  （z 4.18→7.61）、2.0°→5.0° 降（7.61→4.57）；**Z最深 r=2.0°**（探索性）
- `scripts/23_desi_exact_binomial_validation.py`：exact Binomial CDF 做 Gold Standard —
  與 Gaussian 尾互證（3.0°: 1.242e-5 vs 1.25e-5；2.0°: 9.2e-15 vs 1.39e-14）→ 唔係 method artifact
- **Fisher5 更新**: clamp 2e-4（4.694σ）→ **exact@3.0° 指定點 = 1.242e-5 ⟹ 5.153σ**
  （3.0° 係 P5 交接事前指定嘅報告點 → 冇 look-elsewhere 懲罰；clamp 低估咗 0.46σ）
- 記錄: `docs/06_desi_inner_grid_gaussian.md`；輸出: `data/reverify_desi_inner_grid.json` +
  `data/reverify_desi_exact_p.json`

**剩餘（等數據，無內部可推）**: AugerPrime 盲測（N_for_5σ=53）；CMB-S4/SO 偏振（mask 已凍結）；
Euclid DR1（2026-11-12）；O110 全譜缺口。

---

## 2026-10-18 — 路線 3 補完（同 session 續段）

> 附註：本檔 §一 header 早段寫「結構重整 session——非研究攻堅」；同日續段已做路線 2 同路線 3，
> 實際係研究 session。原句保留（append-only）。

**任務**: docs/03 §4.1 第二個幾何預言（**32 阻挫邊 ±5°**）從未做過正式統計檢驗（舊 script 07 只有
描述性 d_edge + 硬編碼失效路徑）；docs/03 §4.3 低能段避開節點亦未正式化。

- `scripts/24_edge_auger_formal_test.py`（修正幾何後重跑 ✅）: 全樣本 + 4 能量層（46/100/130/150）
  邊距離 MC null（scramble RA keep dec, seed 42, N_MC=5000）→ **冇任何層顯著**（全部 p>0.09）
- `scripts/25_frustration_edge_verdict.py`（條件化判決 ✅）: 條件化 edge-only 19/68 = 27.9%
  vs 條件化 MC 25.8%±5.0%（p_excess=0.325）；三分區分解：節點帶 +1.40σ / 邊中段 −0.07σ /
  其餘 −1.24σ，聯合 χ²=2.10 (df=2) p=0.350
- ⚠️ **首輪兩個方法 bug 已修正重跑**（① 球面弧內容判定寫錯 → 邊帶誤縮成節點帶；② 條件化不對等
  → 假 deficit）。詳見 `docs/07` §三。舊讀數「edge-only 0/68、p=4.8e-10」**已撤銷，不得引用**。
- 低能段 46-80 EeV: 0/14 vs MC 4.0±1.7 → 單尾 **p=0.0090**；80+ EeV 段 43.2%
- `scripts/26_lee_correction.py`（LEE 校正 ✅）: family-wise max-statistic null（4 層 × 2 窗, |F|=8）
  → 節點側最強點（80-100 EeV <8°, z=+2.37）naive 0.0160 → **校正 0.0848（唔顯著）**；
  低能避開（−z=2.38）naive 0.0070 → **校正 0.0080（仍顯著）** ⟹ 唯一過校正嘅訊號 = 低能避開
- 記錄: `docs/07`（§4 + §4.5 + §六局限）；輸出: `data/lee_correction.json`
- `scripts/27_ra_exposure_null.py`（RA 曝光硬化 ✅）: RA 邊緣平坦度三重檢驗全過（Rayleigh p=0.964 /
  χ² p=0.980 / KS p=0.959）；實證-RA null（從觀測邊緣抽樣 keep-dec, seed 44）對照 uniform-RA（seed 43）：
  節點帶 0.093/0.172、邊帶 0.091/0.181（兩空都唔顯著）、低能避開 0.0060/0.0094（**兩空都顯著**）、
  family LEE 0.070/0.135（都唔過）⟹ 結論對 RA 曝光假設穩健
- 記錄: `docs/07` §4.6 + §六局限(3) 已標記硬化；輸出: `data/ra_exposure_null.json`
- **判決**: 🔴 32 阻挫邊方向預言 **否證**（四個獨立角度全部落 null）；🟡 60 節點 ±8° 邊際支持（+1.40σ）
- 記錄: `docs/07_frustration_edge_and_lowenergy.md`；輸出: `data/edge_auger_and_lowenergy.json`,
  `data/frustration_edge_verdict.json`
- 副作用發現（integrity）: **12/25 本目錄歷史 scripts 含失效硬編碼路徑**（`~/Projects/IDCM/IDCM-v10.0/`
  只剩 Sep-8 殘殼）→ 不可直接重跑；依時序潔癖**不修改歷史 scripts**，重驗走 P5 scripts/10-16 或本目錄 22-25

**剩餘（等數據，無內部可推）**: AugerPrime 盲測（N_for_5σ=53）；CMB-S4/SO 偏振；Euclid DR1（2026-11-12）；
O110 全譜缺口；look-elsewhere 校正 / RA 曝光非均勻 null（方法論，非數據）。
> ⚠️ 更正附註（2026-10-20, append-only）：**look-elsewhere 校正已收口**（script 26 → docs/07 §4.5）；
> 剩餘方法論項只剩 RA 曝光非均勻 null。
---

## 2026-11-07 — 全鏈 audit-verify（本 session）

**範圍**：P12 全部 28 支 script、26 份 data、4 份 docs＋四檔。

- **鏈盤點（script 29）**：28 支全部在 `scripts/`；可運行 9 支 **9/9 EXIT 0**、6 個輸出 json
  **sha256 = HEAD**；12 支死路徑（`~/Projects/IDCM/IDCM-v10.0/` 殘殼）不可直接重跑 → 替代路線
  （30 = P5 npz 離線重算；31 = 同數據重推；24/25 = 新 MC null）全部跑通，obs counts 與 P5 完全一致
- **統計構造更正（script 31）**：`Fisher 2.66σ`（每 bin post-hoc 揀上/下尾 = 混向，無單一假設）**撤回**，
  正確 null p=0.0308（z≈1.87）；`能量加權 Fisher 3.99σ`（加權和用 χ²₁₂ df=12 錯配）**撤回** ——
  原式可復現（2.51e-5 ≈ 3.27e-5）但正確 null **p=0.0152（z≈2.17）**，單向 excess 0.017、Stouffer 0.730、
  sign 0.344；10° 窗 0.086/0.135 → 同 script 26 LEE（0.085）一致：**節點超額唔過 LEE**
- **星系團真空 LEE（script 30）**：P5 npz 離線重算（N_MC=5000, seed 42）Fisher4 = 3.451σ naive
  → **family-wise（4 目錄 × 12 半徑 max-statistic）p=0.0198 = 2.33σ**；Fisher5（+DESI）= 5.160σ naive
  → 同族 LEE 2.33σ；**DESI 3.0° 事前指定 p=1.242e-5 ≈ 4.22σ**（無懲罰）仍係最強獨立腿
- **孤兒**：`auger_catalogHybrid.csv` 無 script 使用（早期下載未用），已記錄不參與任何結論
- **handoff**：O7/O110/O121/O173 incoming 全部回覆交付；**新增 P12 → P5**（同源統計更正）
- 記錄：`docs/08_script_chain_audit.md`；輸出：`data/{p12_chain_inventory,cluster_vacuum_reverify,joint_test_reverify}.json`

---

## 2026-11-15 — Euclid DR1-Foundation 對 P12 阻塞嘅評估（docs/09）

**問題**：原阻塞「60 節點 A₅ 獨立方向檢驗（需 Euclid DR1，P5 預註冊）」是否解鎖？

- 官方 memo（EUCL-EST-ME-8-020 v1.3）：DR1-Foundation = LE1 + WS LE2/LE3 **除 §3.2.7**；**無 cluster
  catalog、無 WL shear**；完整 DR1 = 2027 年中加 §3.2.7。WS 1900 deg²（北 500 / 南 1400）。
- 覆蓋實測（O179 coverage map nside=8192，量得 2108.5 deg²）：**2/60 節點**——node 34（RA 226.75,
  Dec +74.16）與 node 58（93.29, −35.74），cov_frac = 1.000；其餘 58 個 0.000。P5 獨立核對 E[n]=2.76、
  P(0)=6.3% → 一致。
- **完整性質**：完整 DR1（2027-06）覆蓋同區 → 仍 2 節點；Euclid 全寬場 14,000 deg²（34%）→ ≈20 節點。
  **「60 節點」以 Euclid 做唔到**（要全天空：PSZ2/MCXC/Abell 已做、DESI 第 5 重已做）。
- 新增可做：2 節點探索性 pilot（星系密度；HATS 目錄已可下載——node34 1.35M rows / 3.07 deg²，
  node58 26k / 0.060 deg²）；效應 ~22% vs σ_LSS ~10% → 合併 ~2–3σ，唔會 5σ；WL 示蹤等 2027-06。
- **判決**：🔴 60 節點阻塞未解除；🟡 pilot 解鎖；🟢 框架更正（Euclid = 獨立 tracer 交叉驗證，非 60 節點載體）。
- 記錄：`docs/09_euclid_dr1_assessment.md`；register note + P5 handoff（route-4 措辭）。

---

## 2026-11-15 — Euclid 2 節點 pilot（docs/10）

**執行**：`scripts/32_euclid_node_pilot.py`（Euclid DR1 MER wide HATS `skymap` nside=64 計數圖
888,152,165 objects；erosion 後 2,158 interior pixels = 1,811 deg²；比率統計量 ρ(0–4.5°)/ρ(6–9°)；
null = footprint 內 118 個隨機中心，seed 20261115）。

| 節點 | 內圈可用面積 | ratio | z | 判定 |
|:-:|:-:|:-:|:-:|:--|
| 34 | 57.1 deg²（90%）| **0.9992** | **−0.23** | ✅ 無凹陷（NULL）|
| 58 | 20.8 deg²（33%）| 1.1457 | +2.14 | ⚠️ 面積不足，不採用 |

**判決**：🟡 pilot NULL — 星系密度見唔到節點核心真空。**唔可否證 docs/05**（星系 ≠ 星系團、單節點、
nside=64 粗解析度）；「暗物質示蹤」仍等完整 DR1 WL（2027-06）。正式 cluster 檢驗要 §3.2.7 或
全天空 cluster 目錄（eRASS1 / DESI DR2）。

**詮釋校正（同日，docs/10 §5）**：「節點核心真空」唔係「空洞」——
4.5° cap 內實際有 88（PSZ1）/134（PSZ2）/140（MCXC）/466（Abell）個 cluster，相對缺 22/12/13/4%，
屬 broad shallow antibias；星系 count 對 cluster-level 22% 偏缺嘅敏感度只有 ~10⁻⁵，
所以 pilot NULL 係零信息、唔係反證。**r_vac 與耦合符號從未推導**（docs/05 三個候選全冇閉合）→ 結構缺口。

**2026-11-15 追加（RAG 修復後重查，docs/11）**：節點核心**唔係空洞** —— O173 docs/14「凝聚體喺節點上形成」、
O179 GL（μ²=2, λ=2/123 → |Φ|²=61.5=⟨W⟩²）、P(i)∝W(i) ⟹ 核心係**凝聚極大**；「真空」只適用於 baryon/cluster
（22% 偏缺，核心內仍有 88 個 PSZ1 cluster）。新計算：ξ=√(K/2μ²)=0.707 晶格單位 → ξ_ang ≈ 15–19° ⟹
4.5–6.5° 唔可能係 healing-length 核。張力（P4 渦旋核 vs O173/O179 凝聚極大）已 handoff。

---

## 2026-12-25 — 入站 handoff 裁定（κ 分岔／R2 no-go）

- **入向 10 條**：已處理 5（O7/O110/O121/O173 於 11-07 回覆）＋ 回執 1（P5 11-12，零行動）＋
  結構 1（merged uhecrs→P12）＋ **本輪 4**（O263×3、P17×1）。
- **判決 A（κ）**：**branch a，κ=1**。分岔實為「色散」而非「λ_min 定義」：兩支共用 a=λ_min/2、
  k_max=π/a；線性 → 4.891e19；一維緊束縛 2/π → 3.114e19。兩錨同向排除 b：
  GZK −2.18% vs −37.73%；**OMG 上限亦崩（2.015e20，−37.02%）**。
- **判決 B（P17 R3 發還）**：接受，同判 a（其獨立重算 4.8910e19）。
- **判決 C（O263 R2 no-go）**：P12 源模型 = **廣延 8° 節點窗口**（非點源+偏轉）；σ̂=7.46° 係源區角徑，
  d_nn 9.67° 唔需要偏轉通道。請 O263 以 σ_source=8° 重評。
- 記錄：`docs/12_handoff_adjudication_20261225.md`；docs/03 §2.2 append 附註（λ_min=2a、κ 前提）。
