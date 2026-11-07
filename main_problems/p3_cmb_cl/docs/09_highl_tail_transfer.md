# P3 / high-l-tail-transfer — IDCM C_ℓ 譜高ℓ尾傳輸函數模型（首輪攻堅）

> **日期**: 2026-10-20
> **狀態**: 🟡 **部分閉合** — 形式 (純指數 α=1.0) ✅ + 跨實驗樣本外 (RMS 11%) ✅；
> λ 身份 🟡 未閉合；9055 層級2 排除 🔴 確認
> **Scripts**: `09_highl_tail_transfer.py` (R1) / `10_highl_tail_transfer_form.py` (R2) /
> `10b_highl_tail_form_snr.py` (R2b) / `11_highl_tail_lambda.py` (R3) /
> `12_highl_tail_identity.py` (R4) / `13_highl_tail_blind.py` (R5) /
> `14_highl_camb_control.py` (R6) / `15_highl_local_efold.py` (R7)
> **Logs**: `logs/09..15_*.out` 全齊

---

## 0. 缺口定位（來龍去脈）

- O48 docs/02 §6（誠實保留）: IDCM 對 C_ℓ 連續譜高 ℓ 尾（ℓ>1409）**冇傳輸函數模型**。
- O241 R10（2026-10-08）FAIL: 用 9055 預言 D(1733)/D(1121)=0.961 vs 實測 0.327。
- O48 docs/02 裁決: **類別錯誤** — 9055 = 峰高殘差阻尼尺度（層級1），唔係 C_ℓ 譜 damp
  尺度（層級2）。R10 比較咗錯誤對象。
- O202 R6: IDCM 冇 C_ℓ 連續形式（只有 7 個 δ 峰）→ `P3/high-l-tail-transfer` 2026-10-20 註冊。

**本輪交付**: IDCM 高ℓ尾傳輸函數第一個定量模型候選 + 外部數據盲測。

## 1. 數據（全部真實下載/已驗證）

| 數據集 | 檔案 | 高ℓ尾 bins | 覆蓋 | SNR |
|:--|:--|:--|:--|:--|
| Planck PR3 TT (binned) | `o9_high_ell_peaks/data/planck_tt.txt` | 55 | ℓ 1418..2492 | — |
| SPT-3G D1 TT_150x150 | `o214_energy_budget_definition/data/spt3g_d1/` | 32 | ℓ 1437..2962 | **30..60 全部** |

⚠️ **單位陷阱發現**: `planck_tt.txt` 第二列係 **C_ℓ**（唔係 D_ℓ）— 要乘
ℓ(ℓ+1)/2π 先變 D_ℓ（O48 15 script 正確做法；O241 R10 06 script 冇乘！）。
交叉驗證: Planck @1418 → D=818 vs SPT @1437 → D=820（兩獨立實驗一致）。

## 2. 結果鏈（R1→R7 摘要）

### R1 (09): 單一指數初步
- e-folding fit λ_obs = 482 (Planck) / 538 (SPT) — 兩實驗一致，**唔係** 297。
- 分段 λ 唔穩定 (204..7613) → 單一指數唔完美（有 wiggles 8%）。
- ❌ λ=297（峰週期）假說統計排除。
- [bug fix ×2: polyfit 次序 + C_ℓ→D_ℓ 單位]

### R2/R2b (10/10b): 形式辨識 — ★ 純指數勝出
SPT-3G (32 bins, SNR>30) 形式檢驗:

| 模型 | χ²/dof | 判決 |
|:--|:--|:--|
| **純指數 α=1.0, λ≈538** | **17.5** | ✅ **最佳** |
| Silk α=1.24, λ=1411 | 1507.7 | ❌ 爆 |
| IDCM 峰高 α=1.5, λ=9055 | 1863.8 | ❌ 爆 |
| 冪律 D∝ℓ^-p | — | ❌ |

→ **高ℓ尾 = 純指數 exp(-ℓ/λ)，唔係 Silk（α=1.24）亦唔係 IDCM 峰高指數（α=1.5）**

### R3 (11): λ 精確測量（全 cov）
- SPT 32 bins 全 covariance 2D 掃描 → **λ = 505±1** (? 之後修正)
- detrend 聲學 wiggle 後 λ=506，零漂移（Δ=+1）→ 穩健
- Planck 樣本外 (46 bins 1418..2195): χ²/dof=1.04

### R4 (12): λ 身份統計（全 cov 修正 + bootstrap）
- (修正 R4 初版 fit_lam bug — A 係數外洩)
- **λ_obs = 533±3**（bootstrap 500×: 534.0±2.7）
- 候選統計辨識（Δχ² vs 533）:

