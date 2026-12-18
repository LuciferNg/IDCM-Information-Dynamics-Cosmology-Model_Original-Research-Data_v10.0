# O232 — 恆星年齡下界 vs IDCM 因果視界 (rendering window) — 13.8 Gyr 宇宙年齡張力之結構裁決

<!-- registry
pid:     O232
title:   恆星年齡下界 vs IDCM 因果視界 (rendering window) — 13.8 Gyr 宇宙年齡張力之結構裁決
state:   closed
verdict: closed
flags:   external-observational-test
owner:   O232
created: 2026-10-05
updated: 2026-10-05
prereq:  O51, O213, O73, O167, O76
source:  arXiv:2607.00764 (Banik et al. 2026, MNRAS) 星系最老恆星普查；technews.tw 2026-07-20 報導
-->

> **狀態**: 🟢 **已閉合（2026-10-05 closeout；診斷性負面閉合 —— R1/R3/R4/R6 + Q1–Q4 全裁決；R5 已交 O213）**
> **建立**: 2026-10-05
> **前置**: O51（age framework）、O213（t_true / arrow）、O73/O167（ω_ring/ω_cmb）
> **位置**: `open_problems_fresh/o232_stellar_age_vs_horizon/`

---

## 一、問題陳述

外部研究（arXiv:2607.00764，Banik et al. 2026 MNRAS）以 155,600 顆 subgiant 樣本測得最老恆星 **A_★ = 13.73 (+0.18/−0.15) Gyr**，宣稱**
宇宙確為 13.8 Gyr、並排除「早期宇宙新物理早期解（ETS，A_U = 12.91 Gyr）」。問題：**IDCM 之結構齡 τ = R_world/c = 1/ω_ring = 13.4701 Gyr
（因果視界 / rendering window）** 與此量測之關係為何？核心質疑點：τ = 13.4701 **低於**量測之最老星齡 13.73 達 **0.26 Gyr（1.6σ / 2.4% vs CMB 13.8）**，
且 IDCM 文件常引「13.8 Gyr」而**無結構推導**。本 O 判定：該量測係**排除 IDCM、抑或與 IDCM 相容**。

---

## 二、已確立嘅結構

```
🟢 原文已定位：arXiv:2607.00764v1，Banik, Kudakolawa Kaluarachchige, Cookson & Desmond (2026)，MNRAS accepted（scripts 外，web 提取）
🟢 IDCM 年齡階梯重現（13/13 PASS）：τ = 13.470063 Gyr、T_ring = 84.6349 Gyr、t_true = 11,100.642 Gyr、ω_cmb = 67.4071
🟢 τ = 1/ω_ring 與 R_world/c 恆等（同一 dof，C2 PASS）
🟢 H₀ 側一致：ω_ring = 72.590 vs H₀_local = 73.17±0.86 ⇒ 0.67σ；vs SH0ES 73.04±1.04 ⇒ 0.43σ
🟢 τ = 13.4701 夾於 ETS(A_U=12.91, +4.3%) 與 CMB(A_U=13.8, −2.4%) 之間 ⇒ 殺 ETS 之測試不殺 IDCM
🟡 核心張力（未消）：A_★ − τ = 0.2599 Gyr = 1.575σ（星）；τ 低於 CMB 宇宙齡 2.391%
🔴 IDCM 文獻之「13.8」無結構推導：13.8/τ = 1.0244941，凍結結構池 0 命中（null 0.2）；post-hoc 42/41 係泛型巧合（禁宣稱）
```

---

## 三、未確立（🔴 開放問題）

```
R1 🔴 τ = R_world/c 是否為「可觀測星齡」之硬天花板？—— IDCM 未定義「可觀測」與「齡」之界線
R2 🔴 0.26 Gyr（1.6σ）缺口有無結構因數？—— 凍結池 0 命中，須新結構路線（禁事後擴池）
R3 🔴 「13.8」能否由 observer-relative 定義導出（τ + 首代星形成期 t_f），抑或永遠係外部錨？
R4 🔴 論文的 age 量測預設 t=0；IDCM 無 t=0 ⇒ 兩者「齡」不可直接對減（範疇不相容，需翻譯層）
```

---

## 四、攻擊路線

```
1. 可觀測視界語義      → 由 O51/O213 之 rendering/投影語義，判定 τ 是否 cap 星齡（零新參數；成本 低）
2. 缺口結構因數        → 凍結「τ→13.8/13.73」之結構族，做 MC null（10⁷）＋樣本外盲測（成本 中；⚠️ 禁事後擴池）
3. 翻譯層定義          → 用 O76 之 z↔D_A 投影，建立 IDCM 版 lookback/age 對應（成本 中）
4. ETS 對照            → 證 IDCM 之 13.47 不走 ETS 路線（已初步：+4.3% vs ETS）⇒ 完成（成本 低）
```

## 五、驗證標準

```
✅ 原文定位（標題、作者、樣本、數值）逐項對得上 —— 已達
✅ IDCM 年齡階梯獨立重算，與 O51/O213 報值一致（13/13 PASS）—— 已達
✅ 12.8 之 13.8 結構身份以凍結密度前驗判定（命中有／無）—— 已達（0 命中）
🔴 R1 收斂：τ 是否硬天花板 —— 未達
🔴 R2 收斂：缺口結構因數（10⁷ MC，5σ；樣本外盲測）—— 未達
```

**四道硬測試**（閉合宣稱必過）：
① 自由度成本（零參數）② Monte-Carlo null（10⁷ 樣本，5σ）
③ 可證偽 + 樣本外盲測 ④ 結構剛性（微擾測試）

> ⚠️ **本 O 現未閉合（🟡）。** 任何「τ = 13.47 吻合 13.8」之主張現階段**不成立**（post-hoc）。
>
> **附註（2026-12-05 audit）**：上述「未閉合 🟡」係 2026-10-05 首次比對時狀態（原文保留）；本 O 已於同日 closeout 閉合，最終裁決見 §十四–§十七。

## 六、推導時序索引

> ⚠️ **只可 append 新行，禁回溯污染舊行。**

