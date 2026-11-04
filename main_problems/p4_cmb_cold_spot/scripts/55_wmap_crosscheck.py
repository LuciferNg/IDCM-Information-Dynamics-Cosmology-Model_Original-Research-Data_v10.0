#!/usr/bin/env python3
"""
55 — WMAP 9yr 獨立驗證（CMB-S4 取消後之替代路線）
==================================================
CMB-S4：2025-07-09 DOE/NSF 正式終止（官方聲明）。
替代：WMAP 9yr ILC（獨立衛星、全天空、低 ℓ 強項）— 與 Planck 完全獨立之數據與管線。

本 script:
  1. 讀 wmap_ilc_9yr_v5.fits（nside 512）
  2. 同流程（4.17° FWHM + remove_dipole）→ RID 節點採樣
  3. BFS 錨定統計 + 打亂溫度 null
  4. 對比 Planck 四地圖（+18.35±0.23）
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
EXT = os.path.join(DATA, "external")
rng = np.random.default_rng(777)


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
print(f"RID: E={len(E)}, 阻挫={nfr}, 冷{int((col==0).sum())}/熱{int((col==1).sum())}")

gal = SkyCoord(ra=d[:, 0]*u.deg, dec=d[:, 1]*u.deg, frame='icrs').galactic
sig = np.radians(4.17)/(2*np.sqrt(2*np.log(2)))


def run(path, name, conv_to_uK=True):
    m = hp.read_map(path, field=0, verbose=False)
    nside = hp.get_nside(m)
    if hp.get_nside(m) != 2048:
        pass
    pix = hp.ang2pix(nside, gal.l.deg, gal.b.deg, lonlat=True)
    ms = hp.remove_dipole(hp.smoothing(m, sigma=sig))
    del m
    # 單位: Planck 分量圖 K → μK (1e6); WMAP ILC v5 為 mK → μK (1e3)
    scale = 1e3 if 'wmap' in os.path.basename(path).lower() else 1e6
    T = ms[pix]*scale
    fr = np.array([abs(T[i]-T[j]) for i, j in E if col[i] == col[j]])
    nm = np.array([abs(T[i]-T[j]) for i, j in E if col[i] != col[j]])
    dv = nm.mean()-fr.mean()
    null = []
    for _ in range(400):
        Tp = rng.permutation(T)
        f2 = np.array([abs(Tp[i]-Tp[j]) for i, j in E if col[i] == col[j]])
        n2 = np.array([abs(Tp[i]-Tp[j]) for i, j in E if col[i] != col[j]])
        null.append(n2.mean()-f2.mean())
    null = np.array(null)
    return dict(name=name, nside=nside, node0=T[0], Tstd=T.std(), mfr=fr.mean(), mnm=nm.mean(),
                diff=dv, p=(np.sum(null >= dv)+1)/401, z=(dv-null.mean())/null.std(),
                ksp=ks_2samp(fr, nm).pvalue)


wmap = os.path.join(EXT, "wmap_ilc_9yr_v5.fits")
print(f"\n{'數據':>22} | {'nside':>5} | {'node0':>8} | {'T std':>7} | {'ΔT阻挫':>7} | {'ΔT正常':>7} | {'Δ':>7} | {'p':>7} | {'z':>6} | KS p")
rows = []
if os.path.exists(wmap):
    r = run(wmap, "WMAP 9yr ILC")
    rows.append(r)
    print(f"{r['name']:>22} | {r['nside']:5d} | {r['node0']:8.2f} | {r['Tstd']:7.2f} | {r['mfr']:7.2f} | "
          f"{r['mnm']:7.2f} | {r['diff']:+7.2f} | {r['p']:7.4f} | {r['z']:+6.2f} | {r['ksp']:.5f}")
else:
    print("WMAP 檔案缺失")

# Planck SMICA 對照（同 script 內重算，確保流程一致）
smica = os.path.join(BASE, "main_problems/p14_global_routing_table/data/planck_pr3/smica2.fits")
if os.path.exists(smica):
    r2 = run(smica, "Planck SMICA")
    rows.append(r2)
    print(f"{r2['name']:>22} | {r2['nside']:5d} | {r2['node0']:8.2f} | {r2['Tstd']:7.2f} | {r2['mfr']:7.2f} | "
          f"{r2['mnm']:7.2f} | {r2['diff']:+7.2f} | {r2['p']:7.4f} | {r2['z']:+6.2f} | {r2['ksp']:.5f}")

if len(rows) == 2:
    a, b = rows
    print(f"\nWMAP vs Planck: Δ 差 {abs(a['diff']-b['diff']):.2f} μK "
          f"({100*abs(a['diff']-b['diff'])/b['diff']:.1f}%); 兩者皆 p<0.05: {bool(a['p']<0.05 and b['p']<0.05)}")

lines = ["# 55 — WMAP 9yr 獨立驗證（CMB-S4 取消後替代）",
         "CMB-S4: 2025-07-09 DOE/NSF 正式終止",
         "WMAP 9yr ILC: nside 512, 25,174,080 B (獨立衛星/管線)",
         f"RID: E={len(E)}, 阻挫={nfr}", "",
         "| 數據 | nside | node0 (μK) | T std | ΔT阻挫 | ΔT正常 | Δ | p | z | KS p |",
         "|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|"]
lines += [f"| {r['name']} | {r['nside']} | {r['node0']:.2f} | {r['Tstd']:.2f} | {r['mfr']:.2f} | {r['mnm']:.2f} | "
          f"{r['diff']:+.2f} | {r['p']:.4f} | {r['z']:+.2f} | {r['ksp']:.5f} |" for r in rows]
with open(os.path.join(DATA, "wmap_crosscheck.txt"), "w") as f:
    f.write("\n".join(lines)+"\n")
print("\nwrote data/wmap_crosscheck.txt")