#!/usr/bin/env python3
"""
57 — 圖拉普拉斯譜檢驗（協方差欠定之替代）
=============================================
60 節點協方差 = 1770 參數 > 60 樣本 ⟹ 欠定。改用圖拉普拉斯譜（60 個模式）：

  L = D - A (RID 圖, 4-regular)
  T_i = Σ_k c_k φ_k(i)   （φ_k = L 之本徵向量）
  檢驗: 低 k（圖低頻/平滑）vs 高 k（圖高頻/鋸齒）之功率分佈

若 IDCM 圖像成立（圖結構約束溫度場），預期低頻功率集中；
null = 打亂 60 節點溫度（保持圖）。
"""
import math, os
import numpy as np
import healpy as hp
from astropy.coordinates import SkyCoord
import astropy.units as u
from collections import deque
from scipy.stats import ks_2samp

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
DATA = os.path.join(os.path.dirname(HERE), "data")
rng = np.random.default_rng(570)


def ang(a, b):
    return math.degrees(math.acos(max(-1.0, min(1.0, float(np.dot(a, b))))))


d = np.loadtxt(os.path.join(DATA, "a5_nodes.txt"))
ra, dec = np.radians(d[:, 0]), np.radians(d[:, 1])
V = np.array([[math.cos(b)*math.cos(a), math.cos(b)*math.sin(a), math.sin(b)] for a, b in zip(ra, dec)])
Dm = np.array([[ang(V[i], V[j]) for j in range(60)] for i in range(60)])
np.fill_diagonal(Dm, 999)
E = [(i, j) for i in range(60) for j in range(i+1, 60) if Dm[i, j] <= 28.0]
A = np.zeros((60, 60))
for i, j in E:
    A[i, j] = A[j, i] = 1
L = np.diag(A.sum(1)) - A
ev, evec = np.linalg.eigh(L)
print(f"RID 圖拉普拉斯: 60 節點, {len(E)} 邊")
print(f"本徵值: λ_min={ev[0]:.6f}, λ_1..λ_6={np.round(ev[1:6],4)}, λ_max={ev[-1]:.4f}")
print(f"代數連通度 λ_1 = {ev[1]:.6f} (>0 ⟹ 連通)")

# 節點溫度
smica = os.path.join(BASE, "main_problems/p14_global_routing_table/data/planck_pr3/smica2.fits")
m = hp.read_map(smica, field=0, verbose=False)
nside = hp.get_nside(m)
sig = np.radians(4.17)/(2*np.sqrt(2*np.log(2)))
ms = hp.remove_dipole(hp.smoothing(m, sigma=sig))
del m
gal = SkyCoord(ra=d[:, 0]*u.deg, dec=d[:, 1]*u.deg, frame='icrs').galactic
T = ms[hp.ang2pix(nside, gal.l.deg, gal.b.deg, lonlat=True)]*1e6
print(f"節點 T: mean={T.mean():.2f}, std={T.std():.2f} μK")

c = evec.T @ (T - T.mean())        # 圖頻域係數
P = c**2
print(f"\n圖頻譜功率（前 10 模式）: {np.round(P[:10], 1)}")
lowP = P[:20].sum(); hiP = P[20:].sum()
print(f"低頻 (k<20) 功率 {lowP:.1f}; 高頻 (k≥20) {hiP:.1f}; 比 = {lowP/hiP:.3f}")
# 頻譜傾斜
k = np.arange(len(P))
mask = P > 0
slope = np.polyfit(np.log(k[mask][1:]), np.log(P[mask][1:]), 1)[0]
print(f"功率譜斜率 d ln P / d ln k = {slope:.3f}")

# null：打亂 T
nlow, nslope = [], []
for _ in range(2000):
    Tp = rng.permutation(T)
    cp = evec.T @ (Tp - Tp.mean())
    pp = cp**2
    nlow.append(pp[:20].sum()/pp[20:].sum())
    m2 = pp > 0
    nslope.append(np.polyfit(np.log(k[m2][1:]), np.log(pp[m2][1:]), 1)[0])
nlow = np.array(nlow); nslope = np.array(nslope)
obs_ratio = lowP/hiP
p_ratio = (np.sum(nlow >= obs_ratio)+1)/2001
print(f"\nnull 低/高頻比: {nlow.mean():.3f}±{nlow.std():.3f}")
print(f"觀測 {obs_ratio:.3f} → p={p_ratio:.4f}, z={(obs_ratio-nlow.mean())/nlow.std():+.2f}")
print(f"null 斜率: {nslope.mean():+.3f}±{nslope.std():.3f}; 觀測 {slope:+.3f} → z={(slope-nslope.mean())/nslope.std():+.2f}")

lines = ["# 57 — 圖拉普拉斯譜檢驗（協方差欠定之替代）",
         f"RID: 60 節點 {len(E)} 邊; λ_1={ev[1]:.6f}, λ_max={ev[-1]:.4f}",
         f"節點 T: std={T.std():.2f} μK",
         f"低頻(k<20)/高頻 功率比: 觀測 {obs_ratio:.3f} vs null {nlow.mean():.3f}±{nlow.std():.3f} → p={p_ratio:.4f}, z={(obs_ratio-nlow.mean())/nlow.std():+.2f}",
         f"功率譜斜率: 觀測 {slope:+.3f} vs null {nslope.mean():+.3f}±{nslope.std():.3f} → z={(slope-nslope.mean())/nslope.std():+.2f}",
         "", "註: 60 節點協方差 1770 參數 > 60 樣本 ⟹ 協方差矩陣本身欠定，不可直接估計；圖譜為其低維投影"]
with open(os.path.join(DATA, "graph_laplacian_spectrum.txt"), "w") as f:
    f.write("\n".join(lines)+"\n")
print("\nwrote data/graph_laplacian_spectrum.txt")