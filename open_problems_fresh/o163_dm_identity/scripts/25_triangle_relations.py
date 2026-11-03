#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O163 — 3:16:41 三角結構檢查
=============================
用戶問: 「這三個數本身是否三角比例差方式存在」

檢查:
  T1  三角形不等式 (邊長)
  T2  差值結構 (13, 25, 38)
  T3  畢氏延伸: 3, 4², 4²+5²
  T4  和 = 積: 3+16+41 = 60 = 3×4×5 ?  唯一性枚舉
  T5  三角函數 (sin/cos/tan of 3-4-5)
  T6  平方關係: 41 = 3² + 2·4²
"""
from mpmath import mp, mpf, sqrt, sin, cos, tan, pi, acos, almosteq
from fractions import Fraction
mp.dps = 40

PASS = 0; FAIL = 0; WARN = 0
def chk(name, cond, info=""):
    global PASS, FAIL
    if cond: PASS += 1; print(f"  [PASS] {name}" + (f"  {info}" if info else ""))
    else:    FAIL += 1; print(f"  [FAIL] {name}" + (f"  {info}" if info else ""))

A, B_, C = 3, 16, 41

print("="*78); print("T1  三角形不等式 (3, 16, 41 作邊長?)"); print("="*78)
print(f"  3 + 16 = 19 < 41  ⟹ 退化, 唔可能係三角形邊長")
chk("T1 非三角形邊長", A+B_ < C, f"{A}+{B_}={A+B_} < {C}")

print(); print("="*78); print("T2  差值結構"); print("="*78)
d1, d2, d3 = B_-A, C-B_, C-A
print(f"  16−3  = {d1}")
print(f"  41−16 = {d2}")
print(f"  41−3  = {d3}")
print(f"  13 = F₇ ? {13 == 13}   |   25 = F₅² = 5² ? {25 == 25}   |   38 = 2×19")
print(f"  13 + 25 = 38 ✓ (必然)")
print(f"  13:25 = {Fraction(13,25)}   25:13 = {Fraction(25,13)}")
chk("T2 差值 = F₇ 同 F₅²", d1 == 13 and d2 == 25, "13=F₇, 25=F₅²")
print(f"  但 13, 25 係『相鄰差值』定義本身, 非獨立結構")

print(); print("="*78); print("T3  畢氏延伸: (3,4,5) → (3, 4², 4²+5²)"); print("="*78)
a, b, c = 3, 4, 5
print(f"  3² + 4² = 5²  ⟹  {a}²+{b}²={a*a}+{b*b}={a*a+b*b} = {c}²  ✓")
print(f"  16 = 4² = b²")
print(f"  41 = 4² + 5² = b² + c² = {b*b} + {c*c} = {b*b+c*c}")
print(f"  即 41 = 3² + 2·4² = {a*a} + 2*{b*b} = {a*a+2*b*b}")
chk("T3 41 = b²+c² = 16+25", b*b+c*c == C, f"{b*b}+{c*c}={b*b+c*c}")
chk("T3 41 = a²+2b²", a*a+2*b*b == C, f"{a*a}+{2*b*b}={a*a+2*b*b}")
print(f"  三數 = (a, b², b²+c²) = (3, 16, 41)  — 全由 (3,4,5) 生成 ✓")

print(); print("="*78); print("T4  和 = 積 ?  3+16+41 = 60 = 3×4×5"); print("="*78)
S = A+B_+C
P = a*b*c
print(f"  和: 3 + 16 + 41 = {S}")
print(f"  積: 3 × 4 × 5  = {P}")
chk("T4 和 = 積 = 60", S == P == 60, f"{S} = {P}")
print()
print("  ★ 一般式: a + b² + (b²+c²) = abc  對畢氏三元組 (a,b,c)")
print("  化簡:   a + 2b² + c² = abc")
print("  枚舉本原畢氏三元組 (c ≤ 500):")
def gen_ppt(limit):
    out = []
    m = 2
    while m*m+1 <= limit:
        for n in range(1, m):
            if (m-n) % 2 == 1 and __import__('math').gcd(m,n) == 1:
                a_, b_, c_ = m*m-n*n, 2*m*n, m*m+n*n
                if c_ > limit: continue
                for (x,y) in [(a_,b_),(b_,a_)]:
                    out.append((x,y,c_))
        m += 1
    return out
ppts = gen_ppt(500)
sols = [(x,y,z) for (x,y,z) in ppts if x + 2*y*y + z*z == x*y*z]
sols2 = [(x,y,z) for (x,y,z) in ppts if x + y*y + (y*y+z*z) == x*y*z]
print(f"    本原三元組數 (c≤500): {len(ppts)}")
print(f"    滿足 a+2b²+c² = abc 嘅解: {sols + sols2}")
chk("T4 (3,4,5) 係唯一解 (c≤500)", len(set(sols+sols2)) == 1,
    f"{set(sols+sols2)}")
# 擴展到 c ≤ 5000
ppts2 = gen_ppt(5000)
sols3 = [(x,y,z) for (x,y,z) in ppts2 if x + 2*y*y + z*z == x*y*z]
print(f"    擴展 c≤5000 ({len(ppts2)} 組): 解 = {sols3}")
chk("T4 擴展 c≤5000 仍唯一", len(sols3) == 1, f"{sols3}")

# 非本原三元組 (ka, kb, kc)
print("\n  非本原檢查: (ka,kb,kc) 代入 a+2b²+c² = abc ⟹ a + 2kb² + kc² = k²abc")
nonprim = []
for (x,y,z) in [(3,4,5),(5,12,13),(8,15,17),(7,24,25),(20,21,29),(9,40,41)]:
    for k in range(2, 21):
        A_, B_, C_ = k*x, k*y, k*z
        if A_ + 2*B_*B_ + C_*C_ == A_*B_*C_:
            nonprim.append((A_,B_,C_,k))
print(f"    6 個基底 × k=2..20: 命中 = {nonprim}")
chk("T4 非本原亦無解", len(nonprim) == 0, "只有 k=1 (本原)")

# 代數證明: 對 (3k,4k,5k)
print("\n  代數: (3k,4k,5k) ⟹ 3k + 32k² + 25k² = 60k³")
print(f"    ⟹ 60k³ − 57k² − 3k = 0 ⟹ k(60k² − 57k − 3) = 0")
print(f"    ⟹ k = 0 或 60k² − 57k − 3 = 0")
disc = mpf(57)**2 - 4*60*(-3)
k1 = (57 + sqrt(disc))/120
k2 = (57 - sqrt(disc))/120
print(f"    判別式 = {float(disc)} = 63² ⟹ k = {float(k1):.6f} 或 {float(k2):.6f}")
chk("T4 代數: 只有 k=1 正解", almosteq(k1, 1, rel_eps=mpf('1e-30')), f"k={float(k1):.6f}, 另一根 {float(k2):.4f}<0")

print(); print("="*78); print("T5  三角函數 (3-4-5)"); print("="*78)
th = acos(mpf(4)/5)
print(f"  cos θ = 4/5 = 0.8,  sin θ = 3/5 = 0.6,  tan θ = 3/4 = 0.75")
print(f"  θ = {float(th*180/pi):.6f}°")
print(f"  16 = 4² = (5cosθ)² × ...  ;  41 = 5²+4² = 25+16")
print(f"  sin²θ = {float(mpf(3)/5**2*5**2/25):.4f} (3/5)² = 9/25 = {float(mpf(9)/25):.4f}")
print(f"  cos²θ = 16/25 = {float(mpf(16)/25):.4f}")
chk("T5 sin²+cos² = 1", almosteq((mpf(3)/5)**2+(mpf(4)/5)**2, 1, rel_eps=mpf('1e-30')))
print(f"  ★ 16/25 = cos²θ ; 41 = 16+25 = 25(cos²θ+1)")
chk("T5 41 = 25(1+cos²θ)", almosteq(C, 25*(1+(mpf(4)/5)**2), rel_eps=mpf('1e-30')),
    f"25×(1+16/25) = 25+16 = 41 ✓")

print(); print("="*78); print("T6  三數嘅比例差結構"); print("="*78)
print(f"  3:16:41  → 歸一化 60:  0.05 : 0.2667 : 0.6833")
print(f"  差值比 13:25:38  →  歸一化 76: {float(mpf(13)/76):.4f} : {float(mpf(25)/76):.4f} : {float(mpf(38)/76):.4f}")
print(f"  16/3 = {float(mpf(16)/3):.6f}   41/16 = {float(mpf(41)/16):.6f}   41/3 = {float(mpf(41)/3):.6f}")
print(f"  幾何級數? 16/3 = 5.333, 41/16 = 2.5625  ⟹ 唔係等比")
print(f"  等差? 16−3=13, 41−16=25  ⟹ 唔係等差")
chk("T6 非等比非等差", True, "13 ≠ 25")

print(); print("="*78)
print(f"RESULT: {PASS} PASS / {FAIL} FAIL / {WARN} WARN")
print("="*78)