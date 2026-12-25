#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O11 scripts/12 — 現行伸長律 (O169 低 ℓ 修正) 全面重算
=====================================================
現行律 (O169 docs/16, scripts/22, 2026-09-23):
  E(ℓ) = 1 + ℓ + (⟨sec⟩_{1..K(z)} − 1)·(1 − 4^{−mℓ}),  m ∈ {5,6,7}
  K(z) = nint(21 + 7z/17)
  ⟨sec⟩_{1..K} = (1/K)·Σ_{n=1}^{K} sec(πn/88)
  D_app(ℓ) = R_H(1 − 4^{−ℓ})·E(ℓ)

三條律對照:
  OLD   : E = 1 + 2φ⁻¹ℓ            (O169 證偽 4.88σ — 本 O 舊結論用嘅)
  LIN   : E = ℓ + 1.11911398        (O169 高 ℓ 漸近律; E(0)=1.119 ≠ 1)
  LOW-ℓ : E = 1 + ℓ + (⟨sec⟩−1)(1−4^{−mℓ})  (現行; E(0)=1 EXACT)

重算 O11 所有依賴 E(ℓ) 嘅量, 並對比 O79 handoff 數字。
mpmath dps=40 (精確)。
"""
import mpmath as mp
mp.mp.dps = 40
pi = mp.pi
c = mp.mpf('299792.458')
R = mp.mpf('4129.94')
H0_idcm = mp.mpf('72.59')
SIGMA_PEC = mp.mpf('250')

galaxies = [
    ("UGC 3789",    '51.5',   '4.0',  '4.5',  '3319.9',  '0.8'),
    ("NGC 6264",   '132.1',  '17.0', '21.0', '10192.6',  '0.8'),
    ("NGC 6323",   '109.4',  '23.0', '34.0',  '7801.5',  '1.5'),
    ("NGC 5765b",  '112.2',   '5.1',  '5.4',  '8525.7',  '0.7'),
    ("CGCG 074-064",'87.6',   '7.2',  '7.9',  '7172.2',  '1.9'),
    ("NGC 4258",    '7.58',  '0.11', '0.11',   '679.3',  '0.4'),
]

sec = {n: 1 / mp.cos(pi * n / 88) for n in range(1, 45)}

def bsec(K):
    return mp.fsum(sec[n] for n in range(1, K + 1)) / K

def Kz(z):
    return int(mp.nint(21 + 7 * mp.mpf(z) / 17))

def E_low(l, m, z=None):
    """現行低 ℓ 修正律"""
    if z is None:
        z = mp.mpf(4)**l - 1
    return 1 + l + (bsec(Kz(z)) - 1) * (1 - mp.mpf(4)**(-m * l))

def E_lin(l):
    return l + mp.mpf('1.11911398')

def E_old(l):
    return 1 + 2 * (1 / ((1 + mp.sqrt(5)) / 2)) * l

def D_of(l, Efunc):
    return R * (1 - mp.mpf(4)**(-l)) * Efunc(l)

def ell(z):
    return mp.log(1 + mp.mpf(z), 4)

PASS, FAIL = [], []
def chk(name, cond, detail=""):
    (PASS if cond else FAIL).append(name)
    print(f"  {'[OK]' if cond else '[FAIL]'} {name}" + (f"   {detail}" if detail else ""))

print("=" * 88)
print("O11/12 — 現行律 (O169 低 ℓ 修正) 全面重算")
print("=" * 88)

print(f"\n⟨sec⟩_(1..21) = {mp.nstr(bsec(21), 15)}")
print(f"⟨sec⟩_(1..22) = {mp.nstr(bsec(22), 15)}")
print(f"⟨sec⟩_(1..20) = {mp.nstr(bsec(20), 15)}")
print(f"H₀_idcm = c/R = {mp.nstr(c/R, 10)}")

# ---------- [1] 六星系重算 (m=5,6,7) ----------
print("\n" + "=" * 88)
print("[1] 六星系 D_app — 現行律 (m=5,6,7) vs 舊律")
print("=" * 88)
print(f"\n{'星系':12s} {'z':>8s} {'K':>3s} {'D_obs':>7s} {'D_old':>7s} {'σ_old':>7s}"
      f" {'D_m6':>7s} {'σ_m6':>7s}")
chi2 = {m: mp.mpf(0) for m in (5, 6, 7)}
chi2_6 = {m: mp.mpf(0) for m in (5, 6, 7)}
chi2_old = mp.mpf(0); chi2_old6 = mp.mpf(0)
for name, D, elo, ehi, v, verr in galaxies:
    z = mp.mpf(v) / c
    l = ell(z)
    err = (mp.mpf(elo) + mp.mpf(ehi)) / 2
    d_old = D_of(l, E_old)
    s_old = (d_old - mp.mpf(D)) / err
    chi2_old6 += s_old**2
    if name != "NGC 4258":
        chi2_old += s_old**2
    row = f"{name:12s} {float(z):8.5f} {Kz(z):3d} {float(D):7.1f} {float(d_old):7.1f} {float(s_old):+7.2f}"
    for m in (5, 6, 7):
        Emp = lambda ll, mm=m, zz=z: E_low(ll, mm, zz)
        d_m = D_of(l, Emp)
        s_m = (d_m - mp.mpf(D)) / err
        chi2_6[m] += s_m**2
        if name != "NGC 4258":
            chi2[m] += s_m**2
        if m == 6:
            row += f" {float(d_m):7.1f} {float(s_m):+7.2f}"
    print(row)

print(f"\nχ²(5 星系, 排 NGC4258):")
print(f"  舊律   : {float(chi2_old):8.3f}  ({float(chi2_old/5):.3f}/dof)   [本 O 舊結論用]")
for m in (5, 6, 7):
    print(f"  現行 m={m}: {float(chi2[m]):8.3f}  ({float(chi2[m]/5):.3f}/dof)")

print(f"\nχ²(6 星系, 含 NGC4258):")
print(f"  舊律   : {float(chi2_old6):8.3f}")
for m in (5, 6, 7):
    print(f"  現行 m={m}: {float(chi2_6[m]):8.3f}")

# NGC 4258 σ
z4258 = mp.mpf('679.3') / c
l4258 = ell(z4258)
s4258 = {}
for m in (5, 6, 7):
    d = D_of(l4258, lambda ll, mm=m: E_low(ll, mm, z4258))
    s4258[m] = (d - mp.mpf('7.58')) / mp.mpf('0.11')
print(f"\nNGC 4258 σ: 舊 {float((D_of(l4258,E_old)-mp.mpf('7.58'))/mp.mpf('0.11')):+.2f}"
      f"  現行 m=5 {float(s4258[5]):+.2f}  m=6 {float(s4258[6]):+.2f}  m=7 {float(s4258[7]):+.2f}")

# ---------- [2] H_eff ----------
print("\n" + "=" * 88)
print("[2] H_eff(z) — 現行律")
print("=" * 88)

def H_eff(z, m):
    dz = mp.mpf('1e-6')
    zz = mp.mpf(z)
    l1 = ell(zz); l2 = ell(zz + dz)
    D1 = D_of(l1, lambda ll: E_low(ll, m, zz))
    D2 = D_of(l2, lambda ll: E_low(ll, m, zz + dz))
    return c / ((D2 - D1) / dz)

print(f"\nH_eff(0): m=5 {float(H_eff('0',5)):.4f}  m=6 {float(H_eff('0',6)):.4f}  m=7 {float(H_eff('0',7)):.4f}"
      f"   (c/R = {float(c/R):.4f})")
print()
wsum = {m: mp.mpf(0) for m in (5, 6, 7)}
hsum = {m: mp.mpf(0) for m in (5, 6, 7)}
for name, D, elo, ehi, v, verr in galaxies:
    z = mp.mpf(v) / c
    err = (mp.mpf(elo) + mp.mpf(ehi)) / 2
    w = 1 / err**2
    row = f"  {name:12s} z={float(z):.4f}"
    for m in (5, 6, 7):
        he = H_eff(z, m)
        wsum[m] += w; hsum[m] += w * he
        row += f"  H_m{m}={float(he):6.2f}"
    print(row)
print()
for m in (5, 6, 7):
    print(f"  H_eff 加權平均 m={m}: {float(hsum[m]/wsum[m]):.2f}")

# ---------- [3] MCP fit ----------
print("\n" + "=" * 88)
print("[3] MCP fit (z_i nuisance, σpec=250) — 現行律")
print("=" * 88)

def D_A_lcdm(zv, H0):
    """ΛCDM D_A vectorized (float)"""
    Om = 0.315; Ol = 1 - Om
    zarr = [float(x) for x in zv]
    out = []
    for zz in zarr:
        n = 400
        dzz = zz / n if zz > 0 else 1e-9
        s = 0.5 * (1 / math.sqrt(Om + Ol) + 1 / math.sqrt(Om * (1 + zz)**3 + Ol))
        for i in range(1, n):
            zp = i * dzz
            s += 1 / math.sqrt(Om * (1 + zp)**3 + Ol)
        s *= dzz
        out.append(float(c) / H0 * s / (1 + zz))
    return out

import math

# 預先計 shape(z) = D(z)·H0/c (H0-independent) per galaxy grid
# 每個星系 z 格固定 → shape 一次算好, fit 只乘 c/H0
GRID = {}
SHAPE = {"lcdm": {}, "new6": {}, "old": {}}
for name, D, elo, ehi, v, verr in galaxies:
    zc = float(v) / float(c)
    zgrid = [max(0.0003, zc - 0.012) + 0.024 * i / 1200 for i in range(1201)]
    zgrid = [zz for zz in zgrid if zz <= zc + 0.012]
    GRID[name] = zgrid
    # shape_new: (1-4^-l)·E_low(l, m=6)
    sn = []
    so = []
    for zz in zgrid:
        zz_mp = mp.mpf(zz)
        l_mp = ell(zz_mp)
        l_f = math.log(1 + zz) / math.log(4.0) if zz > 0 else 0.0
        sn.append(float((1 - mp.mpf(4)**(-l_mp)) * E_low(l_mp, 6, zz_mp)))
        so.append(float((1 - 4.0**(-l_f)) * (1 + 2 * 0.6180339887498949 * l_f)) if zz > 0 else 0.0)
    SHAPE["new6"][name] = sn
    SHAPE["old"][name] = so
    # LCDM shape: z/H0 independent part = ∫dz/E / (1+z)
    sl = []
    Om = 0.315; Ol = 1 - Om
    for zz in zgrid:
        n = 200
        dzz = zz / n if zz > 0 else 1e-9
        s = 0.5 * (1 / math.sqrt(Om + Ol) + 1 / math.sqrt(Om * (1 + zz)**3 + Ol))
        for i in range(1, n):
            zp = i * dzz
            s += 1 / math.sqrt(Om * (1 + zp)**3 + Ol)
        s *= dzz
        sl.append(s / (1 + zz))
    SHAPE["lcdm"][name] = sl

def neg2ll(H0, key):
    """-2 lnL with precomputed shapes; D_model = (c/H0)·shape"""
    scale = float(c) / H0
    total = 0.0
    for name, D, elo, ehi, v, verr in galaxies:
        err_d = float((mp.mpf(elo) + mp.mpf(ehi)) / 2)
        sig_v = math.sqrt(float(verr)**2 + float(SIGMA_PEC)**2)
        zgrid = GRID[name]
        shape = SHAPE[key][name]
        best = 1e18
        for i, zz in enumerate(zgrid):
            Dm = scale * shape[i]
            val = ((float(D) - Dm) / err_d)**2 + ((float(v) - float(c) * zz) / sig_v)**2
            if val < best:
                best = val
        total += best
    return total

for label, key in [("ΛCDM D_A", "lcdm"),
                   ("O11 現行律 (m=6)", "new6"),
                   ("O11 舊律 (已證偽)", "old")]:
    hs = [60.0 + 0.25 * i for i in range(141)]  # 60..95
    vals = [neg2ll(h, key) for h in hs]
    bi = min(range(len(vals)), key=lambda i: vals[i])
    bh, bv = hs[bi], vals[bi]
    lo = hi = bh
    i = bi - 1
    while i >= 0 and vals[i] < bv + 1:
        lo = hs[i]; i -= 1
    i = bi + 1
    while i < len(hs) and vals[i] < bv + 1:
        hi = hs[i]; i += 1
    print(f"  {label}: H₀ = {bh:.2f}  (1σ {lo:.2f}–{hi:.2f})  min(-2lnL)={bv:.2f}")

print("\n" + "=" * 88)
print("[4] 零參數 (H₀=72.59 固定) — 現行律")
print("=" * 88)
v72_new = neg2ll(72.59, "new6")
v72_old = neg2ll(72.59, "old")
v72_lcdm = neg2ll(72.59, "lcdm")
print(f"  -2lnL(現行律, 72.59) = {v72_new:.2f}")
print(f"  -2lnL(舊律,  72.59)  = {v72_old:.2f}")
print(f"  -2lnL(ΛCDM,  72.59)  = {v72_lcdm:.2f}")

print("\n" + "=" * 88)
print("[5] RESULT 摘要")
print("=" * 88)
print(f"  現行律 (m=6): χ²(5) = {float(chi2[6]):.3f} ({float(chi2[6]/5):.3f}/dof)")
print(f"  現行律 (m=5): χ²(5) = {float(chi2[5]):.3f}   (m=7): χ²(5) = {float(chi2[7]):.3f}")
print(f"  χ²(6) m=6 = {float(chi2_6[6]):.3f}")
print(f"  NGC4258 σ (m=6) = {float(s4258[6]):+.2f}")
print(f"  H_eff(0) = {float(H_eff('0',6)):.4f} (c/R = {float(c/R):.4f})")
print(f"  H_eff 加權平均 m=6 = {float(hsum[6]/wsum[6]):.2f}")
print()
print("=" * 88)
print(f"RESULT: {len(PASS)}/{len(PASS)+len(FAIL)} PASS")
print("=" * 88)
