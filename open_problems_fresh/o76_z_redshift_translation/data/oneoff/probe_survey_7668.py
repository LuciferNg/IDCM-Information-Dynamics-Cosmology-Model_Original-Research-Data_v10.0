#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""O76 probe: 重現 scripts/29 §G 之 76.80 (grid fit + 邊界截斷 σ) 並對照 GLS"""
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

def fit_MA_grid(mask, arange=(-0.20, 0.301, 0.001)):
    """script 29 之網格 fit (σ = Δχ²≤1 窗半寬, 會被邊界截斷)"""
    m = np.asarray(mask); n = int(m.sum())
    Cm = Ci[np.ix_(m, m)]
    J = np.ones(n)
    zz = Z[m]; mbz = MB[m]; base = mu_idcm[m]; xt = XT[m]
    def chi2_of(a, M):
        r = mbz - (base + a * xt + M)
        return float(r @ Cm @ r)
    def best_M(a):
        d = mbz - base - a * xt
        return float((J @ Cm @ d) / (J @ Cm @ J))
    a0, a1, astep = arange
    best = None
    for a in np.arange(a0, a1, astep):
        c = chi2_of(a, best_M(a))
        if best is None or c < best[2]:
            best = (float(a), best_M(a), c)
    a_b, M_b, c_b = best
    span = max(min(0.12, abs(a_b - a0) - astep, abs(a1 - astep - a_b) - astep), 0.01)
    al = np.arange(a_b - span, a_b + span + 1e-9, astep)
    cs = np.array([chi2_of(a, best_M(a)) for a in al])
    lo = al[cs <= c_b + 1.0]
    sig = (lo.max() - lo.min()) / 2 if len(lo) > 1 else float('nan')
    return a_b, M_b, c_b, float(sig), abs(a_b - a0) < astep * 1.5

def gls(mask):
    m = np.asarray(mask); n = int(m.sum())
    Cm = Ci[np.ix_(m, m)]
    d = MB[m] - mu_idcm[m]
    Xm = np.column_stack([XT[m], np.ones(n)])
    F = Xm.T @ (Cm @ Xm)
    b = Xm.T @ (Cm @ d)
    Fi = np.linalg.inv(F)
    beta = Fi @ b
    return float(beta[0]), float(math.sqrt(Fi[0, 0]))

cnt = collections.Counter(SURV)
top = [s for s, _ in cnt.most_common(6)]
print(f"6 大巡天: {[(s, cnt[s]) for s in top]}\n")
print(f"{'巡天':>6} {'N':>5} | {'grid α':>10} {'σ_grid':>8} {'邊界':>5} | {'GLS α':>10} {'σ_GLS':>8}")
G, S, A = [], [], []
for s in top:
    mk = np.array([x == s for x in SURV])
    a, M, c, sg, bd = fit_MA_grid(mk)
    ag, sgg = gls(mk)
    G.append((s, a, sg, bd)); S.append(ag); A.append(sgg)
    print(f"{s:>6} {int(mk.sum()):>5} | {a:+10.4f} {sg:>8.4f} {str(bd):>5} | {ag:+10.4f} {sgg:>8.4f}")

def cons(vals, sigs):
    w = np.array([1 / x ** 2 for x in sigs]); v = np.array(vals)
    am = float((w * v).sum() / w.sum())
    return float((w * (v - am) ** 2).sum()), am

c_grid, m_grid = cons([x[1] for x in G], [x[2] for x in G])
c_gls, m_gls = cons(S, A)
print(f"\ngrid (scripts/29 §G, 邊界截斷 σ):  χ² = {c_grid:.2f} / 5 dof   加權均值 = {m_grid:+.4f}")
print(f"GLS  (本輪 v2, 精確 σ)        :  χ² = {c_gls:.2f} / 5 dof   加權均值 = {m_gls:+.4f}")
print(f"\n→ docs 記錄 76.80/5 dof ; 本 probe 重現 = {c_grid:.2f}")
n_bound = sum(1 for x in G if x[3])
print(f"→ 6 個巡天中 {n_bound} 個 grid fit 貼掃描邊界 (σ 被截斷成 0.0100 假精度)")
