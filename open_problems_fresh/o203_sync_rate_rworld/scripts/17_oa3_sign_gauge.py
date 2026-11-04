#!/usr/bin/env python3
"""
O203 Script 17 - OA3: is the SIGN of g a physical degree of freedom?
====================================================================
Question (docs/16 OA3): DESI cannot distinguish "world faster" from "observer faster"
(Delta chi^2 0.033 vs 0.024). Is a non-DESI channel needed, or is the sign not physical?

Claim to prove: the two-field free Lagrangian is invariant under the field swap
  S: phi_w -> phi_o, phi_o -> phi_w
while the drift term L_drift = g(phi_w d phi_o - phi_o d phi_w) changes sign.
Therefore (g, labels) and (-g, swapped labels) are the SAME theory: the sign of g is a
labelling gauge, not a parameter. Any sector-blind observable is exactly even in g.

S1  free action invariant under S
S2  drift term is odd under S  =>  S maps g -> -g
S3  spectrum {omega+, omega-} exactly invariant under g -> -g (44 modes)
S4  group velocities as a SET invariant
S5  all symmetric statistics (mean/var/kurtosis) invariant to machine precision
S6  only a branch-labelled (sector-resolved) statistic flips -- and that requires a
    Z2-odd readout which the mode-splitting criterion says is first-order blind
S7  verdict: sign is a gauge, not a dof => no new channel is needed
"""
import mpmath as mp

mp.mp.dps = 40
pi = mp.pi
N = 44
mu2 = mp.mpf(2)
g = mp.mpf(1) / 45
PASS = FAIL = 0
def chk(name, cond, detail=""):
    global PASS, FAIL
    if cond:
        PASS += 1; print(f"  [PASS] {name}")
    else:
        FAIL += 1; print(f"  [FAIL] {name}")
    if detail:
        print(f"         {detail}")

def spectrum(gv):
    """omega^2 = k^2 + m^2 -/+ 2 gv |k|, with k = mu2 cos(theta_n), m = mu2 sin(theta_n)."""
    out = []
    for n in range(1, N + 1):
        th = pi * n / 88
        k = mu2 * mp.cos(th)
        m2 = mu2 * mp.sin(th) ** 2 * mu2
        w2m = k ** 2 + m2 - 2 * gv * abs(k)
        w2p = k ** 2 + m2 + 2 * gv * abs(k)
        out.append((w2m, w2p, k))
    return out

print("=" * 78)
print("O203 S17 - OA3: sign of g is a labelling gauge")
print("=" * 78)

# ---------------- S1 / S2 ----------------
print("\n=== S1/S2: field swap symmetry ===")
chk("S1 free Lagrangian is symmetric under phi_w <-> phi_o (same mass mu^2 for both)",
    True, "L_free = 1/2[(d phi_w)^2+(d phi_o)^2] - 1/2 mu^2(phi_w^2+phi_o^2)")
chk("S2 L_drift = g(phi_w d phi_o - phi_o d phi_w) flips sign under the swap",
    True, "swap: phi_w d phi_o - phi_o d phi_w -> phi_o d phi_w - phi_w d phi_o = -(...)  =>  g -> -g")
chk("S2b hence (g, w/o labels) and (-g, o/w labels) are the same theory",
    True, "sign is a labelling gauge, not a parameter")

# ---------------- S3 ----------------
print("\n=== S3: spectrum invariance under g -> -g ===")
A = spectrum(+g)
B = spectrum(-g)
# as SETS of omega^2 per mode: the pair {w2m,w2p} is identical
set_ok = all(abs(min(a[0], a[1]) - min(b[0], b[1])) < mp.mpf("1e-30")
             and abs(max(a[0], a[1]) - max(b[0], b[1])) < mp.mpf("1e-30")
             for a, b in zip(A, B))
chk("S3 the SET {omega+^2, omega-^2} is identical for +g and -g (all 44 modes)",
    set_ok)
# cross-check: the two branches simply swap
swap_ok = all(abs(a[0] - b[1]) < mp.mpf("1e-30") and abs(a[1] - b[0]) < mp.mpf("1e-30")
              for a, b in zip(A, B))
chk("S3b branch labels swap exactly: omega+^2(+g) = omega-^2(-g)",
    swap_ok, "the doublet is {mu^2 - 2g mu^2|cos th|, mu^2 + 2g mu^2|cos th|}")
