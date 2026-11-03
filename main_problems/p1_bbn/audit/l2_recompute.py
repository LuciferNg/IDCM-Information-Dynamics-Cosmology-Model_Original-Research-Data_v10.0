#!/usr/bin/env python3
"""L2 — P1 獨立重算 (independent recompute)
============================================
規則: 零 import scripts/、零讀 docs/ —— 所有值由第一性原則/formula 重新計算。
精度: mpmath 50 dps。

輸出: audit/l2_keys.json (canonical keys) + stdout 表
"""
import json, os
from mpmath import mp, mpf, sqrt, sin, cot, pi

mp.dps = 50
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "l2_keys.json")

K = {}   # key -> (mpf value, unit label, note)
def put(k, v, note=""):
    K[k] = (mpf(v) if not isinstance(v, mpf) else v, note)

# ── 0. 結構常數（第一性: x²+x-1=0） ────────────────────────────
phi = (1 + sqrt(5)) / 2
phi_inv = 1 / phi
put("phi", phi)
put("phi_inv", phi_inv)
B = phi**3 - phi**-3                     # O34 MERA branching
put("B", B, "φ³-φ⁻³")
kappa = B**-2                             # O163 S1 κ 閾值
put("kappa", kappa, "B⁻²")
eps = phi_inv / B                         # O15/O37 W-field 分支稀釋
put("eps", eps, "φ⁻¹/4")
put("two_eps", 2*eps, "兩步管道")
put("one_minus_eps", 1-eps, "非耗散存活")

# ── 1. K_Chain 譜 γₙ = 4sin²(nπ/88) ───────────────────────────
g = [4*sin(mp.pi*n/88)**2 for n in range(1, 45)]
put("sum_gamma_1_44", sum(g), "Σγ = 90")
put("gamma_7", g[6])
put("gamma_20", g[19])
np_ratio = g[6]/g[19]
put("n_over_p", np_ratio, "γ₇/γ₂₀")
put("one_over_7", mpf(1)/7)
put("np_dev_pct", (np_ratio/(mpf(1)/7)-1)*100)
Yp = 2*np_ratio/(1+np_ratio)
put("Yp", Yp, "2(n/p)/(1+n/p)")
put("Yp_obs", mpf("0.2453"))
put("Yp_sigma", mpf("0.0034"))
put("Yp_dev_pct", (Yp/mpf("0.2453")-1)*100)
put("Yp_z", (Yp-mpf("0.2453"))/mpf("0.0034"))

# ── 2. 宇宙學份額 (O215 3:16:41 / 60) ─────────────────────────
Ob = mpf(1)/20          # 3/60 = N_gen/60
ODM = mpf(16)/60
OL = mpf(41)/60
Om = mpf(19)/60
put("Omega_b", Ob)
put("Omega_DM", ODM)
put("Omega_L", OL)
put("Omega_m", Om)
put("Omega_sum", Ob+ODM+OL)
put("ratio_DM_b", ODM/Ob, "16/3")
put("ratio_b_m", Ob/Om, "3/19")
put("ratio_DM_b_planck", mpf("5.3643"))
put("ratio_DM_b_sigma", mpf("0.0646"))
put("ratio_DM_b_z", (ODM/Ob-mpf("5.3643"))/mpf("0.0646"))
put("ratio_b_m_planck", mpf("0.156434"))
put("ratio_b_m_sigma", mpf("0.001596"))
put("ratio_b_m_z", (Ob/Om-mpf("0.156434"))/mpf("0.001596"))

# ── 3. h, Ω_b h², η_B ────────────────────────────────────────
h = mpf("0.67407112")
put("h_cmb", h)
Obh2 = Ob*h*h
put("Omega_b_h2", Obh2)
put("Omega_b_h2_planck", mpf("0.02237"))
put("Omega_b_h2_sigma", mpf("0.00015"))
put("Omega_b_h2_z_baseline", (Obh2-mpf("0.02237"))/mpf("0.00015"))
eta_coef = mpf("2.7341586e-8")
eta_B = Obh2*eta_coef
put("eta_coef", eta_coef)
put("eta_B", eta_B)
put("eta_B_planck", mpf("6.1163e-10"))
put("eta_B_dev_pct", (eta_B/mpf("6.1163e-10")-1)*100)

# ── 4. 下游豐度 ──────────────────────────────────────────────
eta_rel = eta_B/mpf("6.1e-10")
D_H = mpf("2.53e-5")*eta_rel**(-phi)          # O13 結構指數 −φ
put("D_H", D_H)
put("D_H_obs", mpf("2.527e-5"))
put("D_H_dev_pct", (D_H/mpf("2.527e-5")-1)*100)
He3 = phi**-2 * D_H                           # O13 φ⁻² 兩步衰減
put("He3_H", He3)
put("He3_over_D", phi**-2)
put("He3_upper_central", mpf("1.09e-5"))
put("He3_upper_sigma", mpf("0.18e-5"))
put("He3_in_upper_1sigma", 1 if abs(He3-mpf("1.09e-5")) <= mpf("0.18e-5") else 0)
Li7 = eta_B*2*eps*(1-eps)
put("Li7_H", Li7)
put("Li7_obs", mpf("1.58e-10"))
put("Li7_obs_sigma", mpf("0.31e-10"))
put("Li7_dev_pct", (Li7/mpf("1.58e-10")-1)*100)
put("Li7_z", (Li7-mpf("1.58e-10"))/mpf("0.31e-10"))
put("two_eps_one_minus_eps", 2*eps*(1-eps))

