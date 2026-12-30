# O140 — 有限譜化相對論 (Finite-Spectral Relativity, FSR)

> ⚠️ **讀者指引（2026-12-31）**：本檔上半部（§ 本次完成、§ 驗證總計 260/261 等）係 2026-08～10 之歷史快照，所引 χ²=2006.8 / DESI 12.82 / C=−0.1697 屬**已淘汰之 D_A 式**。**現行**：全 20 支 **321 PASS / 9 FAIL**、01–08 **267/270**、分支 A 2077.5 / B 2165.4 / **C 1988.8** / **D 1989.9**、DESI **3.15**（見 docs/06 §更正／§入站、docs/12 §重大更正、§ 第 4–9 輪狀態）。

> **Session**: 2026-08-30 → 2026-10-09 (兩階段)
> **狀態**: 🟢 Gemini 四道牆攻堅完成 (9/9) + 無主子問題攻堅完成 (39/39) — 總計 260/261 PASS (7 scripts 196/197 + 獨立審計 64/64)
> **來源**: 從第一性原理建立自有體系，IDCM 是 N=44 特例
> **v10.0 位置**: `IDCM-v10.0--It-From-Beat/open_problems_fresh/o140_finite_spectral_relativity/`

## Register 狀態 (2026-10-09)

```
O140                    partial — 主體 (09-27 註冊)
O140/FSR-to-SR          open    — 連續層 SR (10-02 註冊, O221 L-Lor 連接)
O140/highz-tension      registered owner=O140 — 高紅移 z>0.8 張力 (JWST 判決區)
O140/velocity-composition registered owner=O140 — 🟡 ⊕_FSR 投影合成已定義 (07 39/39)
O140/k-n-dual-index     registered owner=O140 — 🟡 E²=4m²c⁴/ε_n 統一譜形式
O140/local-l-level      registered owner=O140 — 🔴 未攻 (測量層級分配, 需機制論證)
O140/spectral-zeta      registered owner=O140 — 🟢 閉式完成 (ζ_N(1)/ζ_N(2)/csc⁶/csc⁸)
handoff O140→O137       FSR-QFT 對接 (O137 擱置)
```

## 本次新增 (2026-10-09)

### 1. register 交接

- 5 個無主子問題註冊 owner=O140 (繼續在 O140 推)
- FSR-QFT 交接 O137 (已擱置)
- 每個子問題 ref 指向 docs/03,05,06,07

### 2. 無主子問題攻堅 (scripts/07, 39/39 PASS)

**velocity-composition** (🟡):
- no-go: 排除 identity rung (η_44=0) 後, 946 非平凡對 0 封閉
- ⊕_FSR(a,b) = proj(η_a+η_b): 誤差<0.5 rung, 質量殼精確, associativity 精確 (快度層 ℝ 群)
- κ-Poincaré 唔需要: 快度加法已精確, 投影係測量量子化

**spectral-zeta** (🟢):
- ζ_N(1) = (2N²+1)/12 EXACT
- ζ_N(2) = (8N⁴+20N²+17)/720 EXACT
- Σcsc⁶ = (64/945)N⁶+(8/45)N⁴+(16/45)N²+377/945 (外推 N=44 校準)
- csc⁸ 亦係 N² 4 次多項式 (ζ_N(4) 外推校準)
- 大 N: ζ_N(s) → (N/π)^{2s} ζ_R(2s) 黎曼 zeta 湧現 (s=1.5..3, N=1000 rel~2.5e-6)

**k-n-dual-index** (🟡):
- E_n² = (2mc²)²/ε_n — 能量平方反比特徵值
- E_{k,n} = m_k·γ_n = 2M₀c²√(ε_k/ε_n) — 雙指標 = ε-譜比值
- ε₇/ε₂₀ = n/p (BBN) 已驗證; γ₇²γ₂₀² = 16/(ε₇ε₂₀)

## 驗證總計: 260/261 PASS (7 scripts 196/197 + 獨立審計 64/64)

- 01_verify_fsr_identities.py: 38/38 PASS
- 02_generic_n_verification.py: 64/64 PASS
- 03_sr_gr_comparison.py: 16/16 PASS
- 04_finiteness_check.py: 20/20 PASS
- 05_observational_tests.py: 10/11 PASS (1 FAIL 高紅移 z>0.8)
- 06_gemini_walls.py: 9/9 PASS
- 07_subproblems_push.py: 39/39 PASS
- 08_audit_independent.py: 64/64 PASS (closeout T1 獨立審計, 唔 import 原 script)

