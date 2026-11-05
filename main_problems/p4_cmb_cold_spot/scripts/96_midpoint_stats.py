#!/usr/bin/env python3
"""
96 — 中點統計量優化（三種投影 + look-elsewhere 計量）
=======================================================
scripts/95 用「面環相鄰中點」得 z=+0.85σ。本檔試三種不同投影，全部報告
（不挑最好的當結論），並計 look-elsewhere。

  M1 環統計      ：五邊形環上相鄰中點 |ΔT| vs 四邊形環
  M2 帶號差      ：五邊形邊中點平均 T − 其他邊中點平均 T
  M3 面心離散    ：每個面之所有邊中點平均（= 面心近似）之離散，五邊形 vs 四邊形

輸出: data/midpoint_stats.txt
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
P14 = os.path.join(BASE, "main_problems/p14_global_routing_table/data/planck_pr3")
SIGMA, NS, NMC = 2.0, 512, 100000
rng = np.random.default_rng(960)
NP = 20000


def ang(a, b):
    return math.degrees(math.acos(max(-1.0, min(1.0, float(np.dot(a, b))))))


d = np.loadtxt(os.path.join(DATA, "a5_nodes.txt"))
ra, dec = np.radians(d[:, 0]), np.radians(d[:, 1])
V = np.array([[math.cos(b)*math.cos(a), math.cos(b)*math.sin(a), math.sin(b)]
              for a, b in zip(ra, dec)])
Dm = np.array([[ang(V[i], V[j]) for j in range(60)] for i in range(60)])
np.fill_diagonal(Dm, 999)
E = [(i, j) for i in range(60) for j in range(i+1, 60) if Dm[i, j] <= 28.0]
lens = np.array([Dm[i, j] for i, j in E])
ISP = lens >= (lens.min()+lens.max())/2

G = nx.Graph(); G.add_nodes_from(range(60)); G.add_edges_from(E)
pl, emb = nx.check_planarity(G)
faces, seen = [], set()
for e0, e1 in G.edges():
    for a, b in ((e0, e1), (e1, e0)):
        if (a, b) in seen:
            continue
        f = emb.traverse_face(a, b)
        for k in range(len(f)):
            seen.add((f[k], f[(k+1) % len(f)]))
        faces.append(list(f))
PENTS = [f for f in faces if len(f) == 5]
QUADS = [f for f in faces if len(f) == 4]

MIDS = np.array([(V[i]+V[j])/np.linalg.norm(V[i]+V[j]) for i, j in E])
eidx = {tuple(sorted(e)): k for k, e in enumerate(E)}
RING = []
for f in faces:
    RING.append((len(f), [eidx[tuple(sorted((f[k], f[(k+1) % len(f)])))] for k in range(len(f))]))


def stats_mid(T):
    """T: 120 中點溫度 → [M1, M2, M3]"""
    def ring(sz):
        v = [np.mean([abs(T[r[k]]-T[r[(k+1) % n]]) for k in range(n)])
             for n, r in RING if n == sz]
        return np.mean(v)
    m1 = ring(4) - ring(5)
    m2 = -np.mean(T[ISP]) + np.mean(T[~ISP])         # >0 ⟹ 五邊形邊中點較冷
    def fcenter(sz):
        return np.array([np.mean(T[r]) for n, r in RING if n == sz])
    m3 = fcenter(5).std(ddof=1) - fcenter(4).std(ddof=1)
    return np.array([m1, m2, m3])


m = hp.read_map(os.path.join(P14, "smica2.fits"), field=0, verbose=False)
sig = np.radians(SIGMA)/(2*np.sqrt(2*np.log(2)))
m = hp.remove_dipole(hp.smoothing(m, sigma=sig))
M = hp.ud_grade(m, NS)*1e6
del m


def pix(Vs):
    r = np.degrees(np.arctan2(Vs[:, 1], Vs[:, 0])) % 360
    de = np.degrees(np.arcsin(np.clip(Vs[:, 2], -1, 1)))
    g = SkyCoord(ra=r*u.deg, dec=de*u.deg, frame='icrs').galactic
    return hp.ang2pix(NS, g.l.deg, g.b.deg, lonlat=True)


TM = M[pix(MIDS)]
obs = stats_mid(TM)
LBL = ["M1 環統計", "M2 帶號差", "M3 面心離散"]
print("觀測（中點 120 個）:")
for k in range(3):
    print(f"  {LBL[k]:>12}: {obs[k]:+8.3f}")

# null（只取中點 → 用 120 點協方差）
D = np.array([[ang(MIDS[i], MIDS[j]) for j in range(120)] for i in range(120)])
np.fill_diagonal(D, 0.0)
x = np.cos(np.radians(D))
cl = hp.anafast(M, lmax=3*NS-1)
lmax = len(cl)-1
C = np.zeros((120, 120))
P2 = np.ones_like(x); C += (2*0+1)/(4*math.pi)*cl[0]*P2
P1 = x;               C += (2*1+1)/(4*math.pi)*cl[1]*P1
for l in range(2, lmax+1):
    Pl = ((2*l-1)*x*P1 - (l-1)*P2)/l
    C += (2*l+1)/(4*math.pi)*cl[l]*Pl
    P2, P1 = P1, Pl
C = (C+C.T)/2 + np.eye(120)*1e-12

draws = rng.multivariate_normal(np.zeros(120), C, size=NMC)
null = np.array([stats_mid(t) for t in draws[:NP]])
print(f"\nnull（{NP} 樣本）:")
z = np.zeros(3)
for k in range(3):
    z[k] = (obs[k]-null[:, k].mean())/null[:, k].std()
    print(f"  {LBL[k]:>12}: {null[:,k].mean():+8.3f} ± {null[:,k].std():.3f} ⟹ z = {z[k]:+.2f}σ")

print("\n相關矩陣（null）:")
Cm = np.corrcoef(null.T)
for i in range(3):
    print(f"  {LBL[i]:>12}: " + " ".join(f"{Cm[i,j]:+.3f}" for j in range(3)))

best = int(np.argmax(np.abs(z)))
print(f"\n最大 |z| = {z[best]:+.2f}σ ({LBL[best]})")
print(f"look-elsewhere：試了 3 個統計量 ⟹ 粗略校正 p ≈ {3*0.5*math.erfc(abs(z[best])/math.sqrt(2)):.4f}")

lines = ["# 96 — 中點統計量（三種投影，全部報告）", "",
         "| 統計量 | 觀測 | null | z |", "|:--|--:|:--|--:|"]
for k in range(3):
    lines.append(f"| {LBL[k]} | {obs[k]:+.3f} | {null[:,k].mean():+.3f}±{null[:,k].std():.3f} | {z[k]:+.2f}σ |")
lines += ["", f"最大 |z| = {z[best]:+.2f}σ；3 個統計量之粗略 LEE 校正 p ≈ "
              f"{3*0.5*math.erfc(abs(z[best])/math.sqrt(2)):.4f}"]
open(os.path.join(DATA, "midpoint_stats.txt"), "w").write("\n".join(lines)+"\n")
print("\nwrote data/midpoint_stats.txt")