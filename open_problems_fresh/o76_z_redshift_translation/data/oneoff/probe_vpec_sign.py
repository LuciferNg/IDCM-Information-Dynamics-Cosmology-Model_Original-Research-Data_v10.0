#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""O76 probe: VPEC 符號確認 — zHD 是否就係 z − VPEC/c"""
import math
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
        if len(p) >= len(hdr): rows.append(p)
def col(n, t=float, d=0.0):
    i = idx[n]; o = []
    for r in rows:
        try: o.append(t(r[i]))
        except Exception: o.append(d)
    return np.array(o)
ZCMB = col('zCMB'); ZHD = col('zHD'); ZHEL = col('zHEL'); V = col('VPEC'); MB = col('m_b_corr')
CL = 299792.458
print("欄位:", [c for c in hdr if 'z' in c.lower() or 'VPEC' in c or 'MU' in c])
print()
for name, cand in [('zCMB − VPEC/c', ZCMB - V / CL), ('zCMB + VPEC/c', ZCMB + V / CL),
                   ('zHEL − VPEC/c', ZHEL - V / CL), ('zHEL + VPEC/c', ZHEL + V / CL)]:
    d = ZHD - cand
    print(f"{name:16s} vs zHD:  中位差 = {np.median(d):+.3e}   RMS = {np.sqrt((d**2).mean()):.3e}"
          f"   max|差| = {np.abs(d).max():.3e}")
print()
print(f"zHD − zCMB: 中位 {np.median(ZHD-ZCMB):+.3e}  |  zHEL − zCMB: 中位 {np.median(ZHEL-ZCMB):+.3e}")
print(f"VPEC/c: 中位 {np.median(V/CL):+.3e}  絕對中位 {np.median(np.abs(V/CL)):.3e}")
print()
# 相關係數
for name, cand in [('zCMB−VPEC/c', ZCMB - V / CL), ('zCMB+VPEC/c', ZCMB + V / CL)]:
    print(f"corr(zHD, {name}) = {np.corrcoef(ZHD, cand)[0,1]:.8f}")
print(f"corr(zHD, zCMB)      = {np.corrcoef(ZHD, ZCMB)[0,1]:.8f}")
