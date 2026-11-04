#!/usr/bin/env python3
"""
70 — 著色無關統計量之聯合（根依賴修正後之真實結果）
======================================================
O182 批評證實後（scripts/69）:
  S1（邊阻挫）與 S5（域壁）依賴 BFS 根 → 30 個相異結果，分佈極寬
    S1 z: mean +0.24 ± 1.19, z>2 比例 3.3%
    S5 z: mean +0.11 ± 1.59, z>2 比例 16.7%
  ⟹ 兩者不穩健，不得使用

本 script 只用**著色無關**統計量:
  S2 = 五邊形面內邊平均 |ΔT|（僅溫度差）
  S3 = 五邊形對角線平均 |ΔT|（僅溫度差）
  S4 = 四邊形對角線（√2 對照）
重算 2D/3D 聯合 + 五數據集。
"""
import math, os
import numpy as np
import healpy as hp
from astropy.coordinates import SkyCoord
import astropy.units as u
from collections import Counter
import networkx as nx
from scipy.stats import chi2

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
DATA = os.path.join(os.path.dirname(HERE), "data")
EXT = os.path.join(DATA, "external")
rng = np.random.default_rng(700)
SIGMA = 2.0


def ang(a, b):
    return math.degrees(math.acos(max(-1.0, min(1.0, float(np.dot(a, b))))))


d = np.loadtxt(os.path.join(DATA, "a5_nodes.txt"))
ra, dec = np.radians(d[:, 0]), np.radians(d[:, 1])
V = np.array([[math.cos(b)*math.cos(a), math.cos(b)*math.sin(a), math.sin(b)] for a, b in zip(ra, dec)])
Dm = np.array([[ang(V[i], V[j]) for j in range(60)] for i in range(60)])
np.fill_diagonal(Dm, 999)
E = [(i, j) for i in range(60) for j in range(i+1, 60) if Dm[i, j] <= 28.0]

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
print(f"五邊形 {len(pents)} 面, 對角線 {len(dp)}; 四邊形 {len(quads)} 面, 對角線 {len(dq)}")
print("（以下統計量全部不涉及著色 ⟹ 根無關）")

gal = SkyCoord(ra=d[:, 0]*u.deg, dec=d[:, 1]*u.deg, frame='icrs').galactic
sig = np.radians(SIGMA)/(2*np.sqrt(2*np.log(2)))
PL = {"Commander": "commander.fits", "SMICA": "smica2.fits", "SEVEM": "sevem.fits", "NILC": "nilc.fits"}


def load(path):
    m = hp.read_map(path, field=0, verbose=False)
    ns = hp.get_nside(m)
    m_s = hp.remove_dipole(hp.smoothing(m, sigma=sig))
    del m
    return ns, m_s, (1e3 if 'wmap' in os.path.basename(path).lower() else 1e6)


def sample(m_s, ns, vecs, sc):
    ra_ = np.degrees(np.arctan2(vecs[:, 1], vecs[:, 0])) % 360
    dec_ = np.degrees(np.arcsin(np.clip(vecs[:, 2], -1, 1)))
    g = SkyCoord(ra=ra_*u.deg, dec=dec_*u.deg, frame='icrs').galactic
    return m_s[hp.ang2pix(ns, g.l.deg, g.b.deg, lonlat=True)]*sc


def stats(T0):
    s2 = -np.mean([np.mean([abs(T0[f[k]]-T0[f[(k+1) % 5]]) for k in range(5)]) for f in pents])
    s3 = -np.mean([abs(T0[i]-T0[j]) for i, j in dp])
    s4 = -np.mean([abs(T0[i]-T0[j]) for i, j in dq])
    return np.array([s2, s3, s4])


Tsets = {}
for k, f in PL.items():
    p = os.path.join(BASE, "main_problems/p14_global_routing_table/data/planck_pr3", f)
    if os.path.exists(p):
        Tsets[k] = p
wmp = os.path.join(EXT, "wmap_ilc_9yr_v5.fits")
if os.path.exists(wmp):
    Tsets["WMAP"] = wmp

