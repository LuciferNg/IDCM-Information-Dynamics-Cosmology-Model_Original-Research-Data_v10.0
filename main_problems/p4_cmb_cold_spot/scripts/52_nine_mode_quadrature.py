#!/usr/bin/env python3
"""
52 — 9 模式準則 × CMB：60 節點作球諧 quadrature
================================================
O137 已立：chiral 60 節點模式集 = [1,2,3,4,5,7,9,11,13]（9 個），achiral RH = 24 個。
「模式」= 節點集對 n 階 Legendre 求和恰等於 N·a₀(n) 者（球形設計性質）。

本 script 檢驗其對 CMB 之實際意義：
  a_lm^quad = (4π/N) Σ_i T(node_i) Y*_lm(node_i)
  比較 quad 估計 vs hp.map2alm 真值，逐 ℓ 相對誤差
判準：
  模式 ℓ 誤差 ≪ 非模式 ℓ ⟹ 9 模式對 CMB 係真約束
  無差異 ⟹ 純屬節點集幾何，與 CMB 無關
"""
import math, os, itertools
import numpy as np
import healpy as hp
try:                                              # scipy >= 1.15
    from scipy.special import sph_harm_y as _shy
    def Ylm(mm, l, ph, th):
        return _shy(l, mm, th, ph)
except ImportError:
    from scipy.special import sph_harm as _sh
    def Ylm(mm, l, ph, th):
        return _sh(mm, l, ph, th)

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(os.path.dirname(HERE), "data")
phi = (1 + 5**0.5) / 2


def norm1(v):
    return v / np.linalg.norm(v)


def Tn(n):
    return np.polynomial.legendre.Legendre.basis(n)


def modes(P, nmax=43, tol=1e-6):
    x = P @ P[0]
    return [n for n in range(1, nmax+1)
            if abs(float(Tn(n)(x).sum()) - len(P)*(0 if n % 2 else 1/(1-n*n))) < tol]


txt = np.loadtxt(os.path.join(DATA, "a5_nodes.txt"))
ra, dec = np.radians(txt[:, 0]), np.radians(txt[:, 1])
V = np.array([norm1([math.cos(d)*math.cos(r), math.cos(d)*math.sin(r), math.sin(d)])
              for r, d in zip(ra, dec)])

ico = set()
for b in [(0, 1, phi), (0, 1, -phi), (0, -1, phi), (0, -1, -phi)]:
    for p in [(0, 1, 2), (1, 2, 0), (2, 0, 1)]:
        ico.add(tuple(round(b[i], 10) for i in p))
ICO = np.array(sorted(ico), float); ICO = ICO/np.linalg.norm(ICO[0])
dd = np.linalg.norm(ICO[:, None, :]-ICO[None, :, :], axis=2)
ee = np.min(dd[dd > 1e-9])
faces = [c for c in itertools.combinations(range(12), 3)
         if all(abs(dd[i, j]-ee) < 1e-6 for i, j in itertools.combinations(c, 2))]
R_rh = 2*math.sqrt(11+4*math.sqrt(5))/2
th3 = math.acos(math.sqrt(R_rh**2-(2/math.sqrt(3))**2)/R_rh)
pts = []
for f in faces:
    c = ICO[list(f)].sum(0); c /= np.linalg.norm(c)
    for i in f:
        v = ICO[i]; p = v-(v@c)*c; p /= np.linalg.norm(p)
        pts.append(math.cos(th3)*c+math.sin(th3)*p)
uniq = []
for p in pts:
    if not any(np.allclose(p, q, atol=1e-9) for q in uniq):
        uniq.append(p)
RH = np.array([norm1(p) for p in uniq])

mch = modes(V); mrh = modes(RH)
print(f"chiral 60 節點 模式 ({len(mch)}): {mch}")
print(f"achiral RH    模式 ({len(mrh)}): {mrh[:12]}{'...' if len(mrh) > 12 else ''}")