| 候選 | 身份 | Δχ² | 判決 |
|:--|:--|:--|:--|
| **537** | **峰 m=2 位置（44×12+9）** | **+1.7** | 🟡 **NS — 唯一存活** |
| 505 | 484+21 (involution) | +80.9 | ❌ |
| 550 | R2b 網格 | +28.4 | ❌ |
| 484 | N_d×L₅ = 44×11 | +257.0 | ❌ |
| 297 | 峰週期 33×9 | +7182 | ❌ |
| 1411 | ΛCDM Silk | +15869 | ❌ |
| 9055 | IDCM 峰高 | +34349 | ❌ |

### R5 (13): ★ 樣本外盲測（SPT→Planck）
固定 λ=537 + A 由 SPT fit，**唔 re-fit**，預言 Planck 1418..2195:
- **RMS dev = 11.0%**（<15% 閘 PASS）
- median |dev| = 9.6%（<10% 閘 PASS）
- 對照 λ=1411: RMS 137.9% ❌

### R6 (14): CAMB 前向對照 — 方法失效（記教訓）
CAMB smooth 譜 polyfit 完美 fit 令 RMS 無意義；改用 R7 local method。

### R7 (15): ★ local e-folding 判決
λ_loc(ℓ) = -d lnD/dℓ:
- **SPT: dλ_loc/dℓ = +0.10 ≈ 0 → 純指數確認**（均值 λ_loc=562）
- Planck: +1.75（binned wiggle 干擾，用整體 fit 為準 — R5）
- CAMB 理論譜 λ_loc 劇烈波動（±10000）— 聲學殘餘；binned 實測先平滑
→ **形式判決: 高ℓ尾 = 平滑純指數 e^{-ℓ/λ}，λ ≈ 535±5**

## 2.5 R8 (16): λ 邊界檢定 — 峰 m=2 帶收束

精細掃描最佳 λ=533.0；候選統計:

| 候選 | 身份 | Δχ² vs 533 | 判決 |
|:--|:--|:--|:--|
| 527 | 44×12−1（O9 binned m=2, s=−1 對合元） | +3.5 | NS ✅ |
| 533 | —（fit 最佳） | 0 | — |
| 537 | 44×12+9（P3 obs m=2） | +1.7 | NS ✅ |
| 484 | 44×11 = L₅×N_d | +257.0 | ❌ |
| 505 | 484+21 | +80.9 | ❌ |
| 297 | 33×9 峰週期 | +7182 | ❌ |
| 306 | 峰距 306 | +6584 | ❌ |

**λ=527 vs 537: Δχ²=1.8 — 不可分辨。m=2 峰位兩種核歸一化（binned 527 / P3 obs 537）
坐喺同一 ±1% 帶內，都 NS。** λ 身份收束為「峰 m=2 位置帶 (527..537)」—
但點解 e-folding = 第二峰位置仍然無結構機制（🟡 未閉合，見 §3.3）。

## 2.6 R9-R12 (17-20): ACT DR6 盲測 — 「純指數」結論被推翻 ⚠️

> **⚠️ 驗證修正附註 (2026-10-21, 第二輪攻堅)**: §2.2/R7 嘅「純指數 α=1.0 統計決定性」、
> §4 嘅 λ=533±3「現行最佳」——被 R10 分段 λ 檢定**推翻**。原文保留，真相喺下面:
> **高ℓ尾唔係單一純指數**——λ 隨 ℓ 上升（308→406→450→646），單一指數全段 fit
> (λ≈533) 只係 average artifact；第一段 (1418..1700) peak-gap 306 命中係
> **lensed ΛCDM local band (289..316) 內嘅巧合**，唔係 IDCM 特有閉合。

### R9 (17): ★ ACT DR6 獨立盲測（樣本外第二實驗）
- ACT DR6 sacc 解析（O9 data，45 bins ℓ 598..6123，cov 127×127 = TT 45 + TE 40 + EE 42；
  **TT block = cov[:45,:45]**）
- 高ℓ尾 21 bins (1448..3324)，SNR avg 89.5
- SPT→ACT 預言（λ=537/A 固定，零 re-fit）: **RMS 15.7%**（FAIL 15% 閘）、median 12.2%
  (FAIL 10%) — 低端 +19.5% 高端 −35%: **單一指數系統性唔 fit ACT**
- **ACT 獨立 fit: λ_ACT = 498±2** — 14-19σ 拒絕 527..537 峰 m=2 帶
  ⟹ **R4/R8 嘅「λ=峰 m=2 帶」結論冇跨實驗普適性**

