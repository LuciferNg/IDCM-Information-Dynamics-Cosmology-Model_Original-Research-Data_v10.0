#!/usr/bin/env python3
"""
66 — 第四統計量 S5（域壁極值）+ 四維聯合
==========================================
docs/65 發現: 域壁（異色邊中點）之 |T_mid − T̄| 顯著大於內部點
  z=+2.18, p=0.0115（3 檢驗校正 0.0345）

S5 = mean|T_mid − T̄|(域壁, 88 點) − mean|T_mid − T̄|(內部, 32 點)
  注意：域壁 88 個（異色邊），內部 32 個（同色邊）

與既有三統計量聯合（S1 邊阻挫 / S2 五邊形面 / S3 五邊形對角線）
"""
import math, os
import numpy as np
import healpy as hp
from astropy.coordinates import SkyCoord
import astropy.units as u
from collections import deque
import networkx as nx
from scipy.stats import chi2

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
DATA = os.path.join(os.path.dirname(HERE), "data")
EXT = os.path.join(DATA, "external")
rng = np.random.default_rng(660)
SIGMA = 2.0


def ang(a, b):
    return math.degrees(math.acos(max(-1.0, min(1.0, float(np.dot(a, b))))))


d = np.loadtxt(os.path.join(DATA, "a5_nodes.txt"))
ra, dec = np.radians(d[:, 0]), np.radians(d[:, 1])
V = np.array([[math.cos(b)*math.cos(a), math.cos(b)*math.sin(a), math.sin(b)] for a, b in zip(ra, dec)])
Dm = np.array([[ang(V[i], V[j]) for j in range(60)] for i in range(60)])
np.fill_diagonal(Dm, 999)
E = [(i, j) for i in range(60) for j in range(i+1, 60) if Dm[i, j] <= 28.0]
adj = {i: set() for i in range(60)}
for i, j in E:
    adj[i].add(j); adj[j].add(i)
col = np.full(60, -1, int); col[0] = 0; q = deque([0])
while q:
    i = q.popleft()
    for j in adj[i]:
        if col[j] < 0:
            col[j] = 1-col[i]; q.append(j)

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

mids = np.array([(V[i]+V[j])/np.linalg.norm(V[i]+V[j]) for i, j in E])
wall = np.array([col[i] != col[j] for i, j in E])   # True = 域壁（異色）
print(f"邊 120: 域壁 {int(wall.sum())}, 內部 {int((~wall).sum())}")

ifr = [k for k, (i, j) in enumerate(E) if col[i] == col[j]]
inm = [k for k, (i, j) in enumerate(E) if col[i] != col[j]]
gal = SkyCoord(ra=d[:, 0]*u.deg, dec=d[:, 1]*u.deg, frame='icrs').galactic
sig = np.radians(SIGMA)/(2*np.sqrt(2*np.log(2)))
PL = {"Commander": "commander.fits", "SMICA": "smica2.fits", "SEVEM": "sevem.fits", "NILC": "nilc.fits"}


def load_maps(path):
    m = hp.read_map(path, field=0, verbose=False)
    ns = hp.get_nside(m)
    m_s = hp.remove_dipole(hp.smoothing(m, sigma=sig))
    del m
    return ns, m_s*(1e3 if 'wmap' in os.path.basename(path).lower() else 1e6)


def sample(m_s, ns, vecs):
    ra_ = np.degrees(np.arctan2(vecs[:, 1], vecs[:, 0])) % 360
    dec_ = np.degrees(np.arcsin(np.clip(vecs[:, 2], -1, 1)))
    g = SkyCoord(ra=ra_*u.deg, dec=dec_*u.deg, frame='icrs').galactic
    return m_s[hp.ang2pix(ns, g.l.deg, g.b.deg, lonlat=True)]


def stats5(T0, Tm):
    ad = np.array([abs(T0[i]-T0[j]) for i, j in E])
    s1 = ad[inm].mean() - ad[ifr].mean()
    s2 = -np.mean([np.mean([abs(T0[f[k]]-T0[f[(k+1) % 5]]) for k in range(5)]) for f in pents])
    s3 = -np.mean([abs(T0[i]-T0[j]) for i, j in dp])
    c = np.abs(Tm - T0.mean())
    s5 = c[wall].mean() - c[~wall].mean()
    return np.array([s1, s2, s3, s5])


Tsets = {}
for k, f in PL.items():
    p = os.path.join(BASE, "main_problems/p14_global_routing_table/data/planck_pr3", f)
    if os.path.exists(p):
        Tsets[k] = p
wmp = os.path.join(EXT, "wmap_ilc_9yr_v5.fits")
if os.path.exists(wmp):
    Tsets["WMAP"] = wmp

