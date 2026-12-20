#!/usr/bin/env python3
"""
O91/11: O169 上游修正獨立重驗 (唔 import 上游任何腳本)
=========================================================
目標: 獨立驗證 O169/O76 新距離律常數，確認本 O 舊式 (C_DELAY=-0.1697,
E=1+2φ⁻¹ℓ) 已證偽，取得權威新式。

新式 (待驗):
  E(ℓ) = ⟨γ⟩_odd/2 · ℓ + 1/⟨v_g⟩_{1..22}
       = 1·ℓ + 1.11911398
  δ(ℓ) = −φ⁻³(ℓ − 1/2),  C = 1−2φ⁻¹ = −(√5−2) = −0.23606798
  D_A(ℓ) = R_world(1−4^{−ℓ})·E(ℓ)
  D_L = (1+z)·D_A  (α = 0)

舊式 (已證偽, 本 O 曾用):
  E_OLD(ℓ) = 1 + 2φ⁻¹ℓ
  C_DELAY = −0.1697
"""
import math
from fractions import Fraction
import mpmath as mp

mp.mp.dps = 40

PASS = 0
FAIL = 0
def chk(tag, cond, detail=""):
    global PASS, FAIL
    if cond:
        PASS += 1
        print(f"  ✅ {tag}")
    else:
        FAIL += 1
        print(f"  ❌ {tag}")
    if detail:
        print(f"     {detail}")

def near(tag, val, ref, tol, detail=""):
    """數值比較"""
    try:
        v = mp.mpf(str(val)); r = mp.mpf(str(ref))
    except Exception:
        chk(tag, False, f"parse fail {val} vs {ref}")
        return
    dev = abs(v - r)
    chk(tag, dev <= mp.mpf(str(tol)), f"{mp.nstr(v,18)} vs {mp.nstr(r,18)} dev={mp.nstr(dev,4)}{detail and ' | '+detail}")

print("=" * 72)
print("  O91/11: O169 上游修正獨立重驗")
print("=" * 72)

# ============ 常數 (純代數定義) ============
phi = (1 + math.sqrt(5)) / 2
phi_inv = phi - 1
R_WORLD = 4129.94  # Mpc (O73)
ND = 44

print(f"\n--- 0. 基礎量 ---")
print(f"  φ = {mp.nstr(mp.mpf(str(phi)),18)}")
print(f"  φ⁻¹ = {mp.nstr(mp.mpf(str(phi_inv)),18)}")
print(f"  2φ⁻¹ = {mp.nstr(2*mp.mpf(str(phi_inv)),18)}")
print(f"  φ⁻³ = {mp.nstr(mp.mpf(str(phi_inv))**3,18)}")

# ============ A. φ 恆等式 ============
print(f"\n--- A. φ 恆等式 (mpmath dps=40, 純代數) ---")
ph = mp.mpf(1)/2 + mp.sqrt(mp.mpf(5))/2      # φ 高精度
phi3 = ph**3
near("A1  φ⁻³ = √5 − 2", 1/phi3, mp.sqrt(mp.mpf(5)) - 2, '1e-38')
near("A2  2φ⁻¹ − φ⁻³ = 1", 2/ph - 1/phi3, 1, '1e-38')
near("A3  C = 1 − 2φ⁻¹ = −φ⁻³", 1 - 2/ph, -(1/phi3), '1e-38')
near("A4  C = −(√5−2)", 1 - 2/ph, -(mp.sqrt(mp.mpf(5))-2), '1e-38')
near("A5  √5/2 = 1/2 + φ⁻¹", mp.sqrt(mp.mpf(5))/2, mp.mpf(1)/2 + 1/ph, '1e-38')

# ============ B. K_Chain 譜和 ============
print(f"\n--- B. K_Chain 譜和 (44-site, γ_n = 4sin²(nπ/88)) ---")
gamma = [4 * mp.sin(mp.pi*n/88)**2 for n in range(1, ND+1)]
vg    = [mp.cos(mp.pi*n/88) for n in range(1, ND+1)]