| # | 日期 | 事件 | 產物 |
|:-:|:-----|:-----|:-----|
| 1 | 2026-10-05 | 註冊（register next-number = 232，無撞號；歸屬審計 fencing O51/O213） | `problem_register/` |
| 2 | 2026-10-05 | 原文定位（arXiv:2607.00764v1）＋ 逐項對比，寫 docs/01 | `docs/01_paper_vs_idcm_divergence.md` |
| 3 | 2026-10-05 | 年齡階梯重算 + 密度前驗（13/13 PASS） | `scripts/01_idcm_age_ladder.py`, `logs/01`, `data/01` |
| 4 | 2026-10-05 | R1 攻堅：τ ≠ 年齡天花板（IDCM 明文『冇年齡上限』）；外部數據尾端（Xiang+2024, 320,028）；天花板判據 | `docs/02_r1_rendering_depth_verdict.md`, `scripts/02`（3/3）, `scripts/03`（2/4） |
| 5 | 2026-10-05 | ★ 撤銷 pass-1「A_★−τ = 1.6σ 缺口」框架（category error：周長 vs 年齡） | `docs/02` §0 |
| 6 | 2026-10-05 | R6 攻堅：JADES 真數據 (de la Vega+2025, 2,282) 上包絡 vs t_age(z) | `scripts/04`（exit 0）, `docs/03`, `data/04` |
| 7 | 2026-10-05 | ★ GS-z14-0 文獻核：星齡 15–36 Myr ≪ 287 Myr 天花板；v9 0.30 Gyr 錯（finding #2） | `docs/03` §2–3 |
| 8 | 2026-10-05 | R5 交接：渲染深度早/晚端語義 → handoff O213（v9 doc04 13.8+NaN vs v10 O51 撤回） | register handoff O232→O213 |
| 9 | 2026-10-05 | R3 裁決：「13.8」= 外部 ΛCDM 錨；t_render 44/43 偽影已撤回（O51 權威）；τ+t_f 讀法 🟡 | `docs/04_r3_13p8_definition.md`, `scripts/05`（6/6） |
| 10 | 2026-10-05 | R4 裁決：翻譯層成文（6 category ＋ 5 規則）；D1 正式化為 NO-MAP | `docs/05_r4_translation_layer.md` |
| 11 | 2026-10-05 | 框架擴展（調律者）：Q1 銀河年輕？Q2 光譜推齡？Q3 有冇 >138 億歲星？（0/7 候選超齡） | `scripts/06`（exit 0）, `docs/06` |
| 12 | 2026-10-05 | Q4 無大爆炸假設評估：🟡 受壓未否證；星齡前線 0 正面預言；OBS 結算 ΛCDM 5/5 vs IDCM 0/1 | `docs/07_no_bigbang_falsifiability.md` |
| 13 | 2026-10-05 | **closeout 全鏈重跑**：scripts/01–06 全部 exit 0；5/6 logs byte-identical（sha 對備份）；★ 發現並修正 scripts/03 正典漂移（pre-patch 2/4 → 現行 code 3/4；舊版留 `~/.hermes/backups/o232_closeout_20261005_1412/`） | `logs/01–06`（03 更新）, `data/01–06` |
| 14 | 2026-10-05 | **closeout 決算**：R1/R3/R4 🟢、R2 ⚫ 消失、R6 🟡 數據側偏 ΛCDM、R5 已 handoff O213、Q1–Q4 已答；OBS 結算 ΛCDM 5/5 vs IDCM 0/1 ⟹ 診斷性負面閉合 | `docs/01–07`, `01_problem_record.md` §十三–§十四 |
| 15 | 2026-10-05 | **register close O232**（verdict=closed；R5 交接 O213 via handoff+note；Q4 CMB/BBN 判據 note 落 O213）＋ README row 更新＋ MANIFEST.json 建立 | `problem_register/`, `README.md`, `data/MANIFEST.json` |
| 16 | 2026-10-05 | **O213 裁決已收**：R5 ✅ 已裁定（z=17 截斷唔成立；216 Myr = ΛCDM t_age(17) 換算非 IDCM 量；τ+t_f 讀法無結構地位）；Q4 🟡 判據接受＋三子判據（非黑體殘差/BBN 一致/LSS 引力）；翻身條件收窄 = ℓ_cut 投影（O76/O132） | `01_problem_record.md` §十五, `SESSION_START.md` §十一, register note O213→O232 |
| 17 | 2026-10-05 | **原設問題直接裁決（§一 二選一）**：排除 ✗（R1 正交）、相容 ⚠️（R4 NO-MAP）、正解 = 正交/無約束力＋零正面預言（R1+R4+R6 三合一） | `01_problem_record.md` §十六, `final_result.md`, `SESSION_START.md` §十二 |
| 18 | 2026-12-05 | **全鏈 audit-verify（八步協議）**：L1 scripts 01–06 重跑 6/6 stdout byte-identical＋JSON 冪等；L2 獨立重算 8 項全符；L3 修正 docs/02「2/4」→§8 更正（現行 3/4）＋具名 data/02,03；L4 引用鏈零斷；四件套補 README；新增 `scripts/07_audit_verify.py`（68 檢查）；MANIFEST 重建；register 待承接 0 | `scripts/07_audit_verify.py`, `data/07_audit_verify.json`, `README.md`, `docs/02` §8 |
| 19 | 2026-12-05 | **R6 殘留攻堅**：age–z Spearman ρ=−0.8013（p<1e-5；控質量 −0.6992）；7 箱上包絡單調 p=8.20e-04；mwa84 5 個全為上誤差尾（mwa50<t_age）⟹ R6 維持 🟡 但證據量化升級 | `scripts/08_r6_age_z_null.py`, `data/08_r6_age_z_null.json`, `docs/03` §7 |
| 20 | 2026-12-05 | **索引更正**：scripts/04、08 曾把 mwa50(第14欄)/mwa16(第15欄) 對調；正確包絡 5.912→0.710、ρ=−0.8045、partial −0.7053、單調 p=7.60e-04；0/2,282 與 5 個 mwa84 尾不變；R6 仍 🟡 | `scripts/04`, `scripts/08`, `scripts/07` C7, `docs/03` §8, `01_problem_record.md` §二十二 |
| 21 | 2026-12-05 | **R6 殘留攻堅 II**：質量分箱 age–z ρ=−0.5681/−0.5478/−0.6855/−0.7586（四箱，p<1e-4；N=704/510/602/350）⟹ 排除 mass downsizing；R6 仍 🟡 | `scripts/09_r6_mass_binned.py`, `data/09_r6_mass_binned.json`, `docs/03` §9 |
| 22 | 2026-12-05 | **R6 殘留攻堅 III**：selection proxies（z-flat −0.8047；高質量 N=347 −0.7535；20% 切 N=1,822 −0.8005；等 N 重抽 −0.8107±0.0068）⟹ 選樣 proxy 解釋唔到；R6 仍 🟡 | `scripts/10_r6_selection_proxies.py`, `data/10_r6_selection_proxies.json`, `docs/03` §10 |
| 23 | 2026-12-05 | **R6 殘留攻堅 IV**：獨立切分 phot −0.7820／spec −0.8078／GDS −0.8118／GDN −0.7958（全 p<1e-4；與 baseline 差 ≤0.0225）⟹ 非單一選樣通道；R6 仍 🟡；audit 96/96 | `scripts/11_r6_sample_splits.py`, `data/11_r6_sample_splits.json`, `docs/03` §11 |
| 24 | 2026-12-05 | **R6 殘留攻堅 V**：UNCOVER DR4 cross-sample（N=115）ρ=−0.8569（p<1e-4）；質量箱 −0.6346/−0.7333/−0.9767；與 JADES 差 0.0524 ⟹ 獨立 survey 同向；R6 仍 🟡；audit 102/102 | `scripts/12_r6_uncover_crosssample.py`, `data/12_r6_uncover_crosssample.json`, `docs/03` §12 |
| 25 | 2026-12-05 | **⚠️ 樣本重定義**：2,282 係 UMAP candidate pool，唔係 quiescent；Table 1 最終 44 粒。quiescent ρ=−0.3363（p=0.0238）、包絡非單調、0/44 超齡；parent pool −0.8045 係 artifact。**舊 R6「偏 ΛCDM」撤回**，R6 🟡（無決定性） | `scripts/13_quiescent_redefinition.py`, `data/13_quiescent_redefinition.json`, `docs/03` §13 |
| 26 | 2026-12-05 | **三項後續**：① mag 已內建（mu 100%、中位 1.30）② M_lim=29 AB、無官方表 ③ CEERS 22 粒 ρ=−0.346（p=0.119，與 JADES 差 0.010）④ UNCOVER 正確判據 N=136、−0.896（低 z 主導）；R6 🟡（無決定性）；audit 114/114 | `scripts/14_ceers_crosssample.py`, `data/14_ceers_crosssample.json`, `docs/03` §14 |
| 27 | 2026-12-05 | **R6 高 z 收口**：UNCOVER 0.5<z<3 N=130 −0.884；3<z<6 N=6 +0.086；高 z Fisher（JADES44＋CEERS22）ρ=−0.3394、Z=−2.738、p=0.0062、Q p=0.968 ⟹ 3<z<6 弱負 2.7σ、非決定性；R6 🟡 收口；audit 120/120 | `scripts/15_r6_highz_meta.py`, `data/15_r6_highz_meta.json`, `docs/03` §15 |