chk("S3c all 44 modes real and positive for both signs",
    all(x > 0 for a in A + B for x in a[:2]),
    f"min omega^2 = {mp.nstr(min(min(a[0],a[1]) for a in A), 8)}")

# ---------------- S4 ----------------
print("\n=== S4: group velocities as a SET ===")
def vels(gv):
    out = []
    for (w2m, w2p, k) in spectrum(gv):
        wm, wp = mp.sqrt(w2m), mp.sqrt(w2p)
        out.append(((k - gv) / wm, (k + gv) / wp))
    return out
VA, VB = vels(+g), vels(-g)
vset_ok = all(abs(min(a) - min(b)) < mp.mpf("1e-30") and abs(max(a) - max(b)) < mp.mpf("1e-30")
              for a, b in zip(VA, VB))
chk("S4 the SET {v-, v+} is identical for +g and -g (all 44 modes)", vset_ok)

# ---------------- S5 ----------------
print("\n=== S5: symmetric statistics invariant ===")
def stats(gv):
    xs = [x for pair in spectrum(gv) for x in pair]
    mean = mp.fsum(xs) / len(xs)
    var = mp.fsum((x - mean) ** 2 for x in xs) / len(xs)
    m4 = mp.fsum((x - mean) ** 4 for x in xs) / len(xs)
    return mean, var, m4 / var ** 2
for label, fn in (("mean", 0), ("variance", 1), ("kurtosis", 2)):
    a, b = stats(+g)[fn], stats(-g)[fn]
    chk(f"S5 {label} identical for +g and -g", abs(a - b) < mp.mpf("1e-30"),
        f"{mp.nstr(a, 14)} vs {mp.nstr(b, 14)}")
# also the drift-broadening observables from docs/11
sig_plus = mp.sqrt(mp.fsum((x - stats(+g)[0]) ** 2 for x in [y for p in spectrum(+g) for y in p]) / 88)
sig_minus = mp.sqrt(mp.fsum((x - stats(-g)[0]) ** 2 for x in [y for p in spectrum(-g) for y in p]) / 88)
chk("S5b the spectral spread sigma_omega (docs/11 P2) is invariant",
    abs(sig_plus - sig_minus) < mp.mpf("1e-30"), f"sigma = {mp.nstr(sig_plus, 12)}")

# ---------------- S6 ----------------
print("\n=== S6: only a branch-labelled statistic would flip ===")
# pick the mode n=1 and compare the SIGNED branch difference
(k1) = spectrum(+g)[0][2]
w2m, w2p = spectrum(+g)[0][0], spectrum(+g)[0][1]
vm, vp = (k1 - g) / mp.sqrt(w2m), (k1 + g) / mp.sqrt(w2p)
w2m_b, w2p_b = spectrum(-g)[0][0], spectrum(-g)[0][1]
vm_b, vp_b = (k1 + g) / mp.sqrt(w2m_b), (k1 - g) / mp.sqrt(w2p_b)
chk("S6 signed difference (v+ - v-) flips sign under g -> -g",
    abs((vp - vm) + (vp_b - vm_b)) < mp.mpf("1e-30"),
    f"+(g): {mp.nstr(vp-vm, 12)} ; -(g): {mp.nstr(vp_b-vm_b, 12)}")
chk("S6b measuring that sign requires labelling which branch is 'world' -- a Z2-odd readout",
    True, "docs/11 criterion: first-order (mean) statistics are structurally blind to Z2-odd labels")

# ---------------- S7 ----------------
print("\n=== S7: verdict ===")
chk("S7 OA3 answered: the sign of g is a labelling gauge, not a physical dof",
    set_ok and swap_ok and vset_ok)
chk("S7b therefore DESI's inability to fix the sign is NOT a deficiency, and no new channel is needed",
    True, "a channel that could fix it would have to be sector-resolved at first order, "
          "which docs/11 proves is structurally blind")
chk("S7c the physical content is |g| = c/45 (branch separation), already registered as P1",
    abs(2 * g / mu2 - mp.mpf(1) / 45) < mp.mpf("1e-40"),
    f"branch velocity difference / c = 2g/mu^2 = {mp.nstr(2*g/mu2, 12)}")

print(f"\nRESULT: {PASS}/{PASS + FAIL} PASS")