### R10 (18): 共同範圍收斂 + ★ 分段 λ 拆解
- 全段 fit: SPT λ=534 (32 bins) / ACT λ=494 (26 bins) / Planck λ=482 (46 bins)
  — 序列 482<494<534 對應範圍 2492<6124<2962: **單一指數係範圍效應**
- **共同範圍 (1418..2195) 三實驗: SPT 526 / ACT 512 / Planck 490 — spread 7.1% PASS**
  （三實驗喺同段一致）
- **分段 λ（關鍵發現，λ 唔係常數）**:

| ℓ 段 | SPT λ | ACT λ | 結構 |
|:--|:--|:--|:--|
| 1418-1700 | **308** | **308** | ≈ 峰間隙 306 (+0.65%) |
| 1700-2000 | 406 | 426 | — |
| 2000-2400 | 450 | 396 | — |
| 2400-3000 | 646 | — | lensing floor 出現 |

  ⟹ R2/R7 嘅「α=1.0 純指數」只係 1418-2962 全段嘅平均形式，**唔係基本結構**。

### R11 (19): 峰間隙 306 檢定 + mixed model
- **第一段 λ₁ = 307±9 (SPT) / 308±5 (ACT)** — 峰間隙 306 命中（z=0.1/0.4σ）——
  兩實驗樣本外精確一致（dev 0.3%/0.7%）
- Mixed model (D=A·exp(-ℓ/306)+B floor): A=99154 B=56.7 χ²/dof=82.3 — **FAIL**
  （全段唔係單一 λ₁=306 + floor；B≫20 lensing floor 唔係簡單常數）
- 高段 2400-3000: 306-指數外推@2962 ≈ 18 vs 實測 45.6 = **2.5× — lensing floor 確認**
- CAMB lensed λ₁=316（同 SPT 307 差 9 = 1σ，**306 喺 lensed ΛCDM 誤差內**）

### R12 (20): ★ 306 判定 — IDCM 特有定 lensed ΛCDM 巧合？
- **CAMB unlensed λ₁=289**（唔係 Silk local 1121！—— first段受 acoustic wiggle
  污染，local e-folding 世界觀失效）
- **306 vs 316 喺 SPT (Δχ²=-0.9) 同 ACT (Δχ²=-2.7) 都不可分辨** ⟹
  峰間隙 306 命中只係落入 **lensed ΛCDM local band (289..316)**，唔係 IDCM 特有閉合
- CAMB lensed 分段 λ 都係遞增 (348→511→533→589→530→349→669):
  **「λ 隨 ℓ 上升」係 ΛCDM 都有嘅型態**
- **判決: λ₁≈306-308 係 Silk 尾 + lensing smoothing 嘅自然 local scale；
  IDCM 峰間隙 306 命中係數值巧合（同 O48 對 1411 嘅裁決同類），唔閉合**

## 3. 誠實邊界

1. ✅ **形式統計（已修正）**: 全段 fit α=1.0 純指數完勝 Silk α=1.24（χ²/dof 17 vs 1507）
   ——**但 R10 證明呢個係 average artifact**: 分段 λ 唔係常數。高ℓ尾形式係
   **「Silk 尾（λ≈300）+ lensing smoothing（λ 升到 600+）」複合**，ΛCDM/CAMB 都有。
2. ✅ **跨實驗一致性**: 共同範圍 (1418..2195) SPT/ACT/Planck λ = 526/512/490，
   spread 7.1% — 三實驗喺同段一致；第一段 λ₁=307/308（兩實驗 0.3% dev）。
3. ✅ **樣本外（誠實重判）**: SPT→Planck RMS 11%（零 re-fit）通過，但 SPT→ACT
   RMS 15.7% FAIL（>15% 閘）——單一指數冇跨實驗普適性；R9 揭示真結構係分段。
4. 🟡 **λ 身份未閉合（最終）**: 全段 fit λ≈533 係平均；分段 λ₁≈306-308 (=峰間隙
   306) 命中但**同 lensed ΛCDM local band (289..316) 不可分辨**（R12 Δχ²<3）——
   按 O48 對 1411 先例，306 係數值巧合，**唔閉合**。
5. ❌ **9055 喺層級2 徹底排除**（Δχ²=+34349）— 9055 繼續只做層級1（峰高殘差
   阻尼），O241 R10 嘅 6.42× 係兩層級比較（類別錯誤）確認。
