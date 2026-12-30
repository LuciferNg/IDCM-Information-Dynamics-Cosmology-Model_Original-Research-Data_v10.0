# O256 — C_ℓ 連續譜包絡 (lensed Silk 複合形式) — 由 K_Chain/K_Tree 推出, 閉合 O202 R6

<!-- registry
pid:     O256
title:   C_ℓ 連續譜包絡 (lensed Silk 複合形式) — 由 K_Chain/K_Tree 推出, 閉合 O202 R6
state:   partial
verdict: partial
flags:   -
owner:   O256
created: 2026-10-21
updated: 2026-12-30
prereq:  O202; O180; O48; O214
source:  P3/high-l-tail-transfer 第二輪攻堅流向 + O202 R6 delivery C; 2026-10-21 開題只註冊禁推
-->

> **狀態**: 🟡 **partial — R1 攻堅 + 微帶檢驗 + 審計完成（2026-10-21）；2026-12-30 handoff 處理：S6/S7 降 🔴（P3 R17 形式層否證）、Q1 收窄（P17 傳輸核已封；O83 A6 度量層封，剩譜密度/連續化）；維持 partial**
> **建立**: 2026-10-21
> **前置**: O202; O180; O48; O214
> **位置**: `open_problems_fresh/o256_cl_continuum_envelope/`

---

## 〇、本 O 只註冊禁推之原因

- **調律者 2026-10-21 開題指示**: 「先開新O, 標準規範, 但是現在不直接推」。
- **閘**: `state=registered` 凍結；scripts/docs/data 零建立；任何「繼續？」必須先確認閘先開。
- 本記錄已載入 P3 兩輪攻堅全部誠實發現（§二），承接 session 引用任何數值前必讀 §三 禁區。

## 一、問題陳述

IDCM 對 C_ℓ 連續譜（尤其高ℓ尾 ℓ>1409）**冇自己嘅連續形式**（O202 R6 deliv C 指明缺口：
「γ→ℓ 密度映射 = R6 譜包絡 C_ℓ 連續形式」）。本 O 目標 = 由 K_Chain/K_Tree 推出
「lensed Silk 型複合包絡」本身——即 IDCM 結構點樣產生一個 smooth 連續 C_ℓ 譜，
而唔係淨係 7 個離散 δ 峰（221/527/815/1121/1409），亦唔係攞 ΛCDM 前向做承托（O214 已做）。

## 二、已確立嘅結構（P3 兩輪攻堅後，全部由實測/重算確立）

```
🟢 C_ℓ 高ℓ尾形式 = 唔係單一純指數 (P3 R10 分段 λ 檢定 2026-10-21):
    分段 λ(ℓ): 1418-1700 → ≈308; 1700-2000 → ≈410; 2000-2400 → ≈420;
    2400-3000 → ≈646 (lensing floor 出現)。λ 隨 ℓ 上升 = 「lensed Silk 型」複合。
🟢 共同範圍 (1418..2195) 三實驗 λ 收斂: SPT 526 / ACT 512 / Planck 490 — spread 7.1%
    (Planck PR3 + SPT-3G D1 + ACT DR6, 三重獨立)。
🟢 第一段 1418-1700 λ₁ = 307±9 (SPT) / 308±5 (ACT) — 兩實驗 0.3% dev, 極一致。
🟢 峰間隙序列 306/288 (m:221→527→815→1121→1409 交替) — 離散峰集層面已閉合 (O48)。
🟢 O214 已做 IDCM Ω=(3:16:41) 幾何 + CAMB 前向全譜閉合 Δχ²=+14.7 (0.42σ)。
🔴 連續譜層面冇 306/288 交替 (CAMB 都冇) — 連續譜唔係離散峰集嘅延伸。
🔴 由 K_Chain/K_Tree 推出連續包絡本身 — 未做 (本 O 核心缺口)。
```

### 已排除（兩輪攻堅統計，Δχ² vs 全段 fit λ=533）