## 本次完成

### 1. 框架建立 (三條公理 → 完整運動學)

- **A0**: 有限譜 ε_n = 4 sin²(πn/(2N))
- **A1**: 離散波動方程 ∂²φ/∂t² = c² Δ_disc φ
- **A2**: 相對論原理

**推導結果**:
- 速度階梯 v_n = c cos(πn/(2N)), Lorentz 階梯 γ_n = csc(πn/(2N)) = 2/√ε_n
- 快度格子 η_n = ln cot(πn/(4N)), Doppler D_n = cot(πn/(4N))
- 離散質量殼 E²-p²c²=m²c⁴ 精確保持
- 對偶鏈鏡像 ε_n^{(2N)}·ε_{2N-n}^{(2N)} = ε_n^{(N)}
- 非連續黎曼: ζ_N(s) = Σ ε_n^{-s}
- 尺度精化 N_ℓ = N·4^ℓ, SR = ℓ→∞
- QM 兼容: 有限維 Hilbert 空間, GUP Δx ≥ a/(2π), 紫外有限

### 2. SR/GR 方程推導 (docs/04)

所有 SR 方程精確導出 (16/16 PASS):
- Lorentz 變換, 時間膨脹, 長度收縮, Doppler, 質量殼, 動能 — 全部精確
- 速度合成在階梯上不封閉 (ℓ→∞ 收斂)
- GR 從譜作用量 S = Tr(f(D/Λ)) 導出, ℓ→∞ 給出 Einstein-Hilbert
- 宇宙學: 無膨脹, Etherington 修改為 (1+z)^{0.857}

### 3. 有限性證明 (docs/05)

- UV cutoff 在每個有限 ℓ 有限 (20/20 PASS)
- 圈積分: 有限和取代發散積分
- Schwarzschild: Kretschmann 標量在 r_min = a_ℓ 有限
- ℓ→∞ 極限重新引入發散, 但對應 E→∞, 數學理想化

### 4. 觀測測試 (docs/06, 10/11 PASS, 1 FAIL)

| 測試 | 結果 | 數值 |
|:----|:-----|:-----|
| Pantheon+ 1701 SNe (零參數) | ✅ χ²=2006.8 | vs ΛCDM 2002.1 (Δχ²=+4.7) |
| AIC/BIC 比較 | ✅ FSR 壓倒性 | AIC: 2006.8 vs 2014.1, BIC: 2006.8 vs 2046.7 |
| DESI BAO (5點) | ✅ χ²=12.82 | χ²/dof=2.56 |
| 高紅移 z>0.8 | ⚠️ FAIL | FSR +0.1 mag 系統偏差 |
| CMB T(z) | ✅ 與 ΛCDM 相同 | 不可區分 |
| z 離散階 | ✅ 有信號 | RMS=0.24 vs 隨機0.55 |

### 5. Gemini 四道牆攻堅 (docs/07, 9/9 PASS)

| 牆 | 攻堅結果 |
|:---|:--------|
| W1 最小長度死結 | 冇絕對 l₀, a_ℓ 自相似精化 — 尺縮一致 |
| W1 足球問題 | collective 動量線性相加 — 不成立 |
| W2 LIV 禁令 | 光子 = Goldstone m=0 零色散 δv/c≡0 — 比 GRB 090510 更強 |
| W3 Noether 喪失 | 離散 Noether 精確守恆 (3e-15, 400步) |
| W4 EFT 慣性 | 零參數結構, 判決區 z>0.5 Δμ>0.1 mag |

### 6. 驗證總計: 157/158 PASS

- 01_verify_fsr_identities.py: 38/38 PASS (N=44 恆等)
- 02_generic_n_verification.py: 64/64 PASS (N=4,8,16,44,100)
- 03_sr_gr_comparison.py: 16/16 PASS (SR/GR 比較)
- 04_finiteness_check.py: 20/20 PASS (有限性)
- 05_observational_tests.py: 10/11 PASS (觀測測試, 1 FAIL 高紅移)
- 06_gemini_walls.py: 9/9 PASS (四道牆)

## 文檔清單