print(f"\n[A] σ={SIGMA}° 四統計量（S5 = 域壁極值）")
print(f"{'數據':>10} | {'S1 edge':>8} | {'S2 pent':>8} | {'S3 pdiag':>9} | {'S5 wall':>8}  |  z")
obs, nul = {}, {}
for n, p in Tsets.items():
    ns, m_s = load_maps(p)
    T0 = sample(m_s, ns, V); Tm = sample(m_s, ns, mids)
    o = stats5(T0, Tm)

    def nullrun(nperm=700):
        out = []
        for _ in range(nperm):
            pT0 = rng.permutation(T0); pTm = rng.permutation(Tm)
            out.append(stats5(pT0, pTm))
        return np.array(out)
    nl = nullrun()
    obs[n] = o; nul[n] = nl
    z = (o-nl.mean(0))/nl.std(0)
    print(f"{n:>10} | {o[0]:+8.2f} | {o[1]:+8.2f} | {o[2]:+9.2f} | {o[3]:+8.2f}  |  {np.round(z,2)}")
    del m_s

zs = np.array([(obs[n]-nul[n].mean(0))/nul[n].std(0) for n in Tsets])
print(f"\n五數據集 z: mean {np.round(zs.mean(0),2)} ± {np.round(zs.std(0),2)}")

if "SMICA" in Tsets:
    nl = nul["SMICA"]; o = obs["SMICA"]
    C = np.cov(nl.T)
    lbl = ["S1 edge", "S2 pent", "S3 pdiag", "S5 wall"]
    print(f"\n[B] 相關矩陣（SMICA）")
    print("          " + "".join(f"{l:>9}" for l in lbl))
    for i in range(4):
        print(f"{lbl[i]:>9}" + "".join(f"{C[i,j]/math.sqrt(C[i,i]*C[j,j]):9.3f}" for j in range(4)))

    mu = nl.mean(0)
    print(f"\n[C] 聯合")
    combos = [(0, 1, 2), (0, 1, 2, 3), (0, 3), (0, 1, 3), (0, 2, 3)]
    best = None
    for cb in combos:
        idx = list(cb)
        Cs = C[np.ix_(idx, idx)]; Cis = np.linalg.inv(Cs)
        dM = float(np.sqrt((o[idx]-mu[idx]) @ Cis @ (o[idx]-mu[idx])))
        p = chi2.sf(dM**2, len(idx))
        z_eq = float(np.sqrt(chi2.isf(p, 1)))
        print(f"  {str([lbl[i] for i in idx]):50s} d_M={dM:6.3f} p={p:.6f} z={z_eq:5.2f}σ")
        if best is None or z_eq > best[1]:
            best = (idx, z_eq, p, dM)

    lines = ["# 66 — 第四統計量 S5（域壁極值）+ 四維聯合",
             f"σ={SIGMA}°; 域壁 {int(wall.sum())} / 內部 {int((~wall).sum())}", "",
             "| 數據 | S1 | S2 | S3 | S5 |", "|:--|:--|:--|:--|:--|"]
    lines += [f"| {n} | " + " | ".join(f"{obs[n][i]:+.2f}" for i in range(4)) + " |" for n in Tsets]
    lines += ["", f"五數據集 z: {np.round(zs.mean(0),2)} ± {np.round(zs.std(0),2)}",
              "", "## 相關", "| | " + " | ".join(lbl) + " |", "|:--|" + ":--|"*4]
    for i in range(4):
        lines.append(f"| {lbl[i]} | " + " | ".join(f"{C[i,j]/math.sqrt(C[i,i]*C[j,j]):.3f}" for j in range(4)) + " |")
    lines += ["", "## 聯合"]
    for cb in combos:
        idx = list(cb); Cs = C[np.ix_(idx, idx)]; Cis = np.linalg.inv(Cs)
        dM = float(np.sqrt((o[idx]-mu[idx]) @ Cis @ (o[idx]-mu[idx])))
        p = chi2.sf(dM**2, len(idx))
        lines.append(f"- {[lbl[i] for i in idx]}: d_M={dM:.3f}, p={p:.6f}, z={float(np.sqrt(chi2.isf(p,1))):.2f}σ")
    lines.append(f"\n最佳: {[lbl[i] for i in best[0]]} z={best[1]:.2f}σ")
    with open(os.path.join(DATA, "four_stats_wall.txt"), "w") as f:
        f.write("\n".join(lines)+"\n")
    print(f"\n[D] 最佳: {[lbl[i] for i in best[0]]} → z={best[1]:.2f}σ (p={best[2]:.6f})")
    print("\nwrote data/four_stats_wall.txt")