#!/usr/bin/env python3
"""
93 — OR1：與 S2/S3/S7 正交的 φ 統計量
=========================================
問題：S2/S3/S7 全部是「邊上 |ΔT| 之平均」，彼此 r = 0.702，非獨立維度。

本檔建兩個**不同投影層級**嘅統計量：

  SFD  面級均值離散（Face-mean Dispersion）
       每個五邊形取 5 個頂點之平均 m_f，統計 12 個 m_f 之離散（std）
       —— 零階（面）而非一階（邊）；且用**帶號**平均，不用 |ΔT|
  SCD  帶號相關（Signed Correlation Difference）
       ⟨T_i T_j⟩ 五邊形邊 − ⟨T_i T_j⟩ 其他邊
       —— 用二階相關，而非絕對差

正交性判據：在 GRF null 下計算與 S7 之相關係數 |r|；|r| < 0.3 才算新維度。

輸出: data/or1_orthogonal_stats.txt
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
rng = np.random.default_rng(930)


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
ISPENT = lens >= (lens.min()+lens.max())/2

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
print(f"面: 五邊形 {len(PENTS)} | 四邊形 {len(QUADS)} | 三角形 {len([f for f in faces if len(f)==3])}")

EI = np.array([i for i, j in E]); EJ = np.array([j for i, j in E])
PI = np.array(PENTS); QI = np.array(QUADS)


def stats(T):
    """回傳 [S7, SFD_pent, SFD_quad, SCD]"""
    ad = np.abs(T[EI]-T[EJ])
    s7 = ad[~ISPENT].mean() - ad[ISPENT].mean()
    mp = T[PI].mean(axis=1)
    mq = T[QI].mean(axis=1)
    sfd_p = mp.std(ddof=1)                     # 12 個五邊形均值之離散
    sfd_q = mq.std(ddof=1)                     # 30 個四邊形（對照）
    prod = T[EI]*T[EJ]
    scd = prod[ISPENT].mean() - prod[~ISPENT].mean()
    return np.array([s7, sfd_p, sfd_q, scd])


m = hp.read_map(os.path.join(P14, "smica2.fits"), field=0, verbose=False)
sig = np.radians(SIGMA)/(2*np.sqrt(2*np.log(2)))
m = hp.remove_dipole(hp.smoothing(m, sigma=sig))
M = hp.ud_grade(m, NS)*1e6
del m
gal = SkyCoord(ra=d[:, 0]*u.deg, dec=d[:, 1]*u.deg, frame='icrs').galactic
PIX = hp.ang2pix(NS, gal.l.deg, gal.b.deg, lonlat=True)
T = M[PIX]
obs = stats(T)
LBL = ["S7(|ΔT| edge)", "SFD(pentagon mean)", "SFD(quad control)", "SCD(signed corr)"]
print("\n觀測:")
for k in range(4):
    print(f"  {LBL[k]:>20}: {obs[k]:+10.3f}")

cl = hp.anafast(M, lmax=3*NS-1)
lmax = len(cl)-1
x = np.cos(np.radians(Dm.copy() * 0 + np.array([[0 if i == j else Dm[i, j] for j in range(60)] for i in range(60)])))
C = np.zeros((60, 60))
P2 = np.ones_like(x); C += (2*0+1)/(4*math.pi)*cl[0]*P2
P1 = x;               C += (2*1+1)/(4*math.pi)*cl[1]*P1
for l in range(2, lmax+1):
    Pl = ((2*l-1)*x*P1 - (l-1)*P2)/l
    C += (2*l+1)/(4*math.pi)*cl[l]*Pl
    P2, P1 = P1, Pl
C = (C+C.T)/2 + np.eye(60)*1e-12
print(f"\n協方差 sanity: sqrt(C_ii) = {np.sqrt(np.diag(C)).mean():.2f} (map rms {M.std():.2f})")

draws = rng.multivariate_normal(np.zeros(60), C, size=NMC)
null = np.array([stats(t) for t in draws[:20000]])
print(f"null（20000 樣本，由 {NMC} 抽取中取前 20000）:")
for k in range(4):
    print(f"  {LBL[k]:>20}: {null[:,k].mean():+9.3f} ± {null[:,k].std():.3f}")

z = (obs - null.mean(0))/null.std(0)
print("\nz:")
for k in range(4):
    print(f"  {LBL[k]:>20}: {z[k]:+.2f}σ")

print("\n=== 正交性（GRF null 下之相關矩陣）===")
Cm = np.corrcoef(null.T)
print(f"{'':>20}" + "".join(f"{L:>20}" for L in LBL))
for i in range(4):
    print(f"{LBL[i]:>20}" + "".join(f"{Cm[i,j]:>20.3f}" for j in range(4)))

lines = ["# 93 — OR1：正交 φ 統計量", "",
         f"NMC={NMC}（null 樣本 20000），σ={SIGMA}°，nside {NS}", "",
         "| 統計量 | 觀測 | null | z |", "|:--|--:|:--|--:|"]
for k in range(4):
    lines.append(f"| {LBL[k]} | {obs[k]:+.3f} | {null[:,k].mean():+.3f}±{null[:,k].std():.3f} | {z[k]:+.2f}σ |")
lines += ["", "## 相關矩陣（GRF null）", ""]
lines.append("| | " + " | ".join(LBL) + " |")
lines.append("|:--|" + ":--|"*4)
for i in range(4):
    lines.append(f"| {LBL[i]} | " + " | ".join(f"{Cm[i,j]:.3f}" for j in range(4)) + " |")
open(os.path.join(DATA, "or1_orthogonal_stats.txt"), "w").write("\n".join(lines)+"\n")
print("\nwrote data/or1_orthogonal_stats.txt")