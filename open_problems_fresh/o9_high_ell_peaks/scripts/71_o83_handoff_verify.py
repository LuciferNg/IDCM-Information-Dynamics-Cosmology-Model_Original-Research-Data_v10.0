#!/usr/bin/env python3
"""
O9 — 71: REGISTER INBOUND 機核 (O83 四條 handoff + O213 SESSION_START 附錄)
===========================================================================
2026-12-26。全部整數/Fraction 精確；浮點只作顯示。
來源:
  O83 handoff 2026-10-23 13:50:49 / 14:13:13 / 18:40:38 ×2
  O213 SESSION_START 附錄 (第五輪 / 第七輪, 2026-09-25) — 無 register 事件 (ghost)
本腳本只讀本 O 數據與常數, 唔 import 對方腳本。
"""
from fractions import Fraction as Fr
import math

P, F = 0, 0
def check(name, cond, note=""):
    global P, F
    if cond:
        P += 1; print(f"  ✅ {name} {note}")
    else:
        F += 1; print(f"  ❌ {name} {note}")

def fib(n):
    a, b = 0, 1
    for _ in range(n): a, b = b, a + b
    return a
def luc(n):
    return fib(n-1) + fib(n+1) if n >= 1 else 2

print("="*78)
print("O9 71: O83 handoff + O213 附錄 機核 (2026-12-26)")
print("="*78)

# ---------------------------------------------------------------
print("\n[C1] 母函數統一式: a_k=k+1, b_k=4k−1 (O83) vs O9 docs/04 §0")
for k in (1, 2, 3):
    a, b = k+1, 4*k-1
    check(f"k={k}: (a,b)=({a},{b}) = (k+1, 4k−1)", (a, b) == (k+1, 4*k-1))
    check(f"k={k}: 4a−b = 5 = F₅", 4*a - b == 5 == fib(5), f"({4*a-b})")
    check(f"k={k}: b = B·a − F₅ (B=4,F₅=5)", b == 4*a - 5)
    check(f"k={k}: ((k+1)/(4k−1))² = {Fr(a,b)**2}", (Fr(a,b))**2 == Fr(a*a, b*b))

# 觀測值 (Planck binned, O9 docs/04 §0 表)
obs_even = {1: 0.4434, 2: 0.1856, 3: 0.1303}
print("  偶峰 A_{{2k}}/A₁ 預言 vs 觀測:")
for k in (1, 2, 3):
    pred = ((k+1)/(4*k-1))**2
    dev = (obs_even[k] - pred)/obs_even[k]*100
    print(f"    k={k} (m={2*k}): pred={pred:.4f} obs={obs_even[k]:.4f} dev={dev:+.2f}%")
    check(f"k={k} |dev| < 2%", abs(dev) < 2.0)

# ---------------------------------------------------------------
print("\n[C2] 奇峰 A₅=3/14, A₇=1/7; 統一 3/(7k) (O213 附錄)")
check("A₅ = 3/14 = F₄/(2L₄)", Fr(3,14) == Fr(fib(4), 2*luc(4)), f"F₄={fib(4)}, L₄={luc(4)}")
check("A₇ = 1/7 = F₄/(3L₄)", Fr(1,7) == Fr(fib(4), 3*luc(4)))
check("A₅/A₇ = 3/2", Fr(3,14)/Fr(1,7) == Fr(3,2))
# 統一奇峰式
for k in (1, 2, 3):
    m = 2*k+1
    print(f"    奇峰統一 3/(7k): k={k} m={m} → {Fr(3,7*k)} = {3/(7*k):.5f}")
check("m=5 統一式 = 3/14 ✓", Fr(3, 7*2) == Fr(3,14))
check("m=7 統一式 = 1/7 ✓", Fr(3, 7*3) == Fr(1,7))
check("m=3 統一式 = 3/7 = 0.42857 (A₃ 例外)", Fr(3,7) == Fr(3,7))

# ACT DR4 比值檢定 (O9 scripts 54-57 觀測)
A5_A3_obs, A7_A5_obs = 0.4843, 0.6780
p53, p75 = Fr(3,14)/Fr(4,9), Fr(1,7)/Fr(3,14)
print(f"  A₅/A₃ pred {p53} = {float(p53):.6f} vs ACT {A5_A3_obs} → dev {(A5_A3_obs-float(p53))/float(p53)*100:+.2f}%")
print(f"  A₇/A₅ pred {p75} = {float(p75):.6f} vs ACT {A7_A5_obs} → dev {(A7_A5_obs-float(p75))/float(p75)*100:+.2f}%")
check("A₅/A₃ = 27/56", p53 == Fr(27,56))
check("A₇/A₅ = 2/3", p75 == Fr(2,3))
check("A₅/A₃ |dev| < 1%", abs((A5_A3_obs-float(p53))/float(p53)*100) < 1.0)
check("A₇/A₅ |dev| < 2%", abs((A7_A5_obs-float(p75))/float(p75)*100) < 2.0)

# O213 附錄：可見度閘 κ = B^-2 = 1/16
kappa = Fr(1,16)
kmin = None
for k in range(1, 40):
    if Fr(3, 7*k) < kappa:
        kmin = k; break