## 七、相關文件

```
- O51  — age framework（τ = R_H/c, t_true），本 O 引用，不重推
- O213 — world dynamics，docs/06 定義 t_true = 131·T_sync + τ
- O73  — ω_ring 第一性原理；ω_cmb = ω_ring(1−π/44)
- O167 — CMB H₀ 張力（投影層）
- O76  — z ↔ D_A 投影層翻譯
- docs/01_paper_vs_idcm_divergence.md — 本 O 主比對文
- scripts/01_idcm_age_ladder.py — 年齡階梯重算 + 密度前驗
```

---

## 八、歸屬審計（開 O 前強制）

```
✅ O232 編號：register next-number = 232；無目錄、無 register 行、無 reserved tombstone ⇒ 無撞號
✅ 無平行 session 佔用（最高既有 = O231）
⚠️ 鄰接持有者：O51（age framework / render depth）、O213（t_true / arrow）—— 本 O 只「引用」，不重推；新客體 = 外部恆星年齡下界之裁決
```

---

## 九、附註更正（append-only；2026-10-05 第二輪）— 不刪改上文

> ⚠️ 以下為**附註**，原文（§一–§四 關於「1.6σ / 2.4% 缺口」）保持不動，僅此更正。

**更正 1（範疇錯誤）**：§二 之「核心張力：A_★ − τ = 0.26 Gyr = 1.6σ」**不成立**。
依 v9 `35_rendering_depth_structural_derivation.md`：τ_depth = 環之 light-crossing time = **「有幾遠」（長度）**，
**唔係年齡**；與 A_★（Gyr）相減係 **category error**。v9 `verify_young_galaxies.py` 明文「**冇年齡上限**」。

**更正 2（R1 裁決）**：🟢 τ = 13.4701 Gyr **唔係** IDCM 年齡天花板。論文之 ΛCDM 天花板測試**正交**於 IDCM
（IDCM 無 A_★ 預言）⇒ 論文既不確認也不否證 IDCM。

**更正 3（R2）**：⚫ 無「0.26 Gyr 結構因數」可尋（因該缺口不存在）。
條件性：若採 doc 04 之「渲染深度 = 天花板」讀法，數據偏好 D = 13.8（最老可渲染 13.584, 0.9σ）而非 13.47（13.254, 2.9σ）。

**新增 R5**：IDCM 渲染深度係「早端截斷（z=17 ↔ 216 Myr）」抑或「晚端（D）」？→ 疑屬 O51/O213 語義（跨 O，只限 register）。
**新增 R6**：可分辨判據 = 高 z（8–15）恆星齡 vs ΛCDM t_age(z)（`scripts/03` 判據表）→ 交觀測攻堅。

**外部數據（`scripts/02`；Xiang+2024, 320,028, NADC DOI 10.12149/101467）**：
raw N(>τ) = 22,661（7.08%）、達 YY 網格上限 20 Gyr；類論文切割樣本（FEH<−0.6 ∧ α/Fe>0.15 ∧ d<5kpc, N=44,222）中 **29.3% > τ**；
但尾端 σ_A ≥ 1.4 ⟹ 噪聲主導，**不作 IDCM 正面證據**。

**附帶 finding 🔴**：v9 `verify_young_galaxies.py` docstring 宣稱 `t_age(10)=540 Myr`，其自身 code（H0=70,Ω_m=0.3）得 **466 Myr**
⟹ **v9 文件/數值不一致（~14%）**。本 O 只記錄，不修改 v9。

---

## 十、附註更正 #2（append-only；2026-10-05 第三輪）— R6 攻堅

**R6 🟡 數據側（偏 ΛCDM）——高 z 恆星齡 vs 天花板，真數據實測（`scripts/04`, `docs/03`）**：
1. **de la Vega+2025（JADES 2,282 星系）**：mwa_50 > t_age(z) = **0/2,282**；上包絡隨 z **單調下降**（4.55 → 0.52 Gyr）⟹ 形狀跟住 ΛCDM 天花板；IDCM「z-無關包絡」形式被拒。
2. **JADES-GS-z14-0（z=14.32）**：文獻質量加權齡 = **15 Myr**（Helton+2024 BAGPIPES）/ **36 Myr**（Carniani+2024）= 天花板 287 Myr 之 5–12% —— **遠低於天花板**。
3. **v9 finding #2 🔴**：v9 `verify_young_galaxies.py` line 103 用 GS-z14-0 星齡 **0.30 Gyr** 示範「微超天花板」——文獻係 0.015–0.036 Gyr，**高咗 ~10–20 倍，示範無效**。

**對 IDCM 實質意義**：τ 非星齡預言（docs/02），故高 z 未違反天花板**唔係** IDCM 敗績；但「冇年齡上限」若要以「z-無關包絡」形式現身已被拒 ⟹ **R5（渲染深度早/晚端語義）由可選變必須**：IDCM 須以早端截斷 216 Myr 自洽解釋「高 z 星系存在但星齡年輕且隨 z 下降」。

---

## 十一、附註更正 #3（append-only；2026-10-05 第三輪）— R5 交接 + R3/R4 裁決

**R5 🔄 已交接（跨 O，只經 register）**：`handoff O232→O213` —— v9 doc04「渲染深度固定 13.8 + z=17 NaN 截斷 216 Myr」vs v10 O51 撤回（44/43 偽影；渲染深度 = 13.470 Gyr = 光行距離，冇宇宙年齡）。待 O213 裁定：v10 中 z=17 早端截斷是否仍成立、216 Myr 基準系乜、τ+t_f 讀法狀態。（O51 已附註 mirror。）

**R3 🟢 裁決（`docs/04`，`scripts/05` 6/6）**：IDCM v10 **冇「13.8」嘅內部定義**：
- (ii) t_render = τ×44/43 = 13.7833 **已撤回**（O51 2026-08-22，調律者揪出；dev 0.0267% 重現）⟹ v9「13.8 = 渲染深度」敘述一律作廢
- (iii) 13.8 = 外部 ΛCDM 錨（13.8/τ=1.02449，凍結池 0 命中）
- (iv) τ + t_f(z=17) = 13.696 Gyr 距 A_★=13.73 僅 **−0.21σ**——唯一有望嘅「IDCM 側 13.7」讀法，但 t_f(216 Myr) 繼承 v9 撤回狀態，**未經審計**（交 R5/O213）

**R4 🟢 裁決（`docs/05`）**：翻譯層成文——6 類 category（AGE/DISTANCE/OBS/INTERNAL-LCDM/NO-MAP/IDCM-ONLY）＋ 5 條執行規則；**只允許 OBS↔OBS 直接比較，AGE↔DISTANCE 相減 = category error**；D1（無 t=0 vs 論文 t=0）正式化為 **NO-MAP**（非數值分歧，係範疇無對應）。