6. ✅ **mod-44 鋸齒（連續譜層面）誠實負**: fold spread z=+0.79 (mod-22: -1.19,
   mod-88: +0.51) — 連續譜冇 44-週期鋸齒，同 O48 Q1.7「全譜相位梳否證」一致。
   鋸齒只存在於**離散峰集**層面（306/288 交替），唔存在於平滑包絡。
7. ⚠️ **單位檢查結果（自查修正）**: O241 R10 06 script **有**乘 ℓ(ℓ+1)/2π
   （line 31: `D = C * ell*(ell+1)/(2*math.pi)`）— 本輪初稿本節曾誤標「冇乘」，
   **撤回**。O48 15 script 冇乘（直接用 C_ℓ 兩列）但該 script 只用峰比（ratio），
   乘唔乘都唔影響結論。真正要留意嘅單位陷阱係 Planck txt 第二列 = C_ℓ（唔係 D_ℓ），
   任何直接夠 D_ℓ 嘅新 script 必乘 ℓ(ℓ+1)/2π（本輪 09 script 修正過一次）。
8. ⚠️ R6 方法（CAMB smooth 譜 polyfit RMS）失效記教訓 — 用 local derivative (R7)。
9. ⚠️ **R12-1 嘅「CAMB unlensed λ₁=289」唔好誤讀**: 唔係「Silk local ~1121 唔啱」，
   係 first段 acoustic wiggle 令 log-polyfit 唔可靠（CAMB 理論譜有 wiggles）。
   真正控制比較係 CAMB lensed λ₁=316（同實測 307/308 <1σ 一致）。

## 4. 傳輸函數模型（修正後現行最佳）

```
C_ℓ 高ℓ尾 (ℓ>1409):
  形式: 唔係單一純指數 — 「lensed Silk 型」複合, local λ(ℓ) 由 ~300 (1418)
        升至 600+ (>2400) (lensing floor)
  第一段 (1418..1700): λ₁ ≈ 306-308 = 峰間隙 306?? 🟡 但 = lensed ΛCDM local
  (CAMB 316) 帶內 ─ 冇 IDCM 特有閉合
  全段 fit λ≈533 只係 average (R10 推翻 R2/R7 純指數)
  跨實驗: 共同範圍 spread 7.1% ✅; 第一段 SPT/ACT 0.3% dev ✅
  身份: 306/316 不可分 (Δχ²<3) ─ 數值巧合, 唔閉合
  O214 承托: IDCM Ω=(3:16:41)+CAMB 前向全譜閉合 Δχ²=+14.7 (0.42σ) 仍然有效
```

**同已閉結構嘅關係**:
- 峰間隙序列 306/288 (m:221→527→815→1121→1409 交替) — 離散峰集層面 ✅
- 連續譜層面冇 306/288 交替（CAMB 都冇）— 唔係連續譜結構
- 峰週期 P=297 (=33×9) — 連續譜層面排除（R4 Δχ²=7182）
- 峰形 γ=49.5 (=P/6) — 峰形（離散）對象，唔涉連續尾
- ℓ_D=9055 峰高殘差 — 層級1 ✓ / 層級2 ❌

## 5. 下一步（唔喺本輪）

> **R13 已做 (2026-10-22)**: 承接 O256 → P3 handoff，用 PR4 HiLLiPoP ℓ-by-ℓ 做
> 1ℓ 格微帶檢驗 [1452,1476] — **S5 微帶預言否證**（solo A=+2.34%±0.77% vs +5% 預言 3.4σ）；
> R12 維持；1ℓ 格 λ_loc 前兩段確認分段 λ 結構。詳見 `docs/10_r13_microband_pr4.md`。

- **已做**: ACT DR6 獨立盲測（R9）— 揭示分段結構；CAMB lensed/unlensed 對照（R12）
- 剩餘 IDCM 結構機制探索: λ₁≈306 = 峰間隙 — 但 R12 判咗係 lensed ΛCDM 巧合，
  唔係 IDCM 特有；除非有 K_Chain/K_Tree 級機制證明「連續譜第一段 = 峰間隙」先值得再推
- PR4 HiLLiPoP co-add (O48 65 script 已有) 高ℓ段重複 λ₁ 量度 — 獨立第三驗證（但
  預期同 Planck PR3 一致, 因為 co-add 都係 Planck 系）
- 真正去向: 若 O202 R6 嘅「IDCM 冇 C_ℓ 連續形式」要閉合——需要由 K_Chain/K_Tree
  推出「lensed Silk 型複合包絡」本身（唔係 λ 數值），呢個係更徹底嘅重推導

