#!/usr/bin/env python3
"""P1 scripts/08 — Ω_b 結構鏈推導 (κ = B⁻² → N_gen = 3 → 3:16:41)
===================================================================
來源: O163 docs/05 §S1 (κ 閾值 → 可見模式 = 3) + O39 (Ω_Λ = ⟨W⟩²/Σγ)
      + O73 docs/16 (O5-1 最終裁定)。數字權威: 3/60, 16/3, 3/19。

推導:
  κ = B⁻² = 1/16 = 0.0625
  e⁻ⁿ > κ → 快子 → 可見;  e⁻ⁿ < κ → 隱藏
  e⁻ⁿ = κ ⟹ n_crit = ln(1/κ) = ln 16 = 2.7726 ⟹ 可見 n = 0,1,2 ⟹ 3 = N_gen
  60 = N_d + B² = 44 + 16
  41 = N_d − N_gen = 44 − 3;   19 = N_gen + B² = 3 + 16
  Ω_b = 3/60; Ω_DM = 16/60; Ω_Λ = 41/60; Ω_m = 19/60
"""
from mpmath import mp, mpf, sqrt, log, sin

mp.dps = 50
phi = (1+sqrt(5))/2
B = phi**3 - phi**-3                      # = 4
kappa = 1/B**2                            # = 1/16

print("="*76)
print("P1 08 — Ω_b 結構鏈 (κ = B⁻² → N_gen = 3 → 3:16:41)")
print("="*76)

print("\n[1] κ 閾值 → 可見模式數")
print(f"  B      = φ³−φ⁻³ = {float(B):.12f}  (=4 EXACT)")
print(f"  κ      = B⁻²    = {float(kappa):.12f}  (=1/16)")
n_crit = log(1/kappa)
print(f"  n_crit = ln(1/κ) = ln 16 = {float(n_crit):.8f}")
visible = [n for n in range(0, 12) if mp.e**(-n) > kappa]
print(f"  e⁻ⁿ > κ 嘅 n = {visible}  ⟹ 可見模式數 = {len(visible)} = N_gen")
assert len(visible) == 3

print("\n[2] 60 = N_d + B²")
N_d = 44; N_gen = 3; two_mu2 = 4
print(f"  60 = {N_d} + {int(B)}² = {N_d + int(B)**2}")
print(f"  41 = N_d − N_gen = {N_d-N_gen};  19 = N_gen + B² = {N_gen+int(B)**2}")
print(f"  L₁₀ = M + Σγ_even = 33 + 90 = 123 = N_gen(N_d−N_gen) = {N_gen*(N_d-N_gen)}")

print("\n[3] 份額 (3:16:41 / 60)")
Ob = mpf(3)/60; ODM = mpf(16)/60; OL = mpf(41)/60; Om = mpf(19)/60
print(f"  Ω_b  = 3/60  = {float(Ob):.10f}")
print(f"  Ω_DM = 16/60 = {float(ODM):.10f}")
print(f"  Ω_Λ  = 41/60 = {float(OL):.10f}")
print(f"  Ω_m  = 19/60 = {float(Om):.10f}")
print(f"  Σ    = {float(Ob+ODM+OL):.12f}  (EXACT 1)")
print(f"  3+16+41 = {3+16+41} = 60 ✓")

print("\n[4] 比値 vs Planck")
r1 = ODM/Ob; r2 = Ob/Om
z1 = float((r1-mpf("5.3643"))/mpf("0.0646"))
z2 = float((r2-mpf("0.156434"))/mpf("0.001596"))
print(f"  Ω_DM/Ω_b = 16/3 = {float(r1):.6f}  vs 5.3643±0.0646 → {z1:+.2f}σ ✓")
print(f"  Ω_b/Ω_m  = 3/19 = {float(r2):.6f}  vs 0.156434±0.001596 → {z2:+.2f}σ ✓")
print(f"  舊 13/2 = +17.58σ 排除; 舊 2/15 = −14.47σ 排除 (O5-1)")

print("\n[5] 強化形式 (O163 docs/39): 60 = 41Σγ/⟨W⟩²")
Sigma_g = 90; W2 = mpf("61.5")
print(f"  Λ 每 dof = ⟨W⟩²/41 = {float(W2/41):.6f}  (=3/2 EXACT)")
print(f"  dof = Σγ/(3/2) = {float(Sigma_g/mpf('1.5')):.1f}")
print(f"  60 = 41×90/61.5 = {float(41*Sigma_g/W2):.10f}")
print(f"  代數等價: Σγ = (3/2)(N_d+B²) ⟺ N_d = 3B²−2μ² = {3*16-2*2}")

print("\n" + "="*76)
print("結論: Ω_b = N_gen/60 = 3/60 (κ=B⁻² 結構強逼); 16/3、3/19 過 Planck;")
print("      60 = 44+16 = 41Σγ/⟨W⟩² (雙重結構錨)")
print("="*76)