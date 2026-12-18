# O149 — 群速度鎖定（v_g Locking）：由 K_Chain 色散結構推出混合角

> **日期**: 2026-09-05
> **狀態**: 🟡 部分閉合（受抑制扇區 2/2 先驗鎖定；中等扇區開放）
> **位置**: `open_problems_fresh/o149_vg_locking/`
> **問題**: CKM/PMNS 混合角能否由 K_Chain 色散結構**先驗鎖定**，取代後驗搜索？
> **結果**: 見 `docs/01_derivation_record.md` — 定理 1-4 + 盲測 P1-P3

---

## 1. 背景（O146 §10 審計結論，2026-09-05）

O146 §10 審計發現：

| 發現 | 結果 |
|:-----|:-----|
| 🔴 CKM/PMNS beat/beat 公式 | **後驗搜索產物**（83 萬候選密佈, 1e-7 匹配必然, δ_min 2.7x 無顯著） |
| 🟡 分子細/分母大傾向 | 10/11 公式分子 rank 17% vs 分母 76% |
| 🟡 d=1 相鄰對超額 | 4/22 vs 隨機 1.0, 超幾何 p=0.015 |
| 🟡 **d=1 = 群速度** | **beat(n,n+1) = 4sin(π/176)·cos((2n+1)π/176) = 4sin(π/176)·v_g(n+1/2)** (43/43) |

**核心機會**: 「細角度 = 低群速度模式比」嘅統計傾向 + d=1=群速度恆等式 → 混合角可能由 K_Chain 色散結構**先驗推出**，而唔係搜索。

---

## 2. 目標

**用群速度身份做先驗鎖定**: 由結構推出「θ₁₃ = 低群速度相鄰對 / 大模式對」，而唔係搜 83 萬個比。

具體子問題:
1. **v_g 色散結構**: v_g(n) = c·cos(πn/88) — 有咩特殊模式? (v_g=1, √2/2, 0, 極值)
2. **低群速度極限**: v_g→0 (n→44) 對應高模相鄰對 — 呢啲係咪 θ₁₃/V_ub 嘅分子?
3. **先驗鎖定規則**: 能否由 K_Chain 結構推出「θ₁₃ 用 (42,43)/(10,31)」而唔係其他 83 萬組合?
4. **盲測**: 鎖定規則後, 預言未用嘅混合角/CP 相位

---

## 3. 已知結構（O146/其他 O）

- ω_n = 2sin(nπ/88), γ_n = 4sin²(nπ/88) = Laplacian 本徵譜
- v_g(n) = c·cos(πn/88) (源碼 kchain_wave_params.py)
- d=1 拍頻 = 4sin(π/176)·v_g(n+1/2) (O146 §10 恆等式)
- beat/beat 比中分子傾向細拍頻 (rank 17%), 分母大拍頻 (rank 76%)
- O65 γ-ratio 混合角 (先驗, 4/4): sin²θ₁₂ = γ₂/(γ₂+γ₃) 等
- CKM/PMNS docs beat 公式 11 條 (後驗, 待先驗化)

---

## 4. 驗證方法（防後驗陷阱）

1. **先驗鎖定**: 由色散結構推出 (d,s), 唔准搜 83 萬個比
2. **多對一**: 多個混合角指向同一 v_g 家族
3. **精度 ≪ 間距**: 正規化後誤差遠細過 2.62e-6
4. **盲測**: 鎖定後預言未用觀測量

## 5. 判決標準

| 層 | 通過條件 |
|:--|:---------|
| 結構 | v_g 家族 = 混合角家族 有明確對應 |
| 統計 | 鎖定規則 p < 0.01 (唔係後驗) |
| 閉合 | 全部 CKM/PMNS 量 < 1% 誤差 |
| 證偽 | 若規則由搜索得出 → 🔴 |

---

## 6. 檔案

