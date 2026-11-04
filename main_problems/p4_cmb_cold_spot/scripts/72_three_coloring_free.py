#!/usr/bin/env python3
"""
72 — 三個著色無關統計量之聯合：S2 + S3 + S7
==============================================
S2 = 五邊形面內邊平均 |ΔT|          z=+2.06±0.17
S3 = 五邊形對角線平均 |ΔT|          z=+2.05±0.11
S7 = |ΔT|(低筒非五邊形邊) − (高筒五邊形邊)  z=+2.20±0.08  ← 新
全部不涉著色 ⟹ 根無關，穩健。

對照: S4 = 四邊形對角線（√2 系）z=−0.14
"""
import math, os
import numpy as np
import healpy as hp
from astropy.coordinates import SkyCoord
import astropy.units as u
import networkx as nx
from scipy.stats import chi2

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
DATA = os.path.join(os.path.dirname(HERE), "data")
EXT = os.path.join(DATA, "external")
rng = np.random.default_rng(720)
SIGMA = 2.0


def ang(a, b):
    return math.degrees(math.acos(max(-1.0, min(1.0, float(np.dot(a, b))))))


d = np.loadtxt(os.path.join(DATA, "a5_nodes.txt"))
ra, dec = np.radians(d[:, 0]), np.radians(d[:, 1])
V = np.array([[math.cos(b)*math.cos(a), math.cos(b)*math.sin(a), math.sin(b)] for a, b in zip(ra, dec)])
Dm = np.array([[ang(V[i], V[j]) for j in range(60)] for i in range(60)])
np.fill_diagonal(Dm, 999)
E = [(i, j) for i in range(60) for j in range(i+1, 60) if Dm[i, j] <= 28.0]
lens = np.array([Dm[i, j] for i, j in E])
mid = (lens.min()+lens.max())/2
low = lens < mid

G = nx.Graph(); G.add_nodes_from(range(60)); G.add_edges_from(E)
pl, emb = nx.check_planarity(G)
faces, seen = [], set()
for e0, e1 in G.edges():
    for a, b in ((e0, e1), (e1, e0)):
        if (a, b) in seen: continue
        f = emb.traverse_face(a, b)
        for k in range(len(f)): seen.add((f[k], f[(k+1) % len(f)]))
        faces.append(list(f))
pents = [f for f in faces if len(f) == 5]
quads = [f for f in faces if len(f) == 4]
dp = sorted({tuple(sorted((f[k], f[(k+m) % 5]))) for f in pents for k in range(5) for m in (2, 3)})
dq = sorted({tuple(sorted((f[k], f[(k+2) % 4]))) for f in quads for k in range(4)})

gal = SkyCoord(ra=d[:, 0]*u.deg, dec=d[:, 1]*u.deg, frame='icrs').galactic
sig = np.radians(SIGMA)/(2*np.sqrt(2*np.log(2)))
PL = {"Commander": "commander.fits", "SMICA": "smica2.fits", "SEVEM": "sevem.fits", "NILC": "nilc.fits"}


def load(path):
    m = hp.read_map(path, field=0, verbose=False)
    ns = hp.get_nside(m)
    m_s = hp.remove_dipole(hp.smoothing(m, sigma=sig))
    del m
    return ns, m_s, (1e3 if 'wmap' in os.path.basename(path).lower() else 1e6)


def Tof(m_s, ns, vecs, sc):
    ra_ = np.degrees(np.arctan2(vecs[:, 1], vecs[:, 0])) % 360
    dec_ = np.degrees(np.arcsin(np.clip(vecs[:, 2], -1, 1)))
    g = SkyCoord(ra=ra_*u.deg, dec=dec_*u.deg, frame='icrs').galactic
    return m_s[hp.ang2pix(ns, g.l.deg, g.b.deg, lonlat=True)]*sc


def stats(T0):
    ad = np.array([abs(T0[i]-T0[j]) for i, j in E])
    s2 = -np.mean([np.mean([abs(T0[f[k]]-T0[f[(k+1) % 5]]) for k in range(5)]) for f in pents])
    s3 = -np.mean([abs(T0[i]-T0[j]) for i, j in dp])
    s7 = ad[low].mean() - ad[~low].mean()
    s4 = -np.mean([abs(T0[i]-T0[j]) for i, j in dq])
    return np.array([s2, s3, s7, s4])