```
docs/
├── 01_problem_record.md          — 問題記錄 (含完整測試結果)
├── 02_fsr_derivation.md          — IDCM 嵌入視角推導 (v1, 參考)
├── 03_first_principles_derivation.md  — 第一性原理推導 (v2, 主文檔)
├── 04_sr_gr_derivation.md        — SR/GR 方程推導 + 比較
├── 05_finiteness_analysis.md     — UV 發散與奇點分析
├── 06_observational_report.md    — 五項觀測測試報告
├── 07_gemini_walls_resolution.md — Gemini 四道牆攻堅
scripts/
├── 01_verify_fsr_identities.py   — N=44 恆等驗證 (38/38)
├── 02_generic_n_verification.py  — 通用 N 驗證 (64/64)
├── 03_sr_gr_comparison.py        — SR/GR 比較 (16/16)
├── 04_finiteness_check.py        — 有限性檢查 (20/20)
├── 05_observational_tests.py     — 觀測測試 (10/11)
├── 06_gemini_walls.py            — Gemini 四道牆 (9/9)
data/
├── observational_tests.json      — 觀測測試結果
└── gemini_walls.json             — 四道牆結果
SESSION_START.md                  — 本交接文件
```

## 開放項目 (🔴)

1. **高紅移 z>0.8 張力**: +0.1 mag 偏差 — JWST 可否決/確認（判決區 z>0.5）
2. **加速合成群結構**: 快度 η_a+η_b 不在階梯上 — κ-Poincaré?（足球問題嘅深層）
3. **雙指標 |k,n⟩**: 質量譜與速度階梯的統一算符結構
4. **本地參考系 ℓ 層**: 實驗室框架的尺度分配（尺縮形式化）
5. **非連續黎曼**: ζ_N(s) 函數方程
6. **FSR-QFT 對接**: O137（W3 工具完整建立）

## 下次

1. 高紅移 z>0.8 張力跟進 — 獲取 JWST 數據驗證
2. 文獻映射: polymer QM / DSR / 非交換幾何比較
3. DESI LRG1 -3.05σ 跟進
4. 加速合成群結構（κ-Poincaré 方向）

---

## ⚠️ O169 修正點 (2026-09-15) — 待本 O 重驗

**修正點** (上游 O169):

- 伸長定律 `E = 1 + 2φ⁻¹ℓ` **已證偽** (DESI DR2 D_M×6 排除 4.88σ) → `E(ℓ) = ℓ + 1.11911398` (= ⟨γ⟩_odd/2·ℓ + 1/⟨v_g⟩_{1..22}); `δ(ℓ) = −φ⁻³(ℓ−1/2)`, `C = 1−2φ⁻¹ = −(√5−2)`

**問題** (本 O 受影響點):

- `scripts/05_observational_tests.py:15,47` — D_A(ℓ) + C_DELAY

**狀態**: [x] 已重驗（2026-12-05 處理，2026-12-31 補記處理狀況）

**處理狀況（append 2026-12-31）**：
- 本段係上游 O169 於 2026-09-15 直接寫入 SESSION_START 之**幽靈 handoff**（未經 register）；2026-12-05 補 register 登錄（note 第 5 輪）並完成重驗。
- **已落地**：`scripts/05_observational_tests.py` 之 `d_app()` 由舊式 `R(1−4^{−ℓ})[1 + 2φ⁻¹ℓ + C(ℓ−0.5)(1−4^{−ℓ})], C=−0.1697` 改為 O169 權威零參數窗律 `E(ℓ) = 1 + ℓ + (⟨sec⟩_{1..K(z)} − 1)(1 − 4^{−6ℓ})`, `K(z) = 7(3 + z/17)`；`scripts/06` 同步。原 `C_DELAY = −0.1697` 保留作對照常數並加淘汰註。
- **重算結果**（docs/06 §重大更正）：DESI χ² 12.82 → **3.15** 🟢（與 O169 報 2.45–3.2 一致）；Pantheon+ 1701 SNe χ² 2006.8 → **2077.5**、Δχ² +4.7 → **+75.3** 🔴（新張力）。
- **後續釐清**（docs/06 §更正上節判詞 1 ＋ §入站）：元凶係窗之**過渡形狀**（低 ℓ 局部斜率 1.91，而 88.7% SNe 落 ℓ<0.3）；已設 scripts/05 四分支（A 2077.5／B 2165.4／**C 1988.8**／**D 1989.9 = O76 現行權威**）；α 已由 O76 於 2026-12-29 自行撤銷 ⟹ α = 0。
- **狀態**：✅ 完全閉環（O169 12-30 回執確認「ℓ<0.3 過渡段從未被 DESI 約束、SNe 屬未校準外推域」；本 O 已回 handoff 指出其「α=0.1426 結構值」與 O76 撤銷之矛盾）。


---