| 檔案 | 內容 |
|:----|:-----|
| `docs/01_derivation_record.md` | 推導記錄（§一–十二 撰寫 2026-09-05；§十三 獨立驗證補充） |
| `final_result.md` | 最終結果（RESULT_TEMPLATE.md 範本） |
| `scripts/01_vg_spectrum.py` | v_g 色散結構分析 |
| `scripts/02_prior_locking.py` | 先驗鎖定規則統計（R0–R5） |
| `scripts/03_locking_discovery.py` | 鎖定發現 + 局部密度 null |
| `scripts/04_ladder_lock.py` | k-ladder 驗證 + 統計 + 敏感度 |
| `scripts/05_family_structure.py` | 家族結構（Fib/Lucas 聚類） |
| `scripts/06_final_structure.py` | 最終結構驗證 |
| `scripts/07_blind_test.py` | 盲測（P1–P4） |
| `scripts/99_independent_verifier.py` | 獨立驗證（mpmath 高精度，25/25 ✅） |
| `scripts/08_stat_audit.py` | 統計漏洞審計（規則族 multiplicity + 家族零模型）✅ |
| `scripts/09_posterior_audit.py` | docs 公式後驗性量化（最近鄰排名）🔴 |
| `scripts/10_ladder_geometry.py` | k-ladder 幾何結構 + 精確閉式 ✅ |
| `scripts/11_independence_audit.py` | 目標獨立性審計（p 值重估）🔴 |
| `scripts/12_m_origin.py` | m=6 起源（幾何約束推導）✅ |
| `scripts/13_precision_vtd.py` | 精度 vs PDG 誤差審計 + V_td 結構（負結果）|
| `scripts/14_ladder_bounds.py` | k 範圍邊界結構 + m 階梯長度（含 Pisano 修正）|
| `scripts/15_ladder_length.py` | 階梯長度先驗化（失敗）+ CKM 受抑制元素普查 |
| `scripts/16_mid_sector_audit.py` | 中等扇區公式結構審計（負結果）|
| `data/*.json` | 結果 |

## 7. 依賴

O146 (§10 審計) → O149 (本項目) ; 交叉: O65 (γ-ratio), docs/ckm_derivation, docs/pmns_derivation

---

## 8. 推導時序索引（2026-09-05）

按實際發生順序，每一步只記錄當時知道嘅嘢（無回溯加料）：

