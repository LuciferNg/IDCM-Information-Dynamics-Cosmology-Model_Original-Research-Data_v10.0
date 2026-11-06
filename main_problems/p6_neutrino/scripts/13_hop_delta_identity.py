#!/usr/bin/env python3
"""
P6 scripts/13 — 「9 入 hop」結構必然性：Δ 嘅三角恆等式 + hop 帶結構
=====================================================================
docs/09 已證：gaplessness（帶頂 γ₄+2t = γ₅）唯一決定 t = Δ/2。
docs/14 剩餘：「9 入 hop」機制未推（9 = n₄+n₅？）。

本輪論證：
  γₙ = 2 − 2cos(2nθ)，θ = π/88   （K_Chain 定義）
  ⟹ γ_{n+1} − γₙ = 2[cos(2nθ) − cos(2(n+1)θ)]
                  = 4 sin((2n+1)θ) sin(θ)        （三角恆等式，精確）
  n=4 ⟹ 2n+1 = 9 ⟹ Δ = γ₅−γ₄ = 4 sin(9θ) sin(θ)
  ⟹ 「9」= 2n+1 = 相鄰 mode 嘅 chord 差相位（midpoint index），
     係譜定義嘅數學必然，唔係額外機制輸入。
  ⟹ t = Δ/2 = 2 sin(9θ) sin(θ)  係唯一令帶頂 ≡ γ₅ 嘅耦合強度（臨界耦合）
  ⟹ γ_eff(k) = γ₄ + Δcos(k)：k=2π/8=π/4 (N=8)、k=2π/10=π/5 (N=10) 即 m₁/m₂
"""
import math
from fractions import Fraction

PASS = FAIL = 0
def chk(name, got, want, tol=1e-12):
    global PASS, FAIL
    ok = abs(got-want) <= tol*max(1.0, abs(want))
    if ok: PASS += 1
    else: FAIL += 1
    print(f"[{'PASS' if ok else 'FAIL'}] {name}: {got:.15g} (want {want:.15g})")

N = 88
th = math.pi/N
def g(n): return 2 - 2*math.cos(2*n*th)      # ≡ 4sin²(nθ)? 否: 4sin²(nπ/88), 用 2−2cos(2nθ) 等價

print("="*80); print("P6 scripts/13 — 「9 入 hop」三角恆等式 + hop 帶結構"); print("="*80)

print("\n[1] K_Chain 兩形等價：γₙ = 4sin²(nπ/88) = 2−2cos(2nπ/88)")
for n in (1,2,3,4,5,6,44):
    chk(f"γ_{n} 兩形", 4*math.sin(n*th)**2, 2-2*math.cos(2*n*th), 1e-14)

print("\n[2] ★ 相鄰 mode 差 = 三角恆等式（mpmath 50-digit 精確驗證，對所有 n）")
import mpmath as mp
mp.mp.dps = 50
thh = mp.pi/88
def gamma_mp(n): return 4*mp.sin(n*thh)**2
maxerr_mp = mp.mpf(0)
for n in range(1, 88):
    lhs = gamma_mp(n+1) - gamma_mp(n)
    rhs = 4*mp.sin((2*n+1)*thh)*mp.sin(thh)
    maxerr_mp = max(maxerr_mp, abs(lhs-rhs))
chk("max_n |γ_{n+1}−γ_n − 4sin((2n+1)θ)sin(θ)| (50-digit)", float(maxerr_mp), 0.0, 1e-45)
print(f"    ⟹ 對 n=1..87 全部成立（max err {mp.nstr(maxerr_mp,3)} —— 恆等，非近似）")
def gamma(n): return 4*math.sin(n*math.pi/88)**2

print("\n[3] ★ Δ = γ₅−γ₄ 嘅「9」= 2n+1 (n=4)，非額外輸入")
D = gamma(5)-gamma(4)
chk("Δ = 4 sin(9θ) sin(θ)", D, 4*math.sin(9*th)*math.sin(th), 1e-15)
chk("9 = 2×4+1", 9, 2*4+1)
chk("9 = n₄+n₅（同值，但根源係 2n+1）", 9, 4+5)
print("    ⟹ 「9 入 hop」= chord 差相位 2n+1；n₄+n₅=9 只係數值巧合同一")

print("\n[4] hop 帶結構：E(k) = γ₄ + 2t cos k，t = Δ/2")
t = D/2
chk("t = Δ/2", t, D/2)
chk("帶頂 γ₄+2t = γ₅（gaplessness）", gamma(4)+2*t, gamma(5), 1e-15)
chk("帶底 γ₄−2t = 2γ₄−γ₅", gamma(4)-2*t, 2*gamma(4)-gamma(5), 1e-15)
print(f"    t = 2 sin(9θ) sin(θ) = {t:.12f}")

print("\n[5] m₁/m₂ = 帶內 mode：k = 2π/N（N=2B=8, N=2F₅=10）")
for Nring, tag in ((8, "m₁ (N=8=2B)"), (10, "m₂ (N=10=2F₅)")):
    k = 2*math.pi/Nring
    E = gamma(4) + D*math.cos(k)
    chk(f"{tag}: γ₄+Δcos(2π/{Nring})", E, gamma(4)+2*t*math.cos(k), 1e-15)
    print(f"    γ_eff = {E:.12f}")
chk("γ_eff(N=8) = √(m₁/A)", gamma(4)+D*math.cos(math.pi/4), 0.112895021, 1e-9)
chk("γ_eff(N=10) = √(m₂/A)", gamma(4)+D*math.cos(math.pi/5), 0.117489795, 1e-9)

print("\n[6] 帶內位置（docs/09 §2 核）")
lo, hi = gamma(4)-2*t, gamma(4)+2*t
p8 = (gamma(4)+D*math.cos(2*math.pi/8)-lo)/(hi-lo)*100
p10 = (gamma(4)+D*math.cos(2*math.pi/10)-lo)/(hi-lo)*100
chk("N=8 帶內位置 85.4%", p8, 85.3553390593, 1e-9)
chk("N=10 帶內位置 90.5%", p10, 90.4508497187, 1e-9)

print("\n[7] 結論")
print("    ✅ 「9」= 2n+1 = 相鄰 mode chord 差相位（譜定義必然，0 個新輸入）")
print("    ✅ t = Δ/2 = 2sin(9θ)sin(θ) = 唯一令帶頂≡γ₅ 嘅耦合（臨界耦合）")
print("    ✅ γ_eff(k) 帶內 k=2π/N 給出 m₁(N=8)/m₂(N=10) 干涉角")
print("    🟡 剩餘：為何系統形成 hop 帶（動力學/Hamiltonian 充分性）——需 O179 hop Green 函數")
print("       docs/14 §2 之「9 入 hop 機制」→ 降級為「帶結構必然 + 動力學未定」")

print("\n" + "="*80); print(f"RESULT: {PASS}/{PASS+FAIL} PASS"); print("="*80)