```
❌ λ=297 (峰週期 33×9)                     Δχ²=+7182
❌ λ=484 (N_d×L₅=44×11)                    Δχ²=+257
❌ λ=505 (484+21)                          Δχ²=+81
❌ λ=537 (=峰 m=2 位)                      Δχ²=+1.7 NS (但 ACT R9 拒絕: λ=498±2, 19σ)
❌ λ=1411 (ΛCDM Silk)                      Δχ²=+15869
❌ λ=9055 (IDCM 峰高殘差阻尼, 層級1)        Δχ²=+34349 (9055 只做層級1, 層級2 類別錯誤)
❌ 純指數 α=1.0 全段 fit                   R10 分段推翻, 只係 average artifact
❌ 峰間隙 306 閉合                        R12: 306 vs CAMB lensed 316 不可分 (Δχ²<3)
    = lensed ΛCDM local band (289..316) 內嘅數值巧合, 唔閉合
```

## 三、未確立（🔴 開放問題）

```
🔴 Q1: K_Chain/K_Tree 點樣產生 smooth 連續包絡 (唔淨係離散 δ 峰)?
🔴 Q2: 「lensed Silk 型」嘅 λ(ℓ) 上升 (308→646) 有冇 IDCM 結構來源
      (定係純粹 ΛCDM lensing 現象, 同 IDCM 無關)?
🔴 Q3: O202 R6 嘅「γ→ℓ 密度映射」形式 — 邊個 kernel/投影算子 (O180 投影核候選)?
```

## 四、禁區（🔴 唔准做）

```
🔴 禁做: 用目標觀測 re-fit 任何 λ (樣本外盲測優先; P3 已驗證 λ=306/537 全係
    lensed ΛCDM 巧合 — 再 fit 任何結構數 = 重複已否證路線)。
🔴 禁做: φ-power fitting (φ-lock 閘, 全系已註冊) — 7 缺口 0 命中先例。
🔴 禁做: 引用 O214 前向做「IDCM 自己嘅連續形式」 — O214 係 CAMB 承托, 唔係
    IDCM 解析式; 本 O 目標正正係填補呢個空。
🔴 禁做: 重推 O48 峰形 γ=49.5 / 9055 峰高模型 — 已閉合 / 層級1 專用。
🔴 禁做: 高ℓ尾 λ 再掃 (P3 R1-R12 已掃盡: λ=297/306/484/505/527/533/537/1411/9055
    全部判決完) — 新方向只能係「結構機制」, 唔可以係「再 fit 一個數」。
```

## 五、攻擊路線（僅列，不執行 — 承接 session 先開閘）

```
1. R1: K_Chain 譜包絡推導 — 由 G_n(0)=1/(4sin(nπ/88)) 做 integration-by-sum,
   睇 44 模 sum → smooth envelope 形式 (O83 basis) → 成本: medium
2. R2: O180 投影核 (γ→ℓ 密度) 數值化 — 接 K_Chain 模權重 ⟹ 連續 P(ℓ) 候選 → 成本: medium
3. R3: lensing 效應喺 IDCM 晶格嘅語義 — lensing = 投影 displacement, 有冇
   lattice-native 對應 (O222 語義層) → 成本: high
```

## 六、驗證標準

```
✅ Q1 閉合: IDCM 結構 (零新常數) 推出 smooth 連續包絡形式, 唔引用 CAMB 前向
✅ Q2 閉合: λ(ℓ) 上升有/冇 IDCM 結構來源有明確判決 (結構 or 負)
✅ 四道硬測試: ① 自由度成本 (零參數) ② MC null (10⁷, 5σ)
    ③ 樣本外盲測 (Planck/SPT/ACT 三取二, 零 re-fit) ④ 結構剛性 (微擾)
```

**四道硬測試**（閉合宣稱必過）：
① 自由度成本（零參數）② Monte-Carlo null（10⁷ 樣本，5σ）
③ 可證偽 + 樣本外盲測 ④ 結構剛性（微擾測試）

## 七、推導時序索引

> ⚠️ **只可 append 新行，禁回溯污染舊行。**

