#!/usr/bin/env python3
"""
43 — Planck 8 大異常之自家基線（觀測優先，不假設 A₅）
========================================================
由 SMICA 地圖直接計，建立 P4 自己嘅基線數值。
定義跟 Planck 2018 VII / Muir et al. 2018。
⚠️ 全天空無 mask（Planck 官方用 40% mask）⟹ 作基線非複製
"""
import math, os
import numpy as np
import healpy as hp

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(os.path.dirname(HERE), "data")
LMAX = 2500
rng = np.random.default_rng(3)

m = hp.read_map(os.environ.get('SMICA_MAP', '/tmp/smica2.fits'), field=0)
nside = hp.get_nside(m)
print(f"SMICA nside={nside}, std={m.std()*1e6:.2f} μK")

alm = hp.map2alm(m, lmax=LMAX)
Cl = hp.alm2cl(alm)
ell = np.arange(len(Cl))

# --- C(θ) via Legendre ---
th = np.linspace(0, np.pi, 1801)
ct = np.cos(th)
Cth = np.zeros_like(th)
from numpy.polynomial import legendre as Lg
from scipy.special import eval_legendre
LCMAX = 300   # 大角度相關主要來自低 ℓ；高階 Legendre 數值不穩
for l in range(2, LCMAX + 1):
    Cth += (2*l+1)/(4*np.pi) * Cl[l] * eval_legendre(l, ct)
Cth *= 1e12

mask = ct <= 0.5
_trapz = getattr(np, "trapezoid", None) or np.trapz
S_half = _trapz(Cth[mask], ct[mask])
D2 = ell[2]*(ell[2]+1)*Cl[2]/2/np.pi*1e12
D3 = ell[3]*(ell[3]+1)*Cl[3]/2/np.pi*1e12
m16 = hp.ud_grade(m, 16)
even = sum(ell[l]*(ell[l]+1)*Cl[l] for l in range(2, 27, 2))
odd = sum(ell[l]*(ell[l]+1)*Cl[l] for l in range(3, 28, 2))
R27 = 1.27 * even/odd
Cp = sum((2*l+1)*Cl[l]*((-1)**l) for l in range(2, 2001))/(4*np.pi)*1e12


def planarity(alm, l):
    idx = hp.Alm.getidx(LMAX, l, np.arange(l+1))
    a = alm[idx]
    tot = np.sum(np.abs(a)**2)
    return float(np.abs(a[-1])**2 / tot)


# A_LV: nside 64，400 隨機方向，取最大半球方差差
sm = hp.smoothing(m, sigma=np.radians(5))
m64 = hp.ud_grade(sm, 64)
vec = np.array(hp.pix2vec(64, np.arange(len(m64)))).T
best = 0.0
for _ in range(400):
    z = rng.normal(size=3); z /= np.linalg.norm(z)
    d = vec @ z
    p1, p2 = m64[d > 0], m64[d < 0]
    A = (p1.var() - p2.var()) / (p1.var() + p2.var())
    if abs(A) > abs(best):
        best = A

print(f"S_1/2 (θ>60°) = {S_half:.1f} μK²")
print(f"C2 = {D2:.1f} μK²; C3 = {D3:.1f} μK²")
print(f"σ²_16 = {m16.std()**2*1e12:.1f} μK²")
print(f"R^27 = {R27:.4f}")
print(f"C(π) = {Cp:.1f} μK²")
print(f"planarity |a_22|²/Σ = {planarity(alm,2):.4f}; |a_33|²/Σ = {planarity(alm,3):.4f}")
print(f"A_LV (簡化) = {best:+.4f}")

lines = [
    "# 43 — Planck 8 大異常自家基線（SMICA 全天空，無 mask）",
    f"nside={nside}, lmax={LMAX}, std={m.std()*1e6:.2f} μK",
    f"S_1/2 (θ>60°, ℓ≤{LCMAX}) = {S_half:.1f} μK²  ⚠️高ℓ截斷, 與 Planck 官方不同定義/遮罩",
    f"C2 = {D2:.1f} μK²; C3 = {D3:.1f} μK²",
    f"σ²_16 = {m16.std()**2*1e12:.1f} μK²",
    f"R^27 = {R27:.4f}  (>1 = odd 較強, Planck 觀測 odd>even)",
    f"C(π) = {Cp:.1f} μK²",
    f"planarity: |a_22|²/Σ={planarity(alm,2):.4f}, |a_33|²/Σ={planarity(alm,3):.4f} (1.0=完全平面)",
    f"A_LV (簡化 nside64/400 方向) = {best:+.4f}",
    "⚠️ 全天空無 mask，與 Planck 官方 40% mask 有差異；作自家基線非複製",
]
with open(os.path.join(DATA, "planck8_baseline.txt"), "w") as f:
    f.write("\n".join(lines) + "\n")
print("\nwrote data/planck8_baseline.txt")