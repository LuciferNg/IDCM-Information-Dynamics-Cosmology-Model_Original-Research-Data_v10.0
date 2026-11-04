#!/usr/bin/env python3
"""
74b — 沿線剖面 + 模板旋轉 null（快取版，nside 64）
====================================================
scripts/73 發現反號:
  C 端點採樣: 五邊形邊 |ΔT| 低 (+12.58 μK)
  A 沿線積分: 五邊形邊沿線平均溫度 **高** (−2.16)
  ⟹ 端點與沿線行為相反，需剖面診斷

本 script 讀 data/cache_*_n64.npy（已平滑 σ=2° + remove_dipole + nside 64）。
"""
import math, os
import numpy as np
import healpy as hp
from astropy.coordinates import SkyCoord
import astropy.units as u

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(os.path.dirname(HERE), "data")
rng = np.random.default_rng(741)
NS = 64
NT = 24
SIGMA = 2.0


def ang(a, b):
    return math.degrees(math.acos(max(-1.0, min(1.0, float(np.dot(a, b))))))


def slerp(a, b, t):
    c = np.clip(np.dot(a, b), -1, 1); th = math.acos(c)
    if th < 1e-12:
        return a.copy()
    return (math.sin((1-t)*th)*a + math.sin(t*th)*b)/math.sin(th)


d = np.loadtxt(os.path.join(DATA, "a5_nodes.txt"))
ra, dec = np.radians(d[:, 0]), np.radians(d[:, 1])
V = np.array([[math.cos(b)*math.cos(a), math.cos(b)*math.sin(a), math.sin(b)] for a, b in zip(ra, dec)])
Dm = np.array([[ang(V[i], V[j]) for j in range(60)] for i in range(60)])
np.fill_diagonal(Dm, 999)
E = [(i, j) for i in range(60) for j in range(i+1, 60) if Dm[i, j] <= 28.0]
lens = np.array([Dm[i, j] for i, j in E])
ispent = lens >= (lens.min()+lens.max())/2

gal = SkyCoord(ra=d[:, 0]*u.deg, dec=d[:, 1]*u.deg, frame='icrs').galactic
PIXN = hp.ang2pix(NS, gal.l.deg, gal.b.deg, lonlat=True)
TS = np.linspace(0, 1, NT)
PROF = np.array([[slerp(V[i], V[j], t) for t in TS] for i, j in E])
pra = np.degrees(np.arctan2(PROF[..., 1], PROF[..., 0])) % 360
pdec = np.degrees(np.arcsin(np.clip(PROF[..., 2], -1, 1)))
pg = SkyCoord(ra=pra.ravel()*u.deg, dec=pdec.ravel()*u.deg, frame='icrs').galactic
PROFPIX = hp.ang2pix(NS, pg.l.deg, pg.b.deg, lonlat=True).reshape(PROF.shape[:-1])
print(f"邊 {len(E)} (五邊 {int(ispent.sum())}), 剖面 {PROF.shape}, nside {NS}")

caches = {}
for k in ["Commander", "SMICA", "SEVEM", "NILC", "WMAP"]:
    p = os.path.join(DATA, f"cache_{k}_n64.npy")
    if os.path.exists(p):
        caches[k] = np.load(p)

print(f"\n[A] 沿線剖面 T(t)（μK；t=0 → 1）")
print("  五數據集平均")
P, O = [], []
per = {}
for name, m in caches.items():
    T = m[PROFPIX]
    per[name] = (T[ispent].mean(0), T[~ispent].mean(0))
    P.append(per[name][0]); O.append(per[name][1])
