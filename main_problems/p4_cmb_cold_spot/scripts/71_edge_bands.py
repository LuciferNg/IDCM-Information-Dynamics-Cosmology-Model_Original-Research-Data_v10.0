#!/usr/bin/env python3
"""
71 — 邊長兩筒對比：五邊形邊 vs 其他邊（著色無關）
====================================================
O182/scripts 確認: 120 條邊分兩筒
  高筒 26.1664° × 60 條 = 五邊形邊（12 個五邊形 × 5）
  低筒 26.0914° × 60 條 = 其餘（三角形/四邊形專屬邊）

檢驗（純幾何分類，完全不涉著色 ⟹ 根無關）:
  S7 = mean|ΔT|(低筒) − mean|ΔT|(高筒)
  預言：若 φ 系（五邊形邊）有結構，則高筒 |ΔT| 應與低筒不同

附帶：面心溫度（62 個：20Δ+30□+12⬠）vs 頂點溫度之對比。
"""
import math, os
import numpy as np
import healpy as hp
from astropy.coordinates import SkyCoord
import astropy.units as u
import networkx as nx
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
DATA = os.path.join(os.path.dirname(HERE), "data")
EXT = os.path.join(DATA, "external")
rng = np.random.default_rng(710)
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
print(f"邊 {len(E)}: 低筒 {int(low.sum())} 條 (mean {lens[low].mean():.6f}°), "
      f"高筒 {int((~low).sum())} 條 (mean {lens[~low].mean():.6f}°)")

# 高筒 = 五邊形邊？驗證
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
pent_edges = set()
for f in pents:
    for k in range(5):
        pent_edges.add(tuple(sorted((f[k], f[(k+1) % 5]))))
is_pent = np.array([tuple(sorted(e)) in pent_edges for e in E])
print(f"五邊形邊 {int(is_pent.sum())} 條; 與高筒重合: {np.array_equal(is_pent, ~low)}")
print(f"  （高筒 = 五邊形邊: {bool(np.array_equal(is_pent, ~low))}）")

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


Tsets = {}
for k, f in PL.items():
    p = os.path.join(BASE, "main_problems/p14_global_routing_table/data/planck_pr3", f)
    if os.path.exists(p):
        Tsets[k] = p
wmp = os.path.join(EXT, "wmap_ilc_9yr_v5.fits")
if os.path.exists(wmp):
    Tsets["WMAP"] = wmp

print(f"\n[A] S7 = mean|ΔT|(低筒) − mean|ΔT|(高筒)   [σ={SIGMA}°]")
print(f"{'數據':>10} | {'低筒|ΔT|':>9} | {'高筒|ΔT|':>9} | {'S7':>8} | {'p':>7} | {'z':>6}")
rows = []
for n, p in Tsets.items():
    ns, m_s, sc = load(p)
    T0 = Tof(m_s, ns, V, sc)
    ad = np.array([abs(T0[i]-T0[j]) for i, j in E])
    s7 = ad[low].mean() - ad[~low].mean()
    nl = []
    for _ in range(1500):
        Tp = rng.permutation(T0)
        a2 = np.array([abs(Tp[i]-Tp[j]) for i, j in E])
        nl.append(a2[low].mean() - a2[~low].mean())
    nl = np.array(nl)
    pv = (np.sum(np.abs(nl-nl.mean()) >= abs(s7-nl.mean()))+1)/1501
    z = (s7-nl.mean())/nl.std()
    rows.append((n, ad[low].mean(), ad[~low].mean(), s7, pv, z))
    print(f"{n:>10} | {ad[low].mean():9.2f} | {ad[~low].mean():9.2f} | {s7:+8.2f} | {pv:7.4f} | {z:+6.2f}")
    del m_s

zs = np.array([r[5] for r in rows])
print(f"\n五數據集 S7 z: {zs.mean():+.2f} ± {zs.std():.2f}")

# 面心溫度對比
print(f"\n[B] 面心溫度（62 個：20Δ+30□+12⬠）")
cents = []
for f in faces:
    c = np.mean([V[k] for k in f], axis=0); cents.append(c/np.linalg.norm(c))
cents = np.array(cents)
kind = np.array([len(f) for f in faces])

ns, m_s, sc = load(Tsets["SMICA"])
Tc = Tof(m_s, ns, cents, sc)
for k in (3, 4, 5):
    sel = kind == k
    print(f"  {k}-面 (n={int(sel.sum())}): T mean {Tc[sel].mean():8.2f} ± {Tc[sel].std():6.2f}")

lines = ["# 71 — 邊長兩筒 + 面心溫度（著色無關）",
         f"低筒 {int(low.sum())} (26.0914°), 高筒 {int((~low).sum())} (26.1664°)",
         f"高筒 ≡ 五邊形邊: {bool(np.array_equal(is_pent, ~low))}",
         "", "| 數據 | 低筒 |ΔT| | 高筒 |ΔT| | S7 | p | z |", "|:--|:--|:--|:--|:--|:--|"]
lines += [f"| {r[0]} | {r[1]:.2f} | {r[2]:.2f} | {r[3]:+.2f} | {r[4]:.4f} | {r[5]:+.2f} |" for r in rows]
lines += ["", f"五數據集 S7 z: {zs.mean():+.2f}±{zs.std():.2f}"]
with open(os.path.join(DATA, "edge_band_test.txt"), "w") as f:
    f.write("\n".join(lines)+"\n")
print("\nwrote data/edge_band_test.txt")