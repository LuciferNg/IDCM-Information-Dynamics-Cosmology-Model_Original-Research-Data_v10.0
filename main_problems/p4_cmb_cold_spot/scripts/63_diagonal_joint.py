#!/usr/bin/env python3
"""
63 — 對角線統計量加入聯合：4 統計量 Mahalanobis
=================================================
docs/62 發現:
  對角線總數 120 = 邊數 120（對偶）
  五邊形對角/邊 = 1.6203 ≈ φ (0.14%)
  五邊形對角線溫差 z = -2.10, p=0.0400
  五邊形對角同色率 60% (vs 邊 26.7%)

本 script: 四統計量相關矩陣 + 聯合 Mahalanobis
  S1 = Δedge        （同色 − 異色 |ΔT| 差）
  S2 = −pent        （五邊形面內平均 |ΔT|）
  S3 = −pdiag       （五邊形對角線平均 |ΔT|）  ← 新
  S4 = −qdiag       （四邊形對角線平均 |ΔT|）  ← 對照
"""
import math, os
import numpy as np
import healpy as hp
from astropy.coordinates import SkyCoord
import astropy.units as u
from collections import deque
import networkx as nx
from scipy.stats import chi2
import itertools

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
DATA = os.path.join(os.path.dirname(HERE), "data")
EXT = os.path.join(DATA, "external")
rng = np.random.default_rng(630)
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
quads = [f for f in faces if len(f) == 4]
pents = [f for f in faces if len(f) == 5]

dq = sorted({tuple(sorted((f[k], f[(k+2) % 4]))) for f in quads for k in range(4)})
dp = sorted({tuple(sorted((f[k], f[(k+m) % 5]))) for f in pents for k in range(5) for m in (2, 3)})
print(f"對角線: 四邊形 {len(dq)}, 五邊形 {len(dp)}, 合計 {len(dq)+len(dp)} (邊 {len(E)})")

ifr = [k for k, (i, j) in enumerate(E) if col[i] == col[j]]
inm = [k for k, (i, j) in enumerate(E) if col[i] != col[j]]
gal = SkyCoord(ra=d[:, 0]*u.deg, dec=d[:, 1]*u.deg, frame='icrs').galactic
sig = np.radians(SIGMA)/(2*np.sqrt(2*np.log(2)))
PL = {"Commander": "commander.fits", "SMICA": "smica2.fits", "SEVEM": "sevem.fits", "NILC": "nilc.fits"}


def nodes_T(path):
    m = hp.read_map(path, field=0, verbose=False)
    ns = hp.get_nside(m)
    T = hp.remove_dipole(hp.smoothing(m, sigma=sig))[hp.ang2pix(ns, gal.l.deg, gal.b.deg, lonlat=True)]
    del m
    return T*(1e3 if 'wmap' in os.path.basename(path).lower() else 1e6)


def fmean(T, pairs):
    return np.mean([abs(T[i]-T[j]) for i, j in pairs])


def stats4(T):
    ad = np.array([abs(T[i]-T[j]) for i, j in E])
    return np.array([ad[inm].mean()-ad[ifr].mean(), -fmean(T, [(f[k], f[(k+1) % 5]) for f in pents for k in range(5)]),
                     -fmean(T, dp), -fmean(T, dq)])


Ts = {}
for k, f in PL.items():
    p = os.path.join(BASE, "main_problems/p14_global_routing_table/data/planck_pr3", f)
    if os.path.exists(p):
        Ts[k] = nodes_T(p)
wmp = os.path.join(EXT, "wmap_ilc_9yr_v5.fits")
if os.path.exists(wmp):
    Ts["WMAP"] = nodes_T(wmp)

print(f"\n[A] σ={SIGMA}° 四統計量")
print(f"{'數據':>10} | {'S1 edge':>8} | {'S2 pent':>8} | {'S3 pdiag':>9} | {'S4 qdiag':>9}  |  z")
obs, nul = {}, {}
for n, T in Ts.items():
    o = stats4(T)
    nl = np.array([stats4(rng.permutation(T)) for _ in range(800)])
    obs[n] = o; nul[n] = nl
    z = (o-nl.mean(0))/nl.std(0)
    print(f"{n:>10} | {o[0]:+8.2f} | {o[1]:+8.2f} | {o[2]:+9.2f} | {o[3]:+9.2f}  |  {np.round(z,2)}")