print(f"\n[A] 著色無關統計量（σ={SIGMA}°，五數據集）")
print(f"{'數據':>10} | {'S2 pent':>9} | {'S3 pdiag':>9} | {'S4 qdiag':>9}  |  z")
obs, nul = {}, {}
for n, p in Tsets.items():
    ns, m_s, sc = load(p)
    T0 = sample(m_s, ns, V, sc)
    o = stats(T0)
    nl = np.array([stats(rng.permutation(T0)) for _ in range(800)])
    obs[n] = o; nul[n] = nl
    z = (o-nl.mean(0))/nl.std(0)
    print(f"{n:>10} | {o[0]:+9.2f} | {o[1]:+9.2f} | {o[2]:+9.2f}  |  {np.round(z,2)}")
    del m_s

zs = np.array([(obs[n]-nul[n].mean(0))/nul[n].std(0) for n in Tsets])
print(f"\n五數據集 z: mean {np.round(zs.mean(0),2)} ± {np.round(zs.std(0),2)}")

if "SMICA" in Tsets:
    nl = nul["SMICA"]; o = obs["SMICA"]
    C = np.cov(nl.T)
    lbl = ["S2 pent", "S3 pdiag", "S4 qdiag"]
    print(f"\n[B] 相關矩陣（SMICA）")
    print("          " + "".join(f"{l:>10}" for l in lbl))
    for i in range(3):
        print(f"{lbl[i]:>9}" + "".join(f"{C[i,j]/math.sqrt(C[i,i]*C[j,j]):10.3f}" for j in range(3)))

    mu = nl.mean(0)
    print(f"\n[C] 聯合（著色無關）")
    for cb in [(0, 1), (0, 1, 2), (0,), (1,)]:
        idx = list(cb)
        if len(idx) == 1:
            zz = (o[idx[0]]-mu[idx[0]])/np.sqrt(C[idx[0], idx[0]])
            print(f"  {lbl[idx[0]]:>10}: z={zz:+.2f}σ")
            continue
        Cs = C[np.ix_(idx, idx)]; Cis = np.linalg.inv(Cs)
        dM = float(np.sqrt((o[idx]-mu[idx]) @ Cis @ (o[idx]-mu[idx])))
        p = chi2.sf(dM**2, len(idx))
        print(f"  {str([lbl[i] for i in idx]):40s} d_M={dM:6.3f} p={p:.6f} z={float(np.sqrt(chi2.isf(p,1))):5.2f}σ")

    # 多重比較（σ 7 × 統計量 3 × 面型 2）
    Cs = C[np.ix_([0, 1], [0, 1])]; Cis = np.linalg.inv(Cs)
    dM2 = float(np.sqrt((o[[0, 1]]-mu[[0, 1]]) @ Cis @ (o[[0, 1]]-mu[[0, 1]])))
    p2 = chi2.sf(dM2**2, 2)
    print(f"\n[D] S2+S3 聯合: p={p2:.6f}; Bonferroni(42)={min(1,p2*42):.4f}")

    lines = ["# 70 — 著色無關統計量（根依賴修正後）",
             "O182 證實 S1/S5 依賴 BFS 根 ⟹ 只用著色無關統計量", "",
             "| 數據 | S2 pent | S3 pdiag | S4 qdiag |", "|:--|:--|:--|:--|"]
    lines += [f"| {n} | " + " | ".join(f"{obs[n][i]:+.2f}" for i in range(3)) + " |" for n in Tsets]
    lines += ["", f"五數據集 z: {np.round(zs.mean(0),2)} ± {np.round(zs.std(0),2)}",
              f"S2+S3 聯合: d_M={dM2:.3f}, p={p2:.6f}, z={float(np.sqrt(chi2.isf(p2,1))):.2f}σ, Bonferroni(42)={min(1,p2*42):.4f}"]
    with open(os.path.join(DATA, "coloring_free_stats.txt"), "w") as f:
        f.write("\n".join(lines)+"\n")
    print("\nwrote data/coloring_free_stats.txt")