# O140 — 有限譜化相對論 (Finite-Spectral Relativity, FSR)

## 狀態: 🟡 部分閉合 (keep open — 6 子項: 4 closed / 1 partial / 1 registered; 高紅移 z>0.8 張力待 JWST)｜最後更新 2026-11-07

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
- d_obs = 2006.8 (FSR χ²) vs d_lcdm = 2002.1 (Δ=+4.7, 零參數)
- BIC: FSR 2006.8 vs ΛCDM 2046.7 (ΔBIC = −39.9, 壓倒性)
- q_obs = 10/11 → 🟡 (高紅移 z>0.8 +0.1mag 張力, 待 JWST 判決區 z>0.5)

---

## ⚠️ 更正（2026-10-25, append-only — 原文不動）

**空洞 check 誠實化**（權威檔 `docs/21_vacuous_check_correction.md`）：14 處 `check("…", True)` 概念陳述／定義恆真／無結論項已改 `note()`（唔入 PASS/FAIL 分母）。
本文所引舊計數與新值對照如下；**FAIL 數不變，物理／數學結論零影響**（改動全屬概念陳述，無一涉及計算式）。

| 舊值（本文） | 新值 | 差異來源 |
|:--|:--|:--|
| 260/261 | **255/256** | 誠實化後 |
| 16/16、10/11、64/64 | **15/15、7/8、63/63** | 同上 |

---

## 更新（2026-11-07, 第 4 輪 audit-verify — append-only）

### 驗證狀態（權威數字）

| 項 | 值 | 出處 |
|:--|:--|:--|
| L1 兩跑 byte-identical | **19/19 DIFF=0** | logs/01–17 |
| L2 獨立審計器 | scripts/08 **63/63** | logs/08 |
| L3 逐 doc 數字核 | 全對（docs/20–22） | docs/20 |
| L4 交叉引用 | **0 斷** | docs/20 §五 |
| 全 19 支 PASS/FAIL | **313 PASS / 7 FAIL**（FAIL 全屬預期負結果）| docs/21 §二 |
| 01–08 誠實化 | 260/261 → **255/256** | docs/21 |
| data | 14/14 deterministic、零時間戳 | docs/20 §三 |

### 子項狀態（register 實況）

```
🟢 closed  FSR-to-SR（17→15/15 誠實化後）、spectral-zeta、local-l-level、velocity-composition
🟡 partial k-n-dual-index（質量表校準三期 null；J^PC 不可解封 — docs/22 §2.4）
📄 registered highz-tension（等 JWST z>1 精確 D_L）
```

### Handoff（2026-11-07）

| 方向 | 對象 | 狀態 |
|:--|:--|:--|
| in | O137 / O244 / O246 / M4×2 | ✅ 全部已回 |
| in | **M5（10-28，route E4）** | ✅ **11-07 回覆**：P=(−1)^{k+1} 可給；J／C 不可；J^PC 自由度不足 ≥1 |
| out | O137（FSR-QFT）／M4／**M5** | ✅ 全部已發 |

### 新增文檔

- `docs/21_vacuous_check_correction.md` — 14 處空洞 check → note()，PASS 分母誠實化
- `docs/22_m5_handoff_processing.md` — M5 三項接口判定
- `docs/23_current_gaps.md` — 缺口四分類（A3／B4／C4／D7）＋ 收工判據
- `README.md` ＋ root `01_problem_record.md` — 四件套補齊
