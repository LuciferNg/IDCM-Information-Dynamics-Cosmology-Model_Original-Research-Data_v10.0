#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""O76 probe: z>0.3 段「4 個巡天 offset」vs「單一 offset」之全協方差 Δχ²"""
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
ER = col('m_b_corr_err_DIAG'); ISCAL = col('IS_CALIBRATOR')
with open(BASE / 'data' / 'pantheon' / 'Pantheon+SH0ES_STAT+SYS.cov') as f:
    nd = int(f.readline().strip())
COV = np.loadtxt(BASE / 'data' / 'pantheon' / 'Pantheon+SH0ES_STAT+SYS.cov', skiprows=1).reshape(nd, nd)
Ci = np.linalg.inv(COV)
R = 4129.94
b_spec = 22 / sum(np.cos(np.pi * n / 88) for n in range(1, 23))
ell = np.log(1 + Z) / np.log(4)
DA = R * (1 - 4.0 ** (-ell)) * (ell + b_spec)
mu_idcm = 5 * np.log10((1 + Z) * DA * 1e6 / 10)

# 對齊檢查: sqrt(diag(COV)) vs ERRD
dg = np.sqrt(np.diag(COV))
print("對齊檢查: corr(sqrt(diag COV), ERRD) =", round(float(np.corrcoef(dg, ER)[0, 1]), 4))
print("  比值中位 =", round(float(np.median(dg / ER)), 4))

mh = np.where(Z >= 0.3)[0]
cnt = collections.Counter(SURV[mh])
sub = [s for s, c in cnt.most_common() if c >= 20]
Cs = COV[np.ix_(mh, mh)]
Cinv = np.linalg.inv(Cs)
dh = MB[mh] - mu_idcm[mh]

def chi2_of(X):
    F = X.T @ (Cinv @ X)
    b = np.linalg.solve(F, X.T @ (Cinv @ dh))
    r = dh - X @ b
    return float(r @ (Cinv @ r)), b

X1 = np.ones((len(mh), 1))
X4 = np.column_stack([np.array([1.0 if SURV[i] == s else 0.0 for i in mh]) for s in sub])
c1, b1 = chi2_of(X1)
c4, b4 = chi2_of(X4)
print(f"\nz>0.3 (N={len(mh)}):")
print(f"  單一 offset   χ² = {c1:10.2f}   b = {b1[0]:+.4f}")
print(f"  4 巡天 offset χ² = {c4:10.2f}   b = {np.round(b4, 4)}")
print(f"  Δχ² = {c1 - c4:.2f} / 3 dof")
from scipy.stats import chi2 as cd
print(f"  p = {cd.sf(c1 - c4, 3):.3e}")

# 但: 對角版本
Cd = np.diag(np.diag(Cs)); Cinvd = np.linalg.inv(Cd)
def chi2_of_d(X):
    F = X.T @ (Cinvd @ X)
    b = np.linalg.solve(F, X.T @ (Cinvd @ dh))
    r = dh - X @ b
    return float(r @ (Cinvd @ r)), b
c1d, _ = chi2_of_d(X1); c4d, b4d = chi2_of_d(X4)
print(f"\n对角版: 單一 {c1d:.2f} → 4 巡天 {c4d:.2f}   Δχ² = {c1d - c4d:.2f} / 3 dof")

# 對角版殘差與全協方差「白化」後之殘差比較
r1 = dh - b1[0]
print(f"\n殘差 std (原始) = {r1.std():.4f}")
print(f"  sqrt(diag(Cs)) 中位 = {np.median(np.sqrt(np.diag(Cs))):.4f}")
print(f"  ERRD 中位           = {np.median(ER[mh]):.4f}")
# 檢查 Cs 是否正定 & 條件數
ev = np.linalg.eigvalsh(Cs)
print(f"  Cs 特徵值 min/max = {ev[0]:.3e} / {ev[-1]:.3e}  cond = {ev[-1]/ev[0]:.2e}")