Tsets = {}
for k, f in PL.items():
    p = os.path.join(BASE, "main_problems/p14_global_routing_table/data/planck_pr3", f)
    if os.path.exists(p):
        Tsets[k] = p
wmp = os.path.join(EXT, "wmap_ilc_9yr_v5.fits")
if os.path.exists(wmp):
    Tsets["WMAP"] = wmp

print(f"[σ={SIGMA}°] 著色無關統計量：S2 pent / S3 pdiag / S7 edge-band / S4 quad(對照)")
print(f"{'數據':>10} | {'S2':>8} | {'S3':>8} | {'S7':>8} | {'S4':>8}  |  z")
obs, nul = {}, {}
for n, p in Tsets.items():
    ns, m_s, sc = load(p)
    T0 = Tof(m_s, ns, V, sc)
    o = stats(T0)
    nl = np.array([stats(rng.permutation(T0)) for _ in range(800)])
    obs[n] = o; nul[n] = nl
    z = (o-nl.mean(0))/nl.std(0)
    print(f"{n:>10} | {o[0]:+8.2f} | {o[1]:+8.2f} | {o[2]:+8.2f} | {o[3]:+8.2f}  |  {np.round(z,2)}")
    del m_s

zs = np.array([(obs[n]-nul[n].mean(0))/nul[n].std(0) for n in Tsets])
print(f"\n五數據集 z: mean {np.round(zs.mean(0),2)} ± {np.round(zs.std(0),2)}")

if "SMICA" in Tsets:
    nl = nul["SMICA"]; o = obs["SMICA"]
    C = np.cov(nl.T)
    lbl = ["S2 pent", "S3 pdiag", "S7 band", "S4 quad"]
    print(f"\n相關矩陣（SMICA）")
    print("          " + "".join(f"{l:>10}" for l in lbl))
    for i in range(4):
        print(f"{lbl[i]:>9}" + "".join(f"{C[i,j]/math.sqrt(C[i,i]*C[j,j]):10.3f}" for j in range(4)))

    mu = nl.mean(0)
    print(f"\n聯合（著色無關，含/不含對照 S4）")
    for cb in [(0, 1), (0, 1, 2), (0, 1, 2, 3)]:
        idx = list(cb)
        Cs = C[np.ix_(idx, idx)]; Cis = np.linalg.inv(Cs)
        dM = float(np.sqrt((o[idx]-mu[idx]) @ Cis @ (o[idx]-mu[idx])))
        p = chi2.sf(dM**2, len(idx))
        z_eq = float(np.sqrt(chi2.isf(p, 1)))
        ntest = 7*4*2
        print(f"  {str([lbl[i] for i in idx]):46s} d_M={dM:6.3f} p={p:.6f} z={z_eq:5.2f}σ  Bonf({ntest})={min(1,p*ntest):.4f}")

    lines = ["# 72 — 著色無關三統計量聯合",
             f"σ={SIGMA}°; 低筒 {int(low.sum())} / 高筒 {int((~low).sum())}",
             "", "| 數據 | S2 | S3 | S7 | S4 |", "|:--|:--|:--|:--|:--|"]
    lines += [f"| {n} | " + " | ".join(f"{obs[n][i]:+.2f}" for i in range(4)) + " |" for n in Tsets]
    lines += ["", f"五數據集 z: {np.round(zs.mean(0),2)} ± {np.round(zs.std(0),2)}",
              "", "## 相關", "| | " + " | ".join(lbl) + " |", "|:--|" + ":--|"*4]
    for i in range(4):
        lines.append(f"| {lbl[i]} | " + " | ".join(f"{C[i,j]/math.sqrt(C[i,i]*C[j,j]):.3f}" for j in range(4)) + " |")
    lines += ["", "## 聯合"]
    for cb in [(0, 1), (0, 1, 2), (0, 1, 2, 3)]:
        idx = list(cb)
        Cs = C[np.ix_(idx, idx)]; Cis = np.linalg.inv(Cs)
        dM = float(np.sqrt((o[idx]-mu[idx]) @ Cis @ (o[idx]-mu[idx])))
        p = chi2.sf(dM**2, len(idx))
        lines.append(f"- {[lbl[i] for i in idx]}: d_M={dM:.3f}, p={p:.6f}, z={float(np.sqrt(chi2.isf(p,1))):.2f}σ")
    with open(os.path.join(DATA, "three_coloring_free.txt"), "w") as f:
        f.write("\n".join(lines)+"\n")
    print("\nwrote data/three_coloring_free.txt")