S_all  = sum(gamma)
S_odd  = sum(gamma[n] for n in range(0, ND, 2))   # n=1,3,...,43 (奇 n, 22 個)
S_even = sum(gamma[n] for n in range(1, ND, 2))   # n=2,4,...,44 (偶 n, 22 個)

near("B1  Σγ = 90", S_all, 90, '1e-30')
near("B2  Σγ_odd (n 奇) = 44 = N_d", S_odd, 44, '1e-30')
near("B3  Σγ_even (n 偶) = 46", S_even, 46, '1e-30')
near("B4  Σγ_even − Σγ_odd = γ_22 = 2 = μ²", S_even - S_odd, 2, '1e-30')
near("B5  γ_22 = μ² = 2", gamma[21], 2, '1e-30')
near("B6  v_g(22) = 1/√2", vg[21], 1/mp.sqrt(2), '1e-38')

# ============ C. 新式常數 a 與 b ============
print(f"\n--- C. 新式 E(ℓ) = a·ℓ + b 之係數 ---")
a_new = S_odd/22/2      # ⟨γ⟩_odd/2
near("C1  a = ⟨γ⟩_odd/2 = 1 (EXACT)", a_new, 1, '1e-30')
near("C2  a = μ²/2", a_new, 1, '1e-30')

# ⟨v_g⟩_{1..22} = 算術平均 (n=1..22)
vg_1_22 = sum(vg[0:22])/22
print(f"  ⟨v_g⟩_{{1..22}} (算術平均) = {mp.nstr(vg_1_22,18)}")
b_spec = 1/vg_1_22
print(f"  1/⟨v_g⟩_{{1..22}} = {mp.nstr(b_spec,18)}")
near("C3  b = 1/⟨v_g⟩_{1..22} = 1.11911398", b_spec, '1.11911398', '1e-8',
     '期望 1.1191139820348 (O76 docs/02)')
near("C4  b 全精度 = 1.1191139820348", b_spec, '1.1191139820348', '1e-12')

# ============ D. 新式 vs 舊式 E(ℓ) ============
print(f"\n--- D. E_NEW vs E_OLD ---")
print(f"  {'ℓ':>8} | {'E_NEW':>16} | {'E_OLD':>16} | {'dev%':>10}")
for ell in ['0', '0.5', '1', '2', '5.0523']:
    e_new = mp.mpf(ell)*a_new + b_spec
    e_old = 1 + 2/ph*mp.mpf(ell)
    dev = (e_old - e_new)/e_new*100
    print(f"  {ell:>8} | {mp.nstr(e_new,12):>16} | {mp.nstr(e_old,12):>16} | {mp.nstr(dev,6):>10}")
    if ell == '5.0523':
        near("D1  ℓ* ≈ 5.0523: E_OLD = 7.245", e_old, '7.245', '1e-3')
        near("D2  ℓ* ≈ 5.0523: E_NEW = 6.171", e_new, '6.171', '1e-3')

# 舊式已證偽標記
dev_at_half = abs((1 + 2/ph*mp.mpf('0.5')) - (mp.mpf('0.5')*a_new + b_spec))
print(f"  → 兩式在 ℓ=0.5 已有 {mp.nstr(dev_at_half,6)} 差異 (不可互換)")

# ============ E. 距離律 ============
print(f"\n--- E. 距離律 (新式) ---")
def DA_new(z):
    ell = mp.log(1+mp.mpf(str(z)))/mp.log(4)
    E = a_new*ell + b_spec
    return R_WORLD*(1 - mp.mpf(4)**(-ell))*E

