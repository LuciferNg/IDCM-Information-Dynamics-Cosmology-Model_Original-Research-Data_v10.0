#!/usr/bin/env python3
"""
O172 - Step 7: adjudication of the last open item ("88x71 Lagrangian-level")
===========================================================================
A/B follow-up: the two residual items of O172 are re-owned:
  (i)  absolute scale  -> O212 anchor theorem (dof=1) -> O86
  (ii) factor naming   -> O159 naming layer (o159 docs/01 fact 3)
This script checks the structural facts behind the adjudication:

  D1  88*71 = 88^2 - 88*17  (F_proj = 17)
  D2  two structural readings of 71: 88-17 and 2*M_tree + F5
  D3  Gram-Schmidt: 1 - det G/(A*B_w) = rho^2 = 4/3150 (correction is kinematic)
  D4  portal route needs mu_H^2 = mu^2/(4 delta) = 3150/8 = 393.75 (composite)
  D5  tensor attribution: f1 pure chain, f2 pure tree; F_proj=17 is NOT a
      sector invariant -> 88*71 itself has no T-factorization
  D6  route inventory bookkeeping: 18 spectral sums -> C(18,2)*2*2 = 612 forms
  D7  O188 operator theorem: J = S^44 on 176-ring, lambda_m = i^m,
      J^2 = (-1)^m -> odd sector J^2 = -1 EXACT (exact content; label stays)
"""
from mpmath import mp, mpf, sqrt, sin, pi, nstr
import cmath

mp.dps = 50
results = []


def chk(tag, name, cond, detail=""):
    results.append(bool(cond))
    print(f"  [{tag}] {name} {'PASS' if cond else 'FAIL'} {detail}")


Nd, M_tree, F5, F_proj, B = mpf(44), mpf(33), mpf(5), mpf(17), mpf(4)

print("=" * 72)
print("  O172 - Step 7: last item adjudication (A/B/C)")
print("=" * 72)

# D1
lhs = 88 * 71
rhs = 88 ** 2 - 88 * 17
print(f"\n  D1: 88*71 = {lhs} ; 88^2 - 88*17 = {rhs} ; 88*17 = {88*17}")
chk("D1", "88*71 = 88^2 - 88*F_proj", lhs == rhs and 88 * 17 == 1496)

# D2
r1 = 88 - 17
r2 = 2 * 33 + 5
print(f"\n  D2: 71 = 88 - 17 = {r1} ; 2*M_tree + F5 = 2*33+5 = {r2}")
chk("D2", "two structural readings of 71 coincide", r1 == 71 and r2 == 71)

# D3 Gram-Schmidt
g = [4 * sin(pi * k / 176) ** 2 for k in range(1, 89)]
Sg_odd = sum(g[k - 1] for k in range(1, 89, 2))
Sg_even = sum(g[k - 1] for k in range(2, 89, 2))
mu2 = Sg_even - Sg_odd
A = Sg_odd + mu2
Bw = M_tree + mu2
detG = A * Bw - mu2 * mu2
gs = 1 - detG / (A * Bw)
delta = mu2 / ((Nd + 1) * (M_tree + mu2))
print(f"\n  D3: A={nstr(A,10)} B_w={nstr(Bw,10)} detG={nstr(detG,10)}")
print(f"      1 - detG/(A*B_w) = {nstr(gs, 20)} ; delta(O172) = {nstr(delta, 20)}")
chk("D3", "correction = Gram-Schmidt loss = rho^2 (kinematic, exact)",
    abs(gs - delta) < mpf("1e-45"), f"diff {nstr(abs(gs-delta), 4)}")

# D4 portal composite check
muH2 = mu2 / (4 * delta)
vocab = [88, 90, 33, 66, 44, 176, 17, 45, 35, 2, 4, 8, 11, 13, 18, 21, 29,
         55, 71, 89, 123, 132, 137, 272, 528, 1575, 3150, 6240, 6248, 61.5,
         41, 47, 49, 5, 7, 3, 16, 32]
in_vocab = any(abs(muH2 - mpf(v)) < mpf("1e-30") for v in vocab)
print(f"\n  D4: mu_H^2 = mu^2/(4 delta) = {nstr(muH2, 12)} ; 3150/8 = {nstr(mpf(3150)/8, 12)}")
print(f"      matches single named constant? {in_vocab}")
chk("D4", "portal route needs composite mu_H^2 = 3150/8 (not a named constant)",
    abs(muH2 - mpf(3150) / 8) < mpf("1e-40") and not in_vocab)
f1 = mu2 / A
f2 = mu2 / Bw
print(f"      f1 = {nstr(f1,12)} ; f2 = {nstr(f2,12)} ; f1*f2 = {nstr(f1*f2,16)}")
chk("D5a", "delta factorises as f1*f2 (chain fraction x tree fraction)",
    abs(f1 * f2 - delta) < mpf("1e-45"))

# D5 tensor attribution: is F_proj=17 a sector invariant?
sector_inv = {"Sg_odd": Sg_odd, "Sg_even": Sg_even, "M_tree": M_tree,
              "Sigma_lambda": 2 * M_tree, "N_d": Nd, "4N_d": 4 * Nd}
hits = [k for k, v in sector_inv.items() if abs(v - F_proj) < mpf("1e-30")]
print(f"\n  D5: F_proj=17 among sector invariants? {hits}")
chk("D5b", "F_proj=17 is NOT a sector invariant -> 88*71 has no T-factorization",
    len(hits) == 0)

# D6 route inventory bookkeeping
n_sums = 18
forms = (n_sums * (n_sums - 1) // 2) * 2 * 2
print(f"\n  D6: C(18,2)*2*2 = {forms} (O144 docs/14 §6: 612 forms, 0 hits)")
chk("D6", "route inventory count reproduced (612)", forms == 612)

# D7 O188 operator theorem: J = S^44 on 176-ring -> lambda_m = i^m ; odd -> J^2=-1
N = 176
bad_lam, bad_sq = 0, 0
for m in range(N):
    lam = cmath.exp(2j * pi * 44 * m / N)
    if abs(lam - (1j) ** (m % 4)) > 1e-12:
        bad_lam += 1
    if m % 2 == 1:
        if abs(lam * lam + 1) > 1e-12:
            bad_sq += 1
    else:
        if abs(lam * lam - 1) > 1e-12:
            bad_sq += 1
print(f"\n  D7: lambda_m = exp(2*pi*i*44*m/176) ; mismatches vs i^m: {bad_lam} ; "
      f"J^2 = (-1)^m mismatches: {bad_sq}")
chk("D7", "O188 theorem: lambda_m = i^m and J^2 = (-1)^m on 176-ring (odd: -1)",
    bad_lam == 0 and bad_sq == 0)

print("\n" + "=" * 72)
print(f"  O172 Step 7 result: {sum(results)}/{len(results)} PASS")
print("=" * 72)

with open("data/07_lagrangian_adjudication.txt", "w") as f:
    f.write("O172 - Step 7: last-item adjudication (A/B/C)\n")
    for t, ok in zip(["D1", "D2", "D3", "D4", "D5a", "D5b", "D6", "D7"], results):
        f.write(f"{t}: {'PASS' if ok else 'FAIL'}\n")
    f.write(f"88*71 = 88^2 - 88*17 = {lhs}\n")
    f.write(f"delta = rho^2 = {nstr(delta, 20)}\n")
    f.write(f"mu_H^2 = {nstr(muH2, 12)}\n")
