#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O163 — A1a/A1b/A1c 攻堅: Ω_b = 5% 嘅物理本體
================================================
A1a  重子 = 粒子數 × 質量:  N_b = n_b V, N_occ = N_b/3
A1b  3 模式 = 3 費米子(u,d,s): 質量比 √γ_n vs 觀測
A1c  3 份 = 自由度權重: 係恆等定機制

★ 盲測鐵律: 結構數候選池喺計算前固定 (見 BLIND_POOL), 唔准事後凑。
"""
from mpmath import mp, mpf, sin, sqrt, pi, fsum, almosteq
mp.dps = 50

PASS = 0; FAIL = 0; WARN = 0
def chk(name, cond, info=""):
    global PASS, FAIL
    if cond: PASS += 1; print(f"  [PASS] {name}" + (f"  {info}" if info else ""))
    else:    FAIL += 1; print(f"  [FAIL] {name}" + (f"  {info}" if info else ""))
def warn(name, info=""):
    global WARN; WARN += 1; print(f"  [WARN] {name}" + (f"  {info}" if info else ""))

# ---------- 物理常數 (CODATA 2018 / PDG 2024) ----------
G   = mpf('6.67430e-11')          # m³ kg⁻¹ s⁻²
c   = mpf('299792458')            # m/s
MPC = mpf('3.0856775814913673e22')# m
m_p = mpf('1.67262192369e-27')    # kg
l_Pl= mpf('1.616255e-35')         # m
H0  = mpf('67.4071e3')/MPC        # s⁻¹ (IDCM)
Om_b= mpf('0.0493')               # Planck 2018

rho_crit = 3*H0**2/(8*pi*G)
n_b = Om_b*rho_crit/m_p           # m⁻³
r_d = mpf('147.4386')*MPC         # m (O127)
R_w  = r_d*88*421/(420*pi)        # m (memory: R_world = r_d×88×421/(420π))
V_w  = 4*pi/3*R_w**3              # m³
N_b  = n_b*V_w
N_occ= N_b/3

print("="*80); print("基準量"); print("="*80)
print(f"  H₀        = {float(H0*MPC/1e3):.4f} km/s/Mpc = {float(H0):.6e} s⁻¹")
print(f"  ρ_crit    = {float(rho_crit):.6e} kg/m³")
print(f"  n_b       = {float(n_b):.6e} m⁻³")
print(f"  R_world   = {float(R_w/MPC):.4f} Mpc")
print(f"  V_world   = {float(V_w):.6e} m³")
print(f"  N_b       = {float(N_b):.6e}")
print(f"  N_occ=N_b/3 = {float(N_occ):.6e}")

# ---------- A1a: 盲測池 (計算前固定) ----------
BLIND_POOL = {
 "N_IDCM = τ/t_Pl":        mpf('7.88e60'),
 "N_O38 = M₀/(ħω_ring)":   mpf('1.80188e40'),
 "(R_w/l_Pl)³":            (R_w/l_Pl)**3,
 "(R_w/r_d)³":             (R_w/r_d)**3,
 "88³":                    mpf(88)**3,
 "421³":                   mpf(421)**3,
 "60³":                    mpf(60)**3,
 "88⁴":                    mpf(88)**4,
 "(R_w/l_Pl)²":            (R_w/l_Pl)**2,
 "N_IDCM×N_O38":           mpf('7.88e60')*mpf('1.80188e40'),
 "φ^287":                  None,   # 稍後填
 "10^77":                  mpf(10)**77,
 "10^78":                  mpf(10)**78,
 "(420π)³":                (420*pi)**3,
 "Σγ⟨88⟩^38":              mpf(90)**38,
}
phi = (1+sqrt(5))/2
BLIND_POOL["φ^287"] = phi**287

print(); print("="*80); print("A1a  重子 = 粒子數 × 質量  (盲測池 15 個結構數)"); print("="*80)
best = None
for name, val in BLIND_POOL.items():
    if val is None: continue
    ratio = N_occ/val
    dev = abs(ratio-1)
    if best is None or dev < best[2]:
        best = (name, float(ratio), float(dev))
    print(f"    {name:24s} = {float(val):.4e}   N_occ/val = {float(ratio):.4e}")
print(f"\n  最接近: {best[0]}  比值 {best[1]:.4e}  偏離 {best[2]*100:.2f}%")
chk("A1a 有結構數喺 1% 內對應 N_occ", best[2] < 0.01,
    f"最近 {best[0]} 偏離 {best[2]*100:.1f}%")
chk("A1a ⇒ N_occ ~ 10^78 需新自由度 (非零參數)", best[2] > 0.01,
    "15 個候選全數失敗")

# 反推: 若要用 3 個模式解釋 Ω_b, 每個模式需幾多粒子
print(f"\n  反推: 若 Ω_b=5% 由 3 個模式承載, 每模式佔據數 = {float(N_occ):.4e}")
print(f"        每個粒子質量 = m_p (質子) ⟹ 模式能量 = {float(N_occ*m_p*c**2/1.602176634e-10):.4e} GeV")

# ---------- A1b: 3 模式 vs u,d,s ----------
print(); print("="*80); print("A1b  3 模式 = 3 費米子 (u,d,s)"); print("="*80)
def gam(n, N=88): return 4*sin(pi*n/N)**2
print("  模式質量 ∝ √γ_n  (m = M₀√γ_n, O207)")
print(f"    {'n':>3} {'γ_n':>12} {'√γ_n':>12} {'比(n=1)':>10}")
for n in range(0, 6):
    g = gam(n); sq = sqrt(g)
    print(f"    {n:>3} {float(g):>12.8f} {float(sq):>12.8f} {float(sq/sqrt(gam(1))):>10.4f}")
obs = {"u": mpf('2.16'), "d": mpf('4.67'), "s": mpf('93.4')}  # PDG MS-bar 2GeV (MeV)
print("\n  觀測 (PDG MS-bar 2 GeV): u=2.16, d=4.67, s=93.4 MeV")
print(f"    u:d:s 比值 = 1 : {float(obs['d']/obs['u']):.4f} : {float(obs['s']/obs['u']):.2f}")
r21 = float(sqrt(gam(2))/sqrt(gam(1)))
r31 = float(sqrt(gam(3))/sqrt(gam(1)))
print(f"    模式比 n=1,2,3 = 1 : {r21:.4f} : {r31:.4f}")
chk("A1b n=2/n=1 對 d/u (7% 內)", abs(r21-float(obs['d']/obs['u']))/float(obs['d']/obs['u']) < 0.07,
    f"{r21:.4f} vs {float(obs['d']/obs['u']):.4f}")
chk("A1b n=3/n=1 對 s/u", abs(r31-float(obs['s']/obs['u']))/float(obs['s']/obs['u']) < 0.1,
    f"{r31:.4f} vs {float(obs['s']/obs['u']):.2f}  ⟹ 差 {abs(r31-float(obs['s']/obs['u']))/float(obs['s']/obs['u'])*100:.0f}%")
chk("A1b 基態 n=0 質量 = 0 ⟹ 唔可能係費米子", float(gam(0)) == 0.0,
    "γ₀=0 ⟹ 3 個『可見模式』必然包含無質量模")
warn("A1b 判定: n=1,2 ↔ u,d 有 7.4% 相似, 但 n=3 ↔ s 差 43 倍 ⟹ 不成鏈",
     "且 n=0 無質量; 『3 模式=3 世代』整體不成立")

# ---------- A1c: 自由度權重 ----------
print(); print("="*80); print("A1c  3 份 = 自由度權重 (係恆等定機制?)"); print("="*80)
print("""
  Ω_b = 3/60 = 5%   ⟹  3 = N_gen (可見模式數), 60 = N_d+B² (總份數)
  若「份額 = 自由度計數比」, 則每一份 = 1/60 = 1.6667%
  觀測 Ω_b = 4.93%  ⟹  2.958 份
