# O140 — 有限譜化相對論 (Finite-Spectral Relativity, FSR)

## 狀態: 🟡 部分閉合 (keep open — 6 子項: 4 closed / 1 partial / 1 registered; 高紅移 z>0.8 張力待 JWST)｜最後更新 2026-10-25

## 結論
從第一性原理(有限譜+離散波動方程+相對論原理)建立自足相對論體系，IDCM 是 N=44 特例；不引用任何 IDCM 痕跡。SR 全部方程在離散階梯上精確成立(16/16)，GR 由譜作用量導出；有限譜使理論 UV 完備(20/20)，不再有發散與奇點。Gemini 四道牆全部攻破(9/9)，三個無主子問題已推(39/39)，獨立審計 64/64。

## 關鍵公式
- v_n = c·cos(πn/2N) (速度階梯)
- γ_n = csc(πn/2N) = 2/√ε_n (Lorentz 階梯)
- η_n = ln cot(πn/4N) = atanh(v_n/c) (快度格子)
- D_n = cot(πn/4N) (Doppler)
- E² − p²c² = m²c⁴ (離散質量殼精確)
- ζ_N(1) = (2N²+1)/12, ζ_N(2) = (8N⁴+20N²+17)/720 (譜 zeta 閉式)
- E_{k,n} = 2M₀c²√(ε_k/ε_n) (雙指標統一)
- 尺度精化: N_ℓ = 44·4^ℓ, SR = ℓ→∞
- 光子: Goldstone 相位模 δv/c ≡ 0 (零色散)

## 依賴
O140 ← 無 (第一性原理); 宇宙學應用 → O76 (1+z=4^ℓ), → O137 (FSR-QFT, 擱置)

## 密度基準 (O208)
- N_search = 1 (唯一結構: 三公理確定全譜)
- N_mc = 10⁶ (Pantheon+ z-離散階 null), seed 隨機
- ★ 2026-12-05 三分支（見 docs/06 §更正上節判詞 1）：
  - 分支 A（O169 窗律 + O76 α=0.1426）：d_obs = **2077.5**（Δ = +75.3 🔴）
  - 分支 B（O169 窗律 + α=0）：d_obs = **2165.4**（Δ = +163.2 🔴）
  - **分支 C（O169 漸近式 + α=0）：d_obs = 1988.8**（Δ = **−13.4** 🟢）；vs d_lcdm = 2002.1
- BIC（分支 C, N=1701, ln N = 7.44）：FSR 1988.8+1×7.44 = **1996.2** vs ΛCDM 2002.1+2×7.44 = **2017.0** ⟹ ΔBIC = **−20.8**（強偏好 FSR）
- q_obs = **12/15**（scripts/05 四分支後；3 FAIL 全屬實證負結果：分支A、分支B、高紅移 31.8 vs 26.7）⟹ 仍 🟡 待 JWST z>1 判決區
- ⚠️ q_obs／BIC 之**判定規則**屬 O208 方法論，本 O 只報數字，規則變更由 O208 裁決

---

## ⚠️ 更正（2026-10-25, append-only — 原文不動）

**空洞 check 誠實化**：14 處 `check("…", True)` 概念陳述／定義恆真／無結論項已改 `note()`（唔入 PASS/FAIL 分母）；權威對照檔 `docs/20_vacuous_check_correction.md`。
本文所引舊計數與新值對照如下；**FAIL 數不變，物理／數學結論零影響**（改動全屬概念陳述，無一涉及計算式）。

| 舊值（本文） | 新值 | 差異來源 |
|:--|:--|:--|
| 260/261 | **255/256** | 誠實化後 |
| 16/16、10/11、64/64 | **15/15、7/8、63/63** | 同上 |

---

## 更新（2026-10-25, 第 4 輪 audit-verify）

### 驗證狀態（權威數字）

| 項 | 值 | 出處 |
|:--|:--|:--|
| L1 兩跑 byte-identical | **21/21 DIFF=0** | logs/01–19 |
| L2 獨立審計器 | scripts/08 **75/75** | logs/08 |
| L3 逐 doc 數字核 | 全對（docs/18–20） | docs/19 |
| L4 交叉引用 | **0 斷** | docs/19 §五 |
| 全 21 支 PASS/FAIL | **335 PASS / 9 FAIL**（FAIL 全屬實證負結果）| docs/21 ＋ docs/20 §二 ＋ docs/06 §更正/§入站 ＋ docs/12 §重大更正 |
| 01–08 誠實化＋O169 傳播＋ħc 更正 | 260/261 → 255/256 → **272/275** | docs/20 ＋ docs/06 ＋ docs/12 ＋ docs/21 |
| data | 16/16 deterministic、零時間戳 | data/ |

### 子項狀態（register 實況）

```
🟢 closed  FSR-to-SR（17→15/15 誠實化後）、spectral-zeta、local-l-level、velocity-composition
🟡 partial k-n-dual-index（質量表校準三期 null）
📄 registered highz-tension（等 JWST z>1 精確 D_L）
```

### Handoff（2026-10-25）

| 方向 | 對象 | 狀態 |
|:--|:--|:--|
| in | O137 / O244 / O246 | ✅ 全部已回 |
| out | O137（FSR-QFT） | ✅ 已發 |

### 新增文檔

- `README.md` ＋ root `01_problem_record.md` — 四件套補齊
