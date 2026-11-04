#!/usr/bin/env python3
"""
61 — 第三統計量：四邊形（30 個）+ 三維聯合
=============================================
docs/42 已達 3.49σ（邊阻挫 + 五邊形，r=0.114）。
RID 有 30 個四邊形（= C₄ 子群數）。若四邊形面內平滑獨立於五邊形 ⟹ 可望 4σ+。

三統計量:
  S1 = Δedge（同色邊 vs 異色邊 |ΔT| 差）
  S2 = −pent（五邊形面內平均 |ΔT|，取負使方向一致）
  S3 = −quad（四邊形面內平均 |ΔT|，同）
聯合: 3D Mahalanobis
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
rng = np.random.default_rng(610)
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
tris = [f for f in faces if len(f) == 3]
quads = [f for f in faces if len(f) == 4]
pents = [f for f in faces if len(f) == 5]
print(f"面: Δ{len(tris)} □{len(quads)} ⬠{len(pents)} = {len(faces)}")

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


def face_mean(T, fl):
    return np.mean([np.mean([abs(T[f[k]]-T[f[(k+1) % len(f)]]) for k in range(len(f))]) for f in fl])


def stats3(T):
    ad = np.array([abs(T[i]-T[j]) for i, j in E])
    s1 = ad[inm].mean() - ad[ifr].mean()
    s2 = -face_mean(T, pents)
    s3 = -face_mean(T, quads)
    return np.array([s1, s2, s3])


Ts = {}
for k, f in PL.items():
    p = os.path.join(BASE, "main_problems/p14_global_routing_table/data/planck_pr3", f)
    if os.path.exists(p):
        Ts[k] = nodes_T(p)
wmp = os.path.join(EXT, "wmap_ilc_9yr_v5.fits")
if os.path.exists(wmp):
    Ts["WMAP"] = nodes_T(wmp)

print(f"\n[A] σ={SIGMA}° 三統計量（五數據集）")
print(f"{'數據':>10} | {'S1 edge':>8} | {'S2 −pent':>9} | {'S3 −quad':>9}")
obs_all, null_all = {}, {}
for n, T in Ts.items():
    o = stats3(T)
    nl = np.array([stats3(rng.permutation(T)) for _ in range(800)])
    obs_all[n] = o; null_all[n] = nl
    z = (o - nl.mean(0))/nl.std(0)
    print(f"{n:>10} | {o[0]:+8.2f} | {o[1]:+9.2f} | {o[2]:+9.2f}   z = [{z[0]:+.2f}, {z[1]:+.2f}, {z[2]:+.2f}]")

if "SMICA" in Ts:
    nl = null_all["SMICA"]; o = obs_all["SMICA"]
    C = np.cov(nl.T)
    print(f"\n[B] 相關矩陣（null, SMICA 800）")
    lbl = ["S1 edge", "S2 pent", "S3 quad"]
    print("        " + "".join(f"{l:>10}" for l in lbl))
    for i in range(3):
        print(f"{lbl[i]:>8}" + "".join(f"{C[i,j]/math.sqrt(C[i,i]*C[j,j]):10.3f}" for j in range(3)))

    Ci = np.linalg.inv(C)
    mu = nl.mean(0)
    dM = float(np.sqrt((o-mu) @ Ci @ (o-mu)))
    pM = chi2.sf(dM**2, 3)
    z_eq = float(np.sqrt(chi2.isf(pM, 1)))
    z_ind = float(np.sqrt(np.sum(((o-mu)/nl.std(0))**2)))
    print(f"\n[C] 3D 聯合")
    print(f"  d_M = {dM:.3f}; χ²(3) p = {pM:.6f}; 等效 z = {z_eq:.2f}σ")
    print(f"  若完全獨立 z = {z_ind:.2f}σ")
    print(f"  2D 對照（docs/42）: d_M=3.730, p=0.00095, z=3.49σ")
    print(f"\n  多重比較: 3 統計量 × 7 σ × 2 面型 = 42 tests → Bonferroni = {min(1.0, pM*42):.4f}")

    # 五數據集平均 z
    zs = np.array([(obs_all[n]-null_all[n].mean(0))/null_all[n].std(0) for n in Ts])
    print(f"\n[D] 五數據集 z 平均: {np.round(zs.mean(0),2)} ± {np.round(zs.std(0),2)}")

    lines = ["# 61 — 第三統計量（四邊形）+ 3D 聯合",
             f"σ={SIGMA}°; 面 Δ{len(tris)} □{len(quads)} ⬠{len(pents)}", "",
             "| 數據 | S1 edge | S2 −pent | S3 −quad |", "|:--|:--|:--|:--|"]
    lines += [f"| {n} | {obs_all[n][0]:+.2f} | {obs_all[n][1]:+.2f} | {obs_all[n][2]:+.2f} |" for n in Ts]
    lines += ["", "## 相關矩陣（SMICA null）", "| | " + " | ".join(lbl) + " |", "|:--|:--|:--|:--|"]
    for i in range(3):
        lines.append(f"| {lbl[i]} | " + " | ".join(f"{C[i,j]/math.sqrt(C[i,i]*C[j,j]):.3f}" for j in range(3)) + " |")
    lines += ["", f"3D: d_M={dM:.3f}, χ²(3) p={pM:.6f}, z={z_eq:.2f}σ (獨立假設 {z_ind:.2f}σ)",
              f"Bonferroni(42) = {min(1.0, pM*42):.4f}",
              f"五數據集 z 平均: {np.round(zs.mean(0),2)}"]
    with open(os.path.join(DATA, "three_stats_joint.txt"), "w") as f:
        f.write("\n".join(lines)+"\n")
    print("\nwrote data/three_stats_joint.txt")