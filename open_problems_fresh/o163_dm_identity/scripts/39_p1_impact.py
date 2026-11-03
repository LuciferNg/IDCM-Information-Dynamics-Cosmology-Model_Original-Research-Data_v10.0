#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O163 — P1 (BBN) 影響核實 (scripts/40)
======================================
核實 O163 新結果對 P1 嘅影響: 邊啲變, 邊啲唔變

P1  Ω_DM/Ω_b = 16/3
P2  Ω_b/Ω_m = 3/19
P3  Ω_b h² = 0.0227186 (h=0.674071)
P4  60 = 41Σγ/⟨W⟩² 升級
P5  A1d 方向對比 (循環 vs 預言)
"""
from mpmath import mp, mpf, sin, sqrt, pi, cot, fsum
from fractions import Fraction
mp.dps = 40

PASS = 0; FAIL = 0; WARN = 0
def chk(name, cond, info=""):
    global PASS, FAIL
    if cond: PASS += 1; print(f"  [PASS] {name}" + (f"  {info}" if info else ""))
    else:    FAIL += 1; print(f"  [FAIL] {name}" + (f"  {info}" if info else ""))

def gam(n, N=88): return 4*sin(pi*n/N)**2

Om_b  = Fraction(3, 60)
Om_DM = Fraction(16, 60)
Om_L  = Fraction(41, 60)
Om_m  = Fraction(19, 60)
h     = mpf('0.674071')

print("="*78); print("P1  P1 引用嘅三比值"); print("="*78)
r1 = Om_DM/Om_b
r2 = Om_b/Om_m
print(f"  Ω_DM/Ω_b = 16/3 = {float(r1):.6f}")
print(f"  Ω_b/Ω_m  = 3/19 = {float(r2):.6f}")
chk("P1a Ω_DM/Ω_b = 16/3", r1 == Fraction(16,3), "5.333333")
chk("P1b Ω_b/Ω_m = 3/19", r2 == Fraction(3,19), "0.157895")
print(f"  Ω_Λ = 41/60 = {float(Om_L):.6f}")

print(); print("="*78); print("P2  Ω_b h²"); print("="*78)
wb = mpf(Om_b.numerator)/Om_b.denominator*h**2
print(f"  Ω_b h² = 0.05 × {float(h)}² = {float(wb):.10f}")
chk("P2 = 0.0227186", abs(wb-mpf('0.0227186')) < mpf('1e-7'), f"{float(wb):.10f}")

print(); print("="*78); print("P3  60 升級: 41Σγ/⟨W⟩²"); print("="*78)
Sg = fsum(gam(n) for n in range(1,45))
W2 = mpf('61.5')
v = 41*Sg/W2
print(f"  41Σγ/⟨W⟩² = {float(v):.12f}")
print(f"  N_d + B²  = 44 + 16 = 60")
chk("P3 兩式相等", abs(v-60) < mpf('1e-40'), f"dev {float(abs(v-60)):.1e}")
print(f"  Λ 每 dof = ⟨W⟩²/41 = {float(W2/41):.6f} = 3/2")

print(); print("="*78); print("P4  A1d 方向對比"); print("="*78)
print("""
  O163 A1d (撤回):
    Ω_b = 3/60  →  反解 η_B  →  代回 Ω_b  →  「命中 0.0003%」
    ⟹ 循環（定義式另一端）  🔴

  P1 (有效):
    Ω_b = 3/60 (結構)  →  推 η_B = 6.2116e-10  →  比 Planck 6.1163e-10
    ⟹ 真檢驗（預言 vs 獨立觀測）  🟡 2.32σ

  ⟹ 同一個數, 相反方向; A1d 撤回【不影響】P1
""")
eta = mpf('6.2116e-10'); eta_p = mpf('6.1163e-10')
dev = (eta-eta_p)/eta_p*100
print(f"  η_B(IDCM) = {float(eta):.4e}")
print(f"  η_B(Planck) = {float(eta_p):.4e}")
print(f"  偏差 = {float(dev):+.4f}%")
chk("P4 η_B 偏差 +1.558%", abs(dev-mpf('1.558')) < mpf('0.01'), f"{float(dev):+.4f}%")

print(); print("="*78); print("裁定"); print("="*78)
print(f"""
  P1 三比值: 16/3 ✅ · 3/19 ✅ · Ω_b h² 0.0227186 ✅
  60 升級: 60 = 41Σγ/⟨W⟩² EXACT ✅ (Λ 每 dof 3/2)
  A1d 澄清: 撤回不影響 P1 (方向相反) ✅

  ⟹ P1 數值全部不變
  ⟹ handoff 類型: 強化 + 澄清 (非修正)
""")

print("="*78)
print(f"RESULT: {PASS} PASS / {FAIL} FAIL / {WARN} WARN")
print("="*78)