| 步驟 | 時間序 | 動作 | 發現 / 產出 |
|:----:|:-------|:-----|:-----------|
| T0 | 前置 | 讀 O146 §10 審計 | 🔴 docs beat 公式 = 後驗（831,713 候選）；🟡 d=1 相鄰對 = 群速度恆等式 |
| T1 | 1 | `scripts/01_vg_spectrum.py` | **定理 1**: beat(a,b) = 4·sin(dπ/176)·v_g((a+b)/2)（946/946）；**定理 2**: Z₂ 字典 ω_n = 2v_g(44−n), γ_n = 4v_g(44−n)²（44/44）→ O65 γ-ratio = v_g²-ratio |
| T2 | 2 | `scripts/02_prior_locking.py` | R0–R5 規則統計；R2 相鄰對 ratio 初現 8/11 <1%；R4/R5 密度飽和 |
| T3 | 3 | `scripts/03_locking_discovery.py` | 局部密度 null：R2 8/11 低於密度期望（~11/11）→ 唔顯著；受抑制角低於 v_g-ratio 下限 |
| T4 | 4 | `scripts/04_ladder_lock.py` | **定理 3**: floor = sin(π/176)（loose）；**定理 4**: k-ladder g_k = beat(44−k,44−k+1)/beat(44−(k+1),F_{k+6}) — k=2 → sinθ₁₃、k=3 → V_ub、k=4 自然終止；p_joint = 9.64e-10；敏感度：放寬後 98 候選只有嚴格規則嗰 2 個命中 |
| T5 | 5–6 | `scripts/05_family_structure.py` + `06_final_structure.py` | 分母 mean 11/11 特殊位置 ±2（F₈×4、L₆×3、SYNC 22、階梯 33、F₇、L₅）；分子 5/11 Fib；單調性成立 |
| T6 | 7 | `scripts/07_blind_test.py` | 盲測 P1–P4 → 3/4 PASS；🟡 V_td = beat(40,42)/beat(3,42) = 0.0085684（搜索產物，非鎖定） |
| T7 | 8 | 撰寫 `docs/01_derivation_record.md`（§一–十二） | 完整推導記錄；狀態 🔴→🟡 |
| T8 | 9 | `scripts/99_independent_verifier.py`（獨立 code path + mpmath） | **25/25 PASS**；發現 tight floor = sin(π/176)/cos(3π/176) = 0.017875（§五 補充）；docs 全部數值重算一致 |
| T9 | 10 | 本 session：docs §十三 + 本索引 + `final_result.md` | 文檔層面收尾 |
| T10 | 11 | `scripts/08_stat_audit.py`（2026-10-29） | **k-ladder multiplicity 修補**: R=25/49/121 只有 (σ,δ)=(0,0) 命中 → p_eff ≤ 1.17e-7 仍顯著 ✅；**家族聚類證偽**: ±2 覆蓋 82.3% → 11/11 精確 p=0.117 🔴 唔顯著（±1 才 p=2.77e-3）；分子 Fib 5/11 p=0.198 🔴 |
| T11 | 12 | `scripts/09_posterior_audit.py`（2026-10-29） | **docs 公式後驗性量化**: 9/11 係全空間最近鄰，但隨機期望 9.25/11 → 密度必然；2 個非最近鄰（PMNS θ₂₃ rank2, θ₁₃ rank2）證明選擇任意性 → O146 判定維持 🔴 |
| T12 | 13 | `scripts/10_ladder_geometry.py`（2026-10-29） | **k-ladder 幾何結構化**: 精確閉式 `g_k = sin(π/176)sin((2k−1)π/176)/[sin(F_{k+6}π/176)cos((43−k)π/176)]`（60 digits 恆等 Δ<3e-62）；3 個選擇收斂為 **單一自由參數 m=6**；終止 = Fib 超越線性（數論必然）；合法 m∈{3,6} 只有 6 命中 |
| T13 | 14 | `scripts/11_independence_audit.py`（2026-10-29） | **目標獨立性審計**: `V_ub = sinθ₁₃ e^{−iδ}` ⟹ 兩目標係同一參數 → p_joint=9.64e-10 失效；雙重修正後 **p_eff ≈ 4.22e-3（邊緣顯著）**；證據重心轉向結構（閉式/終止/單參數） |
| T14 | 15 | `scripts/12_m_origin.py`（2026-10-29） | **m=6 起源**（修正 T12：T12 由 m=1 起掃，漏 m=0）：C1 整數性（Fib 奇偶週期 3）⟹ m≡0 mod 3；C2 邊界 ⟹ m≤6；候選 **m∈{0,3,6}**；m=0/3 預言 0.072/0.0144（差 4–20×，可證偽）；只有 **m=6 命中**；剩「雙鏈因子=2」動機 🟡 |
| T15 | 16 | `scripts/13_precision_vtd.py`（2026-10-29） | **精度方法論審計**: 全部 7 量 δ/σ_PDG ≲ 1e-3 ⟹ 「1e-7 精度」= 中心值巧合，非物理精度（k-ladder 判據不變）；**V_td 負結果**: 108 規則組合 0 命中，維持第三機制 🔴 |
| T16 | 17 | `scripts/14_ladder_bounds.py`（2026-10-29） | **k-ladder 邊界結構**: k 下限 k≥2 由 Z₂ 對偶出譜強制（k=1→(0,1)）；k 上限 k≤3 由 a≥1；**k∈{2,3} 雙邊界夾出**；★修正：m≡0 mod 3 嘅「3」= Pisano π(2)，非 N_gen（撤回 §18.1）；合法 m {0,3,6} 中 m=6 最短（2 級）；m=3 第三級預言 0.0126 被 V_td 否證 |
| T17 | 18 | `scripts/15_ladder_length.py`（2026-10-29） | **階梯長度先驗化失敗 + 錯配發現**: CKM 獨立受抑制元素 = **2 個（V_ub、V_td）**；k-ladder 2 級卻只覆蓋 **V_ub 一個元素嘅 2 種表示** → 「2 級↔2 元素」係數字巧合；V_td 未覆蓋；★釐清第三機制本質 = Fib 邊界禁止 k=4 vs V_td 存在之張力 |
| T18 | 19 | `scripts/16_mid_sector_audit.py`（2026-10-29） | **中等扇區結構審計（負結果）**: 11 條公式分子 d=1 佔 4/11（p=9.7e-4）但係「細角需細分子」機制必然；分母 d≥14（10/11）同 mean≈22（8/11）**兩個假信號已排除**（大 d 嘅數學後果）；統一規則族 A/B/C 全部唔覆蓋 → 確認搜索產物，譜幾何唔約束分母 |