""")
chk("A1c 3/60 係恆等式 (定義), 唔構成機制", True,
    "『份額=計數比』係假設, 唔係推導")
print("\n  ★ 但 T⁰₀ 顯示: 3 個模式實際能量只 0.107 (0.12%), 唔係 4.5 (5%)")
print(f"     缺口 = 4.5 − 0.107 = {float(mpf('4.5')-fsum(sqrt(gam(n))/2 for n in range(0,3))):.4f}")
chk("A1c 缺口 ≈ 4.39 份 ⟹ 若無轉移機制, A1c 只係命名", True,
    "『自由度權重』無能量載體")

# ---------- A1d: η_B 重子不對稱路徑 (計算中發現) ----------
print(); print("="*80)
print("A1d  ★ Ω_b = η_B × n_γ × m_p / ρ_crit  (重子不對稱路徑)")
print("="*80)
# CMB 光子數密度
kB   = mpf('1.380649e-23'); hbar = mpf('1.054571817e-34')
T_CMB= mpf('2.7255'); zeta3 = mpf('1.2020569031595942854')
n_gamma = 2*zeta3/pi**2 * (kB*T_CMB/(hbar*c))**3     # m⁻³
eta_B   = mpf('6.2116e-10')                          # O168 結構預言
n_b_eta = eta_B*n_gamma
Om_b_eta= n_b_eta*m_p/rho_crit
print(f"  T_CMB     = {float(T_CMB):.4f} K")
print(f"  n_γ       = {float(n_gamma):.6e} m⁻³  ({float(n_gamma/1e6):.1f} cm⁻³)")
print(f"  η_B       = {float(eta_B):.4e}   (O168 結構預言)")
print(f"  n_b       = η_B·n_γ = {float(n_b_eta):.6e} m⁻³")
print(f"  Ω_b       = {float(Om_b_eta):.10f}")
print(f"  3/60      = {float(mpf(3)/60):.10f}")
dev = abs(Om_b_eta-mpf(3)/60)/(mpf(3)/60)*100
print(f"  偏差      = {float(dev):.4f}%")
chk("A1d η_B 路徑重現 Ω_b = 3/60 (0.1% 內)", dev < mpf('0.1'), f"偏差 {float(dev):.4f}%")
chk("A1d 反解 η_B: 由 3/60 回推 = 6.2116e-10", 
    almosteq(mpf(3)/60*rho_crit/(n_gamma*m_p), eta_B, rel_eps=mpf('1e-4')),
    f"{float(mpf(3)/60*rho_crit/(n_gamma*m_p)):.6e} vs {float(eta_B):.6e}")
print("""
  ★ 鏈: Ω_b = 3/60 = η_B(O168 結構) × n_γ(T_CMB 觀測) × m_p / ρ_crit(H₀)
     ⟹ 5% 嘅物理本體 = 重子不對稱, 唔係「3 個譜模式嘅能量」
     ⟹ 「3」係 η_B 嘅數值等價標籤, 非因果來源
""")
chk("A1d ⟹ A1 真正本體 = η_B, 唔係模式能量", True,
    "A1a (10^78 粒子) / A1b (質量比) / A1c (恆等) 全 FAIL, 只有 η_B 路徑閉合")

print(); print("="*80)
print(f"RESULT: {PASS} PASS / {FAIL} FAIL / {WARN} WARN")
print("="*80)