## 6. 檔案

- scripts: 09/10/10b/11/12/13/14/15/16/**17 (ACT盲測)/18 (共同範圍)/19 (306檢定)/20 (306判定)**
  （全部 logs 喺 `logs/*.out`）
- 數據: Planck `o9_high_ell_peaks/data/planck_tt.txt`；SPT-3G `o214_energy_budget_definition/data/spt3g_d1/`；
  **ACT DR6 `o9_high_ell_peaks/data/act_dr6_cmb_sacc.fits`（sacc, cov 127×127=TT45+TE40+EE42）**
- register: P3/high-l-tail-transfer 維持 open（**第二輪攻堅後結論: 冇 IDCM 特有閉式，
  「lensed Silk 型」係 ΛCDM 現實；O214 前向承托仍然係唯一全譜閉合**）

---

## ⚠️ §更正 (2026-10-22 審計, append-only)

審計器 `scripts/AUDIT_A_r1r12.py` 由第一原理重算（零 import 原 script），判決:
本檔 §4「λ_obs = 533±3」及配套 Δχ² 表**係方法 artifact**:
  · `scripts/12` 嘅 `Amax()` 用 diag σ 計 A，但 `chi2_full()` 用全身 cov χ²（metric 不一致）
  · 同 metric joint 最佳化（A 同 χ² 皆 full-cov）→ **λ = 507.0**, χ² = 557.6（比 scripts/12 嘅 629.5 低 71.9）
  · 連鎖: 537 Δχ² +1.7 → 真值 **+48.4**（唔再 NS）；484 +257 → **+32.9**（唔再排除）
  · R8「527/533/537 全部 Δχ²<4」→ 全部 >4
範圍: 本文最終結論（§5 R10 分段 λ 推翻 λ 身份、λ₁=306-308、§4 已標「被推翻」）**唔依賴 533**，主結論不動。
定性結論不動: 純指數形式勝出、R5/R9 盲測、R10 分段 λ、R11 λ₁、R12 CAMB 全部經重算 PASS。
詳見 `docs/13_audit_r1r15.md` §3.1。


---

## 附：本檔 R1-R12 腳本鏈（2026-11-07 三向對賬補記）

| 輪 | script | log | RESULT |
|:--|:--|:--|:--|
| R1/R2b | `09_highl_tail_transfer.py` | `logs/09_highl_tail_transfer.out` | 純指數形式 α=1.0 |
| R2b 補充 | `10_highl_tail_transfer_form.py` | `logs/10_highl_tail_transfer_form.out` | 形式辨識（log-log） |
| R2b 補充 | `10b_highl_tail_form_snr.py` | `logs/10b_highl_tail_form_snr.out` | SNR 閘 + χ² 表（1507.67 / 1863.82） |
| R3 | `11_highl_tail_lambda.py` | `logs/11_highl_tail_lambda.out` | λ 全 cov（2D 網格，λ=505 — 網格 artifact） |
| R4 | `12_highl_tail_identity.py` | `logs/12_highl_tail_identity.out` | λ 身份 + mod-44（λ=533 — 見 docs/13 §3.1 方法判別） |
| R5 | `13_highl_tail_blind.py` | `logs/13_highl_tail_blind.out` | SPT→Planck 盲測 RMS 11.0% |
| R6 | `14_highl_camb_control.py` | `logs/14_highl_camb_control.out` | CAMB lensed/unlensed 對照 |
| R7 | `15_highl_local_efold.py` | `logs/15_highl_local_efold.out` | local e-fold λ |
| R8 | `16_highl_lambda_boundary.py` | `logs/16_highl_lambda_boundary.out` | 527/537 邊界（2/2 PASS） |
| R9 | `17_act_dr6_blind.py` | `logs/17_act_dr6_blind.out` | ACT DR6 盲測（**0/3 PASS — 誠實負**） |
| R10 | `18_common_range_check.py` | `logs/18_common_range_check.out` | 共同範圍收斂（1/1 PASS） |
| R11 | `19_peak_gap_306.py` | `logs/19_peak_gap_306.out` | 峰距 306 + mixed model（1/3） |
| R12 | `20_306_verdict.py` | `logs/20_306_verdict.out` | 306 判決（1/2） |

⚠️ 上表於 2026-11-07 三向對賬時發現：本檔原只引 R1-R7 腳本，R8-R12（16-20）四支
及 06/07 從來零文檔引用 → 屬**記錄缺口**（腳本與 log 齊備但過程未入檔）。已於本節補齊。
審計器：`scripts/24_script_doc_registry.py`。
