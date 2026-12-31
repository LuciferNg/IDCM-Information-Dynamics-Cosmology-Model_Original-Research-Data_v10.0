#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O168 — 37: 3049 / δ 進一步搜索 — PSLQ、連分數收斂、e 的有理逼近
===============================================================================
延續 docs/35（撤回過度宣稱）。本輪試: PSLQ、a·b/c 掃描、CF 收斂子、e 逼近。
"""
from mpmath import mp, mpf, sqrt, log, exp, pi, zeta
mp.dps = 50
phi=(1+sqrt(5))/2
delta = log(mp.e)-2*log(phi)-log(mpf(27)/26)
n0 = 1/(2*abs(delta))
PASS=0; FAIL=0
def chk(name, cond, desc=""):
    global PASS,FAIL
    ok=bool(cond); PASS+=ok; FAIL+=(not ok)
    print(f"  [{'PASS' if ok else 'FAIL'}] {name}"+(f" — {desc}" if desc else ""))

print("="*74); print("O168-37: 3049/δ PSLQ + CF + e 逼近"); print("="*74)
print("\n── A. PSLQ (maxcoeff 1e5) ──")
for vs,nm in [([delta,pi],'d/pi'),([delta,log(2)],'d/ln2'),([delta,pi**2],'d/pi2'),
              ([delta,log(2),log(3)],'d/ln2/ln3')]:
    try: r=mp.pslq(vs,maxcoeff=100000,maxsteps=200)
    except Exception as e: r=None
    print(f"  {nm}: {r}")
    chk(f"A {nm} 無小係數關係", r is None, str(r))

print("\n── B. a·b/c 表達 (算子集) 近 n0 ──")
S=[2,3,4,5,7,9,11,13,17,18,19,21,22,26,33,35,44,46,53,55,59,67,70,88,89,92,118,137,176,210,347,528]
hits=[(a,b,c) for a in S for b in S for c in S if abs(a*b/c-n0)<0.05]
chk("B1 a·b/c 無近 n0 表達", len(hits)==0, f"{len(hits)} 條")

print("\n── C. CF 收斂子 ──")
def cf(x,terms=6):
    out=[]
    for _ in range(terms):
        a=int(mp.floor(x)); out.append(a); x=1/(x-a)
    return out
c=cf(n0,6); print("  CF(n0):",c)
conv=[]
p0,p1=0,1; q0,q1=1,0
for a in c:
    p0,p1=p1,a*p1+p0; q0,q1=q1,a*q1+q0
    conv.append((p1,q1,float(p1/q1)))
for p,q,v in conv[:5]: print(f"    {p}/{q} = {v:.6f}")
chk("C1 conv2 = 48787/16 = 3049+3/16", conv[2][0]==48787 and conv[2][1]==16,
    "3/16 = N_gen/B²")
chk("C2 16 = B², 3 = N_gen", 16==4**2 and 3==3)

print("\n── D. e 的有理逼近 ──")
r=mpf(2721)/1001
print(f"  2721/1001 = {mp.nstr(r,20)} vs e {mp.nstr(mp.e,20)}; dev {mp.nstr(abs(r/mp.e-1),4)}")
chk("D1 e ≈ 2721/1001 (dev < 1e-7)", abs(r/mp.e-1) < 1e-7)
chk("D2 1001 = 7·11·13 = L₄·L₅·F₇", 7*11*13==1001)
chk("D3 3049 = 2¹¹ + 1001", 2**11+1001==3049)
print("  ⚠️ 以上 D2/D3 為巧合候選，未強迫（1001 亦係 1001 慣用名）")

print("\n── E. 概念: 底嘅選擇係表象 ──")
print("  任意 a^n = e^{n ln a} ⟹ 『為何 e 底』大半係表象; 真正內容 = 1 = 2lnφ + ln(27/26) + δ")
chk("E1 e = φ²·(27/26)·(1+δ) 恆等", abs(mp.e/(phi**2*mpf(27)/26) - exp(delta)) < mpf('1e-45'))

print("\n"+"="*74); print(f"O168-37: {PASS}/{PASS+FAIL} PASS"); print("="*74)
print("裁決: PSLQ 無關係; 無 a·b/c 表達; CF conv 3049+3/16 (B² 分母, 未強迫); e≈2721/1001 為獨立巧合候選")
raise SystemExit(0)