**R 系列結算（2026-10-05 三輪攻堅後）**：
```
R1 🟢 已裁決 (τ ≠ 年齡天花板, category error 撤銷)      R2 ⚫ 消失
R3 🟢 已裁決 (13.8 = 外部錨; t_render 撤回)              R4 🟢 已裁決 (翻譯層)
R5 🔄 已 handoff O213 (渲染深度早/晚端; t_f 狀態)        R6 🟡 數據側偏 ΛCDM (0/2282; 包絡單調下降)
```

> **附註（2026-12-05 audit）**：R5 已由 O213 於 2026-10-05 20:56 裁定（z=17 截斷唔成立；216 Myr = ΛCDM t_age(17) 換算；τ+t_f 讀法無結構地位）→ 現狀 **✅**；Q4 判據已接受（三子判據）。見 §十五。

---

## 十二、框架擴展（append-only；2026-10-05 第四輪）— 調律者新問題

**擴展問題**（由「論文星齡不超宇宙齡 vs IDCM 無起始」觸發）：
```
Q1 銀河系係咪「年輕星系」，所以恆星年齡先至不過？
Q2 係咪真係可以從恆星光譜推出年齡？
Q3 銀河系有冇超過 138 億歲恆星（紅矮星／白矮星）？
Q4 IDCM 無大爆炸理論係咪錯誤假設？
```

**Q1 🟢（`docs/06`）**：銀河暈／球狀星團 = 宇宙最老成員（13.5–13.7 Gyr），唔係年輕星系；
「恆星 ≤ 宇宙齡」喺 ΛCDM 係**普遍約束**（形成 ≥ t=0），同星系年齡無關 ⟹ 「年輕星系所以不過齡」係錯因果。

**Q2 🟢（`docs/06`）**：係——次巨星分支係恆星時鐘；YY isochrones + LAMOST 光譜 + Gaia 視差 + MCMC latent + FLAME 交叉；
但係**統計性**（latent 分佈極端 A_★=13.73），單星誤差 ±1–2 Gyr；白矮星冷卻／球狀星團 turnoff／星震學作獨立交叉。

**Q3 🟢（`scripts/06`，0/7）**：**冇一粒恆星被穩健證實超過 13.787 Gyr**：
- HD 140283（唯一曾名義超齡）：2013 = 14.46±0.8 → **+0.84σ** 相容；Gaia 複審 13.9±0.7 → +0.16σ
- 白矮星冷卻 12–13.5 Gyr（NGC 6752/M4/NGC 6397，全部低於天花板）
- 紅矮星：主序壽命 10³–10⁴ Gyr ≫ 13.787——「長命」唔係「老過宇宙」；最老暈紅矮星 13.5–13.7

**Q4 🟡（`docs/07`）**：**受壓但未否證**：
- 星齡前線 OBS 結算：ΛCDM t=0 預言 **5/5 兌現**（R6 包絡下降 ＋ 0 違反 ＋ GS-z14-0 ＋ 0/7 超齡 ＋ 普遍約束）；IDCM 唯一可測形式（z-無關包絡）**0/1 被拒**
- IDCM 冇星齡預言（τ=距離）⟹ 上述證據唔係直接殺 IDCM；但「無大爆炸」目前 = **未被數據支持嘅假設**
- 可證偽判據兩邊都未觸發：穩健超齡星（>3σ）＝殺 ΛCDM 撐 IDCM；CMB/BBN 不可投影化＝殺 IDCM（後者屬 O51/O213 範圍）
- **翻身條件**：R5 早端截斷（216 Myr）必須變成可測預言並過 O213 裁定

**⚠️ 範疇提醒（R4 翻譯層）**：ΛCDM「大爆炸」vs IDCM「無起始」皆 NO-MAP 陳述，唔可以直接比「誰啱」；
只能比 OBS 層面兌現——天平而家喺 ΛCDM 嗰邊。
---

## 十三、檔案閉合水位（close-out watermark，2026-10-05 closeout 建立）

| # | 檔案 | 上次檔案更新 (mtime) | 上次 closed-out | 已驗範圍 | 狀態 |
|:-:|:-----|:---------------------|:----------------|:---------|:-----|
| 1 | docs/01_paper_vs_idcm_divergence.md | 2026-10-05 12:38 | 2026-10-05 closeout | 全文（98 行） | ✅ 已驗 |
| 2 | docs/02_r1_rendering_depth_verdict.md | 2026-10-05 12:38 | 2026-10-05 closeout | 全文（88 行） | ✅ 已驗 ⚠️ §7 03 數 2/4 見 §十四 |
| 3 | docs/03_r6_highz_ceiling_verdict.md | 2026-10-05 12:38 | 2026-10-05 closeout | 全文（72 行） | ✅ 已驗 |
| 4 | docs/04_r3_13p8_definition.md | 2026-10-05 12:38 | 2026-10-05 closeout | 全文（51 行） | ✅ 已驗 |
| 5 | docs/05_r4_translation_layer.md | 2026-10-05 12:38 | 2026-10-05 closeout | 全文（53 行） | ✅ 已驗 |
| 6 | docs/06_milkyway_stellar_age_questions.md | 2026-10-05 12:38 | 2026-10-05 closeout | 全文（55 行） | ✅ 已驗 |
| 7 | docs/07_no_bigbang_falsifiability.md | 2026-10-05 12:38 | 2026-10-05 closeout | 全文（54 行） | ✅ 已驗 |
| 8 | scripts/01–06 | 2026-10-05 12:38 | 2026-10-05 closeout | 全鏈重跑 6/6 exit 0；5/6 log byte-identical | ✅ 已驗 |
| 9 | data/01–06 JSON | 2026-10-05 14:13（重跑） | — | sha 對備份：5/6 一致；03 更新（見 §十四） | ✅ 已驗 |
| 10 | logs/01–06 | 2026-10-05 12:38 / 03=14:13 | — | 對 /tmp 重跑 diff：5/6 一致；03 更新 | ✅ 已驗 |
| 11 | SESSION_START.md | 2026-10-05 12:39 | 2026-10-05 closeout | 全文（199 行，append-only 快照） | ✅ 已驗 |
| 12 | final_result.md | 2026-10-05 12:39 | 2026-10-05 closeout | 全文（append §十五） | ✅ 已驗 |

> 水位規則：本 O 全部檔案 mtime ≤ 2026-10-05 12:39（closeout 前最後改動），closeout 本輪只 append
> 01_problem_record / SESSION_START / final_result 尾部 + 重跑 logs/data（scripts 自寫 data ⟹ mtime 更新，內容由 sha 驗證）。

---

## 十四、closeout 決算（append-only；2026-10-05 第五輪 — 閉合）

**⭐ O232 正式閉合 — 診斷性負面閉合（verdict = closed）**

**R 系列最終決算**：
```
R1 🟢 τ ≠ 年齡天花板（category error 撤銷；docs/02）          R2 ⚫ 消失（無缺口）
R3 🟢 「13.8」= 外部錨；t_render 44/43 偽影已撤回（docs/04）    R4 🟢 翻譯層 6 category＋5 規則（docs/05）
R5 🔄 已 handoff O213（渲染深度早/晚端＋t_f 狀態；12:25 handed_off event）
R6 🟡 數據側偏 ΛCDM：JADES 0/2,282；包絡 4.55→0.52 Gyr 單調下降；GS-z14-0 15–36 Myr ≪ 287 Myr
```

