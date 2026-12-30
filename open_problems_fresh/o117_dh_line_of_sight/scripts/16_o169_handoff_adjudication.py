#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O117/16 -- O169 -> O117 handoff adjudication (2026-12-30 handoff; answered 2026-12-31)

Question (O169 docs/19 s2c):
  O18 R15c reports chi2(D_M/rd)=3.6256/6 but chi2(D_H/rd)=55.6967/6 (R=15.36x)
  with O169's m=6 E(l) law, 83.8% from the single DESI Ly-alpha point, sigma=0.101
  -> pull 6.83 sigma (old 0.532 -> 1.30 sigma).  Asks O117 to judge:
    (i) D_H-side sigma convention;
    (ii) whether the D_H tension belongs to O117's domain;
    (iii) alignment with the O170 arch kernel M(l) (chi2(D_H)=3.4712/6).

This script independently recomputes everything from raw DESI DR2 Table 6 values
(no import of, or reading from, O117 scripts; formula constants cited in docstring).

Result (adjudication):
  (i)  sigma(D_H/r_d, Lyalpha) = 0.101 is canon (DESI DR2 Table 6; O117 docs/03).
       0.532 was the Lyalpha D_M error (row-order swap in the v9.0 covariance).
  (ii) O18's D_H is NOT an independent D_H projection: they set H = c/(dD_M/dz)
       (flat-FRW identity D_H = c/H = dD_C/dz), which is exactly the relation
       O117 diagnosed as invalid in IDCM (docs/05: D_H != dD_A/dz; independent
       projections).  So the 55.7/6 "tension" is the known derivative failure
       (same class as the original v10.0 59.1/6), NOT a failure of O169's D_M law.
  (iii) D_H's canon radial law is the O170 arch kernel M(l): chi2(D_H)=3.4712/6,
       Lyalpha pull -0.30 sigma.  Two independent projections: D_M via O169 E(l),
       D_H via O170 M(l); no derivative bridge is required.

