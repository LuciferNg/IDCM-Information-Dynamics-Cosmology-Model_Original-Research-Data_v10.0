#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""O76 probe: z>0.3 巡天 offset — 全協方差 GLS 之 0.81 mag 是否病態 (對照 C[m,m]⁻¹)"""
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
Ci_full = np.linalg.inv(COV)
R = 4129.94
b_spec = 22 / sum(np.cos(np.pi * n / 88) for n in range(1, 23))
ell = np.log(1 + Z) / np.log(4)
DA = R * (1 - 4.0 ** (-ell)) * (ell + b_spec)
mu_idcm = 5 * np.log10((1 + Z) * DA * 1e6 / 10)

mh = np.where(Z >= 0.3)[0]
cnt = collections.Counter(SURV[mh])
sub = [s for s, c in cnt.most_common() if c >= 20]
Xh = np.column_stack([np.array([1.0 if SURV[i] == s else 0.0 for i in mh]) for s in sub])
dh = MB[mh] - mu_idcm[mh]

def solve(Cinv, label):
    F = Xh.T @ (Cinv @ Xh)
    ev = np.linalg.eigvalsh(F)
    Fi = np.linalg.inv(F)
    b = Fi @ (Xh.T @ (Cinv @ dh))
    sb = np.sqrt(np.diag(Fi))
    print(f"\n[{label}]  Fisher 特徵值 = {ev.round(5)}   cond = {ev.max()/ev.min():.1f}")
    for k, s in enumerate(sub):
        print(f"   {str(s):>4}  offset = {b[k]:+10.4f} ± {sb[k]:.4f}")
    # 對比 (vs 最大巡天)
    big = int(np.argmax([cnt[s] for s in sub]))
    for k, s in enumerate(sub):
        if k == big: continue
        dd = b[k] - b[big]
        sd = math.sqrt(Fi[k, k] + Fi[big, big] - 2 * Fi[k, big])
        print(f"   {str(s):>4} − {str(sub[big]):>3} = {dd:+.4f} ± {sd:.4f}  ({dd/sd:+.2f}σ)")
    return b

# (a) 用 C⁻¹ 子矩陣 (scripts/29,30,31 之慣用)
solve(Ci_full[np.ix_(mh, mh)], "a: C⁻¹ 子矩陣 (marginalise 其餘)")

# (b) 用子協方差之逆
Cs = COV[np.ix_(mh, mh)]
print(f"\n子協方差 cond = {np.linalg.cond(Cs):.3e}")
solve(np.linalg.inv(Cs), "b: (C[m,m])⁻¹")

# (c) 只用對角
Cdiag = np.diag(np.diag(Cs))
solve(np.linalg.inv(Cdiag), "c: 只用對角")