P = np.mean(P, 0); O = np.mean(O, 0)
print("  t:    " + " ".join(f"{t:5.2f}" for t in TS[::3]))
print("  五邊: " + " ".join(f"{v:5.1f}" for v in P[::3]))
print("  其他: " + " ".join(f"{v:5.1f}" for v in O[::3]))
print("  差:   " + " ".join(f"{v:+5.1f}" for v in (P-O)[::3]))
e_p = 0.5*(P[0]+P[-1]); mid_p = P[NT//2-2:NT//2+3].mean()
e_o = 0.5*(O[0]+O[-1]); mid_o = O[NT//2-2:NT//2+3].mean()
print(f"\n  五邊: 端點 {e_p:.1f}, 中段 {mid_p:.1f}, Δ(mid−end) {mid_p-e_p:+.2f}")
print(f"  其他: 端點 {e_o:.1f}, 中段 {mid_o:.1f}, Δ(mid−end) {mid_o-e_o:+.2f}")
print(f"  S8 = Δ(五邊) − Δ(其他) = {(mid_p-e_p)-(mid_o-e_o):+.2f}")

print(f"\n[B] 各數據集之剖面差 (五邊 − 其他)，取 t=0, 0.25, 0.5, 0.75, 1")
for name, (pm, om) in per.items():
    idx = [0, NT//4, NT//2, 3*NT//4, NT-1]
    print(f"  {name:>10}: " + " ".join(f"{pm[i]-om[i]:+6.1f}" for i in idx))

# ---------- 模板旋轉 null ----------
def template_of(Vrot, width_deg=1.5, nside=NS):
    npix = hp.nside2npix(nside)
    vec = np.array(hp.pix2vec(nside, np.arange(npix))).T
    w = math.radians(width_deg)
    f = np.zeros(npix)
    for k, (i, j) in enumerate(E):
        ts = np.linspace(0, 1, 10)
        pts = np.array([slerp(Vrot[i], Vrot[j], t) for t in ts])
        sgn = 1.0 if ispent[k] else -1.0
        for p in pts:
            dd = np.arccos(np.clip(vec @ p, -1, 1))
            f += sgn*np.exp(-0.5*(dd/w)**2)/len(pts)
    return f


print(f"\n[C] 模板旋轉 null（1000 次，nside {NS}）")
f0 = template_of(V, 1.5, NS)
print(f"  模板: Σf={f0.sum():.3f}, Σf²={np.sum(f0**2):.1f}")
for name in ["SMICA", "WMAP"]:
    if name not in caches: continue
    m = caches[name]
    snr0 = float(f0 @ m / np.sqrt(np.sum(f0**2)))
    # 旋轉地圖（等價於旋轉模板）
    lmax = 3*NS-1
    alm_m = hp.map2alm(m, lmax=lmax)
    nl = []
    for _ in range(1000):
        e = rng.uniform(0, 2*np.pi); b = np.arccos(rng.uniform(-1, 1)); g = rng.uniform(0, 2*np.pi)
        R = hp.Rotator(rot=[np.degrees(g), 90-np.degrees(b), np.degrees(e)])
        almr = R.rotate_alm(alm_m)
        mr = hp.alm2map(almr, NS, lmax=lmax, verbose=False)
        nl.append(float(f0 @ mr / np.sqrt(np.sum(f0**2))))
    nl = np.array(nl)
    p = (np.sum(np.abs(nl-nl.mean()) >= abs(snr0-nl.mean()))+1)/1001
    print(f"  {name}: obs {snr0:+.2f}, null {nl.mean():+.2f}±{nl.std():.2f}, "
          f"p={p:.4f}, z={(snr0-nl.mean())/nl.std():+.2f}")

lines = ["# 74b — 沿線剖面 + 模板旋轉 null（nside 64）", "",
         "## 五數據集平均剖面", "| t | 五邊 | 其他 | 差 |", "|:--|:--|:--|:--|"]
for i, t in enumerate(TS):
    lines.append(f"| {t:.2f} | {P[i]:.1f} | {O[i]:.1f} | {P[i]-O[i]:+.1f} |")
lines += ["", f"五邊 Δ(mid−end) {mid_p-e_p:+.2f}, 其他 {mid_o-e_o:+.2f}, S8 {(mid_p-e_p)-(mid_o-e_o):+.2f}"]
with open(os.path.join(DATA, "profiles_74b.txt"), "w") as f:
    f.write("\n".join(lines)+"\n")
print("\nwrote data/profiles_74b.txt")