| # | 日期 | 事件 | 產物 |
|:-:|:-----|:-----|:-----|
| 1 | 2026-10-21 | 註冊（只註冊，禁推） | P3 第二輪攻堅流向 → O202 R6 |
| 2 | 2026-10-21 | 開閘「開始推」；R1 攻堅 scripts 01-10 | λ 上升=峰形攤開自然後果 (corr 0.957)；44模態權重 43.8% 未兌現；峰位公式 m≥8 飽和微帶 [1452,1476]；盲測數值閉合 FAIL (RMS 79.8-108%) |
| 3 | 2026-10-21 | R1 終結 scripts 11-14 | ★λ₁=半週期/lnφ=308.60 (blind +0.19%)；λ₄=全間隙/lnφ=635.9 (−1.56%)；MC null p=0.026 但 band null 不可分辨 → R12 判決維持；4 新結構確立 |
| 4 | 2026-10-21 | 微帶檢驗 scripts 15-16 | ★S5 微帶 bump 否證: Planck 微帶內三 bin −2.5/−3.2/−4.0% (相對兩側 −7.8%)；ACT/SPT +12~18% 係 50ℓ+ 平滑平台 (Lorentz ratio 3.1-3.4 vs 實測 1.1-1.2) = P3 Silk+lensing 複合, 非 IDCM 特有 |
| 5 | 2026-10-21 | R3 偵察 | O162 R5 half-site shift (ghost 0.5/88.5, Wilson Π=i) 係 lensing displacement 候選; O222 無 lensing 先例 → R3 需獨立深推, 唔喺本 O 短攻內 |
| 6 | 2026-10-21 | 全產物驗證+審計 (scripts 01-17 重跑, audit 17 48/48 PASS) | 重跑: exit=0×8 + 設計上 FAIL×8 (誠實負結果, 零 Traceback); 獨立重算: O83 峰位 7 峰 / 權重 43.8% / 飽和微帶 [1452,1476] / 半週期 148.5 EXACT / λ₁=308.60 (+0.031% vs 308.5) / λ₄=635.9 (−1.56%) / MC 100k p=0.0264 (seed 42) / band [289,316] mean RMSE 6.356%≈φ 6.371% (R12 維持); docs 01-03 ↔ logs 全數一致; 階梯近似 j≥5 <1% (漸進) |
| 7 | 2026-10-21 | 階段性 closeout: final_result.md + register (partial + handoff ×3) | O256 → partial (close --verdict partial); handoff: 微帶 1ℓ 數據→P3/high-l-tail-transfer, R3 lensing 語義→O162, O83/O48 振幅分歧→O48; 解閘維持: 1ℓ 格高分辨數據 或 R3 完整建立; λ₂=410 身份待 R3 留本 O partial 殘餘 |
| 8 | 2026-11-07 → 2026-12-30 | P3 R17 handoff 處理（docs/04 §2） | ★S6/S7 降 🔴 形式層否證: 三實驗 binned 偏好 M2 分段 (ΔAIC −37/−75/−306) 輸 M1 logistic; CAMB lensed 逐段 ≤13%, unlensed 亦升 (263→379) ⟹ λ 階梯 = Silk damping 曲率, 無 IDCM 特有成分; S5 否證強化 (P3 R13 1ℓ PR4 solo +2.34%±0.77%, 拒 +5% 預言 3.4σ); 1/F_j 階梯事實保留 / λ 連續化預言 🔴 |
| 9 | 2026-12-23 → 2026-12-30 | P17 判負 handoff 處理（docs/04 §3） | 傳輸核三路全封, K=δ 唯一相容 ⟹ 連續化唔可以由傳輸核提供, 必須由譜密度/度量層; Q1 範圍收窄 (傳輸核已封); Q2 判負 (ΛCDM 曲率無 IDCM 成分); Q3 否證 (S5 + P17 路線①); state 維持 partial, 解閘 = 譜密度/度量層 |
| 10 | 2026-12-30 | O83 handoff ×3 處理（docs/05; script 18 13/13） | ★「44 奇模扇區=同一扇區?」核答: 唔係 — O256 44 模態=週期扇區 γ=4sin²(nπ/88) n=1..44, O83 A3′ 反週期 γ=4sin²((2k+1)π/176) k=0..43; 互斥 (even vs odd mod176, 0 collisions), union=176-ring 全譜=2N_d=88; TT 7 峰 0/7≡22 mod44; O83 ℓ=44n 對 TT 峰 1/7; 43.8% 未兌現全在週期扇區; 採納 O83 A6 度量層封 (ℓ(ℓ+1)/2π 零自由度) ⟹ 解閘收窄: 剩譜密度/連續化; A5 全ℓ包絡 O256 側已判負 |
| 11 | 2026-12-30 | 殘留攻堅 Q1 (script 19, 11/11) + O83 19:16/19:17 兩條 handoff 處理（docs/06） | A3′ ℓ 對映作 γ→ℓ 密度映射 ✗ 排除: ① ℓ<220 有 4 模 (n=1..4 → 44..176, ΣG 45.1%) vs O83「0 模」; ② rung-law 峰模 q_m={5,12,18,23,25,30,32}≠1..7 (ΣG 11.3% vs 56.2%); ③ 平權重 λ(1418)=2758 vs 308 (8.9×); ④ 88 格=ℓ=22k, G 統一 1/(4sin(πℓ/3872)); O83 兩 ℓ 約定 (rung-law vs A3′ ℓ=44n) 互斥待澄清; Q1 仍🔴 |
| 12 | 2026-12-30 | 第二輪全鏈審計 (script 20, 44/44) + 四件套同步（docs/07） | 全跑 scripts 01-20 無 Traceback (exit=1×8 全設計上 FAIL); 17 48/48, 18 13/13, 19 11/11, 20 44/44; 引文核 (P3 docs16/10, P17 docs07, O83 docs09/08) 全 token 中; docs/01 §S1 index caveat 註 + docs/02 S6/S7 🔴 cross-ref; README.md + problem_start.md 新建; SESSION_START §六 現況; register 待承接 0 |
| 13 | 2026-12-30 | O83 19:53 兩條 handoff（回應 19:31 receipt）→ docs/06 §7 | ① O83 撤回「ℓ<220 零功率」qualify 為 T(偶)扇區; 奇模 ℓ<220 5 模 (22..198) vs 我週期 4 模 (44..176) — 唔同扇區一致; ② ℓ 約定澄清: 週期 ℓ=44n / 反週期 ℓ=44(n+½); 我用週期約定 ✓; ③ G 歸一化: 我 45.1%=週期 4/44; O83 anti 5/44=59.7% 覆算 ✓; 88-mode 5/88=33.7% vs 29.9% 待示; ④ ℓ≤7 兩扇區 0 模; 待承接 2→0 |

