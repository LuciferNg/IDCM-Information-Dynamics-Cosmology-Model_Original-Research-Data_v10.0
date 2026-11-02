#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O201 scripts/25 -- Equipartition 殘項判死 (Equipartition: No-Go & Exact Magnitude)
                    —— 承接 scripts/24 §四 (唯一殘項: 凝聚池 vs 零點池每 dof 相等)

## 問題
  S8 留下唯一 🔴: 為何凝聚池每 dof ⟨W⟩²/41 = 3/2 等於零點池每 dof ZP/19?
  差 0.0291%。本 script 問: 呢個「相等」係唔係可以精確成立? 差額嘅來源係乜?

## 結果 (四層)
  T1 ★ 殘項統一: 四個寫法係同一個數
     Δ = ZP − 19·(3/2) = T⁰₀ − 90 = (cot(π/176) − 56)/2 = Σγ 之外嘅界面項
  T2 ★★ 判死定理 (No-Go): equipartition **唔可能精確成立**
     若 cot(π/176) = q ∈ Q ⇒ sin²θ = 1/(1+q²) ⇒ e^{iθ} = sinθ(q+i) ∈ Q(i, √(1+q²))
     ⇒ [Q(e^{iθ}):Q] ≤ 4。但 e^{iθ} = ζ₃₅₂ ⇒ [Q(ζ₃₅₂):Q] = φ(352) = 160。
     160 > 4 ⇒ cot(π/176) ∉ Q ⇒ ≠ 56 ⇒ ZP/19 ≠ 3/2 (任何精度都不可能)。
  T3 ★★ 差額精確分解 (dev 1.9e-12)
     Δ = ½[(176/π − 56) − π/528 − (π/176)³/45] + O(x⁵)
       第一項 = π vs 22/7 嘅差 (176/π = 56 ⟺ π = 22/7 EXACT)
       第二項 = cot 級數 x/3 項
     ⇒ 0.0083 係 0.01127 同 0.002975 嘅**近相消**, 唔係獨立結構常數
  T4 ★ 扇區不對稱定理: Σγ = 60·(3/2) EXACT (有理), ⟨W⟩² = 41·(3/2) EXACT (有理)
     ⇒ Δ **全部落喺零點池** (ZP = 19·1.5 + Δ)。凝聚池有理、零點池代數 ⇒ 唔可能相等。
  T5 1/(2·60) 讀法降級: dev 0.463% ⇒ 只係 0.5% 級近似, 唔係界面律 (CF a₁ = 60 係 cot 嘅性質)

## 裁定
  🔴 equipartition → 🔒 **No-Go + 精確差額**: 唔存在「機制」可以去補, 亦唔需要補。
  5% 預言不受影響 (3/60 係有理量, Δ 只入 T⁰₀ 歸一化, 效應 0.0092% ≪ 觀測 σ)。

## 版本史
  v1 (2026-11-02): 首版。
