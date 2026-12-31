#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O168 — 36: 3049 結構搜查 (唔受 IDCM 算子限制) — 更正 docs/34 過度宣稱
===============================================================================
用戶問: 「3049 為什麼無結構路徑？不必硬性規定要用算子/IDCM 框架推導」
本輪: 撤銷「素數 ⟹ 無結構」之 non sequitur，做不受限搜查。
"""
from mpmath import mp, mpf, sqrt, log, exp
from sympy import isprime, primepi, factorint
mp.dps = 40

PASS=0; FAIL=0
def chk(name, cond, desc=""):
    global PASS, FAIL
    ok=bool(cond); PASS+=ok; FAIL+=(not ok)
    print(f"  [{'PASS' if ok else 'FAIL'}] {name}"+(f" — {desc}" if desc else ""))

n=3049
print("="*74); print("O168-36: 3049 結構搜查 (不限算子)"); print("="*74)
print("\n── A. 數論側面 ──")
chk("A1 3049 素數", isprime(n))
chk("A2 π(3049) = 437 = 19·23", primepi(n)==437 and 19*23==437, f"p_437")
chk("A3 3048 = 2³·3·127", factorint(3048)=={2:3,3:1,127:1}, str(factorint(3048)))
chk("A4 3050 = 2·5²·61", factorint(3050)=={2:1,5:2,61:1}, str(factorint(3050)))
chk("A5 3049 = 32²+45² (唯一兩平方和)", [(a,b) for a in range(1,56) for b in range(a,56) if a*a+b*b==n]==[(32,45)])
chk("A6 3049 = 55²+24", 55**2+24==n)
chk("A7 3049 = 24·127+1 (127=2⁷−1)", 24*127+1==n)

print("\n── B. 連分數 ──")
delta = log(mp.e)-2*log((1+sqrt(5))/2)-log(mpf(27)/26)
def cf(x, terms=8):
    out=[]
    for _ in range(terms):
        a=int(mp.floor(x)); out.append(a); r=x-a
        if r==0: break
        x=1/r
    return out
print("  CF(1/|δ|) =", cf(abs(1/delta),10))
print("  CF(n0)    =", cf(1/(2*abs(delta)),8))
chk("B1 CF(1/|δ|) = [6098,2,1,1,1,60,…] (無早收斂)", cf(abs(1/delta),5)[:5]==[6098,2,1,1,1])

print("\n── C. 算子表達 (後驗, 非強迫) ──")
S=[2,3,4,5,7,9,11,13,17,18,19,21,22,26,33,35,44,46,53,55,59,67,70,88,89,92,118,137,176,210,347,528]
hits=set()
for a in S:
    for b in S:
        for c in S:
            if a*b+c==n: hits.add((a,b,c,'+'))
            if a*b-c==n: hits.add((a,b,c,'-'))
print(f"  ab±c 命中 {len(hits)} 條唯一:")
for h in sorted(hits): print("   ", h)
chk("C1 ≥ 4 條後驗表達 (密度高, 唔可作證據)", len(hits)>=4, f"{len(hits)} 條")
chk("C2 其中包含 33·92+13 / 22·137+35 / 46·67−33 / 26·118−19",
    {(33,92,13,'+'),(22,137,35,'+'),(46,67,33,'-'),(26,118,19,'-')} <= hits)

print("\n── D. 裁決 (更正) ──")
print("  ❌ 撤回 docs/34『3049 素數、無算子身份 ⟹ 無結構路徑』— non sequitur")
print("  ✅ 正確講法: 3049 有多條算術身份 (素數#437, 32²+45², 55²+24, 24·127+1),")
print("     亦有 4+ 條算子表達; 但全部係後驗, 無一被強迫 ⟹ 身份未識別 (不等於無結構)")
print("\n"+"="*74); print(f"O168-36: {PASS}/{PASS+FAIL} PASS"); print("="*74)
raise SystemExit(0)
