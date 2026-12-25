#!/usr/bin/env python3
"""
O11 — 新伸長律重算 (O169 2026-09-15 修正)
==========================================
背景: 舊伸長律 E_OLD(ℓ) = 1 + 2φ⁻¹ℓ 被 DESI DR2 排除 4.88σ (O169 docs/01)
      新律 E_NEW(ℓ) = ⟨γ⟩_odd/2·ℓ + 1/⟨v_g⟩_{1..22} = ℓ + 1.11911398
      來源: O169 docs/02 (§二 a=1 EXACT, §三 b=1/⟨v_g⟩)

本腳本: 用新律重算 O11 所有依賴 E(ℓ) 嘅量
       (六星系 D_app, χ², H_eff, MCP fit, mock bias)
       並驗證 O79 handoff (2026-12-17) 給出嘅數字
        χ²(5)=21.779 (4.356/dof), χ²(6)=709.304, NGC4258 +26.22σ
"""
import math

phi = (1 + 5**0.5) / 2
phi_inv = 1 / phi
c_km = 299792.458
R_H = 4129.94
H0_idcm = 72.59
SIGMA_PEC = 250.0

# ---- 新律 E_NEW(ℓ) = ℓ + b, b = 1/⟨v_g⟩_{1..22} ----
vg_avg = sum(math.cos(math.pi * n / 88) for n in range(1, 23)) / 22
b_new = 1.0 / vg_avg
print("=" * 88)
print("O11 新律重算 — O169 E_NEW(ℓ) = ℓ + 1.11911398")
print("=" * 88)
print(f"\n⟨v_g⟩_(1..22) = {vg_avg:.10f}")
print(f"b = 1/⟨v_g⟩ = {b_new:.8f}")
print(f"  (O169 docs/02: b = 1.11911398, ⟨v_g⟩ = 0.8935640302)")

def D_app_new(z, H0=H0_idcm):
    """新律: D_A(ℓ) = R(1−4^{−ℓ})·E(ℓ), E(ℓ) = ℓ + b"""
    RH = c_km / H0
    ell = math.log(1 + z, 4)
    return RH * (1 - 4**(-ell)) * (ell + b_new)

def D_app_old(z, H0=H0_idcm):
    """舊律 (已證偽): E_OLD(ℓ) = 1 + 2φ⁻¹ℓ"""
    RH = c_km / H0
    ell = math.log(1 + z, 4)
    return RH * (1 - 4**(-ell)) * (1 + 2 * phi_inv * ell)

# ---- MCP XIII Table 1 ----
galaxies = [
    ("UGC 3789",    51.5, 4.0, 4.5, 3319.9, 0.8),
    ("NGC 6264",   132.1, 17.0, 21.0, 10192.6, 0.8),
    ("NGC 6323",   109.4, 23.0, 34.0, 7801.5, 1.5),
    ("NGC 5765b",  112.2, 5.1, 5.4, 8525.7, 0.7),
    ("CGCG 074-064", 87.6, 7.2, 7.9, 7172.2, 1.9),
    ("NGC 4258",     7.58, 0.11, 0.11, 679.3, 0.4),
]

print("\n" + "=" * 88)
print("[1] 六星系 D_app 重算 (新律 vs 舊律)")
print("=" * 88)
print(f"\n{'星系':12s} {'z':>7s} {'D_obs':>7s} {'D_old':>7s} {'σ_old':>7s} {'D_new':>7s} {'σ_new':>7s}")
chi2_old_5 = chi2_new_5 = 0
chi2_old_6 = chi2_new_6 = 0
for name, D, elo, ehi, v, verr in galaxies:
    z = v / c_km
    d_old = D_app_old(z)
    d_new = D_app_new(z)
    err = (elo + ehi) / 2
    s_old = (d_old - D) / err
    s_new = (d_new - D) / err
    chi2_old_6 += s_old**2
    chi2_new_6 += s_new**2
    if name != "NGC 4258":
        chi2_old_5 += s_old**2
        chi2_new_5 += s_new**2
    print(f"{name:12s} {z:7.4f} {D:7.1f} {d_old:7.1f} {s_old:+7.2f} {d_new:7.1f} {s_new:+7.2f}")

print(f"\nχ²(5, 排 NGC4258): 舊 {chi2_old_5:.3f} ({chi2_old_5/5:.3f}/dof)  →  新 {chi2_new_5:.3f} ({chi2_new_5/5:.3f}/dof)")
print(f"χ²(6, 全 6 星系):  舊 {chi2_old_6:.3f}  →  新 {chi2_new_6:.3f}")
print(f"\nO79 handoff 數字: χ²(5)=21.779 (4.356/dof), χ²(6)=709.304")
print(f"本重算:          χ²(5)={chi2_new_5:.3f} ({chi2_new_5/5:.3f}/dof), χ²(6)={chi2_new_6:.3f}")

# NGC 4258 新 σ
z4258 = 679.3 / c_km
s4258_new = (D_app_new(z4258) - 7.58) / 0.11
print(f"\nNGC 4258 σ_new = {s4258_new:+.2f}  (O79: +26.22σ)")

print("\n" + "=" * 88)
print("[2] H_eff(z) 新律")
print("=" * 88)

def H_eff_new(z, dz=1e-5):
    return c_km / ((D_app_new(z + dz) - D_app_new(z - dz)) / (2 * dz))

def H_eff_old(z, dz=1e-5):
    return c_km / ((D_app_old(z + dz) - D_app_old(z - dz)) / (2 * dz))

