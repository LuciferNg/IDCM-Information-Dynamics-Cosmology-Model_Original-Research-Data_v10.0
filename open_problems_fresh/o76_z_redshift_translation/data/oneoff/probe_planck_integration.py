#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""O76 probe: 2002.1 (第 1 輪粗積分) vs 2001.79 (4000 點累積積分) 差異來源"""
import math, numpy as np
from pathlib import Path
BASE = Path(__file__).resolve().parent.parent.parent
C = 299792.458
p_dat = BASE / 'data' / 'pantheon' / 'Pantheon+SH0ES.dat'
p_cov = BASE / 'data' / 'pantheon' / 'Pantheon+SH0ES_STAT+SYS.cov'
hdr = open(p_dat).readline().split()
idx = {c: i for i, c in enumerate(hdr)}
rows = []
with open(p_dat) as f:
    f.readline()
    for line in f:
        p = line.split()
        if len(p) >= len(hdr):
            rows.append(p)
Z = np.array([float(r[idx['zCMB']]) for r in rows])
MB = np.array([float(r[idx['m_b_corr']]) for r in rows])
with open(p_cov) as f:
    nd = int(f.readline().strip())
COV = np.loadtxt(p_cov, skiprows=1).reshape(nd, nd)
Ci = np.linalg.inv(COV)
J = np.ones(len(Z))

def chi2_M(mu0, mask=None):
    if mask is None:
        mask = np.ones(len(Z), bool)
    m = np.asarray(mask); n = int(m.sum())
    Cm = Ci[np.ix_(m, m)]
    d = MB[m] - mu0[m]; Jm = np.ones(n)
    M = float((Jm @ Cm @ d) / (Jm @ Cm @ Jm))
    r = d - M
    return float(r @ Cm @ r), M

# --- 方法 A: 第 1 輪 (scripts/20) 粗積分 trapezoid over geomspace(1e-6, z, 2000) ---
def mu_old(Om=0.315, H0=67.4):
    out = []
    for zi in Z:
        zz = np.geomspace(1e-6, max(zi, 1e-4), 2000)
        E = np.sqrt(Om * (1 + zz) ** 3 + (1 - Om))
        dc = C / H0 * np.trapezoid(1 / E, zz)
        out.append(5 * np.log10((1 + zi) * dc * 1e6 / 10))
    return np.array(out)

# --- 方法 B: 累積積分 (scripts/28 / 本輪) ---
def mu_new(Om=0.315, H0=67.4):
    zg = np.geomspace(1e-8, float(Z.max()), 4000)
    E = np.sqrt(Om * (1 + zg) ** 3 + (1 - Om))
    integ = 1 / E
    cum = np.concatenate([[0.0], np.cumsum(0.5 * (integ[1:] + integ[:-1]) * np.diff(zg))])
    dc = np.interp(Z, zg, cum) * C / H0
    return 5 * np.log10((1 + Z) * dc * 1e6 / 10)

mask_hi = Z >= 0.1
for lab, f in [('A 第1輪粗積分', mu_old), ('B 4000點累積', mu_new)]:
    mu = f()
    c_all, _ = chi2_M(mu)
    c_hi, _ = chi2_M(mu, mask_hi)
    print(f"{lab:16s} 全樣本 ΛCDM(Planck) χ² = {c_all:10.4f}   高 z = {c_hi:10.4f}")

# Δ_planck 對照 (IDCM 值已知 1989.893 / 848.278)
print("\nΔ_planck = χ²_IDCM − χ²_LCDM(Planck):")
for lab, f in [('A (第1輪)', mu_old), ('B (精算)', mu_new)]:
    mu = f()
    c_all, _ = chi2_M(mu); c_hi, _ = chi2_M(mu, mask_hi)
    print(f"  {lab:10s} 全樣本 {1989.893 - c_all:+9.4f}   高 z {848.278 - c_hi:+9.4f}")
print("\nO91 聲稱: 高 z Δ = +8.574 ; 第 1 輪記錄 2002.1")
