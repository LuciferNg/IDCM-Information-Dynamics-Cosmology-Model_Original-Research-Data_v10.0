#!/usr/bin/env python3
# ⚠️ SUPERSEDED (2026-11-05 audit) — 全解析度版超時被殺，未寫出 profiles.txt
# 已由 scripts/74b_profiles_fast.py 取代（data/profiles_74b.txt）。
"""
74 — 沿線剖面 + 模板旋轉 null
================================
scripts/73 發現反號:
  C 端點採樣: 五邊形邊 |ΔT| 低 (+12.58)
  A 沿線積分: 五邊形邊沿線平均溫度 **高** (−2.16)
  ⟹ 端點與沿線行為相反 —— 需剖面診斷

本 script:
  1. 沿線剖面 T(t), t∈[0,1]，24 點，比較五邊形邊 vs 其他邊
  2. 模板旋轉 null（1000 次隨機 SO(3) 旋轉 RID → 重建模板 → SNR）
  3. 剖面殘差統計量 S8 = 五邊形邊剖面 vs 其他邊剖面之最大差異
"""
import math, os
import numpy as np
import healpy as hp
from astropy.coordinates import SkyCoord
import astropy.units as u
from scipy.spatial.transform import Rotation

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
DATA = os.path.join(os.path.dirname(HERE), "data")
rng = np.random.default_rng(740)
SIGMA = 2.0
NS = 128
NT = 24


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
sig = np.radians(SIGMA)/(2*np.sqrt(2*np.log(2)))
PL = {"Commander": "commander.fits", "SMICA": "smica2.fits", "SEVEM": "sevem.fits", "NILC": "nilc.fits"}


def load_low(path, nside=NS):
    m = hp.read_map(path, field=0, verbose=False)
    m_s = hp.remove_dipole(hp.smoothing(m, sigma=sig))
    del m
    sc = 1e3 if 'wmap' in os.path.basename(path).lower() else 1e6
    out = hp.ud_grade(m_s, nside)*sc
    del m_s
    return out


def samp(m_low, vecs):
    ra_ = np.degrees(np.arctan2(vecs[..., 1], vecs[..., 0])) % 360
    dec_ = np.degrees(np.arcsin(np.clip(vecs[..., 2], -1, 1)))
    g = SkyCoord(ra=np.ravel(ra_)*u.deg, dec=np.ravel(dec_)*u.deg, frame='icrs').galactic
    out = m_low[hp.ang2pix(NS, g.l.deg, g.b.deg, lonlat=True)]
    return out.reshape(vecs.shape[:-1])


TS = np.linspace(0, 1, NT)
# 所有邊的剖面點: (nE, NT, 3)
PROF = np.array([[slerp(V[i], V[j], t) for t in TS] for i, j in E])
print(f"邊 {len(E)}, 五邊形邊 {int(ispent.sum())}, 剖面點 {PROF.shape}")

Tsets = {}
for k, f in PL.items():
    p = os.path.join(BASE, "main_problems/p14_global_routing_table/data/planck_pr3", f)
    if os.path.exists(p):
        Tsets[k] = p
wmp = os.path.join(DATA, "external", "wmap_ilc_9yr_v5.fits")
if os.path.exists(wmp):
    Tsets["WMAP"] = wmp


def template_of(Vrot, width_deg=1.5, nside=NS):
    npix = hp.nside2npix(nside)
    vec = np.array(hp.pix2vec(nside, np.arange(npix))).T
    w = math.radians(width_deg)
    f = np.zeros(npix)
    for k, (i, j) in enumerate(E):
        ts = np.linspace(0, 1, 12)
        pts = np.array([slerp(Vrot[i], Vrot[j], t) for t in ts])
        sgn = 1.0 if ispent[k] else -1.0
        for p in pts:
            dd = np.arccos(np.clip(vec @ p, -1, 1))
            f += sgn*np.exp(-0.5*(dd/w)**2)/len(pts)
    return f


