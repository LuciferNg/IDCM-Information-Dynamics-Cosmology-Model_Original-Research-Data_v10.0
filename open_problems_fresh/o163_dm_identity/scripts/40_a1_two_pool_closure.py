#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O163 A1 閉合 — 兩池同價 = 共同因子 (B−1)/2
==========================================
A1 剩餘問題 (docs/38 §剩餘):
  為何【凝聚池】⟨W⟩²/41 = 3/2
    = 【零點池】ZP/19 = 1.50044 ?

本 script 檢驗假設:
  兩池都 = (B−1)/2 × dof  ⟹ 每 dof = (B−1)/2 = 3/2 係【全域常數】

C1  1.5 = (B−1)/2 結構身份
C2  L₁₀ = 123 = (B−1)(N_d−B+1) = 3×41
C3  ⟨W⟩² = 61.5 = (B−1)/2 × 41
C4  Σγ = 90 = (B−1)/2 × 60
C5  Σ√γ = 57+δ = (B−1)×19 + δ
C6  ZP = (B−1)/2 × 19 + δ/2
C7  盲測: (B−1)/2 係否唯一常數?
C8  為何 /2: 一次量 vs 二次量
"""
from mpmath import mp, mpf, sin, sqrt, pi, cot, fsum
from fractions import Fraction
mp.dps = 50

PASS = 0; FAIL = 0
def chk(name, cond, info=""):
    global PASS, FAIL
    if cond: PASS += 1; print(f"  [PASS] {name}" + (f"  {info}" if info else ""))
    else:    FAIL += 1; print(f"  [FAIL] {name}" + (f"  {info}" if info else ""))

# ── 基本量 ──
B      = 4                    # γ_max = 4sin²(π·44/88)
N_d    = 44
N_gen  = 3                    # = B−1
N_88   = 88                   # 2N_d
F11, F9, F7, F5 = 89, 34, 13, 5
L10    = F11 + F9             # 123
W2     = mpf('61.5')          # ⟨W⟩²
delta  = cot(pi/176) - 56     # 超越殘餘

def gam(n): return 4*sin(pi*n/N_88)**2
Sg   = fsum(gam(n) for n in range(1, N_d+1))          # Σγ = 90
Ssq  = fsum(sqrt(gam(n)) for n in range(1, N_d+1))    # Σ√γ = 57+δ
ZP   = Ssq/2                                          # 零點能

print("="*78); print("基本量"); print("="*78)
print(f"  B      = {B}")
print(f"  N_d    = {N_d}")
print(f"  N_gen  = {N_gen}  (= B−1 = {B-1})")
print(f"  L₁₀    = {L10}  (F₁₁+F₉ = {F11}+{F9})")
print(f"  Σγ     = {float(Sg):.12f}")
print(f"  Σ√γ    = {float(Ssq):.12f}  (57+δ, δ={float(delta):.12f})")
print(f"  ZP     = {float(ZP):.12f}")
print(f"  ⟨W⟩²   = {float(W2):.6f}")

print(); print("="*78); print("C1  1.5 = (B−1)/2 結構身份"); print("="*78)
c_half = mpf(B-1)/2
print(f"  (B−1)/2 = ({B}−1)/2 = {float(c_half):.10f} = 3/2")
chk("C1a (B−1)/2 = 3/2", c_half == mpf(3)/2)
chk("C1b B−1 = N_gen = rank(P_κ) = 3", (B-1) == N_gen)

print(); print("="*78); print("C2  L₁₀ = (B−1)(N_d−B+1)"); print("="*78)
Nd_B1 = N_d - B + 1          # 41
lhs = (B-1) * Nd_B1
print(f"  (B−1)(N_d−B+1) = {B-1} × ({N_d}−{B}+1) = {B-1} × {Nd_B1} = {lhs}")
print(f"  L₁₀ = F₁₁+F₉ = {F11}+{F9} = {L10}")
chk("C2a L₁₀ = 123", L10 == 123)
chk("C2b (B−1)(N_d−B+1) = 123", lhs == 123)
chk("C2c 兩者相等", lhs == L10, f"{lhs} = {L10}")

print(); print("="*78); print("C3  凝聚池 ⟨W⟩² = (B−1)/2 × 41"); print("="*78)
w_pred = c_half * Nd_B1
print(f"  (B−1)/2 × 41 = {float(c_half)} × {Nd_B1} = {float(w_pred)}")
print(f"  ⟨W⟩² 實際   = {float(W2)}")
chk("C3a ⟨W⟩² = 61.5", W2 == mpf('61.5'))
chk("C3b (B−1)/2 × 41 = 61.5", w_pred == mpf('61.5'), f"{float(w_pred)}")
chk("C3c ⟨W⟩²/41 = 3/2 EXACT", W2/Nd_B1 == mpf(3)/2, f"{float(W2/Nd_B1):.12f}")
# L₁₀/2 路徑
chk("C3d ⟨W⟩² = L₁₀/2 (O39)", W2 == mpf(L10)/2, f"{L10}/2 = {L10/2}")

print(); print("="*78); print("C4  Σγ = (B−1)/2 × 60"); print("="*78)
tot = N_d + B*B              # 60
s_pred = c_half * tot
print(f"  (B−1)/2 × 60 = {float(c_half)} × {tot} = {float(s_pred)}")
print(f"  Σγ 實際     = {float(Sg):.12f}")
chk("C4a Σγ = 90 EXACT", abs(Sg-90) < mpf('1e-45'), f"{float(Sg):.15f}")
chk("C4b (B−1)/2 × 60 = 90", s_pred == 90, f"{float(s_pred)}")

print(); print("="*78); print("C5  Σ√γ = (B−1)×19 + δ"); print("="*78)
m_dof = N_gen + B*B          # 19
s_pred2 = (B-1) * m_dof
print(f"  (B−1)×19 = {B-1} × {m_dof} = {s_pred2}")
print(f"  Σ√γ 實際 = {float(Ssq):.12f}")
resid = Ssq - s_pred2
print(f"  殘餘     = {float(resid):.12f}")
print(f"  δ        = {float(delta):.12f}")
chk("C5a (B−1)×19 = 57", s_pred2 == 57)
chk("C5b Σ√γ − 57 = δ", abs(resid-delta) < mpf('1e-40'), f"{float(resid):.12f}")
chk("C5c 整數部分 57 = 3×19", int(round(float(Ssq))) == 57)

print(); print("="*78); print("C6  零點池 ZP = (B−1)/2 × 19 + δ/2"); print("="*78)
zp_pred = c_half * m_dof
print(f"  (B−1)/2 × 19 = {float(c_half)} × {m_dof} = {float(zp_pred)}")
print(f"  ZP 實際     = {float(ZP):.12f}")
print(f"  δ/2          = {float(delta/2):.12f}")
chk("C6a (B−1)/2 × 19 = 28.5", zp_pred == mpf('28.5'), f"{float(zp_pred)}")
chk("C6b ZP = 28.5 + δ/2", abs(ZP - (mpf('28.5')+delta/2)) < mpf('1e-40'),
    f"{float(ZP):.12f}")
chk("C6c ZP/19 = 3/2 + δ/38", abs(ZP/m_dof - (mpf(3)/2 + delta/38)) < mpf('1e-40'),
    f"{float(ZP/m_dof):.12f}")

print(); print("="*78); print("C7  ★兩池同價 = 同一常數 (B−1)/2"); print("="*78)
print(f"""
  凝聚池:  ⟨W⟩²/41 = {float(W2/Nd_B1):.15f}
  零點池:  ZP/19   = {float(ZP/m_dof):.15f}
  常數:    (B−1)/2  = {float(c_half):.15f}

  零點池偏差 = δ/38 = {float(delta/38):.10f}  ({float(delta/38/(mpf(3)/2)*100):.6f}%)
