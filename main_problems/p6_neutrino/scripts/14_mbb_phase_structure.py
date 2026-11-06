#!/usr/bin/env python3
"""
P6 scripts/14 — m_ββ 相位結構：CP 守恆子集 4 離散值 + 全相位帶
=================================================================
問題（docs/14 §3）：Majorana 相位 (α,β) 有冇結構約束？
IDCM 質量譜 m_i = A·γ_eff_i² 全實（譜本徵值）；CP 破壞只由 Dirac δ（O123=211.717°）提供。

若 Majorana 相位受 CP 對稱限制 ⟹ α,β ∈ {0, π} ⟹ m_ββ 只取 4 個離散值。
本輪計出 4 值 + 全相位帶邊界，作為未來相位約束推出後嘅直接對照表。
（唔聲稱係預言——相位機制未推，只列結構可能性。）
"""
import math
import mpmath as mp
mp.mp.dps = 30

PASS = FAIL = 0
def chk(name, got, want, tol=1e-6):
    global PASS, FAIL
    ok = abs(got-want) <= tol*max(1.0, abs(want))
    if ok: PASS += 1
    else: FAIL += 1
    print(f"[{'PASS' if ok else 'FAIL'}] {name}: {got:.12g} (want {want:.12g})")

N = 88
th = mp.pi/88
def g(n): return 4*mp.sin(n*th)**2
phi = (1+mp.sqrt(5))/2
M_pl = mp.mpf("1.220910e19")
g4,g5,g6 = g(4),g(5),g(6)
D = g5-g4
M_comp = M_pl*mp.mpf(10)**(-(1/g6-1/76))
A = mp.mpf("246.2196")**2/M_comp*1e9
m1 = (g4+D*mp.cos(mp.pi/4))**2*A
m2 = (g4+D*mp.cos(mp.pi/5))**2*A
m3 = g6**2*A

# O65 PMNS 第一性原理
g2,g3 = g(2),g(3)
s12sq = g2/(g2+g3); s13sq = g6/8
c12sq = 1-s12sq; c13sq = 1-s13sq
U1 = c13sq*c12sq      # |U_e1|²
U2 = c13sq*s12sq      # |U_e2|²
U3 = s13sq            # |U_e3|²

print("="*78); print("P6 scripts/14 — m_ββ 相位結構"); print("="*78)
print(f"\n質量: m1={mp.nstr(m1,8)} m2={mp.nstr(m2,8)} m3={mp.nstr(m3,8)} eV")
print(f"PMNS: |Ue1|²={mp.nstr(U1,6)} |Ue2|²={mp.nstr(U2,6)} |Ue3|²={mp.nstr(U3,6)}")
chk("|Ue1|²+|Ue2|²+|Ue3|²", float(U1+U2+U3), 1.0, 1e-12)

print("\n[1] CP 守恆子集：α,β ∈ {0,π} ⟹ 4 離散值")
vals = {}
for a_tag, sa in (("0", 1), ("π", -1)):
    for b_tag, sb in (("0", 1), ("π", -1)):
        m = abs(sa*m1*U1 + sb*m2*U2 + m3*U3)
        vals[(a_tag,b_tag)] = m
        print(f"    (α,β)=({a_tag},{b_tag}): m_ββ = {mp.nstr(m*1000,6)} meV")
chk("(0,0) = 上界", float(vals[("0","0")]*1000), 22.208746, 1e-5)
print(f"    ⟹ 4 值範圍 [{mp.nstr(min(vals.values())*1000,5)}, {mp.nstr(max(vals.values())*1000,5)}] meV")

print("\n[2] 全相位掃描（α,β ∈ [0,2π)，1° 步）")
best_lo = mp.mpf("1e9"); best_hi = mp.mpf(0)
arglo = arghi = None
for ai in range(0, 360):
    a = mp.pi*ai/180
    for bi in range(0, 360):
        b = mp.pi*bi/180
        z = abs(m1*U1 + m2*U2*mp.e**(2j*a) + m3*U3*mp.e**(2j*b))
        if z < best_lo: best_lo, arglo = z, (ai,bi)
        if z > best_hi: best_hi, arghi = z, (ai,bi)
print(f"    帶 = [{mp.nstr(best_lo*1000,5)}, {mp.nstr(best_hi*1000,5)}] meV  (argmin {arglo}°, argmax {arghi}°)")
chk("下界 ≈ 6.119", float(best_lo*1000), 6.119, 1e-3)
chk("上界 ≈ 22.209", float(best_hi*1000), 22.209, 1e-4)

print("\n[3] 4 離散值 vs 全帶（結構意義）")
print("    全帶 = 連續（相位自由）；4 值 = CP 守恆子集")
print("    IDCM 若有 CP 守恆 Majorana 結構 ⟹ m_ββ 只能係上表 4 值之一")
print("    ⟹ 下一代實驗（nEXO 6-15 meV / LEGEND-1000 9-24 meV）可二分：")
print("       若測到 < 4 值最小值 ⟹ 非 CP 守恆子集 ⟹ 相位有連續自由度")
print("       若測到等於某值 ⟹ 支持 CP 守恆子集")

print("\n[4] 誠實邊界")
print("    ❌ 本輪未推 Majorana 相位機制（需 dim-5 Weinberg 算符相位理論）")
print("    ❌ 4 值唔係預言——只係『若 CP 守恆』嘅條件值")
print("    ✅ 可用作未來約束推出後嘅即時對照表")
print("\n" + "="*78); print(f"RESULT: {PASS}/{PASS+FAIL} PASS"); print("="*78)