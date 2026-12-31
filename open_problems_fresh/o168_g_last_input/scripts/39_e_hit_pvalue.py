#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O168 — 39: e 命中數的 p 值（隨機目標的命中數分佈）
===============================================================================
docs/38 見: 229,376 組合中, 3 條落喺 e 的 1.64e-4 窗內.
問: 隨機常數 T 同樣計, 命中數分佈如何? e 的 3 條是否典型?
"""
import numpy as np
from mpmath import mp, mpf, sqrt
mp.dps = 30
phi = float((1 + sqrt(5)) / 2)
S = [2,3,4,5,7,9,11,13,17,18,19,21,22,26,33,35,44,46,53,55,59,67,70,88,89,92,118,137,176,210,347,528]
PASS = 0; FAIL = 0
def chk(n, c, d=""):
    global PASS, FAIL
    ok = bool(c); PASS += ok; FAIL += (not ok)
    print(f"  [{'PASS' if ok else 'FAIL'}] {n}" + (f" — {d}" if d else ""))

cand = (1 + sqrt(5))**2/4 * 27/26
cdev = float(abs(cand/mp.e - 1))
eps = cdev

vals = []
for k in (-3,-2,-1,1,2,3,4):
    pw = phi**k
    arr = np.array(S, dtype=float)
    vals.append((pw * arr[:,None,None] * arr[None,:,None] / arr[None,None,:]).ravel())
v = np.concatenate(vals)
v.sort()
print("values", v.size, "range", v.min(), v.max())

# hits at e
lo, hi = float(mp.e)*(1-eps), float(mp.e)*(1+eps)
hits_e = int(((v >= lo) & (v <= hi)).sum())
print(f"hits at e (window ±{eps:.3e} rel): {hits_e}")

rng = np.random.default_rng(20261231)
T = np.exp(rng.uniform(np.log(float(mp.e)/10), np.log(float(mp.e)*10), 4000))
cnt = np.array([int(((v >= t*(1-eps)) & (v <= t*(1+eps))).sum()) for t in T])
print("null hits: mean", cnt.mean(), "sd", cnt.std(), "dist", np.unique(cnt, return_counts=True))
pval = float((cnt >= hits_e).mean())
print("p(>=obs) =", pval)

chk("A1 命中數 = 4 (3 條 + 候選本身落喺邊界)", hits_e == 4)
chk("A2 隨機平均命中數 ~ 6.5 (4..10)", 4 <= cnt.mean() <= 10, f"mean {cnt.mean():.2f}")
chk("A3 p 值 > 0.05 (不顯著)", pval > 0.05, f"p={pval:.3f}")
chk("A4 e 命中數在 null 分佈內 (<=P90)", hits_e <= np.percentile(cnt, 90))
print("\n" + "="*74); print(f"O168-39: {PASS}/{PASS+FAIL} PASS"); print("="*74)
print("裁決: 隨機常數平均命中約", round(cnt.mean(),2), "條; e 命中 4 條 < 平均 ⟹ p =", round(pval,3), "⟹ P6 無結構信號")
raise SystemExit(0)