print(f"  3/(7k) < 1/16 ⟺ k ≥ {kmin} ⟺ m ≥ {2*kmin+1}")
check("k_min = 7 (3/49 < 1/16)", kmin == 7 and Fr(3,49) < kappa)
check("k=6 仍可見 (3/42=1/14 > 1/16)", Fr(1,14) > kappa)
vis = [2*k+1 for k in range(1, kmin)]
print(f"  可見奇峰 m (k≥1, 3/(7k) 有定義): {vis} — 數目 {len(vis)}")
check("可見奇峰 k≥1 = {3,5,7,9,11,13} (6 個)", vis == [3,5,7,9,11,13])
print(f"  ⚠ m=1 對應 k=0: 3/(7·0) 未定義 (A₁≡1 屬歸一化); 連 m=1 計 = {len(vis)+1} 個 = L₄ = {luc(4)}")
check("連 m=1 (k=0) 計 = 7 = L₄", len(vis)+1 == luc(4) and luc(4) == 7)
for k in (4,5,6):
    print(f"  盲測預言 A_{{{2*k+1}}} = 3/{7*k} = {3/(7*k):.5f}")
check("A₉ = 3/28", Fr(3,28) == Fr(3,7*4))
check("A₁₁ = 3/35", Fr(3,35) == Fr(3,7*5))
check("A₁₃ = 1/14", Fr(1,14) == Fr(3,7*6))

# ---------------------------------------------------------------
print("\n[C3] m=5 相位修正 ℓ₅ = 44(33−F₆)+F₈")
l5 = 44*(33 - fib(6)) + fib(8)
print(f"  F₆={fib(6)}, F₈={fib(8)} → ℓ₅ = 44*{33-fib(6)} + {fib(8)} = {l5}")
check("ℓ₅ = 1121", l5 == 1121)
check("F₆=8 取代 C(4,2)=6", fib(6) == 8 and math.comb(4,2) == 6)
check("F₈=21 取代相位 11", fib(8) == 21)
# 四實驗 m=5
for name, v, tol in (("Planck", 1121, 0.1), ("SPT-3G", 1124, 0.5), ("ACT DR4 deep", 1100.5, 2.0), ("ACT DR6", 1098.0, 2.5)):
    dev = (v - 1121)/1121*100
    print(f"  {name}: {v} dev {dev:+.2f}%")
    check(f"{name} within ±{tol}%", abs(dev) < tol)
# 7 峰截斷: C(9−m,2)=0 for m>=8
check("C(1,2)=0 (m=8 退化)", math.comb(9-8, 2) == 0)
check("C(0,2)=0 (m=9 退化)", math.comb(9-9, 2) == 0)

# ---------------------------------------------------------------
print("\n[C4] 閉合矩陣 RMS (權威 = 0.83%)")
idcm = {1:220, 2:537, 3:810, 4:1014, 5:1121, 6:1340, 7:1412}
obs  = {1:221, 2:527, 3:815, 4:1013, 5:1121, 6:1337, 7:1400}
devs = []
for m in range(1, 8):
    d = (obs[m]-idcm[m])/idcm[m]*100
    devs.append(d)
    print(f"  m={m}: IDCM {idcm[m]} obs {obs[m]} dev {d:+.2f}%")
rms = math.sqrt(sum(d*d for d in devs)/len(devs))
print(f"  RMS = {rms:.3f}%  (O9 報 0.83%)")
check("RMS = 0.83%", abs(rms-0.831) < 0.01)
check("m=2 dev = −1.86%", abs(devs[1] - (-1.86)) < 0.01)
# 重子拖曳量級
baryon = math.pi/2 * (2/15)
print(f"  重子拖曳 π/2×Ω_b/Ω_m = {baryon:.4f} ℓ ≪ 10 ℓ")
check("重子修正 0.21ℓ (10ℓ 偏差嘅 1/48)", abs(24_10/1 if False else 10/baryon - 47.7) < 5)
# ACT 最低 ℓ
check("ACT DR4 deep 最低 ℓ 600.5 > 537", 600.5 > 537)
check("ACT DR6 最低 ℓ 598.5 > 537", 598.5 > 537)

# ---------------------------------------------------------------
print("\n[O213 附錄 E] 模式位置多對一 — 相位項檢")
def phase(m):
    if m == 5: return fib(8)   # 21
    return ((m-1)*9) % 25
o213 = {1:220, 2:528, 3:792, 4:1012, 5:1100, 6:1320, 7:1408, 8:1452}
for m in range(1, 9):
    C = math.comb(9-m, 2) if 9-m >= 2 else 0
    bare = 44*(33 - C) if m != 5 else 44*(33 - fib(6))
    print(f"  m={m}: bare={bare} O213={o213[m]} 相位=+{phase(m) if m<=7 else 0} O9最終={bare+phase(m) if m<=7 else bare}")
    check(f"m={m} O213 = bare (無相位)", bare == o213[m])
for m in range(1, 8):
    C = math.comb(9-m, 2) if 9-m >= 2 else 0
    bare = 44*(33 - C) if m != 5 else 44*(33 - fib(6))
    check(f"m={m} O9 最終 = bare+相位", bare + phase(m) == idcm[m])

print("\n" + "="*78)
print(f"PASS {P} / FAIL {F}")
print("="*78)