# ── 5. BBN 鎖 H₀ ────────────────────────────────────────────
G = mpf("6.67430e-11"); m_p = mpf("1.67262192369e-27")
T_cmb = mpf("2.72548")
# n_γ = 2ζ(3)/π² (k_B T/ħc)³
from mpmath import zeta
kB = mpf("1.380649e-23"); hbar = mpf("1.054571817e-34"); c = mpf("299792458")
n_gamma = 2*zeta(3)/mp.pi**2 * (kB*T_cmb/(hbar*c))**3
put("n_gamma", n_gamma)
for tag, eta_use in (("O5-3", mpf("6.2145e-10")), ("planck", mpf("6.104e-10")), ("idcm", eta_B)):
    H0_si = sqrt(8*mp.pi*G*eta_use*m_p*n_gamma/(3*Ob))
    H0_kmsMpc = H0_si*mpf("3.0856775814913673e22")/mpf("1e3")
    put(f"H0_BBN_{tag}", H0_kmsMpc)
put("H0_cmb", h*100)
put("H0_BBN_dev_pct", (K["H0_BBN_O5-3"][0]/(h*100)-1)*100)

# ── 6. 通道 z (O163 docs/17 八通道) ──────────────────────────
channels = {
    "Planck_TT": ("0.02212", "0.00022"),
    "Planck_TE": ("0.02249", "0.00025"),
    "Planck_EE": ("0.02400", "0.00120"),
    "Planck_TTTEEE": ("0.02236", "0.00015"),
    "Planck_baseline": ("0.02237", "0.00015"),
    "Planck_BAO": ("0.02242", "0.00014"),
    "ACT_DR6": ("0.02260", "0.00010"),
    "BBN_DH": ("0.02218", "0.00055"),
}
for name, (w, s) in channels.items():
    put(f"z_{name}", (Obh2-mpf(w))/mpf(s))
put("z_channel_range", max(K[f"z_{n}"][0] for n in channels) - min(K[f"z_{n}"][0] for n in channels))

# ── 7. 質量制 (O163 docs/19 G1, 已降級) ──────────────────────
delta = cot(mp.pi/176) - 56
put("delta", delta, "cot(π/176)−56")
put("sum_sqrt_gamma", 57+delta)
put("Omega_b_mass", (3-delta)/60)
Obh2_m = (3-delta)/60*h*h
put("Omega_b_h2_mass", Obh2_m)
eta_m = Obh2_m*eta_coef
put("eta_B_mass", eta_m)
put("D_H_mass", mpf("2.53e-5")*(eta_m/mpf("6.1e-10"))**(-phi))
put("Li7_mass", eta_m*2*eps*(1-eps))
put("He3_mass", phi**-2*mpf("2.53e-5")*(eta_m/mpf("6.1e-10"))**(-phi))

# ── 8. 循環引用校驗 ─────────────────────────────────────────
put("circ_check_9p76", phi**-2*mpf("2.555e-5"), "φ⁻²×2.555e-5 — 證明 9.76e-6 = IDCM 自預測")

# ── 輸出 ────────────────────────────────────────────────────
data = {k: {"value": mp.nstr(v, 30), "note": note} for k, (v, note) in K.items()}
with open(OUT, "w") as f:
    json.dump(data, f, indent=1, ensure_ascii=False)

print("="*78)
print("L2 — P1 獨立重算 (mpmath 50 dps, 零 import scripts / 零讀 docs)")
print("="*78)
groups = [
    ("結構常數", ["phi","B","kappa","eps","two_eps","one_minus_eps"]),
    ("K_Chain 譜", ["sum_gamma_1_44","gamma_7","gamma_20","n_over_p","Yp"]),
    ("宇宙學份額", ["Omega_b","Omega_DM","Omega_L","Omega_m","Omega_sum","ratio_DM_b","ratio_b_m"]),
    ("η_B 鏈", ["h_cmb","Omega_b_h2","eta_B","eta_B_dev_pct"]),
    ("豐度", ["D_H","He3_H","Li7_H","Li7_z","He3_in_upper_1sigma"]),
    ("BBN 鎖 H₀", ["H0_BBN_O5-3","H0_cmb","H0_BBN_dev_pct"]),
    ("質量制(降級)", ["delta","Omega_b_mass","eta_B_mass"]),
    ("循環引用", ["circ_check_9p76"]),
]
for gname, keys in groups:
    print(f"\n[{gname}]")
    for k in keys:
        v, note = K[k]
        print(f"  {k:22s} = {mp.nstr(v, 14):>24s}   {note}")
print(f"\n通道 z: " + " ".join(f"{n.split('_',1)[1]}={float(K[f'z_{n}'][0]):+.2f}" for n in channels))
print(f"  range = {float(K['z_channel_range'][0]):.2f}σ")
print(f"\nL2 keys = {len(K)}  → {OUT}")