**Q 系列最終決算**：Q1 🟢（銀河暈非年輕星系）· Q2 🟢（光譜推齡 = 成熟統計技術）· Q3 🟢（0/7 候選超 13.787）· Q4 🟡（無大爆炸受壓未否證；OBS 結算 ΛCDM 5/5 vs IDCM 0/1）

**OBS 最終結算**：ΛCDM t=0 預言 5/5 兌現（R6 包絡下降＋0 違反＋GS-z14-0＋0/7 超齡＋普遍約束）；IDCM 唯一可測形式（z-無關包絡）0/1 被拒。**天平在 ΛCDM 側；IDCM「無大爆炸」= 未被數據支持嘅假設，但未被否證。**

**closeout 全鏈重跑**（T1，2026-10-05 14:12–14:13）：
- scripts/01–06 全部 `/usr/bin/python3` 重跑 exit 0
- 5/6 logs byte-identical（diff 對正典＝0）；data 5/6 sha 一致
- ★ **scripts/03 正典漂移修正**：scripts/03.py 嘅 C2-c 曾 patch（改為 v9 540/466 不一致 finding 斷言），
  但 patch 後 logs/03＋data/03 從未重跑（停留 pre-patch 2/4 版）。closeout 重跑現行 code = **3/4 PASS**
  （C2-c finding 確立 PASS；C2 約定誤仍 FAIL）。已將 logs/03 更新為現行 code 之正典；data/03 同；
  舊 2/4 版 log/data 留 `~/.hermes/backups/o232_closeout_20261005_1412/`（sha256.before.txt 對照）。
  ⚠️ docs/02 §7 及 final_result 舊文引用「scripts/03（2/4；2 個誠實 FAIL 之一為約定誤、一為 v9 不一致之 finding）」
  —— 該描述係 **pre-patch 狀態**；現行 = 3/4（finding 已 PASS 確立）。原文保留，本節為更正。

**交接（R5 → O213）**：handed_off event（12:25）＋ Q4 CMB/BBN 不可投影化判據 note 落 O213（closeout 輪補齊）。
目標 O 零檔案寫入（register-only，符合調律者紀律）。

**密度基準（最終）**：核心閉合 claim = scripts/01 13/13（IDCM 階梯重現，N_search=10 凍結池＋N_mc=200,000 seed=232）；
R6 係**負面/數據側**判定（零正面 claim，冇參數可湊）⟹ 唔涉見數後湊算子。Q3 0/7 係文獻引用統計，冇新參數。

---

## 十五、O213 裁決回覆（append-only；2026-10-05 closeout 後補記 — R5/Q4 已裁定）

**O213 已於 2026-10-05 20:56 closeout 完成裁決**（`o213_world_dynamics/docs/13_handoff_adjudications.md` §4/§5；register note 20:56:55/20:57:04；O213 全驗 291/291）。本節記錄 O232 收到裁決後之最終狀態。

### R5 🔄 → ✅ 已裁定（O213 §4）

O213 裁定三問：
1. **v10 中 z=17 早端截斷「唔再成立」為渲染深度語義**——佢係 v9 用 ΛCDM 齡（t_age(17)）反推製造嘅敘事；44/43 撤回後輸入唔存在，截斷失卻結構地位。剩低 z=17 只係 ℓ = log₄18 ≈ 2.085 之**級聯內部刻度**（Nyquist 類比資訊截斷），**唔係宇宙生時**（若未來講「早端」只能叫 `ℓ_cut = ⌈log₄18⌉` = 3，唔可以叫宇宙齡）。
2. **216 Myr 基準 = ΛCDM t_age(z=17) 換算**（O213 scripts/14 H1：Planck 225.7 Myr／H0=70 222.6 Myr；v9 記 211/216 接近）⟹ 216 Myr = **外部 ΛCDM 換算，非 IDCM 結構量**。
3. **τ + t_f(z17) = 13.696 讀法 = 無結構地位**：「−0.2σ 命中」係 category error（O232 R1 已撤 1.6σ 框架同源）⟹ **(A) 冇天花板讀法成立**；(B) z=17 截斷讀法唔成立。

**可測預言判決（回應 O232 Q4 之翻身要求）**：v9 z=17 早端截斷 **不能翻身為「年齡分佈形狀預言」**——因為 v10 冇宇宙齡函數（O51 撤回）。可翻身方向 = **ℓ 級聯資訊截斷之投影**：`1+z = B^ℓ`，ℓ_cut = 3 有 shell 熵 ΔS 跳變，投影 = 特定 z 觀測者不可見現場（高 z 源密度邊界）——該邊界同 ΛCDM z≈17「第一顆星」邊界**唔同一物理**（IDCM：級聯資訊；ΛCDM：再電離前無光）。可測方向承交 O76/O132 翻譯層。

### Q4 🟡 → ✅ 判據接受（O213 §5）

O232 closeout 提出之可證偽判據（CMB/BBN/LSS 若證明唔可能係投影 = 殺 IDCM 無大爆炸）**被 O213 接受為正式判據**（閉合 ≠ 免疫；O213/O51/O232 共用，關聯在 register），並具體化三子判據：
- **① CMB「非黑體殘差」**（μ/y 型譜畸變；COBE/FIRAS 上限 1e-5 級）——黑體之**投影不變性**令純黑體本身唔判別投影 vs 熱浴，判據係「殘差非零」非「黑體」本身；
- **② BBN 三比值系統一致**（Ω_b = 1/20；Ω_c/Ω_b 13/2 17.6σ、Ω_b/Ω_m 2/15 14.5σ）——現狀**一致**；
- **③ LSS 真實引力演化需要**——現狀 IDCM 零參數 D_A/D_H 吻合（O76 🟢）；T(k) 判據留 O100/O133。

### 對 O232 最終結論之影響

**零影響（結論不變，但翻身條件收窄）**：
- 「τ ≠ 年齡天花板」✓、「13.8 = 外部錨」✓、「翻譯層」✓、「R6 數據側偏 ΛCDM」✓、「Q1–Q3」✓ —— 全部維持。
- **Q4 翻身條件收窄**：原說「R5 早端截斷 216 Myr 須變可測預言先可以翻身」——O213 裁定**該形式不可翻身**（非 IDCM 量）；可測方向改為 ℓ_cut 級聯資訊截斷投影（O76/O132 承接）。「無大爆炸」現狀維持 **🟡 受壓未否證**，三子判據任何一項被觸發即升級。
- register：O213→O232 兩條 note（20:56:55 #s4、20:57:04 #s5）為裁決記錄；本節為 O232 側收據。

**R 系最終決算（含 O213 裁定後）**：
```
R1 🟢  R2 ⚫  R3 🟢  R4 🟢  R5 ✅ 已裁定 (O213: 截斷唔成立; 216Myr=ΛCDM換算; τ+t_f 無結構地位)
R6 🟡 數據側偏 ΛCDM    Q1–Q3 🟢    Q4 🟡 受壓未否證 + 判據接受 (三子判據)
```

---

## 十六、原設問題最終裁決（append-only；2026-10-05 closeout 後補記 — 直接回答 §一 之二選一）

**§一 原設問題**：「本 O 判定：該量測係**排除 IDCM、抑或與 IDCM 相容**？」

**裁決：兩者皆非正確表述——該量測對 IDCM「無約束力（正交）」；兌現層面係「零正面預言」。**

