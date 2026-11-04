#!/usr/bin/env python3
"""
53 — 四地圖交叉驗證：2.6σ 信號係 CMB 還是 SMICA 算法 artifact？
================================================================
Planck PR3 提供 4 個獨立分量分離：Commander / SMICA / SEVEM / NILC。
若 RID 阻挫統計在 4 個地圖都出現 → 穩健；只在 SMICA → 算法 artifact。

同時報告 Planck 官方 common mask (COM_Mask_CMB-common-Mask-Int_2048_R3.00) 對
60 節點之覆蓋率。
"""
import math, os, gc
import numpy as np
import healpy as hp
from astropy.coordinates import SkyCoord
import astropy.units as u
from collections import deque
from scipy.stats import ks_2samp

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))   # repo root
DATA = os.path.join(os.path.dirname(HERE), "data")
rng = np.random.default_rng(4242)

MAPS = {
    "Commander": os.path.join(BASE, "main_problems/p14_global_routing_table/data/planck_pr3/commander.fits"),
    "SMICA": os.path.join(BASE, "main_problems/p14_global_routing_table/data/planck_pr3/smica2.fits"),
    "SEVEM": os.path.join(BASE, "main_problems/p14_global_routing_table/data/planck_pr3/sevem.fits"),
    "NILC": os.path.join(BASE, "main_problems/p14_global_routing_table/data/planck_pr3/nilc.fits"),
}
MASK = os.path.join(BASE, "open_problems_fresh/o27_node47_foreground/data/COM_Mask_CMB-common-Mask-Int_2048_R3.00.fits")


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
print(f"60 節點 Galactic b: min={gal.b.deg.min():.1f}°, |b|<20° 者 {int((np.abs(gal.b.deg)<20).sum())} 個")


MK = hp.read_map(MASK, verbose=False) if os.path.exists(MASK) else None


def clean_edges(verbose=False):
    """只保留兩端 mask > 0.9 之邊"""
    if MK is None:
        return None
    ns = hp.get_nside(MK)
    cv = MK[hp.ang2pix(ns, gal.l.deg, gal.b.deg, lonlat=True)]
    Ec = [(i, j) for i, j in E if cv[i] > 0.9 and cv[j] > 0.9]
    ncl = int((cv > 0.9).sum())
    if verbose:
        print(f"  乾淨節點 {ncl}/60; 乾淨邊 {len(Ec)}/{len(E)}; 其中阻挫 {sum(1 for i,j in Ec if col[i]==col[j])}")
    return Ec, ncl


def analyse(name, path):
    m = hp.read_map(path, field=0, verbose=False)
    nside = hp.get_nside(m)
    pix = hp.ang2pix(nside, gal.l.deg, gal.b.deg, lonlat=True)
    sig = np.radians(4.17)/(2*np.sqrt(2*np.log(2)))
    ms = hp.remove_dipole(hp.smoothing(m, sigma=sig))
    del m; gc.collect()
    T = ms[pix]*1e6
    del ms; gc.collect()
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
    out = dict(name=name, nside=nside, node0=T[0], Tstd=T.std(), mfr=fr.mean(), mnm=nm.mean(),
               diff=dv, p=(np.sum(null >= dv)+1)/401, z=(dv-null.mean())/null.std(),
               ksp=ks_2samp(fr, nm).pvalue)
    if MK is not None:
        cv = MK[hp.ang2pix(hp.get_nside(MK), gal.l.deg, gal.b.deg, lonlat=True)]
        Ec = [(i, j) for i, j in E if cv[i] > 0.9 and cv[j] > 0.9]
        if len(Ec) >= 20:
            f2 = np.array([abs(T[i]-T[j]) for i, j in Ec if col[i] == col[j]])
            n2 = np.array([abs(T[i]-T[j]) for i, j in Ec if col[i] != col[j]])
            if len(f2) >= 3 and len(n2) >= 3:
                out["clean_diff"] = n2.mean()-f2.mean()
                out["clean_nE"] = len(Ec)
                out["clean_nfr"] = len(f2)
    return out


rows = []
print(f"\n{'地圖':>10} | {'nside':>5} | {'node0':>8} | {'T std':>7} | {'ΔT阻挫':>7} | {'ΔT正常':>7} | {'Δ':>7} | {'p':>7} | {'z':>6} | KS p")
for name, path in MAPS.items():
    if not os.path.exists(path):
        print(f"{name:>10} | 檔案缺失")
        continue
    r = analyse(name, path)
    rows.append(r)
    cd = f"{r['clean_diff']:+9.2f} | {r.get('clean_nE',0):6d}" if 'clean_diff' in r else "     n/a |    n/a"
    print(f"{r['name']:>10} | {r['node0']:8.2f} | {r['diff']:+9.2f} | {r['p']:7.4f} | {r['z']:+6.2f} | {cd}")

if len(rows) >= 2:
    diffs = np.array([r['diff'] for r in rows])
    ps = np.array([r['p'] for r in rows])
    print(f"\n四地圖 Δ: mean {diffs.mean():+.2f} ± {diffs.std():.2f}, range {diffs.min():+.2f}..{diffs.max():+.2f}")
    print(f"p 值: {[round(float(x),4) for x in ps]}; 全部 <0.05: {bool((ps<0.05).all())}; "
          f"全部 <0.01: {bool((ps<0.01).all())}")
    print(f"符號一致 (全部 Δ>0): {bool((diffs>0).all())}")

# mask 覆蓋
if os.path.exists(MASK):
    mk = hp.read_map(MASK, verbose=False)
    nside_m = hp.get_nside(mk)
    pixm = hp.ang2pix(nside_m, gal.l.deg, gal.b.deg, lonlat=True)
    cov = mk[pixm]
    print(f"\n官方 common mask: fsky={mk.mean():.3f}; 60 節點中被遮罩 {int((cov<0.5).sum())} 個")
    print(f"  冷斑節點0 mask={cov[0]:.3f}; Galactic |b|>20° 節點 mask 平均={cov[np.abs(gal.b.deg)>20].mean():.3f}")

lines = ["# 53 — 四地圖交叉驗證（Planck PR3: Commander/SMICA/SEVEM/NILC）",
         f"RID: E={len(E)}, 阻挫={nfr}", "",
         "| 地圖 | node0 (μK) | Δ(全天空) | p | z | Δ(乾淨邊) | 阻挫/E |",
         "|:--|:--|:--|:--|:--|:--|:--|"]
lines += [f"| {r['name']} | {r['node0']:.2f} | {r['diff']:+.2f} | {r['p']:.4f} | {r['z']:+.2f} | "
          + (f"{r['clean_diff']:+.2f} | {r.get('clean_nfr',0)}/{r.get('clean_nE',0)} |" if 'clean_diff' in r else "n/a | n/a |")
          for r in rows]
if len(rows) >= 2:
    lines += ["", f"Δ: {diffs.mean():+.2f}±{diffs.std():.2f} ({diffs.min():+.2f}..{diffs.max():+.2f}); "
                  f"全部 p<0.05 = {bool((ps<0.05).all())}; 全部 p<0.01 = {bool((ps<0.01).all())}"]
if os.path.exists(MASK):
    lines += [f"官方 mask fsky={mk.mean():.3f}; 節點被遮罩 {int((cov<0.5).sum())}/60"]
with open(os.path.join(DATA, "four_map_crosscheck.txt"), "w") as f:
    f.write("\n".join(lines)+"\n")
print("\nwrote data/four_map_crosscheck.txt")