print(f"\nH_eff(0) 舊 = {H_eff_old(0.0001):.2f}  新 = {H_eff_new(0.0001):.2f}")
print("  → 新律低 z 斜率 = c/(R_H·b) = %.2f km/s/Mpc" % (c_km / (R_H * b_new)))
print()
for name, D, elo, ehi, v, verr in galaxies:
    z = v / c_km
    print(f"  {name:12s} z={z:.4f}  H_eff_old={H_eff_old(z):6.2f}  H_eff_new={H_eff_new(z):6.2f}")

# 加權平均
wsum_o = hsum_o = wsum_n = hsum_n = 0
for name, D, elo, ehi, v, verr in galaxies:
    z = v / c_km
    err = (elo + ehi) / 2
    w = 1 / err**2
    wsum_o += w; hsum_o += w * H_eff_old(z)
    wsum_n += w; hsum_n += w * H_eff_new(z)
print(f"\nH_eff 加權平均: 舊 {hsum_o/wsum_o:.2f}  →  新 {hsum_n/wsum_n:.2f}")

print("\n" + "=" * 88)
print("[3] MCP fit 重現 — 新律")
print("=" * 88)

def D_A_lcdm(z, H0=67.36, Om=0.315):
    Ol = 1 - Om
    def E(zp):
        return math.sqrt(Om * (1 + zp)**3 + Ol)
    n = 2000
    dz = z / n
    s = 0.5 * (1 / E(0) + 1 / E(z))
    for i in range(1, n):
        s += 1 / E(i * dz)
    s *= dz
    return c_km / H0 * s / (1 + z)

def neg2ll(H0, model):
    """MCP: L = L_D × L_v, z_i nuisance, σpec=250"""
    import numpy as np
    total = 0.0
    for name, D, elo, ehi, v, verr in galaxies:
        err_d = (elo + ehi) / 2
        sig_v = math.sqrt(verr**2 + SIGMA_PEC**2)
        zc = v / c_km
        zgrid = np.linspace(max(0.0003, zc - 0.012), zc + 0.012, 1201)
        Dm = model(zgrid, H0)
        chi2_d = ((D - Dm) / err_d)**2
        chi2_v = ((v - c_km * zgrid) / sig_v)**2
        total += float(np.min(chi2_d + chi2_v))
    return total

import numpy as np
def D_app_new_vec(z, H0):
    z = np.asarray(z, dtype=float)
    RH = c_km / H0
    ell = np.log1p(z) / np.log(4.0)
    return RH * (1 - 4.0**(-ell)) * (ell + b_new)

def D_A_lcdm_vec(z, H0, Om=0.315):
    z = np.asarray(z, dtype=float)
    Ol = 1 - Om
    zgrid = np.linspace(0, 0.05, 1001)
    E = np.sqrt(Om * (1 + zgrid)**3 + Ol)
    integ = np.cumsum(1.0 / E) * (zgrid[1] - zgrid[0])
    integ = np.concatenate([[0], integ])
    idx = np.clip(np.searchsorted(zgrid, z), 0, len(zgrid) - 1)
    zprev = np.where(idx > 0, zgrid[np.clip(idx - 1, 0, len(zgrid) - 1)], 0)
    val_prev = integ[np.clip(idx - 1, 0, len(zgrid) - 1)]
    frac = (z - zprev) / max(zgrid[1] - zgrid[0], 1e-12)
    dcomp = 1.0 / E[np.clip(idx, 0, len(E) - 1)]
    val = val_prev + frac * dcomp * (zgrid[1] - zgrid[0])
    return c_km / H0 * val / (1 + z)

for model_name, model in [("ΛCDM D_A", D_A_lcdm_vec), ("IDCM D_app 新律", D_app_new_vec)]:
    hs = np.arange(60.0, 95.0, 0.5)
    vals = np.array([neg2ll(h, model) for h in hs])
    bi = int(np.argmin(vals))
    bh, bv = hs[bi], vals[bi]
    lo = hi = bh
    for i in range(bi - 1, -1, -1):
        if vals[i] < bv + 1:
            lo = hs[i]
        else:
            break
    for i in range(bi + 1, len(hs)):
        if vals[i] < bv + 1:
            hi = hs[i]
        else:
            break
    print(f"  {model_name}: H₀ = {bh:.2f} (1σ {lo:.1f}–{hi:.1f})  min(-2lnL)={bv:.1f}")

print("\n" + "=" * 88)
print("[4] 零參數測試 (新律, H₀=72.59 固定)")
print("=" * 88)
print(f"  -2lnL(IDCM_new, 72.59) = {neg2ll(72.59, D_app_new_vec):.2f}")
print(f"  -2lnL(ΛCDM, 72.59) = {neg2ll(72.59, D_A_lcdm_vec):.2f}")

print("\n" + "=" * 88)
print("RESULT 摘要 (新律):")
print("=" * 88)
print(f"  χ²(5) = {chi2_new_5:.3f} ({chi2_new_5/5:.3f}/dof)  [舊律 5.001 → 新律]")
print(f"  χ²(6) = {chi2_new_6:.3f}  [舊律 265.594]")
print(f"  NGC4258 σ_new = {s4258_new:+.2f}  [舊律 +16.14]")
print(f"  H_eff(0) 新律 = {H_eff_new(0.0001):.2f} km/s/Mpc")
print(f"  H_eff 加權平均 新律 = {hsum_n/wsum_n:.2f}")