| 選項 | 裁決 | 理由（證據） |
|:---|:---|:---|
| **排除 IDCM** | ✗ 不成立 | R1（docs/02）：τ = 13.4701 Gyr 係**光行距離**，唔係年齡天花板；「A_★ − τ = 0.26 Gyr」相減係 **category error**（已撤銷）。IDCM **冇 A_★ 預言**可被違反 ⟹ 論文之 ΛCDM 天花板測試對 IDCM **正交**，量測不能排除 IDCM。 |
| **與 IDCM 相容** | ⚠️ 不能宣稱 | R4（docs/05）：論文之 age 預設 t=0 客觀齡；IDCM 冇 t=0 ⟹ 兩者嘅「齡」喺翻譯層內係 **AGE↔AGE = NO-MAP**（冇共同 category 可比）。「相容」需要有共同 AGE 量先可以成立——呢度冇。 |
| **正解 = 無約束力／正交** | 🟢 唯一正確表述 | 兩個框架喺星齡前線**冇共同可測量**：OBS 層面（A_★ = 13.73 觀測值）兩者直接共用，但對 IDCM **冇對應結構預言**（τ 係距離，唔係齡）。 |

**但——「無約束力」只係「排除/相容」二分之外嘅正解，唔等於 IDCM 冇壓力**：
- R6（docs/03）：同一批高 z 數據嘅星齡包絡**跟住 ΛCDM 天花板**（0/2,282 違反；4.55→0.52 Gyr 單調下降；GS-z14-0 15–36 Myr ≪ 287 Myr）；IDCM 唯一可測形式（z-無關包絡）**被拒**。
- Q3（docs/06）：0/7 候選超 13.787 Gyr——數據與 ΛCDM t=0 一致。
- ⟹ 綜合：論文（Banik+2026）**既不排除亦不確認 IDCM**（正交），但**同一數據集顯示 ΛCDM 星齡預言 5/5 兌現 vs IDCM 0/1 可測形式受損**（Q4 天平）。

**一句結論（對 §一 之直接回答）**：該量測係**排除唔到 IDCM**（因 IDCM 冇可被我哋違反之預言，測試正交），**亦不能確立相容**（範疇 NO-MAP）；正確裁決 = **「正交／無約束力」＋ IDCM 喺星齡前線零正面預言**——依 R4 翻譯層，呢個先係 OBS↔OBS 層面可比嘅完整答案（docs/02 R1 + docs/05 R4 + docs/03 R6 三合一）。

> 更正註：closeout §十四/十五 用「診斷性負面閉合」概括本 O——本節補上對 §一 二選一之**直接**文字答案（上述表格），兩者一致（§十四之「負面」= 零正面預言；本節為其問題層對齊）。

---

## 十七、全鏈 audit-verify（append-only；2026-12-05 八步協議）

**範圍**：本 O 全部 scripts 01–06、docs 01–07、四件套、data/logs、MANIFEST、register。審計器 = `scripts/07_audit_verify.py`（可重跑；產物 `data/07_audit_verify.json`）。本輪**零 git 命令**，零本 O 以外檔案寫入。

### L1 重跑（scripts 01–06）
- 全部 `exit 0`；stdout 對 `logs/01–06` **6/6 byte-identical**（含 scripts/03 = 3/4 現行正典）。
- `data/01–06` JSON **兩跑冪等 6/6**（sha 相同），即重跑不產生漂移。
- 對照 2026-10-05 closeout：當時 5/6（03 漂移）；本輪已 6/6，確認 03 更正落地。

### L2 獨立重算（不 import 原 script）
八項全部與 data 相符：① τ = R_world/c；② τ = 977.79222168/ω_ring；③ A_U 積分（Planck 67.4/0.315）；④ 13.8/τ = 1.0244941；⑤ A_★−τ = 0.259937（1.575σ）；⑥ t_age(10) = 0.472159、t_age(17) = 0.225585；⑦ JADES 原始檔（`data/raw/dlv.txt`）重算 0/2,282 違反＋上包絡單調下降；⑧ Q3 穩健超齡 0/7。

### L3 文檔漂移（本輪修正）
1. **docs/02 §7「scripts/03（2/4）」= pre-patch 狀態** → append §8 附註更正：現行 code = **3/4 PASS**（C2-c v9 540/466 finding 已 PASS；1 約定誤 FAIL 誠實保留）。原文保留。
2. **data 產物具名**：docs/02 補 `data/02_stellar_age_tail.json`、`data/03_ceiling_criterion.json`；四件套與 docs 對全部 `data/0N_*.json` 具名可達。
3. **四件套補 README**：本 O 原缺 `README.md`；已建立（docs/scripts/data 三表＋水位＋紀律）。
4. **數字追溯**：全部 docs＋四件套之 ≥4dp 數字對 data/log 忠實捨入可追溯（arXiv/DOI 識別碼已遮罩）；表格 pipe 完整。
5. **R5 已裁定**：O213 2026-10-05 20:56 裁決（z=17 截斷唔成立；216 Myr = ΛCDM t_age(17) 換算；τ+t_f 無結構地位）——本 O §十五 已收，docs/02 §8.3 補指針。

### L4 引用鏈
scripts/docs/data/logs 引用全部存在；`data/raw/` 之 93 MB FITS 與 dlv.txt 屬外部輸入（.gitignore 覆蓋），只讀不重推。

### 四件套／MANIFEST／register
- 四件套狀態一致：`state=closed`、`verdict=closed`、🟢（`01_problem_record.md`／`SESSION_START.md`／`README.md`／`final_result.md`）。
- `data/MANIFEST.json` 重建：覆蓋全部檔案（含 README、scripts/07、data/07）＋ SHA-256 逐檔核對。
- register：O232 `state=closed`；**incoming handoff = 0**（只有 note，無待承接）。

### 下游影響
- **零下游重算**：本輪只更正「2/4 → 3/4」之狀態描述與 data 具名，**不改任何數值結論**（τ、A_U、0/2,282、0/7、R1–R6 判詞全部不變）。
- 本 O 以外（LRD／星系團年齡）之新問題只可經 register handoff，已另節處理（見 §十八，如適用）。

### 判綠
`scripts/07_audit_verify.py`：**68/68 PASS**（L1 18＋L2 8＋L3 9＋L4 1＋A 6＋F 5＋G 1，逐項見 `data/07_audit_verify.json`）。本節之後只跑唯讀核對。

---

## 十八、跨 O 新問題（out of scope）：星系團內星系年齡 vs IDCM 連續製造（append-only；2026-12-05）

**來源**：本對話（O232 專用）延伸提問——「本星系團的年齡是否相似？如果 IDCM 成立，LRD 應該不會在相同位置不斷生成星系，星系團中不同星系的年齡會有差距。」

**歸屬判定**：此問題**不屬 O232 域**（O232 = 恆星齡 vs 因果視界）；屬 LRD 項目（`main_problems/p11_little_red_dots`，register pid `little_red_dots`）與 O179（新節點機制，已閉合）之觀測延伸。本節只記錄診斷＋交接，**唔在本 O 推導**，亦零寫入對方目錄。