> ⚠️ **索引註記 (2026-12-30)**: #2 之 S1「7 峰 56.2%／背景 43.8%」有 index 約定 caveat（n=1..7 vs rung-law q_m → 11.3%，見 docs/01 更正註 / docs/06 §2）；#3/#8 之 S6/S7 已降 🔴（見 docs/04）。

## 八、相關文件

```
- O202 docs/06_verdict_and_delivery.md — R6 譜包絡 C_ℓ 連續形式缺口 (本 O 核心來源)
- O180 docs/02_projection_kernel.md — γ→ℓ 密度投影核 (Q3 候選單元)
- O48 docs/02_q1_ell_D_mechanism.md — ℓ>1409 缺口定義源頭
- O214 docs/08_full_spectrum.md + final_result.md — CAMB 前向承托 (唔係本 O 目標)
- P3 main_problems/p3_cmb_cl/docs/09_highl_tail_transfer.md — 兩輪攻堅全部詳細記錄
- P3 高ℓ尾 scripts/09..20 + logs — 攻堅原始輸出
- O241 docs/10_r10_high_ell_run.md — 9055 層級1 唯一合法用途
- docs/04_handoff_adjudication.md — P3 R17 / P17 判負 handoff 處理 (2026-12-30): S6/S7 降 🔴; Q1 收窄
- docs/05_handoff_o83_20261230.md — O83 handoff ×3 處理 (2026-12-30): 44 奇模扇區核查 (13/13); A6 度量層封
- docs/06_handoff_o83_q1_ellmap_test.md — 殘留 Q1 攻堅: A3′ ℓ 對映核驗 (script 19, 11/11): ✗ 排除; O83 兩 ℓ 約定互斥
- docs/07_audit_round2.md — 第二輪全鏈審計 (script 20, 44/44 PASS); 四件套同步 (README/problem_start/SESSION_START §六)
- P3 docs/16_r17_lambda_ladder_verdict.md — R17 λ(ℓ) 階梯判決 (λ 階梯 = ΛCDM 曲率)
- P3 docs/10_r13_microband_pr4.md — R13 1ℓ 格 PR4 微帶檢驗 (S5 否證強化)
- P17 docs/07_verdict_and_rerouting.md — P17 傳輸層判負 (K=δ; 缺口歸 O256/度量層)
```