Writes data/16_o169_handoff_adjudication.json ; prints PASS: n/n.
"""
import json
import math
import os
import mpmath as mp

mp.mp.dps = 50
PI = mp.pi
R = mp.mpf("4129.94")
RD = PI * R / 88 * mp.mpf(420) / 421
C = mp.mpf("299792.458")
BNEW = 22 / mp.fsum(mp.cos(PI * n / 88) for n in range(1, 23))

# DESI DR2 Table 6 (O170 data/01; O117 docs/03): z, D_M/r_d, sM, D_H/r_d, sH
T6 = [
    ("LRG1", "0.510", "13.588", "0.167", "21.863", "0.425"),
    ("LRG2", "0.706", "17.351", "0.177", "19.455", "0.330"),
    ("LRG3+ELG1", "0.934", "21.576", "0.152", "17.641", "0.193"),
    ("ELG2", "1.321", "27.601", "0.318", "14.176", "0.221"),
    ("QSO", "1.484", "30.512", "0.760", "12.817", "0.516"),
    ("Lyalpha", "2.330", "38.988", "0.531", "8.632", "0.101"),
]

PASS = FAIL = 0


def check(name, cond, detail=""):
    global PASS, FAIL
    if cond:
        PASS += 1
        print(f"  [PASS] {name}" + (f"  -- {detail}" if detail else ""))
    else:
        FAIL += 1
        print(f"  [FAIL] {name}" + (f"  -- {detail}" if detail else ""))


def ell(z):
    return mp.log(1 + z) / mp.log(4)


# ---- O169 docs/16 m=6 law: E(l)=1+l+(<sec>_{1..K(z)}-1)(1-4^{-6l}); K=nint(21+7z/17)
SEC = {n: 1 / mp.cos(PI * n / 88) for n in range(1, 45)}


def bsec(K):
    return mp.fsum(SEC[n] for n in range(1, K + 1)) / K


def bK(l):
    z = mp.mpf(4) ** l - 1
    return bsec(int(mp.nint(21 + 7 * z / 17)))


def Efun(l, m=6):
    return 1 + l + (bK(l) - 1) * (1 - mp.mpf(4) ** (-m * l))


def DM(l):
    return R * (1 - mp.mpf(4) ** (-l)) * Efun(l)


def DH_derivative(z):
    """O18 construction: H = c/(dD_M/dz) => D_H := c/H = dD_M/dz (flat FRW)."""
    dz = mp.mpf("1e-8")
    return (DM(ell(z + dz)) - DM(ell(z - dz))) / (2 * dz)


def arch_M(l):
    lt = mp.log(3) / mp.log(4)
    nc = 22 + 4 * mp.sin(PI * l) if l < lt else mp.mpf(22)
    return mp.sec(PI * nc / 88)


def DH_arch(z):
    l = ell(z)
    return R * mp.mpf(4) ** (-l) * arch_M(l) / mp.log(4)


print("=" * 78)
print("  O117/16 -- O169 -> O117 handoff adjudication (2026-12-30 / answered 12-31)")
print("=" * 78)
print(f"  R = {R} Mpc ; r_d = pi R/88 * 420/421 = {mp.nstr(RD, 12)} Mpc")
print(f"  B_NEW = 22/Sum cos = {mp.nstr(BNEW, 12)}")

chi2_dm = mp.mpf(0)
chi2_dh_der = mp.mpf(0)
chi2_dh_arch = mp.mpf(0)
rows = []
for nm, zs, dms, dmss, dhs, dhss in T6:
    z = mp.mpf(zs); dm_o = mp.mpf(dms); sm = mp.mpf(dmss)
    dh_o = mp.mpf(dhs); sh = mp.mpf(dhss)
    l = ell(z)
    dm_p = DM(l) / RD
    dh_d = DH_derivative(z) / RD
    dh_a = DH_arch(z) / RD
    chi2_dm += ((dm_p - dm_o) / sm) ** 2
    chi2_dh_der += ((dh_d - dh_o) / sh) ** 2
    chi2_dh_arch += ((dh_a - dh_o) / sh) ** 2
    rows.append((nm, zs, mp.nstr(dm_p, 8), dms, mp.nstr(dh_d, 8), dhs, mp.nstr(dh_a, 8)))
    print(f"  {nm:<10} z={zs} D_M pred={mp.nstr(dm_p,7)} obs={dms} | D_H(dM/dz)={mp.nstr(dh_d,7)} "
          f"D_H(arch)={mp.nstr(dh_a,7)} obs={dhs}")

print(f"\n  chi2_DM (O169 E, m=6)      = {mp.nstr(chi2_dm, 12)}")
print(f"  chi2_DH (via dD_M/dz)      = {mp.nstr(chi2_dh_der, 12)}  (/dof {mp.nstr(chi2_dh_der/6, 8)})")
print(f"  chi2_DH (O170 arch kernel) = {mp.nstr(chi2_dh_arch, 12)}  (/dof {mp.nstr(chi2_dh_arch/6, 8)})")

# Lyalpha
zL = mp.mpf("2.330"); lL = ell(zL)
dL = DH_derivative(zL) / RD
aL = DH_arch(zL) / RD
print(f"\n  Lyalpha: D_H(dM/dz)={mp.nstr(dL, 8)} obs 8.632 -> sigma 0.101: "
      f"{mp.nstr((dL - mp.mpf('8.632'))/mp.mpf('0.101'), 6)} ; sigma 0.532: "
      f"{mp.nstr((dL - mp.mpf('8.632'))/mp.mpf('0.532'), 6)}")
print(f"  Lyalpha: D_H(arch)={mp.nstr(aL, 8)} -> {mp.nstr((aL - mp.mpf('8.632'))/mp.mpf('0.101'), 6)} sigma")
print(f"  Lyalpha: D_M={mp.nstr(DM(lL)/RD, 8)} obs 38.988 -> {mp.nstr((DM(lL)/RD - mp.mpf('38.988'))/mp.mpf('0.531'), 6)} sigma")

print("\n" + "-" * 78)
print("  CHECKS")
print("-" * 78)
check("O169 m=6 E(l) law reproduces chi2(D_M)=3.6256 (6 dof)", abs(chi2_dm - mp.mpf("3.6256")) < mp.mpf("5e-4"),
      mp.nstr(chi2_dm, 10))
check("O18's D_H via H=c/(dD_M/dz): chi2(D_H)=55.6967 (6 dof)", abs(chi2_dh_der - mp.mpf("55.6967")) < mp.mpf("5e-3"),
      mp.nstr(chi2_dh_der, 10))
check("O170 arch kernel chi2(D_H)=3.4712 (6 dof)", abs(chi2_dh_arch - mp.mpf("3.4712")) < mp.mpf("5e-4"),
      mp.nstr(chi2_dh_arch, 10))
ratio = (chi2_dh_der / 6) / (chi2_dm / 6)
check("ratio R = chi2(D_H)/chi2(D_M) = 15.36", abs(ratio - mp.mpf("15.36")) < mp.mpf("0.02"), mp.nstr(ratio, 6))
check("Lyalpha D_H(dM/dz) pred=9.3220; sigma 0.101 -> 6.83 sigma", abs(dL - mp.mpf("9.3220")) < mp.mpf("5e-4")
      and abs((dL - mp.mpf("8.632")) / mp.mpf("0.101") - mp.mpf("6.83")) < mp.mpf("0.02"),
      mp.nstr(dL, 8))
check("Lyalpha with old sigma 0.532 -> 1.30 sigma", abs((dL - mp.mpf("8.632")) / mp.mpf("0.532") - mp.mpf("1.30")) < mp.mpf("0.02"))
check("O170 arch Lyalpha pull = -0.30 sigma", abs((aL - mp.mpf("8.632")) / mp.mpf("0.101") + mp.mpf("0.30")) < mp.mpf("0.02"),
      mp.nstr((aL - mp.mpf("8.632")) / mp.mpf("0.101"), 5))
check("Lyalpha D_M pull = +0.55 sigma (model-obs)", abs((DM(lL) / RD - mp.mpf("38.988")) / mp.mpf("0.531") - mp.mpf("0.55")) < mp.mpf("0.02"))
check("Lyalpha D_H sigma 0.101 == sqrt(cov[11,11]=1.02136194e-2) = 0.10106 (not 0.532)",
      abs(mp.mpf("0.101") - mp.sqrt(mp.mpf("1.02136194e-02"))) < mp.mpf("0.001"),
      "v9.0 covariance row 11 = Lyalpha D_H (row-order swap gave 0.532)")

out = {
    "script": "16_o169_handoff_adjudication.py",
    "date": "2026-12-31",
    "handoff": "O169->O117 2026-12-30 (O18 R15c D_H tension)",
    "values": {
        "chi2_DM_O169_m6": mp.nstr(chi2_dm, 12),
        "chi2_DH_via_dDMdz": mp.nstr(chi2_dh_der, 12),
        "chi2_DH_arch": mp.nstr(chi2_dh_arch, 12),
        "ratio_R": mp.nstr(ratio, 8),
        "lyalpha_DH_dDMdz": mp.nstr(dL, 10),
        "lyalpha_DH_arch": mp.nstr(aL, 10),
        "lyalpha_pull_sigma0101": mp.nstr((dL - mp.mpf("8.632")) / mp.mpf("0.101"), 6),
        "lyalpha_pull_sigma0532": mp.nstr((dL - mp.mpf("8.632")) / mp.mpf("0.532"), 6),
        "lyalpha_pull_arch": mp.nstr((aL - mp.mpf("8.632")) / mp.mpf("0.101"), 6),
        "R_Mpc": str(R),
        "r_d_Mpc": mp.nstr(RD, 12),
    },
    "verdict": {
        "i_sigma": "0.101 is canon (DESI DR2 Table 6; O117 docs/03); 0.532 was the Lyalpha D_M sigma (row-order swap).",
        "ii_domain": "O118-type D_H 'tension' is the derivative relation D_H=dD_M/dz which O117 docs/05 declared invalid in IDCM -> not a failure of O169's D_M law.",
        "iii_alignment": "D_M: O169 E(l) (chi2 3.6256/6); D_H: O170 arch kernel M(l) (chi2 3.4712/6, Lyalpha -0.30 sigma). Independent projections; no derivative bridge.",
    },
    "pass": PASS, "fail": FAIL,
}
here = os.path.dirname(os.path.abspath(__file__))
outp = os.path.join(os.path.dirname(here), "data", "16_o169_handoff_adjudication.json")
with open(outp, "w", encoding="utf-8") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print(f"\n  PASS: {PASS}/{PASS+FAIL}")
print(f"  Saved -> {outp}")