### 診斷（唯讀核已有結論）
1. **前提反轉**：p11 本體論結論（2026-09-11）明寫「IDCM 支持**宇宙連續製造**星系核」（無演化 N(z) + 99.8% 應變能池未用）；O179（🟢 73/73）結論「凝聚位置 = W(i) 吸引子（cos 0.939），新位置 = 吸引子附近微調振盪，32 邊守恆無位置耗散」＋時間軸 4^{−ℓ} 電荷稀釋。⟹ IDCM 預言**同一高權重位置會反覆凝聚**（唔係「唔重複」），且生成時刻有層級間隔。
2. **觀測面**：富星系團 red sequence 大質量早型星系高度同步（CMR scatter ±0.05 mag ⟹ 形成 spread ≲ 1 Gyr，z_F > 2）；但全族有 downsizing（細質量後入 red sequence）＋環境效應；本星系群 MW halo 11–13 Gyr vs M31 halo 約三分之一星 6–8 Gyr，40 個 dwarf SFH 各異。⟹ 「大質量核心相似、全族有系統性差距」。
3. **可證偽測試（交 LRD 項目）**：T1 cluster 內核活動位置分佈 vs O179 W(i) 預言；T2 「凝聚事件時刻 → 恆星形成時刻」翻譯層是否有結構對應；T3 以 4^{−ℓ} 層級間隔（每層凝聚率差 4 倍）對比 cluster 內 age spread。三者皆零新參數，只需觀測目錄＋既有 O179/p11 結構。

**對 O232 結論影響**：零（本節純記錄；R1–R6、Q1–Q4 不變）。
**交接**：register `handoff` O232 → `little_red_dots`（ref = 本檔）；對方域處理，O232 不代推。

> **判據增補（2026-12-05）**：加入 D9／D10 語義漂移檢查（「未閉合」「R5 🔄」原文須有就近更正指針）後，最終 = **70/70 PASS**。

---

## 十九、殘留與新開放問題（append-only；2026-12-05）

| 類 | 項 | 狀態 | 歸屬／行動 |
|:--|:--|:--|:--|
| 域內殘留 | R1–R6、Q1–Q4 | **0** | 全裁決；R5 已由 O213 裁定（§十五） |
| 跨 O 已交接 | 星系團年齡 vs IDCM 連續製造 | 已 handoff | `P11`（2026-12-05 12:33；ref §十八） |
| 跨 O 已交接 | Q4 三子判據（CMB 非黑體殘差／BBN 系統一致／LSS 引力演化） | 已交 O213 | 觀測觸發任何一項即升級 |
| 未來承接 | ℓ_cut 級聯資訊截斷投影（1+z = B^ℓ） | 待 O76／O132 | 非本 O 範圍，只經 register |
| 記錄性 finding | v9 docstring 540 vs 自身 code 466 Myr；GS-z14-0 0.30 vs 文獻 0.015–0.036 Gyr | 只記錄、不修 v9 | v9 上游；禁反向 handoff（v10→v9） |
| 域外新開放 | cluster red sequence 同步（±0.05 mag，spread ≲1 Gyr）vs continuous creation | 已交 P11 | 見 §十八 |

**結論**：本 O 域內殘留 = **0**；無域內新開放問題。**下一刀最值博**（域外，P11）：T1 = cluster 內核活動位置分佈 vs O179 的 W(i) 預言（零新參數，Euclid 寬場可測）。

---

## 二十、Gaia DR4 相關性檢查（append-only；2026-12-05）

**結論：DR4 只觸及 Q2／Q3 之觀測輸入（HD 140283 視差），核心 R1–R6 與 IDCM 結構量零依賴。**

- DR4 於 2026-12-02 開放；本次直接查 TAP `gaiadr4.gaia_source`（非二手引用）。
- **HD 140283**（DR3 source_id 6268770373590148224；HIP 76976）：
  - DR3：ϖ = 16.267 ± 0.026 mas → d = 61.47 pc
  - DR4：ϖ = 16.222 ± 0.011 mas → d = 61.64 pc
  - Δϖ = −0.045 mas（−0.28%）；Δd = +0.17 pc（+0.28%）；Δ(m−M) = +0.006 mag；視差誤差縮小 2.37 倍。
- **對 Q3**：0.006 mag 距離模數變化 ≪ 0.70 Gyr 年齡誤差（靈敏度上限 <0.03 Gyr）⟹ 13.90 ± 0.70（+0.16σ）不變；**0/7 穩健超齡結論不變**。
- **對 Q2**：DR4 epoch astrometry（66 個月）＋更佳視差可改善 FLAME 類推齡與雙星污染控制；但 O232 冇依賴 DR4 嘅數值 claim。
- **對 R1／R3／R4／R5／R6**：零影響（τ、A_U、13.8 外部錨、翻譯層、JADES 高 z 全部與 Gaia 無關）。
- 原始 TAP 回應：`data/raw/gaia_dr4_hd140283.json`、`data/raw/gaia_dr3_hd140283.json`（外部輸入，唯讀）。
- **下游**：零重算；無需 handoff（Q3 仍 0/7）。

---

## 二十一、R6 殘留攻堅（append-only；2026-12-05）— age–z null tests

`scripts/08_r6_age_z_null.py`（`data/08_r6_age_z_null.json`，7/7 PASS）：
- **T1** Spearman ρ(age,z) = **−0.8013**（10^5 置換 p < 1e-5）；控質量 partial ρ = **−0.6992**。
- **T2** 7 箱上包絡單調下降；z-無關 null 置換 p = **8.20e-04**。
- **T3** mwa84 > t_age = **5/2,282（0.22%）**，5 個全部 mwa50 < t_age（上誤差尾）；壓制因子 ~73×。

**R6 維持 🟡（數據側偏 ΛCDM，非決定性）**；證據量化升級，剩餘系統 = z<6 選樣＋SED prior。R1／R3／R4／Q3／Q4 不變。

> **更新（2026-12-05，R6 攻堅後）**：加入 `scripts/08_r6_age_z_null.py` 後，全鏈 audit = **76/76 PASS**。

---

## 二十二、索引更正（append-only；2026-12-05）— mwa50/mwa16 對調

**發現**：`data/raw/dlv.txt` header：mwa_50 = 第 14 欄、mwa_16 = 第 15 欄、mwa_84 = 第 16 欄；`scripts/04`、`08` 原以 p[15] 當 mwa50、p[14] 當 mwa16。已修 scripts/04、08、audit C7 並重跑。

| 量 | 原（誤用 mwa16） | 更正（mwa50） |
|:--|:--|:--|
| 7 箱上包絡 (Gyr) | 4.555 / 4.152 / 1.861 / 1.495 / 0.783 / 0.518 / 0.230 | **5.912 / 4.828 / 2.367 / 1.652 / 0.890 / 0.710 / 0.396** |
| Spearman ρ(age,z) | −0.8013 | **−0.8045** |
| 控質量 partial ρ | −0.6992 | **−0.7053** |
| 單調置換 p | 8.20e-04 | **7.60e-04** |
| mwa50 > t_age | 0/2,282 | **0/2,282（不變）** |
| mwa84 違反 | 5（全 mwa50<t_age） | **5（不變）** |

**影響範圍**：§十二、§十四、§十六、§二十一、timeline row 19 之 mwa50 數字（原文保留）；結論（R6 🟡、IDCM z-無關被拒、0/2,282）**全部不變**。

> **更新（2026-12-05，索引更正後）**：加入 D11／D12（mwa50 更正與 ρ 追溯）後，全鏈 audit = **78/78 PASS**。

---

## 二十三、R6 殘留攻堅 II（append-only；2026-12-05）— 質量分箱

`scripts/09_r6_mass_binned.py`（`data/09_r6_mass_binned.json`，**6/6 PASS**）：固定 log M* 四箱，逐箱 age–z Spearman：

