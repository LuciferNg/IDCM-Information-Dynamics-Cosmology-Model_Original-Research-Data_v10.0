#!/usr/bin/env python3
"""
51 — 低 ℓ 帶通重測：ℓ ≤ 44 = 2N_d（IDCM 核心尺度）
====================================================
冷斑係大尺度（~4.17° ≈ ℓ 43），全譜 (ℓ 到 2500) 可能稀釋信號。
本 script: 對 SMICA 做低通 ℓ≤L，L ∈ {10, 20, 30, 44, 64, 100, 2500(全譜)}
重測 RID (chiral orbit) 之 BFS 錨定統計 + 打亂溫度 null。
"""
import math, os
import numpy as np
import healpy as hp
from astropy.coordinates import SkyCoord
import astropy.units as u
from collections import deque
from scipy.stats import ks_2samp

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(os.path.dirname(HERE), "data")
rng = np.random.default_rng(3131)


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
print(f"RID 圖: E={len(E)}, 阻挫={sum(1 for i,j in E if col[i]==col[j])}")

m = hp.read_map(os.environ.get('SMICA_MAP', '/tmp/smica2.fits'), field=0)
nside = hp.get_nside(m)
LMAX = 2500
alm = hp.map2alm(m, lmax=LMAX)
gal = SkyCoord(ra=d[:, 0]*u.deg, dec=d[:, 1]*u.deg, frame='icrs').galactic
pix = hp.ang2pix(nside, gal.l.deg, gal.b.deg, lonlat=True)


def band_map(L):
    a = alm.copy()
    for l in range(L+1, LMAX+1):
        idx = hp.Alm.getidx(LMAX, l, np.arange(l+1))
        a[idx] = 0
    mp = hp.alm2map(a, nside, lmax=LMAX, verbose=False)
    return hp.remove_dipole(hp.smoothing(mp, sigma=np.radians(4.17)/(2*np.sqrt(2*np.log(2)))))


def test(L, nperm=300):
    mp = band_map(L)
    T = mp[pix]*1e6
    fr = np.array([abs(T[i]-T[j]) for i, j in E if col[i] == col[j]])
    nm = np.array([abs(T[i]-T[j]) for i, j in E if col[i] != col[j]])
    dv = nm.mean() - fr.mean()
    null = []
    for _ in range(nperm):
        Tp = rng.permutation(T)
        f2 = np.array([abs(Tp[i]-Tp[j]) for i, j in E if col[i] == col[j]])
        n2 = np.array([abs(Tp[i]-Tp[j]) for i, j in E if col[i] != col[j]])
        null.append(n2.mean()-f2.mean())
    null = np.array(null)
    return dict(L=L, Tstd=T.std(), node0=T[0], mfr=fr.mean(), mnm=nm.mean(), diff=dv,
                p=(np.sum(null >= dv)+1)/(nperm+1), z=(dv-null.mean())/null.std(),
                ksp=ks_2samp(fr, nm).pvalue)


print(f"\n{'ℓ_max':>6} | {'T std':>7} | {'node0':>8} | {'ΔT阻挫':>7} | {'ΔT正常':>7} | {'Δ':>7} | {'p':>7} | {'z':>6} | KS p")
rows = []
for L in (10, 20, 30, 44, 64, 100, LMAX):
    r = test(L)
    rows.append(r)
    print(f"{r['L']:6d} | {r['Tstd']:7.2f} | {r['node0']:8.2f} | {r['mfr']:7.2f} | {r['mnm']:7.2f} | "
          f"{r['diff']:+7.2f} | {r['p']:7.4f} | {r['z']:+6.2f} | {r['ksp']:.5f}")

best = max(rows, key=lambda r: r['diff'])
print(f"\n最大 Δ @ ℓ≤{best['L']} (Δ={best['diff']:+.2f}, p={best['p']:.4f}, z={best['z']:+.2f})")
print(f"ℓ≤44 (=2N_d): Δ={[r for r in rows if r['L']==44][0]['diff']:+.2f}, p={[r for r in rows if r['L']==44][0]['p']:.4f}")
ps = [r['p'] for r in rows]
print(f"多重比較 ({len(ps)} 帶通): 最小 p={min(ps):.4f}, Bonferroni={min(1.0, min(ps)*len(ps)):.4f}")

lines = ["# 51 — 低 ℓ 帶通重測（RID, BFS 錨定）", f"圖: E={len(E)}, 阻挫 {sum(1 for i,j in E if col[i]==col[j])}",
         "| ℓ_max | T std | node0 | ΔT阻挫 | ΔT正常 | Δ | p | z | KS p |", "|:--|:--|:--|:--|:--|:--|:--|:--|:--|"]
lines += [f"| {r['L']} | {r['Tstd']:.2f} | {r['node0']:.2f} | {r['mfr']:.2f} | {r['mnm']:.2f} | {r['diff']:+.2f} | {r['p']:.4f} | {r['z']:+.2f} | {r['ksp']:.2e} |" for r in rows]
lines += ["", f"最大 Δ @ ℓ≤{best['L']}; 多重比較 Bonferroni={min(1.0,min(ps)*len(ps)):.4f}"]
with open(os.path.join(DATA, "low_ell_bands.txt"), "w") as f:
    f.write("\n".join(lines)+"\n")
print("\nwrote data/low_ell_bands.txt")