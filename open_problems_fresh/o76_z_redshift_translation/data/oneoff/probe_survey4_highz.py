#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""O76 probe: z>0.3 段巡天 4 vs 10/15 之 0.81 mag 差異來源"""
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
ERR = col('m_b_corr_err_DIAG'); C = col('c'); X1 = col('x1')
R = 4129.94
b_spec = 22 / sum(np.cos(np.pi * n / 88) for n in range(1, 23))
ell = np.log(1 + Z) / np.log(4)
DA = R * (1 - 4.0 ** (-ell)) * (ell + b_spec)
mu_idcm = 5 * np.log10((1 + Z) * DA * 1e6 / 10)
res = MB - mu_idcm

print("全樣本每巡天: N, z 範圍, 中位 z, 中位殘差")
cnt = collections.Counter(SURV)
for s, n in cnt.most_common():
    mk = np.array([x == s for x in SURV])
    print(f"  {str(s):>4} N={n:4d}  z[{Z[mk].min():.4f},{Z[mk].max():.4f}]  zmed={np.median(Z[mk]):.4f}"
          f"  res_med={np.median(res[mk]):+.4f}  err_med={np.median(ERR[mk]):.4f}")

print("\n★ z>0.3 段每巡天: N, 中位 z, 殘差均值(對角), 中位 err")
mh = Z >= 0.3
cnt2 = collections.Counter(SURV[mh])
for s, n in cnt2.most_common():
    if n < 20:
        continue
    mk = mh & np.array([x == s for x in SURV])
    w = 1.0 / ERR[mk] ** 2
    mean = float((w * res[mk]).sum() / w.sum())
    sd = float(1 / math.sqrt(w.sum()))
    print(f"  {str(s):>4} N={int(mk.sum()):4d}  zmed={np.median(Z[mk]):.4f}  z[{Z[mk].min():.3f},{Z[mk].max():.3f}]"
          f"  res={mean:+.4f} ± {sd:.4f}  err_med={np.median(ERR[mk]):.4f}")

print("\n★ 若按 z 細分: 巡天 4 之 z 分佈 vs 10/15")
for s in ['4', '10', '15']:
    mk = mh & np.array([x == s for x in SURV])
    qs = np.percentile(Z[mk], [10, 25, 50, 75, 90])
    print(f"  {s:>3}: z 分位 10/25/50/75/90 = {qs[0]:.3f} {qs[1]:.3f} {qs[2]:.3f} {qs[3]:.3f} {qs[4]:.3f}"
          f"   中位 m_b_corr = {np.median(MB[mk]):.3f}")