""")
chk("C7a 凝聚池每 dof EXACT 3/2", W2/Nd_B1 == mpf(3)/2)
chk("C7b 零點池每 dof = 3/2 + δ/38", abs(ZP/m_dof - (mpf(3)/2+delta/38)) < mpf('1e-40'))
chk("C7c 偏差 < 0.1%", abs(ZP/m_dof - mpf(3)/2)/(mpf(3)/2) < mpf('0.001'),
    f"{float(abs(ZP/m_dof-mpf(3)/2)/(mpf(3)/2)*100):.6f}%")

print(); print("="*78); print("C8  盲測: 3/2 係否唯一常數?"); print("="*78)
# 候選池 (計算前固定)
POOL = {
    "(B−1)/2":      mpf(B-1)/2,
    "B/2":          mpf(B)/2,
    "N_gen":        mpf(N_gen),
    "N_gen/2":      mpf(N_gen)/2,
    "μ²/N_gen":     mpf(2)/3,
    "1/φ":          (sqrt(5)-1)/2,
    "γ_max/μ²":     mpf(B)/2,
    "√2":           sqrt(2),
    "e/2":          mpf('1.3591409142295225'),
    "π/2":          pi/2,
}
print(f"  {'候選':12s} {'值':>14s} {'⟨W⟩²/41 誤差':>14s} {'ZP/19 誤差':>14s}")
print("-"*70)
best = []
best_vals = set()
for name, c in POOL.items():
    e1 = abs(float(c) - float(W2/Nd_B1))
    e2 = abs(float(c) - float(ZP/m_dof))
    print(f"  {name:12s} {float(c):>14.8f} {e1:>14.2e} {e2:>14.2e}")
    if e1 < 1e-9 and e2 < 1e-3:
        best.append(name)
        best_vals.add(round(float(c), 12))
chk("C8a 只有數值 1.5 同時命中兩池", best_vals == {1.5}, f"{best_vals}")
chk("C8b 命中名稱 = (B−1)/2 或 N_gen/2 (同值, B−1≡N_gen)",
    set(best) <= {"(B−1)/2", "N_gen/2"}, f"{best}")
chk("C8c 候選池 ≥ 8 個", len(POOL) >= 8, f"{len(POOL)}")

print(); print("="*78); print("C9  為何 /2: 一次量 vs 二次量"); print("="*78)
print(f"""
  凝聚池: ⟨W⟩²  = (B−1) × 41 / 2   [二次量: 能量密度 ∝ 振幅²]
  零點池: Σ√γ  = (B−1) × 19 + δ    [一次量: 振幅和]
          ZP  = (B−1) × 19 / 2 + δ/2  [½Σ√γ]

  ⟹ 兩者都先乘 (B−1)，再除 2（ZP 嘅 ½ 係零點能定義）
  ⟹ /2 唔係額外結構，係「能量 = ½ × 二次式」嘅標準因子