m = hp.read_map(os.environ.get('SMICA_MAP', '/tmp/smica2.fits'), field=0)
nside = hp.get_nside(m)
LMAX = 2500
LMAP = 20
sig = np.radians(4.17)/(2*np.sqrt(2*np.log(2)))
m_s = hp.remove_dipole(hp.smoothing(m, sigma=sig))
alm_true = hp.smoothalm(hp.map2alm(m_s, lmax=LMAP), sigma=sig, verbose=False)


def theta_phi(P):
    return np.arccos(np.clip(P[:, 2], -1, 1)), np.arctan2(P[:, 1], P[:, 0]) % (2*np.pi)


def T_at(P):
    ra_ = np.degrees(np.arctan2(P[:, 1], P[:, 0])) % 360
    dec_ = np.degrees(np.arcsin(np.clip(P[:, 2], -1, 1)))
    return m_s[hp.ang2pix(nside, ra_, dec_, lonlat=True)]


def quad_alm(P, T, lmax):
    th, ph = theta_phi(P)
    out = {}
    for l in range(lmax+1):
        for mm in range(0, l+1):
            Y = Ylm(mm, l, ph, th)
            out[(l, mm)] = 4*np.pi/len(P)*np.sum(T*np.conj(Y))
    return out


res = {}
for name, P in [("chiral", V), ("achiral RH", RH)]:
    T = T_at(P)
    q = quad_alm(P, T, LMAP)
    errs = {}
    for l in range(LMAP+1):
        tru = np.array([alm_true[hp.Alm.getidx(LMAP, l, mm)] for mm in range(0, l+1)])
        est = np.array([q[(l, mm)] for mm in range(0, l+1)])
        den = np.linalg.norm(tru)
        errs[l] = np.linalg.norm(est-tru)/den if den > 0 else np.nan
    res[name] = errs

print(f"\n{'ℓ':>3} | {'模式':>4} | {'chiral 誤差':>11} | {'achiral 誤差':>12}")
for l in range(LMAP+1):
    print(f"{l:3d} | {'★' if l in mch else ' ':>4} | {res['chiral'][l]:11.4f} | {res['achiral RH'][l]:12.4f}")

e_modes = [res['chiral'][l] for l in mch if l <= LMAP]
e_other = [res['chiral'][l] for l in range(1, LMAP+1) if l not in mch]
print(f"\n[chiral] 模式 ℓ 平均誤差 {np.nanmean(e_modes):.4f} (n={len(e_modes)})")
print(f"[chiral] 非模式 ℓ 平均誤差 {np.nanmean(e_other):.4f} (n={len(e_other)})")
print(f"比值 (非模式/模式) = {np.nanmean(e_other)/np.nanmean(e_modes):.3f}")
print(f"註: 遮罩/平滑後 CMB 之 quad 誤差 ~O(1) 屬預期（60 點不足以積分 20 階）")

lines = ["# 52 — 9 模式準則 × CMB quadrature",
         f"chiral 模式 ({len(mch)}): {mch}", f"achiral RH 模式 ({len(mrh)})",
         "", "| ℓ | 模式? | chiral 誤差 | achiral 誤差 |", "|:--|:--|:--|:--|"]
lines += [f"| {l} | {'★' if l in mch else ''} | {res['chiral'][l]:.4f} | {res['achiral RH'][l]:.4f} |"
          for l in range(LMAP+1)]
lines += ["", f"chiral 模式 ℓ 平均誤差 {np.nanmean(e_modes):.4f}; 非模式 {np.nanmean(e_other):.4f}; "
              f"比值 {np.nanmean(e_other)/np.nanmean(e_modes):.3f}"]
with open(os.path.join(DATA, "nine_mode_quadrature.txt"), "w") as f:
    f.write("\n".join(lines)+"\n")
print("\nwrote data/nine_mode_quadrature.txt")