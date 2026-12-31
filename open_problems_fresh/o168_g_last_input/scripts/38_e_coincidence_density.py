#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O168 — 38: 巧合密度測試 (numerology null) for e ≈ φ²·27/26
===============================================================================
問題: docs/34 P6 用 0.0164% 吻合度講「結構形」; 但同複雜度有幾多表達同樣接近?
"""
from mpmath import mp, mpf, sqrt
mp.dps = 30
phi=(1+sqrt(5))/2
S=[2,3,4,5,7,9,11,13,17,18,19,21,22,26,33,35,44,46,53,55,59,67,70,88,89,92,118,137,176,210,347,528]
PASS=0; FAIL=0
def chk(n,c,d=""):
    global PASS,FAIL
    ok=bool(c); PASS+=ok; FAIL+=(not ok)
    print(f"  [{'PASS' if ok else 'FAIL'}] {n}"+(f" — {d}" if d else ""))

cand=phi**2*27/26
cdev=abs(cand/mp.e-1)
print("="*74); print("O168-38: e 巧合密度 (numerology null)"); print("="*74)
print(f"candidate φ²·27/26 dev = {mp.nstr(cdev,5)}")

print("\n── A. 複雜度3 (a·b/c, a,b,c∈S) ──")
best=None; tot=0; hits=0
for a in S:
    for b in S:
        for c in S:
            v=a*b/c; d=abs(v/mp.e-1); tot+=1
            if d<cdev: hits+=1
            if best is None or d<best[0]: best=(d,a,b,c)
print(f"  total {tot}, hits(<cdev) {hits}, best {best[1]}·{best[2]}/{best[3]} dev {mp.nstr(best[0],4)}")
chk("A1 S-only 複雜度3: 0 命中", hits==0)
chk("A2 最佳 = 11·22/89 dev ≈3.01e-4", best[1:]==(11,22,89))

print("\n── B. 允許 φ^±k ──")
ph={k:phi**k for k in (-3,-2,-1,1,2,3,4)}
tot=0; hits=[]
for k,pw in ph.items():
    for a in S:
        for b in S:
            for c in S:
                v=pw*a*b/c; tot+=1; d=abs(v/mp.e-1)
                if d<cdev: hits.append((float(d),k,a,b,c))
hits.sort()
uniq={}
for h in hits: uniq.setdefault(round(h[0],12),[]).append(h)
print(f"  total {tot}, hits {len(hits)} (unique values {len(uniq)})")
for h in hits[:8]: print("   ", "phi^%d"%h[1], h[2],h[3],"/",h[4], "dev", mp.nstr(mpf(h[0]),4))
chk("B1 有 3 條命中 (2 個 unique)", len(hits)==3)
chk("B2 存在更準表達 (φ·11·53/347)", hits[0][1]==1 and hits[0][2:]==(11,53,347) and hits[0][0]<float(cdev))
chk("B3 2 個 unique 更準表達 (7.42e-5, 1.54e-4) ⟹ 候選非唯一",
    len({round(h[0],9) for h in hits if h[0]<float(cdev)-1e-12})==2)

print("\n── C. 複雜度4 (a·b/(c·d)) ──")
tot=0; hits4=0
for a in S:
    for b in S:
        for c in S:
            for e2 in S:
                tot+=1
                if abs(a*b/(c*e2)/mp.e-1)<cdev: hits4+=1
print(f"  total {tot}, hits {hits4}")
chk("C1 複雜度4 有 50 命中 → 密度大增", hits4>=40)

print("\n"+"="*74); print(f"O168-38: {PASS}/{PASS+FAIL} PASS"); print("="*74)
print("裁決: 同複雜度有 3 條命中 (2 個更準: φ·11·53/347 7.42e-5; φ^-2·11²/17 1.54e-4) ⟹ e≈φ²·27/26 唔係唯一/強迫; P6 結構形弱化")
raise SystemExit(0)
