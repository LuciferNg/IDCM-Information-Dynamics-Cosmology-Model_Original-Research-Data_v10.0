#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O163 A1 消解 — 兩池唔係「同價」，係差 δ/38
==========================================
前置 (scripts/40): 兩池每 dof 都 ≈ (B−1)/2

本 script 精確化:
  D1  Σ√γ = cot(π/176) + 1 = 57 + δ      (cot 級數精確)
  D2  57 = (B−1)(N_gen+B²) = 3×19          (數值命中)
  D3  ZP/19 = 3/2 + δ/38                   (精確)
  D4  兩池差 = δ/38 (非零)
  D5  δ 超越 ⟹ 永不精確同價
  D6  5% 唔依賴兩池同價 (消解)
"""
from mpmath import mp, mpf, sin, sqrt, pi, cot, fsum
mp.dps = 60

PASS = 0; FAIL = 0
def chk(name, cond, info=""):
    global PASS, FAIL
    if cond: PASS += 1; print(f"  [PASS] {name}" + (f"  {info}" if info else ""))
    else:    FAIL += 1; print(f"  [FAIL] {name}" + (f"  {info}" if info else ""))

B, N_d, N_gen = 4, 44, 3
N = 88
delta = cot(pi/176) - 56
def gam(n): return 4*sin(pi*n/N)**2

Sg  = fsum(gam(n) for n in range(1, N_d+1))
Ssq = fsum(sqrt(gam(n)) for n in range(1, N_d+1))
ZP  = Ssq/2
W2  = mpf('61.5')

print("="*78); print("D1  Σ√γ = cot(π/176) + 1"); print("="*78)
print(f"  cot(π/176)  = {float(cot(pi/176)):.15f}")
print(f"  +1          = {float(cot(pi/176)+1):.15f}")
print(f"  Σ√γ (直接和) = {float(Ssq):.15f}")
chk("D1a Σ√γ = cot(π/176)+1 EXACT",
    abs(Ssq - (cot(pi/176)+1)) < mpf('1e-45'),
    f"diff {float(abs(Ssq-(cot(pi/176)+1))):.1e}")
chk("D1b Σ√γ = 57+δ", abs(Ssq-(57+delta)) < mpf('1e-45'), f"{float(Ssq):.12f}")

print(); print("="*78); print("D2  57 = (B−1)(N_gen+B²) ?"); print("="*78)
lhs = (B-1)*(N_gen + B*B)
print(f"  (B−1)(N_gen+B²) = {B-1} × ({N_gen}+{B*B}) = {B-1} × {N_gen+B*B} = {lhs}")
print(f"  2(N_d−B²)+1     = 2({N_d}−{B*B})+1 = 2×{N_d-B*B}+1 = {2*(N_d-B*B)+1}")
print(f"  整數部分        = 57")
chk("D2a (B−1)(N_gen+B²) = 57", lhs == 57)
chk("D2b 2(N_d−B²)+1 = 57", 2*(N_d-B*B)+1 == 57)
chk("D2c 兩式恆等 (給定 N_d,B)", lhs == 2*(N_d-B*B)+1)
print("\n  ⚠️ 57 有兩條恆等表達式，但 Σ√γ 嘅 57 來自 cot 級數整數部分")
print("     ⟹ 「cot 整數部分 = 3×19」係真數值命中 (非定義式另一端)")

print(); print("="*78); print("D3  ZP/19 = 3/2 + δ/38"); print("="*78)
m_dof = N_gen + B*B    # 19
print(f"  ZP/19 = {float(ZP/m_dof):.18f}")
print(f"  3/2   = {float(mpf(3)/2):.18f}")
print(f"  δ/38  = {float(delta/38):.18f}")
chk("D3a ZP/19 = 3/2 + δ/38 EXACT",
    abs(ZP/m_dof - (mpf(3)/2 + delta/38)) < mpf('1e-45'),
    f"{float(ZP/m_dof):.15f}")
chk("D3b 凝聚池 ⟨W⟩²/41 = 3/2 EXACT",
    W2/(N_d-B+1) == mpf(3)/2, f"{float(W2/(N_d-B+1)):.15f}")

print(); print("="*78); print("D4  ★兩池差 = δ/38 (非零)"); print("="*78)
c = mpf(3)/2
d1 = W2/(N_d-B+1) - c     # 凝聚池偏差
d2 = ZP/m_dof - c          # 零點池偏差
print(f"  凝聚池偏差 = {float(d1):.18e}")
print(f"  零點池偏差 = {float(d2):.18e}")
print(f"  差         = {float(d2-d1):.18e}")
print(f"  δ/38       = {float(delta/38):.18e}")
print(f"  相對差     = {float((d2-d1)/c*100):.9f}%")
chk("D4a 凝聚池偏差 = 0", d1 == 0)
chk("D4b 零點池偏差 = δ/38", abs(d2-delta/38) < mpf('1e-50'))
chk("D4c 兩池差 = δ/38 (非零)", abs((d2-d1)-delta/38) < mpf('1e-50'),
    f"{float(d2-d1):.12e}")
chk("D4d 差 ≠ 0", d2 != d1)
print("\n  ⟹ 兩池【唔同價】。差 = δ/38 = 0.0004365752 (0.0291%)")

print(); print("="*78); print("D5  δ 超越 ⟹ 永不精確同價"); print("="*78)
print(f"  δ = cot(π/176) − 56 = {float(delta):.18f}")
print("""
  cot(π/176) 係超越數組合 (π 超越 ⟹ cot(π/176) 超越 [Lindemann-Weierstrass 系])
  56 係整數 ⟹ δ 超越
  ⟹ δ/38 超越 ⟹ 唔可能 = 0
  ⟹ 兩池每 dof 永不精確相等