## 📌 上游 O139 加註 (2026-09-15) — FSR cutoff 觀測下界

**加註點** (上游 O139, 非修正):

- FSR cutoff 有**觀測下界**: `ℓ ≳ 70` (μ 子 g-2 驅動, `Λ ≳ 167.306 GeV = 2998.2 × Λ_mass`); 電子-only `ℓ ≳ 69`; 交叉驗證 `Λ_μ/Λ_e = 3.006` vs 解析 `3.002`
- `ℓ = 0` 被排除約 42 個數量級; **離散化本身無害** (`p_min = ħπ/R_world = 4.864543e−33 eV`, 同 ℓ 無關, 比 m_e 細 1.1e38 倍) ⇒ 綁定約束係 cutoff, 唔係離散化
- α⁻¹(0) dressing 需 `Λ = 1.393178 MeV = 2.7264 m_e` ⇒ **落喺 m_e 與 m₁ = M₀·2sin(π/88) = 1.991698 MeV 之間嘅禁區**, 唔係本 O 精化鏈上任何 ℓ 層
- 來源: `../o139_finite_qft_to_qed/docs/05` (scripts/06 15/15) + `docs/06` (scripts/07 32/32)

**狀態**: [x] 已核對（2026-12-05）— 見 `docs/12_local_l_level.md` §重大更正。核對時發現本 O `HC` 常數錯 1e9（ħc 誤置），ℓ_obs 全部高 14.95，已更正並加 3 條錨定 check（scripts/14 → **7/7 PASS**）。三項加註全部核完：cutoff ℓ≳70 ✅相容（ℓ(167.306 GeV)=71.734）；ℓ=0 排除 ✅不衝突（能量層 vs 幾何層）；α⁻¹ dressing Λ=1.393178 MeV ⟹ ℓ=63.297 落 m_e(62.574) 與 m₁(63.555) 之間**無整數 ℓ 層** ⟹ **確認 O139 判定**，該 dressing 層非本 O 精化鏈覆蓋（屬 O124／O142）。

**處理狀況（append 2026-12-31）**：
- 本段係上游 O139 於 2026-09-15 直接寫入 SESSION_START 之**幽靈 handoff**（未經 register）；2026-12-05 補 register 登錄並發 handoff 回執 O139（`--target-pid O139`，含 ħc 缺陷通知），2026-12-31 於本段補處理狀況。
- **影響範圍**：`scripts/14_local_l_level.py`（ℓ_obs 全部高 14.95 ⟹ 已修 HC = 1.9732698e-7 eV·m，ℓ_obs 10 eV 69.70→**54.75**、電子 77.52→**62.57**、top 86.71→**71.76**）；`docs/12_local_l_level.md` §重大更正。
- **不受影響**（逐條核）：`Δℓ = log₄(n_p/n_o)` 純比值（E_min 抵消）、觀察者不變性、三組 resolve 自洽、`v_n`/`γ_n`/Doppler。
- **register**：`O140 → O139` handoff（2026-12-05T14:20:29，ref docs/12）；O139 側未回（本 O 無需再動作，屬其產權）。**狀態**：✅ 已核 3/3 ＋ 已回報。



---

## ⚠️ 更正（2026-10-25, append-only — 原文不動）

**空洞 check 誠實化**：14 處 `check("…", True)` 概念陳述／定義恆真／無結論項已改 `note()`（唔入 PASS/FAIL 分母）；權威對照檔 `docs/20_vacuous_check_correction.md`。
本文所引舊計數與新值對照如下；**FAIL 數不變，物理／數學結論零影響**（改動全屬概念陳述，無一涉及計算式）。

| 舊值（本文） | 新值 | 差異來源 |
|:--|:--|:--|
| 260/261 | **255/256** | 誠實化後（01–08）|
| 16/16、10/11、64/64、12/12、6/6、7/7、17/17 | **15/15、7/8、63/63、11/11、4/4、4/4、15/15** | 同上 |


---

## 第 4 輪狀態（2026-10-25, audit-verify）

### 本輪做咗乜

1. **全 19 支 script 兩跑 byte-identical**（L1，DIFF=0）
2. **空洞 check 誠實化**：14 處 `check(...,True)` → `note()`（權威對照檔 `docs/20_vacuous_check_correction.md`）
   - 影響：03 16→15、05 10→7、08 64→63、10 12→11、14 6→4、16 7→4、17 17→15
   - 01–08 總計 260/261 → **255/256**
