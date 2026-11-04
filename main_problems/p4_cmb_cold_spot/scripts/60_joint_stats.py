#!/usr/bin/env python3
"""
60 — σ=2° 五數據集重現 + 兩統計量相關 + 聯合顯著度
=====================================================
docs/41 發現:
  ① 邊阻挫 σ=2° 最優 z=+2.90
  ② 五邊形面平滑 z=−2.56（獨立信號？）

本 script:
  A. σ=2° 下五個數據集（Planck×4 + WMAP）重跑邊阻挫 + 五邊形
  B. 兩統計量在 null 樣本下之相關 r（決定可否合併）
  C. 聯合顯著度：2D Mahalanobis（自動處理相關）
"""
import math, os
import numpy as np
import healpy as hp
from astropy.coordinates import SkyCoord
import astropy.units as u
from collections import deque, Counter
import networkx as nx

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
DATA = os.path.join(os.path.dirname(HERE), "data")
EXT = os.path.join(DATA, "external")
rng = np.random.default_rng(600)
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
tris = [f for f in faces if len(f) == 3]
print(f"RID: E={len(E)}, 面={len(faces)} (Δ{len(tris)} ⬠{len(pents)}), 阻挫 {sum(1 for i,j in E if col[i]==col[j])}")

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


def stats_pair(T):
    ad = np.array([abs(T[i]-T[j]) for i, j in E])
    d_edge = ad[inm].mean() - ad[ifr].mean()
    pm = np.array([np.mean([abs(T[f[k]]-T[f[(k+1) % len(f)]]) for k in range(5)]) for f in pents])
    return d_edge, pm.mean()


Ts = {}
for k, f in PL.items():
    p = os.path.join(BASE, "main_problems/p14_global_routing_table/data/planck_pr3", f)
    if os.path.exists(p):
        Ts[k] = nodes_T(p)
wmp = os.path.join(EXT, "wmap_ilc_9yr_v5.fits")
if os.path.exists(wmp):
    Ts["WMAP"] = nodes_T(wmp)

# ---------- A. 五數據集 ----------
print(f"\n[A] σ={SIGMA}° — 五數據集")
print(f"{'數據':>10} | {'Δedge':>8} | {'p_edge':>7} | {'z_edge':>7} | {'pent':>8} | {'p_pent':>7} | {'z_pent':>7}")
rowsA = []
for n, T in Ts.items():
    o1, o2 = stats_pair(T)
    n1, n2 = [], []
    for _ in range(800):
        Tp = rng.permutation(T)
        a, b = stats_pair(Tp)
        n1.append(a); n2.append(b)
    n1 = np.array(n1); n2 = np.array(n2)
    p1 = (np.sum(n1 >= o1)+1)/801
    p2 = (np.sum(n2 <= o2)+1)/801
    z1 = (o1-n1.mean())/n1.std()
    z2 = (o2-n2.mean())/n2.std()
    rowsA.append((n, o1, p1, z1, o2, p2, z2, n1, n2))
    print(f"{n:>10} | {o1:+8.2f} | {p1:7.4f} | {z1:+7.2f} | {o2:8.2f} | {p2:7.4f} | {z2:+7.2f}")

zs_e = np.array([r[3] for r in rowsA]); zs_p = np.array([r[6] for r in rowsA])
print(f"\nz_edge: mean {zs_e.mean():+.2f} ± {zs_e.std():.2f}")
print(f"z_pent: mean {zs_p.mean():+.2f} ± {zs_p.std():.2f}")

# ---------- B/C. 相關 + 聯合（用 SMICA）----------
if "SMICA" in Ts:
    row = [r for r in rowsA if r[0] == "SMICA"][0]
    n1, n2 = row[7], row[8]
    o1, o2 = row[1], row[4]
    r12 = np.corrcoef(n1, n2)[0, 1]
    print(f"\n[B] 兩統計量之 null 相關 r(Δedge, pent) = {r12:+.4f}")
    print(f"    觀測 (Δedge={o1:+.2f}, pent={o2:.2f})")

    # Mahalanobis（2D，處理相關）
    C = np.cov(np.vstack([n1, n2]))
    Ci = np.linalg.inv(C)
    mu = np.array([n1.mean(), n2.mean()])
    obs = np.array([o1, o2])
    dM = float(np.sqrt((obs-mu) @ Ci @ (obs-mu)))
    # null 的 Mahalanobis 分佈
    dnull = np.sqrt(np.einsum('ij,jk,ik->i', n1[:, None]-mu[0], Ci, (n2[:, None]-mu[1])))
    pM = (np.sum(dnull >= dM)+1)/len(dnull)
    from scipy.stats import chi2
    print(f"\n[C] 聯合 2D Mahalanobis: d_M = {dM:.3f}")
    print(f"    null d_M: mean {dnull.mean():.3f}±{dnull.std():.3f}")
    print(f"    p(聯合) = {pM:.4f}; χ²(2) 解析 p = {chi2.sf(dM**2, 2):.5f}")
    print(f"    等效 z（單尾） = {np.sqrt(chi2.isf(chi2.sf(dM**2, 2)/2, 1)):.2f}σ")
    print(f"    對照: 若兩統計量獨立 z_comb = {math.sqrt(row[3]**2+row[6]**2):.2f}σ")
    print(f"    ⟹ 相關 r={r12:+.3f} {'降低' if r12>0 else '提高'}合併增益")

lines = ["# 60 — σ=2° 五數據集 + 兩統計量聯合",
         f"σ={SIGMA}°, RID E={len(E)}, 阻挫 {sum(1 for i,j in E if col[i]==col[j])}",
         "", "| 數據 | Δedge | p_edge | z_edge | pent | p_pent | z_pent |",
         "|:--|:--|:--|:--|:--|:--|:--|"]
lines += [f"| {r[0]} | {r[1]:+.2f} | {r[2]:.4f} | {r[3]:+.2f} | {r[4]:.2f} | {r[5]:.4f} | {r[6]:+.2f} |" for r in rowsA]
lines += ["", f"z_edge mean {zs_e.mean():+.2f}±{zs_e.std():.2f}; z_pent mean {zs_p.mean():+.2f}±{zs_p.std():.2f}"]
if "SMICA" in Ts:
    lines += [f"null 相關 r = {r12:+.4f}", f"聯合 Mahalanobis d_M={dM:.3f}, p={pM:.4f}",
              f"chi2 解析 p={chi2.sf(dM**2,2):.5f}"]
with open(os.path.join(DATA, "joint_stats.txt"), "w") as f:
    f.write("\n".join(lines)+"\n")
print("\nwrote data/joint_stats.txt")