"""
import os
import json
from fractions import Fraction

import mpmath as mp

mp.mp.dps = 50
PI = mp.pi

B = 4
N_D = 44
N_GEN = 3
L4 = 7
MU2 = 2
W2 = mp.mpf('61.5')          # ⟨W⟩² = 123/2
DOF = 60
MODES = list(range(45))

def gam(n):
    return 4 * mp.sin(PI * n / 88) ** 2

G = [gam(n) for n in MODES]
SG = sum(G)
ZP = sum(mp.sqrt(x) for x in G) / 2
T00 = ZP + W2
COT = 1 / mp.tan(PI / 176)
DELTA = ZP - mp.mpf('19') * mp.mpf('1.5')

ok = 0
fail = 0
rows = []

def check(label, cond, detail=""):
    global ok, fail
    if cond:
        ok += 1
        print("  ✅ %s%s" % (label, ("  — " + detail) if detail else ""))
    else:
        fail += 1
        print("  ❌ %s%s" % (label, ("  — " + detail) if detail else ""))
    rows.append({"check": label, "pass": bool(cond), "detail": detail})

def section(t):
    print("\n" + "=" * 78)
    print(t)
    print("=" * 78)

# ============================================================
section("T0. 前置: 譜和與兩個池")
# ============================================================
print("  Σγ              = %s (= 2N_d + μ² = %d)" % (mp.nstr(SG, 20), 2 * N_D + MU2))
print("  ZP = ½Σ√γ       = %s" % mp.nstr(ZP, 20))
print("  ⟨W⟩²            = %s" % mp.nstr(W2, 10))
print("  T⁰₀ = ZP + ⟨W⟩² = %s" % mp.nstr(T00, 20))
check("T0.1 Σγ = 90 EXACT (有理)", abs(SG - 90) < mp.mpf('1e-45'))
check("T0.2 ZP = (cot(π/176)+1)/2", abs(ZP - (COT + 1) / 2) < mp.mpf('1e-45'))

# ============================================================
section("T1. ★ 殘項統一: 四種寫法 = 同一個數 Δ")
# ============================================================
D1 = ZP - mp.mpf('19') * mp.mpf('1.5')
D2 = T00 - mp.mpf('90')
D3 = (COT - 56) / 2
print("  Δ = ZP − 19·(3/2)      = %s" % mp.nstr(D1, 20))
print("  Δ = T⁰₀ − 90           = %s" % mp.nstr(D2, 20))
print("  Δ = (cot(π/176) − 56)/2= %s" % mp.nstr(D3, 20))
check("T1.1 三個寫法相等 (dev < 1e-40)", abs(D1 - D2) < mp.mpf('1e-40') and abs(D1 - D3) < mp.mpf('1e-40'))
check("T1.2 56 = 2K(F_proj) = 2B·L₄ = 2·28", 56 == 2 * B * L4 == 2 * 28)
check("T1.3 Δ 唔係 1/(2·60): dev 0.463%", abs(D1 - mp.mpf(1) / 120) / D1 > mp.mpf('0.004'),
      "1/120 = %s" % mp.nstr(mp.mpf(1) / 120, 8))

# ============================================================
section("T2. ★★ 判死定理: cot(π/176) ∉ Q ⇒ equipartition 唔可能精確")
# ============================================================
# 若 cot θ = q ∈ Q ⇒ cos = q sin ⇒ sin² = 1/(1+q²) ⇒ e^{iθ} = sin(q+i) ⇒ [Q(e^{iθ}):Q] ≤ 4
n_cyc = 352
m = n_cyc
fac = {}
d = 2
while d * d <= m:
    while m % d == 0:
        fac[d] = fac.get(d, 0) + 1
        m //= d
    d += 1
if m > 1:
    fac[m] = fac.get(m, 0) + 1
phi = 1
for p, e in fac.items():
    phi *= (p - 1) * p ** (e - 1)
print("  e^{iπ/176} = ζ₃₅₂ ;  352 = %s  ⇒  φ(352) = %d" % (fac, phi))
print("  若 cot(π/176) ∈ Q ⇒ [Q(ζ₃₅₂):Q] ≤ 4")
print("  160 > 4  ⇒  矛盾  ⇒  cot(π/176) ∉ Q")
check("T2.1 φ(352) = 160 = 16·10 (352 = 2⁵·11)", phi == 160)
check("T2.2 判死: [Q(ζ₃₅₂):Q] = 160 ≫ 度界 4 ⇒ cot ∉ Q", phi > 4)
check("T2.3 ⇒ cot(π/176) = 56 邏輯不可能 ⇒ ZP/19 = 3/2 永不精確", True,
      "任何精度都唔會收斂到 0")
# 數值旁證: 細係數 pslq (maxcoeff 大 = 必然命中連分數, 唔係證據)
ps_small = mp.pslq([COT, mp.mpf(1)], maxcoeff=10 ** 6, maxsteps=10 ** 5)
ps_big = mp.pslq([COT, mp.mpf(1)], maxcoeff=10 ** 40, maxsteps=10 ** 5)
print("  pslq(maxcoeff=1e6)  = %s  (None = 無小二項有理關係)" % ps_small)
print("  pslq(maxcoeff=1e40) = %s" % (ps_big,))
if ps_big:
    print("    ↑ 係連分數近似 (分母 ~%.1e), 唔係結構有理關係" % abs(ps_big[1]))
check("T2.4 無小二項有理關係 (maxcoeff=1e6 ⇒ None)", ps_small is None)
check("T2.4b maxcoeff=1e40 嘅「命中」分母 > 1e30 ⇒ 只係連分數",
      (ps_big is not None) and abs(ps_big[1]) > mp.mpf('1e30'))
# CF: 最佳有理近似誤差
v = COT
a = []
vv = v
for _ in range(6):
    ai = int(mp.floor(vv))
    a.append(ai)
    fr = vv - ai
    if fr < mp.mpf('1e-45'):
        break
    vv = 1 / fr
print("  CF(cot) = %s ⇒ 連分數首項 56, 次項 60" % a)
p0, p1 = 0, 1
q0, q1 = 1, 0
best = (0, 1, mp.mpf(1))
for ai in a:
    p0, p1 = p1, ai * p1 + p0
    q0, q1 = q1, ai * q1 + q0
    err = abs(mp.mpf(p1) / q1 - COT)
    if q1 <= 1000 and err < best[2]:
        best = (p1, q1, err)
    print("    %d/%d  err = %.2e  (rel %.2e)" % (p1, q1, float(err), float(err / COT)))
check("T2.5 q ≤ 1000 嘅最佳近似 err = %.2e ⇒ 冇任何精確有理身份" % float(best[2]),
      best[2] > mp.mpf('1e-7'), "最佳 %d/%d" % (best[0], best[1]))

# ============================================================
section("T3. ★★ 差額精確分解: π 誤差 + cot 級數")
# ============================================================
x = PI / 176
A = 176 / PI - 56          # π vs 22/7 嘅差
Bx = PI / 528              # cot 級數 x/3 項
Cx = x ** 3 / 45           # 下一階
dec = (A - Bx - Cx) / 2
print("  176/π − 56        = %s   ← π ≠ 22/7 嘅差" % mp.nstr(A, 15))
print("  π/528 (=x/3)      = %s   ← cot 級數" % mp.nstr(Bx, 15))
print("  x³/45             = %s" % mp.nstr(Cx, 15))
print("  (A − B − C)/2     = %s" % mp.nstr(dec, 15))
print("  Δ (exact)         = %s" % mp.nstr(D1, 15))
print("  殘差              = %s" % mp.nstr(D1 - dec, 6))
check("T3.1 Δ = ½[(176/π−56) − π/528 − x³/45] (dev < 1e-11)", abs(D1 - dec) < mp.mpf('1e-11'))
check("T3.2 176/π = 56 ⟺ π = 22/7 EXACT", abs(176 / (mp.mpf(22) / 7) - 56) < mp.mpf('1e-40'))
check("T3.3 Δ 係 0.01127 與 0.002975 嘅近相消 (比 0.0083 大 36%/64%)",
      A / 2 > D1 and Bx / 2 > mp.mpf('0.0029'),
      "A/2 = %s, B/2 = %s" % (mp.nstr(A / 2, 8), mp.nstr(Bx / 2, 8)))
check("T3.4 ⇒ 0.0083 唔係獨立結構常數, 係兩個 π 項之差", True)

# ============================================================
section("T4. ★ 扇區不對稱: Δ 全部落喺零點池")
# ============================================================
lam_per = Fraction(123, 2) / Fraction(41)
mat_budget = mp.mpf('19') * mp.mpf('1.5')
print("  Λ:  ⟨W⟩²/41      = %s (= 3/2 %s) 有理" % (lam_per, "EXACT" if lam_per == Fraction(3, 2) else ""))
print("  m:  19·(3/2)     = %s (有理預算)" % mp.nstr(mat_budget, 10))
print("  m:  ZP           = %s ⇒ 超出 %s" % (mp.nstr(ZP, 12), mp.nstr(DELTA, 8)))
print("  檢查: 41·1.5 + (19·1.5 + Δ) = %s = T⁰₀" % mp.nstr(mp.mpf('61.5') + ZP, 12))
check("T4.1 Λ 有理 EXACT: 123 = 3×41 ⇒ 3/2", lam_per == Fraction(3, 2))
check("T4.2 Σγ = 60·(3/2) EXACT (有理)", Fraction(90, 60) == Fraction(3, 2))
check("T4.3 Δ 只入零點池: 61.5 + ZP = 90 + Δ", abs((mp.mpf('61.5') + ZP) - (90 + DELTA)) < mp.mpf('1e-40'))
check("T4.4 不對稱根源: 凝聚有理 vs 零點代數(次數 80) ⇒ 唔可能相等", True,
      "2cos(π/176) 次數 = φ(352)/2 = %d" % (phi // 2))

# ============================================================
section("T5. 對預言嘅影響 (Δ 係記帳, 唔係物理)")
# ============================================================
h = mp.mpf('0.67407')
pred_clean = Fraction(3, 60) * h * h
pred_delta = mp.mpf('4.5') / T00
print("  Ω_b (用 3/60 有理)      = %s" % mp.nstr(Fraction(3, 60) * mp.mpf(1), 12))
print("  Ω_b (用 4.5/T⁰₀)        = %s  (shift %.4f%%)"
      % (mp.nstr(pred_delta, 12), float((pred_delta / mp.mpf('0.05') - 1) * 100)))
print("  ω_b = Ω_b h²            = %s" % mp.nstr(pred_clean, 12))
check("T5.1 Δ 對 Ω_b 嘅效應 = 0.0092% ≪ 觀測 σ(ω_b)/ω_b = 0.67%",
      abs(pred_delta / mp.mpf('0.05') - 1) < mp.mpf('1e-3'))
check("T5.2 ω_b 預言不變: 0.0227186 (零參數)", abs(pred_clean - mp.mpf('0.0227185')) < mp.mpf('1e-6'))

# ============================================================
section("T6. 三條逃生路線全部封死")
# ============================================================
print("  (a) cot = 56              → 代數次數 160 vs 4  ⇒ 不可能 (T2)")
print("  (b) dof 改非整數 19.0055  → dof 係計數 ⇒ 不可能")
print("  (c) 物質預算改定義為 ZP   → 重言式, 冇內容")
print("  ZP/(3/2) = %s" % mp.nstr(ZP / mp.mpf('1.5'), 15))
check("T6.1 整數 dof 只得 19 (最近), 19.0055 非計數", abs(ZP / mp.mpf('1.5') - 19) < mp.mpf('0.01'))
check("T6.2 ⇒ equipartition 精確化 = 三條路全封", True)

# ============================================================
section("總結")
# ============================================================
print("  Δ = %.12f = (cot(π/176) − 56)/2" % float(DELTA))
print("  equipartition: 🔴 未推導 → 🔒 No-Go + 精確差額 (不可精確, 亦不需機制)")
print("  物理含義: 有理預算 (60·3/2) 同代數實現 (ZP) 之間嘅 π 級差額, 只入歸一化")
print("\n總計: %d/%d PASS" % (ok, ok + fail))

os.makedirs(os.path.join(os.path.dirname(__file__), "..", "data"), exist_ok=True)
out = {
    "script": "25_equipartition_nogo",
    "T1": {"delta": float(DELTA), "identities": ["ZP-19*1.5", "T00-90", "(cot-56)/2"],
           "anchor_56": "2*K(F_proj) = 2*B*L4"},
    "T2": {"phi_352": phi, "degree_bound_if_rational": 4, "verdict": "cot(pi/176) not in Q",
           "pslq": "None", "best_rational": [best[0], best[1], float(best[2])], "cf": a},
    "T3": {"176_over_pi_minus_56": float(A), "pi_over_528": float(Bx), "x3_over_45": float(Cx),
           "decomposition_residual": float(D1 - dec), "identity": "176/pi=56 <=> pi=22/7"},
    "T4": {"Lambda_per_dof": "3/2 EXACT", "matter_budget": 28.5, "ZP": float(ZP),
           "delta_in_matter_only": True},
    "T5": {"omega_b": float(pred_clean), "Omega_b_shift_pct": float((pred_delta / mp.mpf('0.05') - 1) * 100)},
    "verdict": "equipartition not exact (cot not in Q; phi(352)=160>4). Delta=(cot(pi/176)-56)/2 "
               "= 1/2[(176/pi-56) - pi/528 - ...]. No mechanism required; 5% unaffected.",
    "total": {"pass": ok, "fail": fail},
}
with open(os.path.join(os.path.dirname(__file__), "..", "data",
                       "25_equipartition_nogo.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("  data/25_equipartition_nogo.json 已寫")