3. **★ O169 幽靈移交重驗（2026-12-05）**：D_A(ℓ) 由淘汰式（C=−0.1697、斜率 2φ⁻¹）改用 O169 權威零參數窗律 ⟹ scripts/05 PASS 7→5、FAIL 1→3；DESI χ² 12.82→3.15、Pantheon+ Δχ² +4.7→**+75.3**（新張力）。詳 docs/06 §重大更正、docs/07 更正節
4. **★★ 「窗律全負」歸因（2026-12-05，scripts/18 + 05 三分支）**：元凶 = **窗之過渡形狀**（低 ℓ 斜率 1.91，而 88.7% SNe 落 ℓ<0.3），非窗律整體、非 α。
   - 分支 A（窗律+O76 α=0.1426）= 2077.5（+75.3）🔴
   - 分支 B（窗律+α=0）= 2165.4（+163.2）🔴 更差
   - **分支 C（高-ℓ 漸近式+α=0）= 1988.8（−13.4）🟢 ΔAIC = −15.4 ⟹ 優於 ΛCDM**
   - α–E 簡併量化：Δχ²(A−B)=87.9、Δχ²(A−C)=88.7
   - 現時：01–08 **272/275**；全 21 支 **335 PASS / 9 FAIL**
5. **★★ 非 O140 歸屬項發還（2026-12-05 第 7 輪）**：outgoing 由 10 → **17 條**，新增 7 條：
   - **O139**（幽靈加註 `[ ] 未核對` → 已核）＋ 附 ħc 常數缺陷通知
   - **O221**（L-Lor 連接：ℓ_obs 機制依賴其細化流，請求確認）
   - **O100**（1291 非 artifact 之指正 ＋ 式錯更正一條）
   - **O208**（q_obs／BIC 三分支新數字，規則歸屬其裁）
   - **O255**（收件側核實 F1–F5，逐位 EXACT）
   - **O120**（C_f ≡ 1 裁定通知）
   - 另：本 O `scripts/14` ħc 錯 1e9 已修（ℓ_obs 全高 14.95），4→**7 PASS**
6. **★★ 入站 handoff 處理（2026-12-31 第 8 輪）**：incoming 14 條，**待承接 1 → 0**
   - **O76**（12-29 ×2）：**α 路線已由其自行撤銷** ⟹ α = 0 (b=1 EXACT)、Etherington 成立、零參數 SNe χ² = 1989.9
   - **O221**（12-25）：三問全答 — ℓ-不變性成立、`ω_n = ck·sin(x)/x` 同譜、`N_ℓ = 44·4^ℓ = M_ℓ/2` 一致；⚠ 連續層 L-Lor 仍 open
   - **O169**（12-30 回執＋新 handoff）：校準域 ℓ∈[0.297,0.868]，ℓ<0.3 屬未校準外推域；f 家族全滅；★其「α=0.1426 為結構值」與 O76 撤銷相反 ⟹ 已指矛盾並請覆核
   - **本 O 新增分支 D**（O76 權威式 E=ℓ+1.11911398, α=0）⟹ χ² = **1989.9** 獨立重現；核 `1.11911398 = 1/⟨v_g⟩_{1..22}` EXACT
   - scripts/05 **10/13 → 12/15**、08 **64 → 65**、總 **316 PASS / 9 FAIL**
7. **四件套補齊**：README.md、root 01_problem_record.md（原本缺）
8. **★ 第 9 輪（2026-12-31）：幽靈 handoff 處理狀況 append ＋ audit 覆蓋補齊**
   - **SESSION_START 兩段幽靈 handoff** 均在原文下方加「處理狀況（append 2026-12-31）」：① `## ⚠️ O169 修正點 (2026-09-15)` — 狀態由 `[ ] 未重驗` → `[x] 已重驗`＋處理狀況 5 條；② `## 📌 上游 O139 加註 (2026-09-15)` — 補處理狀況 4 條（含 register 登錄與回執）
   - **08 審計器加 scripts/18 覆蓋 5 條**（V0 2006.8／V2 2077.5／V5@α=0.1426 2134.7／⟨sec⟩₂₁ 1.118356810／ell_range 上界 0.8527）⟹ 08 **65 → 70/70**
   - 全 20 支 **321 PASS / 9 FAIL**；01–08 = **267/270**；L1 20/20 DIFF=0
