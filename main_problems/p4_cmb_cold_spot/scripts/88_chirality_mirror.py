#!/usr/bin/env python3
"""
88 — IDCM 獨有預言有無訊號？手性鏡像檢驗
=============================================
問題：有冇一個預言係「ΛCDM 產生唔到」而有觀測訊號？

判準（關鍵）：
  任何「ΛCDM 也能產生」的預言 → GRF null 測（已做：~1σ，docs/55）
  「ΛCDM 期望值恰為零」的預言 → 才是 IDCM 獨有

IDCM 獨有之結構主張 = **chirality 偏轉 2.6722°**（O137）：
  a5_nodes.txt 對 A5 不變（1e-4°）但對 Ih **不變性差 5.34°** ⟹ 手性（無鏡面對稱）。

檢驗設計：
  取網絡之**鏡像**（相反手性），同一組統計量。
  ΛCDM（各向同性 GRF）：原網絡 vs 鏡像網絡之期望值**相同** ⟹ E[D] = 0
  IDCM：只有**特定手性**的網絡對應真實結構 ⟹ E[D] ≠ 0
  統計量 D = S7(原) − S7(鏡像)

輸出: data/chirality_mirror.txt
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
SIGMA, NS, NMC = 2.0, 512, 20000
P14 = os.path.join(BASE, "main_problems/p14_global_routing_table/data/planck_pr3")
rng = np.random.default_rng(880)


def ang(a, b):
    return math.degrees(math.acos(max(-1.0, min(1.0, float(np.dot(a, b))))))


def build_net(V):
    n = len(V)
    D = np.array([[ang(V[i], V[j]) for j in range(n)] for i in range(n)])
    np.fill_diagonal(D, 999)
    E = [(i, j) for i in range(n) for j in range(i+1, n) if D[i, j] <= 28.0]
    lens = np.array([D[i, j] for i, j in E])
    ispent = lens >= (lens.min()+lens.max())/2
    G = nx.Graph(); G.add_nodes_from(range(n)); G.add_edges_from(E)
    pl, emb = nx.check_planarity(G)
    faces, seen = [], set()
    for e0, e1 in G.edges():
        for a, b in ((e0, e1), (e1, e0)):
            if (a, b) in seen:
                continue
            f = emb.traverse_face(a, b)
            for k in range(len(f)):
                seen.add((f[k], f[(k + 1) % len(f)]))
            faces.append(list(f))
    pents = [f for f in faces if len(f) == 5]
    diag = sorted({tuple(sorted((f[k], f[(k+m) % 5]))) for f in pents for k in range(5) for m in (2, 3)})
    return E, ispent, pents, diag


def stats(T, E, ispent, pents, diag):
    ad = np.array([abs(T[i]-T[j]) for i, j in E])
    s7 = ad[~ispent].mean() - ad[ispent].mean()
    s2 = -np.mean([np.mean([abs(T[f[k]]-T[f[(k+1) % 5]]) for k in range(5)]) for f in pents])
    s3 = -np.mean([abs(T[i]-T[j]) for i, j in diag])
    return np.array([s2, s3, s7])


d = np.loadtxt(os.path.join(DATA, "a5_nodes.txt"))
ra, dec = np.radians(d[:, 0]), np.radians(d[:, 1])
V = np.array([[math.cos(b)*math.cos(a), math.cos(b)*math.sin(a), math.sin(b)] for a, b in zip(ra, dec)])

# 鏡像：經 xy 平面反射（z → −z）；只讀取，不改檔
Vm = V.copy(); Vm[:, 2] *= -1.0
print(f"原網絡 vs 鏡像：逐點最近角距 min={min(ang(a, b) for a in V for b in Vm):.4f}° "
      f"（>0 ⟹ 兩者不同天空位置）")

E, ispent, pents, diag = build_net(V)
Em, ispent_m, pents_m, diag_m = build_net(Vm)
# 鏡像之邊索引與原網絡同構（同一編號），故 (E, diag) 索引可共用
print(f"原: E={len(E)} 五邊形邊={ispent.sum()} | 鏡像: E={len(Em)} 五邊形邊={ispent_m.sum()} "
      f"same_idx={E == Em}")

# 觀測
m = hp.read_map(os.path.join(P14, "smica2.fits"), field=0, verbose=False)
sig = np.radians(SIGMA)/(2*np.sqrt(2*np.log(2)))
m = hp.remove_dipole(hp.smoothing(m, sigma=sig))
M = hp.ud_grade(m, NS)*1e6
del m


def pix(Vset):
    """⚠️ Planck 圖係 GALACTIC：必須先由 ICRS 向量轉 galactic，唔可以直接用 RA/Dec。"""
    ra = np.degrees(np.arctan2(Vset[:, 1], Vset[:, 0])) % 360
    dec = np.degrees(np.arcsin(np.clip(Vset[:, 2], -1, 1)))
    g = SkyCoord(ra=ra*u.deg, dec=dec*u.deg, frame='icrs').galactic
    return hp.ang2pix(NS, g.l.deg, g.b.deg, lonlat=True)


To = M[pix(V)]
Tm = M[pix(Vm)]
so = stats(To, E, ispent, pents, diag)
sm = stats(Tm, E, ispent, pents, diag)
D_obs = so - sm
print(f"\n觀測: 原 S2 {so[0]:+.2f} S3 {so[1]:+.2f} S7 {so[2]:+.2f}")
print(f"      鏡像 S2 {sm[0]:+.2f} S3 {sm[1]:+.2f} S7 {sm[2]:+.2f}")
print(f"      差 D = S2 {D_obs[0]:+.2f} | S3 {D_obs[1]:+.2f} | S7 {D_obs[2]:+.2f} μK")

# GRF null：120 節點（原 60 + 鏡像 60）聯合協方差
P = np.vstack([V, Vm])
n = 120
Dm = np.array([[ang(P[i], P[j]) for j in range(n)] for i in range(n)])
np.fill_diagonal(Dm, 0.0)
x = np.cos(np.radians(Dm))
cl = hp.anafast(M, lmax=3*NS-1)
lmax = len(cl)-1
C = np.zeros((n, n))
P2 = np.ones_like(x); C += (2*0+1)/(4*math.pi)*cl[0]*P2
P1 = x;               C += (2*1+1)/(4*math.pi)*cl[1]*P1
for l in range(2, lmax+1):
    Pl = ((2*l-1)*x*P1 - (l-1)*P2)/l
    C += (2*l+1)/(4*math.pi)*cl[l]*Pl
    P2, P1 = P1, Pl
C = (C+C.T)/2 + np.eye(n)*1e-12
print(f"協方差 sanity: sqrt(C_ii) = {np.sqrt(np.diag(C)).mean():.2f} (map rms {M.std():.2f})")

draws = rng.multivariate_normal(np.zeros(n), C, size=NMC)
idx_o, idx_m = slice(0, 60), slice(60, 120)
ad_all = np.abs(draws[:, [i for i, j in E]] - draws[:, [j for i, j in E]])   # (NMC,120)
s7_o = ad_all[:, ~ispent].mean(1) - ad_all[:, ispent].mean(1)
pent_idx = np.array([[f[k] for k in range(5)] for f in pents])
dg_i = np.array([i for i, j in diag]); dg_j = np.array([j for i, j in diag])


def stats_from(Tb):
    v = Tb[:, pent_idx]
    s2 = -np.abs(v - np.roll(v, -1, axis=2)).mean(axis=(1, 2))
    s3 = -np.abs(Tb[:, dg_i] - Tb[:, dg_j]).mean(1)
    ad = np.abs(Tb[:, [i for i, j in E]] - Tb[:, [j for i, j in E]])
    s7 = ad[:, ~ispent].mean(1) - ad[:, ispent].mean(1)
    return np.stack([s2, s3, s7], axis=1)


so_d = stats_from(draws[:, :60])
sm_d = stats_from(draws[:, 60:])
D_null = so_d - sm_d
print(f"\nGRF null（{NMC}）D: " + " | ".join(
    f"S{k+2} {D_null[:,k].mean():+.2f}±{D_null[:,k].std():.2f}" for k in range(3)))
z = (D_obs - D_null.mean(0))/D_null.std(0)
print(f"⟹ z(D): S2 {z[0]:+.2f} | S3 {z[1]:+.2f} | S7 {z[2]:+.2f}")
C2 = np.cov(D_null[:, :2].T); Ci = np.linalg.inv(C2)
dM = float(np.sqrt((D_obs[:2]-D_null[:, :2].mean(0)) @ Ci @ (D_obs[:2]-D_null[:, :2].mean(0))))
p2 = chi2.sf(dM**2, 2)
print(f"   2D 聯合（S2,S3 之差）: d_M={dM:.3f} p={p2:.4f} z={float(np.sqrt(chi2.isf(p2,1))):.2f}σ")

lines = ["# 88 — IDCM 獨有預言：手性鏡像檢驗", "",
         "判準：ΛCDM（各向同性 GRF）⟹ E[S7(原) − S7(鏡像)] = 0；IDCM 手性 ⟹ ≠ 0", "",
         f"觀測: 原 S2 {so[0]:+.2f} S3 {so[1]:+.2f} S7 {so[2]:+.2f}", 
         f"      鏡像 S2 {sm[0]:+.2f} S3 {sm[1]:+.2f} S7 {sm[2]:+.2f}",
         f"      D = {D_obs.round(2).tolist()}", "",
         f"GRF null D: {D_null.mean(0).round(2).tolist()} ± {D_null.std(0).round(2).tolist()}",
         f"z(D): {z.round(2).tolist()}；2D 聯合 {float(np.sqrt(chi2.isf(p2,1))):.2f}σ"]
open(os.path.join(DATA, "chirality_mirror.txt"), "w").write("\n".join(lines)+"\n")
print("\nwrote data/chirality_mirror.txt")