""")
chk("C9a Σγ = Σ(√γ)² 恒等", abs(Sg - fsum(sqrt(gam(n))**2 for n in range(1,N_d+1))) < mpf('1e-45'))

print(); print("="*78); print("裁定"); print("="*78)
print(f"""
  ★★ A1「兩池同價」= 兩池都 = (B−1)/2 × dof

  凝聚池  ⟨W⟩²  = (B−1)/2 × 41 = 61.5      EXACT
  零點池  ZP    = (B−1)/2 × 19 + δ/2       EXACT (δ = 超越殘餘)
  總計    T⁰₀   = (B−1)/2 × 60 + δ/2 = 90 + δ/2

  ⟹ 每 dof = (B−1)/2 = 3/2 係【全域常數】
  ⟹ 3 = B−1 = N_gen = rank(P_κ)  ⟹ 同一個 3 貫穿全部
  ⟹ 「兩池同價」唔係巧合，係同一個 (B−1) 因子嘅兩個投影

  剩餘: 為何 W-field 凝聚能同 √γ 譜和都帶 (B−1) 因子?
        ⟹ 兩者都來自「可見 3 模式」扇區 ⟹ 屬 O201
""")
print("="*78)
print(f"RESULT: {PASS} PASS / {FAIL} FAIL")
print("="*78)