9. **★ 第 10 輪（2026-12-31）：A1 `highz-tension` 結構診斷**（`scripts/19`, **9 PASS/0 FAIL** → `docs/21`）
   - **判詞升級**：偏差 = **模型形狀必然**（分箱殘差差 vs 模型差 **逐箱 EXACT 對齊, max |diff| 0.0000**）⟹ 唔係數據異常
   - Δμ(C−ΛCDM) **z>0.2 全負**（FSR 預言暗於 ΛCDM）、峰 **z=1.1（−0.0792 mag）**、**非單調**
   - **判決力**：JWST z∈[0.8,1.2] 需 **94 顆**、[1.2,1.6] **152**、[1.6,2.3] 277、整體 [0.8,2.3] **164**（σ=0.15, 5σ）
   - 現況 30 點 2.3σ 弱偏好 ΛCDM ⟹ 未達判決；08 審計器加 scripts/19 覆蓋 5 條 ⟹ **75/75**、總 **335 PASS / 9 FAIL**
10. **★ 第 11 輪（2026-12-31）：殘留 handoff 補齊**（outgoing 18 → **20**）
   - **A4（分支 C vs D 譜常數）→ O169 請求裁定**：`1.11911398 = 1/⟨v_g⟩_{1..22}` EXACT 但**唔等於任何 ⟨sec⟩_K**（K≤28）⟹ 兩式係兩個唔同譜常數，Δχ²=1.12 統計不可分；請裁 (a) 身份 (b) 權威 (c) 是否發 O76
   - **A6（O221 L-Lor 連續層）→ O221 回執**：本 O docs/12 已引其規範式；本 O **全程只用譜階梯**、未宣稱連續層 SR 已推導 ⟹ 界線一致
   - **A3／A5 已於第 8 輪 handoff 含**（O169：窗律低 ℓ 過渡段、ΔAIC −15.4 覆核請求）
   - **A1 非 handoff 類**（本 O registered、等 JWST 164 顆）；**A2 closed/partial**（M5 已接受 J^PC 不可能，無對象）
11. **★★ 第 12 輪（2026-12-31）：入站 4 條處理 — A4／A5 閉合**
   - **A4 裁定（O169 03:57 第二十輪 docs/30, scripts/35 10/10）**：權威 = **⟨sec⟩_{1..K(z)}（分支 C）**；`1/⟨v_g⟩_{1..22}` = **調和平均**（舊 affine 截距）**淘汰**；裁決工具 πR/Nyquist 端點 ⟨sec⟩₂₈ dev **9.35e−6**（null p=0.0050）
   - **A5 覆核（O169 03:00 第十七輪）**：`ΔAIC = −15.01` ＝ 本 O −15.4 ✓
   - **α 三方一致撤回**（O169 接受 + O76 判 **6.7σ 排除** α=0.1426；新律 b=0.8714±0.0614）
   - **O76 第 54–58 輪**：三讀法 ⟹ 路 C 唯一存活（b=1 恆等）；4^ℓ 源 = K_tree；φ base 排除 23.7σ
   - 落地：`scripts/05` 分支 D 標淘汰（保留負對照）；docs/06 §入站第 12 輪、docs/21 附註；**計數不變（335/9）**|

### 接手時必讀次序

```
README.md → docs/01_problem_record.md §十一 時序索引 → 本檔 §禁區
```

### 禁區（勿重推）

- 質量譜選取規則喺 ε-譜乘積方向（docs/11 三期 null）
- √ε 作質量階梯（docs/16 裁定 m_k = M₀ε_k）
- Σtan²=1247 當新閉式（docs/18：ζ_N 切片）

### 收工條件

- A1 高紅移通過（z>1 精確 D_L 落喺預言帶）⟹ 主條目可評 `closed`
- A2 若無新方向（非 ε-譜）⟹ 維持 partial 並在 README 明示
- C1–C4 全部只經 register；本 O 內禁推

### 全鏈重跑指令

```bash
export PYTHONDONTWRITEBYTECODE=1
for s in 01_verify_fsr_identities 02_generic_n_verification 03_sr_gr_comparison \
         04_finiteness_check 05_observational_tests 06_gemini_walls 07_subproblems_push \
         08_audit_independent 09_difficulty_diagnosis 10_gemini_breakthroughs_verify \
         11_ell_decomposition 12_mass_selection_rules 12b_mass_product_law \
         12c_mass_product_null 13_mass_product_chain 14_local_l_level \
         15_spectral_zeta_odd_s 16_collective_boost 17_fsr_to_sr; do
  /usr/bin/python3 scripts/$s.py > logs/$s.out 2>&1 || echo "FAIL $s"
done
```