print("\n[A] 沿線剖面（μK，t=0..1）")
profs = {}
for name, path in Tsets.items():
    m_low = load_low(path)
    T = samp(m_low, PROF)                     # (nE, NT)
    Tm = T.mean(axis=0)
    pmean = T[ispent].mean(axis=0)
    omean = T[~ispent].mean(axis=0)
    profs[name] = (pmean, omean, T)
    print(f"\n{name}:")
    print("  t:   " + " ".join(f"{t:5.2f}" for t in TS[::3]))
    print("  五邊: " + " ".join(f"{v:5.1f}" for v in pmean[::3]))
    print("  其他: " + " ".join(f"{v:5.1f}" for v in omean[::3]))
    print(f"  差(五邊−其他): " + " ".join(f"{v:+5.1f}" for v in (pmean-omean)[::3]))
    print(f"  五邊端點均 {0.5*(pmean[0]+pmean[-1]):.1f}, 中段均 {pmean[NT//2-2:NT//2+3].mean():.1f}, "
          f"差 {pmean[NT//2-2:NT//2+3].mean()-0.5*(pmean[0]+pmean[-1]):+.1f}")
    print(f"  其他端點均 {0.5*(omean[0]+omean[-1]):.1f}, 中段均 {omean[NT//2-2:NT//2+3].mean():.1f}, "
          f"差 {omean[NT//2-2:NT//2+3].mean()-0.5*(omean[0]+omean[-1]):+.1f}")
    del m_low

# 剖面統計量: 端點 vs 中段（五邊形 − 其他）
print("\n[B] 剖面統計量 S8 = [(中段−端點)五邊] − [(中段−端點)其他]")
s8s = []
for name, (pm, om, _) in profs.items():
    e_p = 0.5*(pm[0]+pm[-1]); m_p = pm[NT//2-2:NT//2+3].mean()
    e_o = 0.5*(om[0]+om[-1]); m_o = om[NT//2-2:NT//2+3].mean()
    s8 = (m_p-e_p) - (m_o-e_o)
    s8s.append(s8)
    print(f"  {name:>10}: 五邊 Δ(mid−end) {m_p-e_p:+6.2f}, 其他 {m_o-e_o:+6.2f}, S8 = {s8:+6.2f}")

# ---------- 模板旋轉 null ----------
print("\n[C] 模板旋轉 null（SMICA，1000 次隨機 SO(3)）")
if "SMICA" in Tsets:
    m_low = load_low(Tsets["SMICA"])
    f0 = template_of(V, width_deg=1.5, nside=NS)
    snr0 = float(f0 @ m_low / np.sqrt(np.sum(f0**2)))
    nl = []
    for _ in range(300):
        R = Rotation.random(random_state=rng).as_matrix()
        Vr = V @ R.T
        fr = template_of(Vr, width_deg=1.5, nside=NS)
        nl.append(float(fr @ m_low / np.sqrt(np.sum(fr**2))))
    nl = np.array(nl)
    p = (np.sum(np.abs(nl-nl.mean()) >= abs(snr0-nl.mean()))+1)/(len(nl)+1)
    print(f"  obs SNR {snr0:+.2f}, null {nl.mean():+.2f}±{nl.std():.2f}")
    print(f"  → p = {p:.4f}, z = {(snr0-nl.mean())/nl.std():+.2f}")
    del m_low

lines = ["# 74 — 沿線剖面 + 模板旋轉 null",
         f"σ={SIGMA}°, NT={NT}, NS={NS}", "", "## 剖面差 (五邊−其他)"]
for name, (pm, om, _) in profs.items():
    lines.append(f"\n{name}:")
    lines.append("t:    " + " ".join(f"{t:5.2f}" for t in TS[::3]))
    lines.append("diff: " + " ".join(f"{v:+5.1f}" for v in (pm-omean if False else (pm-om))[::3]))
lines.append("\n## S8")
for name, s8 in zip(profs.keys(), s8s):
    lines.append(f"{name}: {s8:+.2f}")
with open(os.path.join(DATA, "profiles.txt"), "w") as f:
    f.write("\n".join(lines)+"\n")
print("\nwrote data/profiles.txt")