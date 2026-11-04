#!/usr/bin/env python3
"""
56 — 偏振檢驗（Planck IQU → 偏振強度 |P|）
=============================================
偏振訊號比溫度弱 ~100×，E/B 分解需 spin-2 Wigner d（healpy 無直接函數）。
本 script 用座標無關之標量 |P| = √(Q²+U²) 作節點統計，並誠實標註限制：
  - |P| 含 E-mode + 噪聲，非純 CMB 偏振
  - 需噪聲加權才能真正檢驗；簡化版只能給上界
"""
import math, os
import numpy as np
import healpy as hp
from astropy.coordinates import SkyCoord
import astropy.units as u
from collections import deque

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
DATA = os.path.join(os.path.dirname(HERE), "data")
rng = np.random.default_rng(6060)


def ang(a, b):
    return math.degrees(math.acos(max(-1.0, min(1.0, float(np.dot(a, b))))))


d = np.loadtxt(os.path.join(DATA, "a5_nodes.txt"))
ra, dec = np.radians(d[:, 0]), np.radians(d[:, 1])
V = np.array([[math.cos(b)*math.cos(a), math.cos(b)*math.sin(a), math.sin(b)] for a, b in zip(ra, dec)])
D = np.array([[ang(V[i], V[j]) for j in range(60)] for i in range(60)])
np.fill_diagonal(D, 999)
E = [(i, j) for i in range(60) for j in range(i+1, 60) if D[i, j] <= 28.0]
adj = {i: set() for i in range(60)}
for i, j in E:
    adj[i].add(j); adj[j].add(i)
col = np.full(60, -1, int); col[0] = 0; q = deque([0])
while q:
    i = q.popleft()
    for j in adj[i]:
        if col[j] < 0:
            col[j] = 1-col[i]; q.append(j)
nfr = sum(1 for i, j in E if col[i] == col[j])

gal = SkyCoord(ra=d[:, 0]*u.deg, dec=d[:, 1]*u.deg, frame='icrs').galactic
IQU = os.path.join(BASE, "open_problems_fresh/o26_node57_region/data/smica_iqu_2048.fits")
sig = np.radians(4.17)/(2*np.sqrt(2*np.log(2)))

mQ = hp.read_map(IQU, field=1, verbose=False)
mU = hp.read_map(IQU, field=2, verbose=False)
nside = hp.get_nside(mQ)
P = np.sqrt(mQ**2 + mU**2)
del mQ, mU
Ps = hp.smoothing(P, sigma=sig)
pix = hp.ang2pix(nside, gal.l.deg, gal.b.deg, lonlat=True)
T = Ps[pix]*1e6
print(f"偏振 |P|: nside={nside}, 全天空 std={P.std()*1e6:.3f} μK, 節點 std={T.std():.3f} μK")
print(f"RID: E={len(E)}, 阻挫={nfr}")

fr = np.array([abs(T[i]-T[j]) for i, j in E if col[i] == col[j]])
nm = np.array([abs(T[i]-T[j]) for i, j in E if col[i] != col[j]])
dv = nm.mean()-fr.mean()
null = []
for _ in range(2000):
    Tp = rng.permutation(T)
    f2 = np.array([abs(Tp[i]-Tp[j]) for i, j in E if col[i] == col[j]])
    n2 = np.array([abs(Tp[i]-Tp[j]) for i, j in E if col[i] != col[j]])
    null.append(n2.mean()-f2.mean())
null = np.array(null)
p = (np.sum(null >= dv)+1)/2001
z = (dv-null.mean())/null.std()
print(f"\n|ΔP| 阻挫 {fr.mean():.4f} vs 正常 {nm.mean():.4f} → Δ={dv:+.4f} μK")
print(f"null {null.mean():+.4f}±{null.std():.4f}; p={p:.4f}; z={z:+.2f}")
print(f"訊號/噪聲比: Δ/null_std = {dv/null.std():.2f}")

# 對照：溫度通道（同流程）
mI = hp.read_map(IQU, field=0, verbose=False)
Tt = hp.smoothing(mI, sigma=sig)
del mI
Ti = Tt[pix]*1e6
fr_t = np.array([abs(Ti[i]-Ti[j]) for i, j in E if col[i] == col[j]])
nm_t = np.array([abs(Ti[i]-Ti[j]) for i, j in E if col[i] != col[j]])
print(f"\n[對照 溫度] Δ={nm_t.mean()-fr_t.mean():+.2f} μK (|P| 為其 {100*dv/(nm_t.mean()-fr_t.mean()):.2f}%)")

lines = ["# 56 — 偏振檢驗（|P| 標量）",
         f"Planck SMICA IQU nside={nside}; 4.17° FWHM",
         f"全天空 |P| std={P.std()*1e6:.3f} μK; 節點 std={T.std():.3f} μK",
         f"|ΔP| 阻挫 {fr.mean():.4f} vs 正常 {nm.mean():.4f} → Δ={dv:+.4f} μK",
         f"null {null.mean():+.4f}±{null.std():.4f}; p={p:.4f}; z={z:+.2f}",
         "",
         "限制: |P| 含 E-mode + 噪聲，非純 CMB 偏振；未做噪聲加權（NILC 偏振需半天空 mask）",
         f"對照: 溫度 Δ={nm_t.mean()-fr_t.mean():+.2f} μK; |P| 僅為其 {100*dv/(nm_t.mean()-fr_t.mean()):.2f}%"]
with open(os.path.join(DATA, "polarization_test.txt"), "w") as f:
    f.write("\n".join(lines)+"\n")
print("\nwrote data/polarization_test.txt")