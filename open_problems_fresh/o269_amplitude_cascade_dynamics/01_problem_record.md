# O269 — 振幅級聯動力學 — (k+1)/(Bk−1)² 之作用量/算子來源

<!-- registry
pid:     O269
title:   振幅級聯動力學 — (k+1)/(Bk−1)² 之作用量/算子來源
state:   registered
verdict: -
flags:   -
owner:   P19
created: 2026-12-30
updated: 2026-12-30
prereq:  O83, O80, O36, O10, O9
source:  O83 A1-core 殘留 (2026-12-30): docs/11/13 詞彙內唯一命中但無動力學來源; 動力學層 L4 無主 ⟹ 新開
-->

> **狀態**: 📄 **已註冊 — 未開始（只開不做）**
> **建立**: 2026-12-30
> **前置**: O83 (A1-core 殘留) / O80 (L_W Lagrangian) / O36 (A_n = √γ_n = ω_n) / O10 (峰幅度) / O9 (母函數)
> **所屬層**: 建議 L4（場 EOM／缺陷；P19）— 待 P19 裁定（2026-12-30 handoff 已發）
> **位置**: `open_problems_fresh/amplitude_cascade_dynamics/`

---

## 一、問題陳述

O83 已把 CMB 峰幅度級聯**偶峰**鎖成單一參數式：`A_{2k}/A_1 = ((k+1)/(Bk−1))²`，`B = 4`，`k = 1,2,3`
（= 4/9, 9/49, 16/121，Fraction 逐位精確）。且 O83 用 88 環／B 塊粗粒化嘅計數詞彙（|F| = 25，去重 16）
全掃 `N_search = 1,200` 個有序對 × 指數 e ∈ {1,2} ⟹ **唯一命中** `(塊邊界 k+1)/(路徑鍵 kB−1)` 平方，
密度 null 期望 6.8e−4（差 ~1,500×）。

**但唯一性 ≠ 推導**：該比值至今**冇任何作用量／Hamiltonian／算子來源**。本 O 問：
`(k+1)/(Bk−1)` 由 88 環（或 K_chain⊗K_tree）嘅邊個動力學結構迫出？為何取平方？

## 二、已確立嘅結構

```
🟢 偶峰級聯精確式: A_{2k} = ((k+1)/(Bk−1))², B=4, k=1,2,3  (4/9, 9/49, 16/121)
   分子 {2,3,4} = {Z₂, N_gen, B}; 分母 {3,7,11} = {N_gen, L₄, L₅} (等差步 B)
   k→∞ ⟹ 1/B² = 1/16（極限亦係原子）                     [O83 docs/11 L1, scripts/18]
🟢 計數詞彙內唯一: |F|=25 / N_search=1,200 ⟹ 唯一命中 (k+1)/(kB−1)^2
   密度 null 期望 6.8e−4; 去重原形 16                     [O83 docs/13, scripts/20]
🟢 級聯坐落 D_ℓ（每對數區間功率）而非 C_ℓ（每模式），差 50.6×
   度量因子 ℓ(ℓ+1)/2π = [−∇²_{S²} 本徵值]/(4π÷2) 零自由度  [O83 docs/08, scripts/14]
🟢 振幅 = w_m²·G_m(0), G_m(0)=1/(4sin(mπ/88)) ⟹ w_m² = 2A_m√γ_m, γ_m = 4sin²(mπ/88)
   對照 O36「三合一 A_n = √γ_n = ω_n」                [O83 docs/02 §4.3; O36]
🟢 Niven 永久收窄: sin(mπ/88) 無理 ⟹ w_m² 唔可能由計數原子直接構成
🔴 奇峰 (m=3,5,7: 18/41, 3/14, 1/7) 無母函數 (O83 docs/10/11 判負)
🔴 作用量／算子來源: 完全空白
```

## 三、未確立（🔴 開放問題）

```
🔴 A1-core-①: (k+1)/(Bk−1) 之作用量 / Hamiltonian / 算子來源（核心）
🔴 A1-core-②: 為何振幅取「平方」(指數 2) 而非一次方
🔴 A1-core-③: 奇峰三值 (18/41, 3/14, 1/7) 之統一來源（O83 A2 判負後懸空）
🔴 A1-core-④: w_m² = 2A_m√γ_m 與 O36 之 A_n = √γ_n 是否同一算子（已 handoff 問 O36）
```

## 四、攻擊路線

```
1. L4 場 EOM 路線: 由 O80 之 L_W（∇²+μ² 場方程 + 源項）導出模態響應幅，
   檢其比是否 ∝ (k+1)/(Bk−1)  ⟹ 需「驅動源譜」假設（成本中）
2. 算子不變量路線: 檢 88 環截斷塊（k 塊 × B 站）之 Laplacian 之
   rank / nullity / 譜和 比是否自然給出 (塊邊界)/(鍵)（成本低）
3. 響應恆等式路線: 用 O36 之 A_n = √γ_n 與 O83 之 w_m² = 2A_m√γ_m 消 w ⟹
   檢級聯是否即某個傳播子比值（成本低）
4. 平方來源路線: 振幅平方 = 功率 ⟹ 檢係咪「功率 = 響應²」之普遍律（成本中）
5. 奇峰路線: 反週期扇區（O83 A3′: ℓ_n = 22(2n+1)）是否另有一套母函數（成本中）
```

## 五、驗證標準

```
✅ 導出 (k+1)/(Bk−1) 且**零自由參數**（係數全部由 K_chain⊗K_tree 譜給出）
✅ 退化檢查: 在已知極限退化回 O83 靜態結果（偶峰 4/9, 9/49, 16/121）
✅ 可證偽: 給出具體 X 使「若觀測到 X 則本 O 判死」
✅ 平方來源有獨立論證（唔可以「因為係功率」一句帶過）
✅ 出貨時可否證地預言第 4 個偶峰振幅 (k=4 ⟹ (5/15)² = 1/9)
```

**四道硬測試**（閉合宣稱必過）：① 自由度成本（零參數）② Monte-Carlo null（10⁷，5σ）
③ 可證偽 + 樣本外盲測 ④ 結構剛性（微擾測試）

**禁區**：φ-power 掃描；後驗 rational fit（O83 已示兩者皆誘餌）；把 O83 詞彙內唯一性當成推導。

## 六、推導時序索引

> ⚠️ **只可 append 新行，禁回溯污染舊行。**

| # | 日期 | 事件 | 產物 |
|:-:|:-----|:-----|:-----|
| 1 | 2026-12-30 | 開題註冊（O83 A1-core 三缺口發還無主 ⟹ 新開）；owner 建議 P19；handoff P19/O36/O9 已發 | `o83 docs/11, docs/13, scripts/18, scripts/20` |

## 七、相關文件

```
- open_problems_fresh/o83_correlator_cmb/docs/11_a1_mother_relation_and_odd_peaks.md — 偶峰精確式 + 奇峰判負
- open_problems_fresh/o83_correlator_cmb/docs/13_a1core_graph_counting_uniqueness.md — 詞彙內唯一性 (N_search 1,200)
- open_problems_fresh/o83_correlator_cmb/docs/08_a6_metric_factor.md — D_ℓ 口徑 + 度量因子零自由度
- open_problems_fresh/o83_correlator_cmb/scripts/18_a1_mother_relation.py · scripts/20_a1core_graph_counting.py
- DYNAMICS_GAP_INVENTORY.md — 動力學層 L1–L5 判準與 Hard Tests
- O80 (L_W Lagrangian) · O36 (A_n = √γ_n) · O10 (峰幅度) · O9 (母函數) · P19 (L4 owner)
```