| 箱 | N | z 跨度 | ρ | p |
|:--|--:|--:|--:|--:|
| [7.5,8.5) | 704 | 6.38 | −0.5681 | <1e-4 |
| [8.5,9.5) | 510 | 9.26 | −0.5478 | <1e-4 |
| [9.5,10.5) | 602 | 11.31 | −0.6855 | <1e-4 |
| [10.5,12.0) | 350 | 9.84 | −0.7586 | <1e-4 |

**判詞**：age–z 反相關喺固定質量箱內全部保留 ⟹ **排除 mass downsizing**；R6 仍 🟡（z<6 選樣未完全去除），其餘裁決不變。

> **更新（2026-12-05，質量分箱後）**：加入 `scripts/09_r6_mass_binned.py` 後，全鏈 audit = **84/84 PASS**。

---

## 二十四、R6 殘留攻堅 III（append-only；2026-12-05）— selection proxies

`scripts/10_r6_selection_proxies.py`（`data/10_r6_selection_proxies.json`，**6/6 PASS**）：

| Proxy | 結果 |
|:--|:--|
| P1 z-flat 加權 | −0.8047 |
| P2 高質量（logM≥10.5，z<6） | N=347，−0.7535 |
| P3 低質量 20% 切 | N=1,822，−0.8005 |
| P4 等 N 重抽（z<6，122/bin） | −0.8107 ± 0.0068 |

全部與 baseline −0.8045 差 ≤0.051 ⟹ **選樣 proxy 解釋唔到**；R6 仍 🟡（完整 M_lim(z) 未在 `dlv.txt`，未達決定性）。

> **更新（2026-12-05，selection proxies 後）**：加入 `scripts/10_r6_selection_proxies.py` 後，全鏈 audit = **90/90 PASS**。

---

## 二十五、R6 殘留攻堅 IV（append-only；2026-12-05）— 獨立選樣切分

`scripts/11_r6_sample_splits.py`（`data/11_r6_sample_splits.json`，**6/6 PASS**）：

| 切分 | N | ρ | p |
|:--|--:|--:|--:|
| phot-z | 1,895 | −0.7820 | <1e-4 |
| spec-z | 368 | −0.8078 | <1e-4 |
| GOODS-S | 1,142 | −0.8118 | <1e-4 |
| GOODS-N | 1,140 | −0.7958 | <1e-4 |

與 baseline −0.8045 最大差 0.0225 ⟹ 唔係單一 z_type／field 選樣通道；R6 仍 🟡。全鏈 audit **96/96 PASS**。

---

## 二十六、R6 殘留攻堅 V（append-only；2026-12-05）— UNCOVER cross-sample

`scripts/12_r6_uncover_crosssample.py`（`data/12_r6_uncover_crosssample.json`，**6/6 PASS**）：

| 量 | 值 |
|:--|--:|
| UNCOVER DR4 rows | 74,020 |
| 選樣（quiescent, 0.5<z<8, m>8） | 115 |
| ρ(mwa,z) | −0.8569 |
| 置換 p | <1e-4 |
| 質量箱 ρ | −0.6346（25）／−0.7333（10）／−0.9767（80） |
| 與 JADES −0.8045 差 | 0.0524 |

**判詞**：獨立 survey／獨立 SED fitting 同向，排除 JADES 單一樣本系統；但 N=115、高質量箱主導、UNCOVER 係 lensing cluster field，R6 仍 🟡。全鏈 audit **102/102 PASS**。

---

## 二十七、⚠️ 樣本重定義更正（append-only；2026-12-05）— R6 舊結論撤回

**根因**：`dlv.txt` 嘅 2,282 係 de la Vega+2025 嘅 **UMAP candidate pool**（2,282 fits），唔係最終 quiescent 樣本；論文 Table 1 最終樣本 = **44 粒**（3<z<6、sSFR₁₀₀ ≤ 0.2/t_U）。scripts 04/06/08–11 誤將 pool 當 quiescent。

`scripts/13_quiescent_redefinition.py`（`data/13_quiescent_redefinition.json`，**7/7 PASS**）：

| 樣本 | N | ρ | p |
|:--|--:|--:|--:|
| Table 1 quiescent | **44** | **−0.3363** | **0.0238** |
| Parent pool（舊） | 2,282 | −0.8045 | <1e-5 |

- 包絡（Δz=0.5）：1.652／1.171／0.794／**0.831**／**0.173**／**0.710** ⟹ 非單調。
- 質量箱：+0.137（13）／−0.350（15）／−0.444（16）。
- mwa50 > t_age = **0/44**；max age/t_age = 0.878。

**撤回**：舊 R6「數據側偏 ΛCDM、IDCM z-無關被拒」**撤回**；正確 = quiescent 44 無決定性訊號（弱負相關 p=0.024、包絡非單調、零超齡）。R6 維持 🟡（無決定性）。scripts 04/06/08–11 之 2,282 數字只描述 pool；原文保留，本節更正。全鏈 audit **109/109 PASS**。

> **更正（2026-12-05）**：上節「109/109」係誤寫；實際 **108/108 PASS**（13 個 scripts）。

---

## 二十八、三項後續（append-only；2026-12-05）— magnification／M_lim／CEERS

| 項 | 結果 |
|:--|:--|
| ① UNCOVER magnification | SPS 已 on-the-fly demagnify；`mu_num_50` 有效 **100%**、中位 **1.300**；質量 intrinsic，唔再除 mu。JADES 無 lensing。 |
| ② M_lim(z) | JADES 六波段 **29 AB mag** 選樣（paper §II.3）；catalog 無官方 M_lim(z) 表；44 已係最終 quiescent；完整 Pozzetti 需 43,926 parent sources（不在 dlv.txt）。 |
| ③ CEERS | 10,323 rows；quiescent 3<z<6 **N=22**、ρ=**−0.3461**（p=**0.1186**）；質量箱 −0.440／−0.095。與 JADES 44（−0.3363）差 **0.0098**。 |
| ④ UNCOVER 正確判據 | 0.5<z<8、0.2/t_U：**N=136、ρ=−0.8961**；強負來自低 z 延伸，非 3<z<6。 |

`scripts/14`（`data/14`）**7/7 PASS**。R6 維持 🟡（無決定性）。全鏈 audit **114/114 PASS**。

---

## 二十九、R6 高 z 收口（append-only；2026-12-05）— UNCOVER 分層＋Fisher meta

`scripts/15_r6_highz_meta.py`（`data/15_r6_highz_meta.json`，**7/7 PASS**）：

| 樣本 | N | ρ |
|:--|--:|--:|
| UNCOVER 0.5<z<3 | 130 | −0.8837 |
| UNCOVER 3<z<6 | 6 | +0.0857 |
| UNCOVER 0.5<z<8 | 136 | −0.8961 |
| JADES44（3<z<6） | 44 | −0.3363 |
| CEERS（3<z<6） | 22 | −0.3461 |
| **Pooled 高 z** | 66 | **−0.3394** |

Pooled：Z=**−2.738**、p=**0.00619**（2.7σ）；Q=0.0016、p=0.968（同質）。

**判詞**：3<z<6 quiescent 弱負（ρ≈−0.34，2.7σ）、非決定性；UNCOVER 的 −0.90 係低 z（0.5<z<3）現象；R6 最終 🟡（弱負、非決定性），舊 −0.80 撤回。全鏈 audit **120/120 PASS**。