def DA_old(z):
    """本 O 舊式: R(1-4^-ℓ)(1+2φ⁻¹ℓ+δ), δ=C(ℓ-0.5)(1-4^-ℓ), C=-0.1697"""
    ell = mp.log(1+mp.mpf(str(z)))/mp.log(4)
    base = R_WORLD*(1 - mp.mpf(4)**(-ell))
    proj = 1 + 2/ph*ell
    delta = mp.mpf('-0.1697')*(ell - mp.mpf('0.5'))*(1 - mp.mpf(4)**(-ell))
    return base*(proj + delta)

print(f"  {'z':>6} | {'D_A NEW':>12} | {'D_A OLD':>12} | {'dev%':>9}")
for z in ['0.1', '0.2', '0.3', '0.5', '0.7', '1.0', '2.0']:
    dn = DA_new(z); do = DA_old(z)
    dev = (do - dn)/dn*100
    print(f"  {z:>6} | {mp.nstr(dn,10):>12} | {mp.nstr(do,10):>12} | {mp.nstr(dev,6):>9}")

# z→0
near("E1  D_A(z→0) → 0", DA_new('1e-8'), 0, 1e-3)

# H_eff(0) = c/R_world
C_LIGHT = 299792.458
near("E2  c/R_world = 72.59 (= ω_ring)", mp.mpf(str(C_LIGHT))/R_WORLD, '72.59', '1e-2')

# Nyquist: D_A(ℓ_Nyq) = 0.9632 πR
ell_nyq = mp.log(18)/mp.log(4)
DA_nyq = DA_new(17)
ratio_nyq = DA_nyq/(mp.pi*R_WORLD)
print(f"  ℓ_Nyq = log₄18 = {mp.nstr(ell_nyq,10)}")
print(f"  D_A(z=17) = {mp.nstr(DA_nyq,10)} Mpc")
print(f"  D_A/πR_world = {mp.nstr(ratio_nyq,8)}")
near("E3  D_A(ℓ_Nyq) = 0.9632 πR (O76 修正值)", ratio_nyq, '0.9632', '1e-3')

# ============ F. IDCM vs ΛCDM D_A 比較 (新式) ============
print(f"\n--- F. IDCM(新式) vs ΛCDM D_A(z) ---")
H0, Om, OL = 67.4, 0.315, 0.685
def chi_lcdm(z):
    zf = float(z)
    n = 200000
    dz = zf/n
    s = 0.0
    for i in range(n):
        zz = (i+0.5)*dz
        s += 1.0/math.sqrt(Om*(1+zz)**3 + OL)
    return C_LIGHT/H0*s*dz

print(f"  {'z':>6} | {'D_A IDCM':>11} | {'D_A LCDM':>11} | {'ratio':>8} | {'舊式 ratio':>10}")
rows = []
for z in ['0.1', '0.2', '0.3', '0.5', '0.7', '0.8', '1.0', '1.5', '2.0']:
    dn = float(DA_new(z))
    dl = chi_lcdm(z)/(1+float(z))
    do = float(DA_old(z))
    r_new = dn/dl
    r_old = do/dl
    print(f"  {z:>6} | {dn:11.1f} | {dl:11.1f} | {r_new:8.4f} | {r_old:10.4f}")
    rows.append((z, r_new, r_old))

# ============ G. 舊式證偽確認 ============
print(f"\n--- G. 舊式證偽狀態 ---")
print(f"  E_OLD(ℓ) = 1 + 2φ⁻¹ℓ, 2φ⁻¹ = {mp.nstr(2/ph,10)}")
print(f"  O169 判詞: DESI DR2 D_M ×6 排除 4.88σ")
print(f"  → 本 O scripts 03,04,07,08,09,10 全部內含 C_DELAY=-0.1697 + 舊 E 形式")
print(f"  → 結論: 本 O 全部距離相關數字必須以新式重算")

print(f"\n{'='*72}")
print(f"  PASS {PASS}/{PASS+FAIL}  FAIL {FAIL}/{PASS+FAIL}")
print(f"{PASS}/{PASS+FAIL} PASS（O91/11）")
print(f"{'='*72}")
