#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O168 — 40: 26/27 每站因子機制 — 譜數量比值掃描 (negative)
===============================================================================
問: 每站因子 26/27 對應 K_chain 88 站譜上嘅邊個比值?
(26 = (k-1)/2 = 2F7, 27 = N_gen^3 — 算子身份已有; 缺機制)
"""
from mpmath import mp, mpf, cos, sin, pi, sqrt
mp.dps = 30
N = 88
target = mpf(26)/27
PASS=0; FAIL=0
def chk(n,c,d=""):
    global PASS,FAIL
    ok=bool(c); PASS+=ok; FAIL+=(not ok)
    print(f"  [{'PASS' if ok else 'FAIL'}] {n}"+(f" — {d}" if d else ""))

Q={}
for n in range(1,45):
    th=2*pi*n/N
    Q[f'g{n}']=2*(1-cos(th))
    Q[f'cos{n}']=cos(th)
    Q[f'2cos{n}']=2*cos(th)
    Q[f'sin2_{n}']=sin(th/2)**2
    Q[f'1-g4_{n}']=1-(2*(1-cos(th)))/4
    Q[f'tan_{n}']=cos(th)/sin(th)
items=list(Q.items())
print("="*74); print("O168-40: 26/27 譜比值掃描"); print("="*74)
print("quantity pool:", len(items), "ratio pairs:", len(items)**2)
mind=1e9; arg=None
for ni,vi in items:
    for nj,vj in items:
        if abs(vj)<1e-12: continue
        d=abs(vi/vj-target)
        if d<mind: mind=d; arg=(ni,nj)
print("best ratio dev:", mp.nstr(mind,4), arg)
chk("A1 69,696 對比值無一命中 (<1e-5)", mind>mpf('1e-5'))
print("target 26/27 =", mp.nstr(target,10))
chk("A2 26/27 = ((k−1)/2)/N_gen³ 恒等", mpf(26)/27 == mpf((53-1)//2)/mpf(3**3))
# per-step factor
P = 26/(27*((1+sqrt(5))/2)**2)
print("per-step factor 26/(27φ²) =", mp.nstr(P,10))
print("1/e                        =", mp.nstr(1/mp.e,10))
chk("A3 per-step ≈ 1/e (dev 1.64e-4)", abs(P*mp.e-1) < mpf('2e-4'))
# scan pool for P
mind2=1e9; arg2=None
for k,v in items:
    d=abs(v-P)
    if d<mind2: mind2=d; arg2=k
print("closest pool value to P:", arg2, mp.nstr(mind2,4))
chk("A4 無譜量 ≈ per-step P (最近 >1e-3)", mind2>mpf('1e-3'))
print("\n"+"="*74); print(f"O168-40: {PASS}/{PASS+FAIL} PASS"); print("="*74)
print("裁決: 26/27 唔係譜比值; per-step 因子亦唔係譜量 ⟹ 機制仍未找到 (negative)")
raise SystemExit(0)
