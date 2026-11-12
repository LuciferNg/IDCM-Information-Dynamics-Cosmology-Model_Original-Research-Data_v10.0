# O140 — 有限譜化相對論（Finite-Spectral Relativity, FSR）

> **狀態**: 🟡 `partial`（register: `v10.0/O140` / verdict `partial`）
> **位置**: `open_problems_fresh/o140_finite_spectral_relativity/`
> **最終結果**: [`final_result.md`](final_result.md)｜**主文檔**: [`docs/01_problem_record.md`](docs/01_problem_record.md)｜**接手入口**: [`SESSION_START.md`](SESSION_START.md)

## 一句話

由 44-site K_chain 譜（`ε_k = 4sin²(πk/88)`）建構一套**零參數**相對論：SR 嘅連續譜換成有限階梯，`v_n = c·cos(πn/88)`、`γ_n = csc(πn/88)`，SR 恆等式 `γ = 1/√(1−v²/c²)` **精確保留**，`ℓ→∞` 極限回復 SR（17/17）。

## 核心結果（帶出處）

| 結果 | 式子 | 出處 |
|:--|:--|:--|
| 速度階梯 | `v_n = c·cos(πn/88)`，`v₄₄ = 0`（Nyquist） | docs/03 §2.1 |
| Lorentz 因子 | `γ_n = csc(πn/88)`，`γ₄₄ = 1` | docs/03 §2.1 |
| 快度 | `η_n = ln cot(πn/176)` | docs/03 §2.3 |
| Doppler | `D_n = e^{η_n} = cot(πn/176)` | docs/03 §2.4 |
| 質量殼 | `E_n = m c²csc(πn/88)`、`p_n = m c cot(πn/88)`，`E²−p²c²=m²c⁴` 精確 | docs/03 §3 |
| 質量階梯 | `m_k = M₀·ε_k = M₀·4sin²(πk/88)`（= O137 正典 γ_n 譜） | docs/16 |
| 單模可達比上限 | `γ₄₄/γ₁ = 4/γ₁ = 784.9647`（γ₄₄=4, γ₁=4sin²(π/88) 直算） | docs/03 §2.1 |
| 譜 zeta | `ζ_N(1)=(2N²+1)/12`、`ζ_N(2)=(8N⁴+20N²+17)/720`、`s=1..7` 全有理閉式 | docs/13 |
| 尺度精化 | `N_ℓ = 88·4^ℓ`，`Δv = 3π²/(2N_ℓ²)`，`ℓ→∞` 回復 SR | docs/15 |
| 光速 | 光子 = 零模 Goldstone，零色散 `c_W = R_world·ω_ring` | docs/07 |

## 驗證狀態（2026-10-25 全鏈 audit）

```
scripts 19 支：19/19 exit 0，全數兩跑 byte-identical（L1）
PASS/FAIL：313 PASS / 7 FAIL（7 個 FAIL 全屬預期實證負結果）
  01–08（docs 舊稱 260/261）→ 誠實化後 255/256
誠實化：14 處空洞 check(...,True) 已改 note()（權威對照檔 `docs/20_vacuous_check_correction.md`）
data 14/14 deterministic、零時間戳；交叉引用 0 斷
```

## 檔案

| 類 | 數量 | 備註 |
|:--|--:|:--|
| docs | 22 | 01 = 主文檔（含 §十一 時序索引／§十二 水位 38 項）|
| scripts | 19 | 01–17 + 12b/12c |
| logs | 19 | 01–17，全數兩跑一致 |
| data | 14 | JSON 輸出，deterministic |

## Handoff 狀態（2026-10-25）

| 方向 | 對象 | 狀態 |
|:--|:--|:--|
| incoming | O137（ζ_N(1) 2× 錯 + 質量語義） | ✅ 2026-10-10 回覆 |
| incoming | O244（T4 unblock 質量語義） | ✅ 2026-10-10 裁定 |
| incoming | O246（Σtan²=1247 新閉式） | ✅ 2026-10-11 判不接納（docs/17/18）|
| outgoing | O137（FSR-QFT 對接） | ✅ O137 承接 56/56，尾巴交 O244（已 closed）|

## 開放問題

現時開放項見 [`docs/01_problem_record.md`](docs/01_problem_record.md) §十二 水位表 與 register 子項狀態（`O140/highz-tension` registered、`O140/k-n-dual-index` partial、其餘 4 子項 closed）。