#!/usr/bin/env python3
"""P1 scripts/11 — O163 docs/17+19 雙制全鏈重算
================================================
來源: O163 docs/17 (Ω_b 2.32σ 通道依賴, 17/17 PASS)
      O163 docs/19 G1 (三層精度) + 附註更正/docs/20 (質量制降級)
用途: 雙制對照重算 P1 全鏈, 確認計數制正典下數值不變。

δ = cot(π/176) − 56 = 0.0165898558709
60 = Σ√γ + (3−δ);  Σ√γ = 57+δ
三層: 計數制 3/60 | γ制 4.5/90 | 質量制 (3−δ)/60 (已降級)
"""
from mpmath import mp, mpf, sqrt, sin, cot, pi, zeta

mp.dps = 50
phi = (1+sqrt(5))/2
phi_inv = 1/phi
eps = phi_inv/4
h = mpf("0.67407112")
eta_coef = mpf("2.7341586e-8")

print("="*76)
print("P1 11 — O163 雙制全鏈重算 (mpmath 50 dps)")
print("="*76)

delta = cot(pi/176) - 56
print(f"\nδ = cot(π/176) − 56 = {mp.nstr(delta, 14)}")
print(f"Σ√γ(88) = 57+δ = {mp.nstr(57+delta, 14)}")
print(f"60 = Σ√γ + (3−δ) = {mp.nstr((57+delta)+(3-delta), 12)} EXACT")

# 三層
print("\n[1] 三層份額")
print(f"  計數制  3/60      = {float(mpf(3)/60*100):.6f}%")
print(f"  γ制     4.5/90    = {float(mpf('4.5')/90*100):.6f}%")
print(f"  質量制  (3−δ)/60  = {float((3-delta)/60*100):.6f}%  (降級: 扇區歸屬未證)")

# 3−δ 對照 3 模式 √γ 和（docs/19 附註)
sig_sqrt_012 = sum(sqrt(4*sin(pi*n/88)**2) for n in range(3))
print(f"\n[2] 降級依據: Σ√γ(n=0,1,2) = {float(sig_sqrt_012):.6f} vs (3−δ) = {float(3-delta):.6f}")
print(f"    差 = {float((3-delta)/sig_sqrt_012*100-100):+.0f}% ⟹ 3−δ 唔係 3 模式能量, 只係補集")

# 雙制全鏈
def chain(Ob, label):
    wb = Ob*h*h; eta = wb*eta_coef
    rel = eta/mpf("6.1e-10")
    D = mpf("2.53e-5")*rel**(-phi)
    He = phi_inv**2*D
    Li = eta*2*eps*(1-eps)
    print(f"\n[{label}] Ω_b = {float(Ob*100):.6f}%")
    print(f"  Ω_b h² = {float(wb):.10f}")
    print(f"  η_B    = {float(eta):.7e}")
    print(f"  D/H    = {float(D):.6e}  ({float((D/mpf('2.527e-5')-1)*100):+.4f}%)")
    print(f"  ³He/H  = {float(He):.6e}")
    print(f"  ⁷Li/H  = {float(Li):.6e}  ({float((Li/mpf('1.58e-10')-1)*100):+.4f}%)")
    return wb

wb_count = chain(mpf(3)/60, "計數制正典")
wb_mass = chain((3-delta)/60, "質量制對照(降級)")

# 通道 z 雙制
ch = {"TT":("0.02212","0.00022"),"TE":("0.02249","0.00025"),"EE":("0.02400","0.00120"),
      "TTTEEE":("0.02236","0.00015"),"baseline":("0.02237","0.00015"),
      "BAO":("0.02242","0.00014"),"ACT_DR6":("0.02260","0.00010"),"BBN":("0.02218","0.00055")}
print("\n[3] 通道 z (計數制 | 質量制)")
for k,(w,s) in ch.items():
    zc = float((wb_count-mpf(w))/mpf(s)); zm = float((wb_mass-mpf(w))/mpf(s))
    print(f"  {k:10s} {zc:+7.3f} | {zm:+7.3f}")

print("\n" + "="*76)
print("結論: 計數制正典下 P1 全鏈數值不變; 質量制僅數值觀察, 不升格。")
print("="*76)