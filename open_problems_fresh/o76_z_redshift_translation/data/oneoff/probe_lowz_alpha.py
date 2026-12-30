#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""O76 probe: 極低 z (z<0.03) α = −3.12±0.59 嘅來源診斷"""
import math, collections
import numpy as np
from pathlib import Path
BASE = Path(__file__).resolve().parent.parent.parent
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
Z = col('zCMB'); MB = col('m_b_corr'); SURV = col('IDSURVEY', str, '?')
ISCAL = col('IS_CALIBRATOR'); ERR = col('m_b_corr_err_DIAG')
VPEC = col('VPEC'); VPECE = col('VPECERR')
with open(BASE / 'data' / 'pantheon' / 'Pantheon+SH0ES_STAT+SYS.cov') as f:
    nd = int(f.readline().strip())
COV = np.loadtxt(BASE / 'data' / 'pantheon' / 'Pantheon+SH0ES_STAT+SYS.cov', skiprows=1).reshape(nd, nd)
Ci = np.linalg.inv(COV)
R = 4129.94
b_spec = 22 / sum(np.cos(np.pi * n / 88) for n in range(1, 23))
ell = np.log(1 + Z) / np.log(4)
DA = R * (1 - 4.0 ** (-ell)) * (ell + b_spec)
mu_idcm = 5 * np.log10((1 + Z) * DA * 1e6 / 10)
XT = 5 * np.log10(1 + Z)

def gls(mask):
    m = np.asarray(mask); n = int(m.sum())
    if n < 5:
        return float('nan'), float('nan'), float('nan')
    Cm = Ci[np.ix_(m, m)]
    d = MB[m] - mu_idcm[m]
    Xm = np.column_stack([XT[m], np.ones(n)])
    F = Xm.T @ (Cm @ Xm)
    if abs(np.linalg.det(F)) < 1e-32:
        return float('nan'), float('nan'), float('nan')
    Fi = np.linalg.inv(F)
    beta = Fi @ (Xm.T @ (Cm @ d))
    return float(beta[0]), float(math.sqrt(Fi[0, 0])), float(beta[1])

print("A. z 界逐步收緊 (α 隨 cut 變化):")
for zc in [0.005, 0.01, 0.015, 0.02, 0.03, 0.05, 0.08, 0.10]:
    mk = Z < zc
    a, s, M = gls(mk)
    print(f"   z < {zc:5.3f}  N={int(mk.sum()):4d}  α = {a:+9.4f} ± {s:7.4f}  ({a/s:+6.2f}σ)")

print("\nB. z<0.03 內部再分 (睇係唔係最極端段驅動):")
for lo, hi in [(0.001, 0.008), (0.008, 0.015), (0.015, 0.022), (0.022, 0.03)]:
    mk = (Z >= lo) & (Z < hi)
    a, s, M = gls(mk)
    print(f"   [{lo:.3f},{hi:.3f}) N={int(mk.sum()):4d}  α = {a:+9.4f} ± {s:7.4f}  ({a/s:+6.2f}σ)")

print("\nC. z<0.03 內：IS_CALIBRATOR vs 非校準星:")
for lab, mk in [('校準星 (Cepheid hosts)', (Z < 0.03) & (ISCAL > 0.5)),
                ('非校準星', (Z < 0.03) & (ISCAL <= 0.5)),
                ('全部 z<0.03', Z < 0.03)]:
    a, s, M = gls(mk)
    print(f"   {lab:24s} N={int(mk.sum()):4d}  α = {a:+9.4f} ± {s:7.4f}  ({a/s:+6.2f}σ)")

print("\nD. z<0.03 殘差分箱 (data − IDCM − M, 用全樣本 M):")
m_all = np.ones(len(Z), bool)
_, _, M_all = gls(m_all)
res = MB - mu_idcm - M_all
for lo, hi in [(0.001, 0.005), (0.005, 0.01), (0.01, 0.02), (0.02, 0.03),
               (0.03, 0.06), (0.06, 0.1), (0.1, 0.3), (0.3, 2.3)]:
    mk = (Z >= lo) & (Z < hi)
    if mk.sum() < 5:
        continue
    w = 1.0 / ERR[mk] ** 2
    mean = float((w * res[mk]).sum() / w.sum())
    err = float(1 / math.sqrt(w.sum()))
    print(f"   [{lo:.3f},{hi:.3f}) N={int(mk.sum()):4d}  <res> = {mean:+.4f} ± {err:.4f} mag"
          f"   ({mean/err:+.2f}σ)")

print("\nE. z<0.03 之 VPEC 量級 (peculiar velocity 殘差風險):")
mk = Z < 0.03
print(f"   |VPEC| 中位 = {np.median(np.abs(VPEC[mk])):.1f} km/s; "
      f"VPECERR 中位 = {np.median(VPECE[mk]):.1f} km/s")
print(f"   → 對 z 之影響 ≈ v/c: 中位 |VPEC|/c = {np.median(np.abs(VPEC[mk]))/299792.458:.2e}")
print(f"   對 μ 之影響 ≈ (5/ln10)·|VPEC|/(c·z): 中位 = "
      f"{np.median(5/math.log(10)*np.abs(VPEC[mk])/(299792.458*Z[mk])):.3f} mag")