zs = np.array([(obs[n]-nul[n].mean(0))/nul[n].std(0) for n in Ts])
print(f"\n五數據集 z: mean {np.round(zs.mean(0),2)} ± {np.round(zs.std(0),2)}")

if "SMICA" in Ts:
    nl = nul["SMICA"]; o = obs["SMICA"]
    C = np.cov(nl.T)
    lbl = ["S1 edge", "S2 pent", "S3 pdiag", "S4 qdiag"]
    print(f"\n[B] 相關矩陣（SMICA 800 null）")
    print("          " + "".join(f"{l:>9}" for l in lbl))
    for i in range(4):
        print(f"{lbl[i]:>9}" + "".join(f"{C[i,j]/math.sqrt(C[i,i]*C[j,j]):9.3f}" for j in range(4)))

    # 逐組合聯合
    mu = nl.mean(0); Ci = np.linalg.inv(C)
    print(f"\n[C] 各種聯合（Mahalanobis）")
    combos = [(0, 1), (0, 1, 2), (0, 1, 3), (0, 2), (0, 1, 2, 3), (0, 2, 3)]
    best = None
    for cb in combos:
        idx = list(cb)
        sub_o = o[idx]; sub_mu = mu[idx]
        Cs = C[np.ix_(idx, idx)]; Cis = np.linalg.inv(Cs)
        dM = float(np.sqrt((sub_o-sub_mu) @ Cis @ (sub_o-sub_mu)))
        p = chi2.sf(dM**2, len(idx))
        z_eq = float(np.sqrt(chi2.isf(p, 1)))
        ntest = 7*4*2  # σ×統計量×面型
        print(f"  {str([lbl[i] for i in idx]):45s} d_M={dM:6.3f} p={p:.6f} z={z_eq:5.2f}σ  Bonf({ntest})={min(1,p*ntest):.4f}")
        if best is None or z_eq > best[1]:
            best = (idx, z_eq, p, dM)

    print(f"\n[D] 最佳: {[lbl[i] for i in best[0]]} → z={best[1]:.2f}σ (d_M={best[3]:.3f}, p={best[2]:.6f})")

    lines = ["# 63 — 對角線統計量加入聯合",
             f"對角線: 四邊形 {len(dq)} + 五邊形 {len(dp)} = {len(dq)+len(dp)} (邊 {len(E)})",
             "", "| 數據 | S1 edge | S2 pent | S3 pdiag | S4 qdiag |", "|:--|:--|:--|:--|:--|"]
    lines += [f"| {n} | " + " | ".join(f"{obs[n][i]:+.2f}" for i in range(4)) + " |" for n in Ts]
    lines += ["", f"五數據集 z 平均: {np.round(zs.mean(0),2)} ± {np.round(zs.std(0),2)}",
              "", "## 相關矩陣", "| | " + " | ".join(lbl) + " |", "|:--|" + ":--|"*4]
    for i in range(4):
        lines.append(f"| {lbl[i]} | " + " | ".join(f"{C[i,j]/math.sqrt(C[i,i]*C[j,j]):.3f}" for j in range(4)) + " |")
    lines += ["", "## 聯合", "| 組合 | d_M | p | z |", "|:--|:--|:--|:--|"]
    for cb in combos:
        idx = list(cb); sub_o = o[idx]; sub_mu = mu[idx]
        Cs = C[np.ix_(idx, idx)]; Cis = np.linalg.inv(Cs)
        dM = float(np.sqrt((sub_o-sub_mu) @ Cis @ (sub_o-sub_mu)))
        p = chi2.sf(dM**2, len(idx))
        lines.append(f"| {[lbl[i] for i in idx]} | {dM:.3f} | {p:.6f} | {float(np.sqrt(chi2.isf(p,1))):.2f} |")
    lines.append(f"\n最佳: {[lbl[i] for i in best[0]]} z={best[1]:.2f}σ")
    with open(os.path.join(DATA, "diagonal_joint.txt"), "w") as f:
        f.write("\n".join(lines)+"\n")
    print("\nwrote data/diagonal_joint.txt")