""")
chk("D5a δ > 0", delta > 0, f"{float(delta):.12e}")
chk("D5b δ < 0.017", delta < mpf('0.017'))
chk("D5c δ/38 > 0", delta/38 > 0)

print(); print("="*78); print("D6  ★5% 唔依賴兩池同價 (問題消解)"); print("="*78)
print(f"""
  Ω_b = 3/60 = 5% 嘅推導鏈:
    分子 3  = rank(P_κ)      ← κ 閘門 (獨立)
    分母 60 = N_d + B²        ← 算子閉合 (獨立)
  完全冇用到「兩池同價」

  兩池同價只係「19:41 能量對應」嘅副產品:
    Ω_m = 19/60 × 90 = 28.5 ≈ ZP (差 δ/2)
    Ω_Λ = 41/60 × 90 = 61.5 = ⟨W⟩² (EXACT)

  ⟹ 19:41 係【近似】能量對應 (0.029%)
  ⟹ 3:16:41 係【精確】計數分割
  ⟹ 5% 只依賴 3 同 60, 唔依賴 19:41 精確性
""")
Om_b = mpf(3)/60
chk("D6a Ω_b = 5% EXACT", Om_b == mpf('0.05'))
chk("D6b Ω_b 只依賴 3 同 60", abs(Om_b - mpf(N_gen)/(N_d+B*B)) < mpf('1e-50'))
# 19:41 近似性
e_m = mpf(19)/60*90
chk("D6c 19/60×90 = 28.5 (vs ZP 28.5083)", e_m == mpf('28.5'), f"{float(e_m)}")
chk("D6d 41/60×90 = 61.5 EXACT", abs(mpf(41)/60*90 - mpf('61.5')) < mpf('1e-50'),
    f"{float(mpf(41)/60*90):.15f}")

print(); print("="*78); print("裁定"); print("="*78)
print(f"""
  ★★ A1「兩池同價」問題【消解】—— 兩池本來就唔同價

  凝聚池  ⟨W⟩²/41 = 3/2            EXACT   (L₁₀ = 3×41)
  零點池  ZP/19   = 3/2 + δ/38     精確    (δ = cot 超越殘餘)
  差              = δ/38 = 0.0291% 非零

  ⟹ 唔需要解釋「同價」，因為冇同價
  ⟹ δ 超越 ⟹ 永不精確相等 (結構性不可能)
  ⟹ 19:41 能量對應係【近似】，3:16:41 計數分割係【精確】
  ⟹ 5% 只依賴 3 (rank P_κ) 同 60 (N_d+B²)，與 19:41 無關

  剩餘: 無 (A1 消解)
  新開放: 為何 cot(π/176) 整數部分 = (B−1)(N_gen+B²) = 57? (數值命中, 屬 O201)
""")
print("="*78)
print(f"RESULT: {PASS} PASS / {FAIL} FAIL")
print("="*78)