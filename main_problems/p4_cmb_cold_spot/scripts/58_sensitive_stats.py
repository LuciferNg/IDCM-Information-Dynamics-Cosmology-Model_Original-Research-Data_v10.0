#!/usr/bin/env python3
"""
58 — 更敏感統計量：σ 掃描 + 三角形閉合 + 二階邊統計
=====================================================
回答「係數據限制定未算盡」：本 script 榨同一批數據的統計量空間。

A. σ 掃描（平滑尺度 1°–10°）— 4.17° 只是其中一點，從未掃過
B. 三角形閉合：RID 有 20 個三角形（20Δ），檢驗面內 3 邊之 |ΔT| 關係
C. 二階邊統計：同色邊/異色邊的變異數比（不只均值差）
D. 五邊形（12 個）同樣檢驗
全部用打亂溫度 null（同流程）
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
rng = np.random.default_rng(5858)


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
fsz = Counter(len(f) for f in faces)
tris = [f for f in faces if len(f) == 3]
pents = [f for f in faces if len(f) == 5]
quads = [f for f in faces if len(f) == 4]
print(f"RID: E={len(E)}, 面={dict(fsz)} (Σ={sum(fsz.values())})")
print(f"三角形 {len(tris)}, 四邊形 {len(quads)}, 五邊形 {len(pents)}")
print(f"阻挫 {sum(1 for i,j in E if col[i]==col[j])}/120")

m = hp.read_map(os.path.join(BASE, "main_problems/p14_global_routing_table/data/planck_pr3/smica2.fits"),
                field=0, verbose=False)
nside = hp.get_nside(m)
pix = hp.ang2pix(nside, SkyCoord(ra=d[:, 0]*u.deg, dec=d[:, 1]*u.deg, frame='icrs').galactic.l.deg,
                 SkyCoord(ra=d[:, 0]*u.deg, dec=d[:, 1]*u.deg, frame='icrs').galactic.b.deg, lonlat=True)


def smoothT(sigma_deg):
    sig = np.radians(sigma_deg)/(2*np.sqrt(2*np.log(2)))
    return hp.remove_dipole(hp.smoothing(m, sigma=sig))[pix]*1e6


# ---------- A. σ 掃描 ----------
print(f"\n[A] σ 掃描")
print(f"{'σ(°)':>6} | {'Δ':>7} | {'p':>7} | {'z':>6} | {'var ratio':>9} | p(var)")
rowsA = []
for sd in (1.0, 2.0, 3.0, 4.17, 6.0, 8.0, 10.0):
    T = smoothT(sd)
    fr = np.array([abs(T[i]-T[j]) for i, j in E if col[i] == col[j]])
    nm = np.array([abs(T[i]-T[j]) for i, j in E if col[i] != col[j]])
    dv = nm.mean()-fr.mean()
    vr = nm.var()/fr.var() if fr.var() > 0 else np.nan
    # null
    nA, nV = [], []
    for _ in range(500):
        Tp = rng.permutation(T)
        f2 = np.array([abs(Tp[i]-Tp[j]) for i, j in E if col[i] == col[j]])
        n2 = np.array([abs(Tp[i]-Tp[j]) for i, j in E if col[i] != col[j]])
        nA.append(n2.mean()-f2.mean()); nV.append(n2.var()/f2.var() if f2.var() > 0 else np.nan)
    nA = np.array(nA); nV = np.array(nV)
    p = (np.sum(nA >= dv)+1)/501
    pv = (np.sum(nV <= vr)+1)/501
    rowsA.append((sd, dv, p, (dv-nA.mean())/nA.std(), vr, pv))
    print(f"{sd:6.2f} | {dv:+7.2f} | {p:7.4f} | {(dv-nA.mean())/nA.std():+6.2f} | {vr:9.3f} | {pv:.4f}")

# ---------- B/C. 三角形 + 五邊形閉合 ----------
T = smoothT(4.17)
print(f"\n[B] 面內邊統計（4.17° 平滑）")
for nm_, fl in (("三角形(20Δ)", tris), ("五邊形(12⬠)", pents)):
    if not fl:
        continue
    sums = []
    for f in fl:
        ws = [abs(T[f[k]]-T[f[(k+1) % len(f)]]) for k in range(len(f))]
        sums.append(np.mean(ws))
    sums = np.array(sums)
    # null
    ns = []
    for _ in range(1000):
        Tp = rng.permutation(T)
        s2 = [np.mean([abs(Tp[f[k]]-Tp[f[(k+1) % len(f)]]) for k in range(len(f))]) for f in fl]
        ns.append(np.mean(s2))
    ns = np.array(ns)
    obs = sums.mean()
    p = (np.sum(ns <= obs)+1)/1001
    z = (obs-ns.mean())/ns.std()
    print(f"  {nm_}: 面內平均 |ΔT| = {obs:.2f} μK (null {ns.mean():.2f}±{ns.std():.2f}) p={p:.4f} z={z:+.2f}")

# 三角形內部：是否每面恰好 1 條同色邊（奇面飽和律）
same_cnt = Counter(sum(1 for k in range(3) if col[f[k]] == col[f[(k+1) % 3]]) for f in tris)
print(f"  三角形同色邊數分佈: {dict(sorted(same_cnt.items()))} (預期全 1 = 奇面飽和律)")

lines = ["# 58 — 更敏感統計量（σ 掃描 / 面閉合 / 二階）",
         f"RID: E={len(E)}, 面={dict(fsz)}, 阻挫 {sum(1 for i,j in E if col[i]==col[j])}",
         "", "## A. σ 掃描", "| σ | Δ | p | z | var ratio | p(var) |", "|:--|:--|:--|:--|:--|:--|"]
lines += [f"| {r[0]:.2f} | {r[1]:+.2f} | {r[2]:.4f} | {r[3]:+.2f} | {r[4]:.3f} | {r[5]:.4f} |" for r in rowsA]
lines += ["", f"三角形同色邊數分佈: {dict(sorted(same_cnt.items()))}",
          f"面尺寸: {dict(fsz)}"]
with open(os.path.join(DATA, "sensitive_stats.txt"), "w") as f:
    f.write("\n".join(lines)+"\n")
print("\nwrote data/sensitive_stats.txt")