#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""O76 probe: O91 之 高z Δ=+8.574 喺邊個 convention 下出現?"""
import numpy as np
from pathlib import Path
BASE = Path(__file__).resolve().parent.parent.parent
C = 299792.458
hdr = open(BASE / 'data' / 'pantheon' / 'Pantheon+SH0ES.dat').readline().split()
idx = {c: i for i, c in enumerate(hdr)}
rows = []
with open(BASE / 'data' / 'pantheon' / 'Pantheon+SH0ES.dat') as f:
    f.readline()
    for line in f:
        p = line.split()
        if len(p) >= len(hdr):
            rows.append(p)
def col(n, t=float, d=0.0):
    i = idx[n]; o = []
    for r in rows:
        try: o.append(t(r[i]))
        except Exception: o.append(d)
    return np.array(o)
Z = col('zCMB'); MB = col('m_b_corr')
with open(BASE / 'data' / 'pantheon' / 'Pantheon+SH0ES_STAT+SYS.cov') as f:
    nd = int(f.readline().strip())
COV = np.loadtxt(BASE / 'data' / 'pantheon' / 'Pantheon+SH0ES_STAT+SYS.cov', skiprows=1).reshape(nd, nd)
Ci = np.linalg.inv(COV)
R = 4129.94
b_spec = 22 / sum(np.cos(np.pi * n / 88) for n in range(1, 23))
ell = np.log(1 + Z) / np.log(4)
DA = R * (1 - 4.0 ** (-ell)) * (ell + b_spec)
mu_idcm = 5 * np.log10((1 + Z) * DA * 1e6 / 10)

def chi2_M(mu0, mask, Mfix=None):
    m = np.asarray(mask); n = int(m.sum())
    Cm = Ci[np.ix_(m, m)]
    d = MB[m] - mu0[m]
    if Mfix is None:
        J = np.ones(n); M = float((J @ Cm @ d) / (J @ Cm @ J))
    else:
        M = Mfix
    r = d - M
    return float(r @ Cm @ r), M

def mu_lcdm(Om=0.315, H0=67.4):
    zg = np.geomspace(1e-8, float(Z.max()), 4000)
    E = np.sqrt(Om * (1 + zg) ** 3 + (1 - Om))
    cum = np.concatenate([[0.0], np.cumsum(0.5 * (1/E[1:] + 1/E[:-1]) * np.diff(zg))])
    dc = np.interp(Z, zg, cum) * C / H0
    return 5 * np.log10((1 + Z) * dc * 1e6 / 10)

mask_all = np.ones(len(Z), bool); mask_hi = Z >= 0.1
mu_L = mu_lcdm()
cI_all, MI_all = chi2_M(mu_idcm, mask_all)
cL_all, ML_all = chi2_M(mu_L, mask_all)
cI_hi, _ = chi2_M(mu_idcm, mask_hi)
cL_hi, _ = chi2_M(mu_L, mask_hi)
print(f"基準 (M 重擬):  IDCM hi {cI_hi:.3f}  ΛCDM hi {cL_hi:.3f}  Δ = {cI_hi-cL_hi:+.4f}")
print(f"全樣本:         IDCM {cI_all:.3f}  ΛCDM {cL_all:.3f}  Δ = {cI_all-cL_all:+.4f}")

# 變體: M 用全樣本值 (唔重擬)
for lab, MI, ML in [('M 固定為全樣本值', MI_all, ML_all),
                    ('IDCM M 固定, ΛCDM M 重擬', MI_all, None),
                    ('IDCM M 重擬, ΛCDM M 固定', None, ML_all)]:
    a, _ = chi2_M(mu_idcm, mask_hi, MI); b, _ = chi2_M(mu_L, mask_hi, ML)
    print(f"變體 [{lab:24s}]: IDCM {a:.3f}  ΛCDM {b:.3f}  Δ = {a-b:+.4f}")

# 變體: 平面 ΛCDM 參數組合
for Om, H0 in [(0.315, 67.4), (0.3153, 67.36), (0.316, 67.4), (0.31, 67.4), (0.315, 67.0), (0.315, 73.0)]:
    mu = mu_lcdm(Om, H0)
    a, _ = chi2_M(mu, mask_hi)
    print(f"變體 [Ωm={Om}, H0={H0}]: ΛCDM hi χ² = {a:.3f}  Δ = {cI_hi - a:+.4f}")

# 變體: 用 zHD 代替 zCMB 分箱
ZHD = col('zHD')
for lab, zz in [('zCMB<0.1', Z < 0.1), ('zHD<0.1', ZHD < 0.1)]:
    mk = ~zz
    a, _ = chi2_M(mu_idcm, mk); b, _ = chi2_M(mu_L, mk)
    print(f"分箱 [{lab:9s}] N={int(mk.sum()):4d}  IDCM {a:.3f}  ΛCDM {b:.3f}  Δ = {a-b:+.4f}")

print("\nO91 聲稱 Δ = +8.574")