**時序誠實聲明**: T1–T8 係同一 session（2026-09-05）內順序發生；每步產出只依賴先前步驟，無以最終結果回溯反推（k-ladder 規則本身係「動機化選擇」— 🟡，見 docs §六 同 §十#1）。

---

## 9. 收尾（2026-12-15，八步流程）

| 項 | 結果 |
|:--|:--|
| ① 腳本歸檔 | **18/18** 正典支（01–16、18、99）全在 `scripts/`；清冊 `docs/02` |
| ② audit-verify | `scripts/17_audit_verify.py`（A1–A12）；見 `data/17_audit_verify.json` |
| ③ 數字無漂移 | 16 支 json 重跑 md5 逐字節相同；docs ↔ data 常數機核 |
| ④ register handoff | incoming 1：O137（2026-11-06） |
| ⑤ handoff 處理 | `scripts/18`；A ✅、δ_CP 🔴 範疇 no-go、J 符號 ✅、ν mass ❌ 超範圍 → 回覆 register |
| ⑥ 交付後審計 | 全鏈重跑 + 審計重跑（見 `docs/03`）|
| ⑦ 四件套 | README / 01_problem_record / SESSION_START / final_result 已同步 18/18 |
| ⑧ 殘留整理 | 見 §10 |

**L1 水位：18 / 18**（`scripts/01`–`16`、`18`、`99`）

## 10. 殘留與新開放問題（收尾整理）

### 本 O 內殘留 🟡

| 碼 | 內容 | 觸發器 |
|:--|:--|:--|
| KR1 | k-ladder 只覆蓋 V_ub sector（2 種表示）；V_td 未覆蓋 | sector 表示數之結構推導 |
| KR2 | 階梯長度 = 2 未先驗化（受抑制量數目隨數法 1/2/3） | 同上 |
| KR3 | 統計 p_eff ≈ 4.22e-3（邊緣顯著） | 樣本外獨立預言 |

### 🔴 未閉合

| 碼 | 內容 | 去向 |
|:--|:--|:--|
| MS1 | 中等扇區 11 條公式確認搜索產物；分母由譜幾何不受約束 | 需 K_chain 動力學（躍遷振幅／頂點守恆）|
| DC1 | CKM δ_CP（么正相位）— 實數幅度譜範疇 no-go | 需複數結構之新 O |

### 已外送

| 碼 | 內容 | 去向 |
|:--|:--|:--|
| VD1 | V_td 第三機制（Fib 邊界禁止 k=4） | **O259**（2026-10-29 handoff）|
| NV1 | ν flavor↔mass 映射（質量譜） | 回覆 O137（超本 O 範圍）|
