#!/usr/bin/env python3
"""
92 — ER2：RAW SED 嚴謹版（剔除 |b|<20° 低銀緯節點）
======================================================
docs/56 之局限 #1：60 節點中 22 個在 |b|<20°，受銀河污染。
本檔補做：
  ① 只保留 |b|>20° 之節點（銀緯乾淨），重算 RAW 頻率 SED
  ② 同一子樣本重算 S2/S3/S7 與 GRF null（檢驗信號是否只來自低緯污染）
  ③ 報告剩餘有效邊數（網絡結構在子樣本上會斷裂，必須誠實列出）

判據：
  若 CMB 成分符號（+）與 dust 成分符號（−）在高緯子樣本仍成立 ⟹ docs/56 之結論穩健
  若符號消失 ⟹ 原結論依賴低緯污染，須降級

輸出: data/er2_highlat_sed.txt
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
HFI = os.path.join(BASE, "open_problems_fresh/o27_node47_foreground/data")
SIGMA, NS, NMC = 2.0, 512, 50000
BLIM = 20.0
rng = np.random.default_rng(920)


def ang(a, b):
    return math.degrees(math.acos(max(-1.0, min(1.0, float(np.dot(a, b))))))


d = np.loadtxt(os.path.join(DATA, "a5_nodes.txt"))
ra, dec = np.radians(d[:, 0]), np.radians(d[:, 1])
V = np.array([[math.cos(b)*math.cos(a), math.cos(b)*math.sin(a), math.sin(b)]
              for a, b in zip(ra, dec)])
gal = SkyCoord(ra=d[:, 0]*u.deg, dec=d[:, 1]*u.deg, frame='icrs').galactic
GB = gal.b.deg
KEEP = np.abs(GB) > BLIM
idx = np.where(KEEP)[0]
print(f"節點: 全部 60 | |b|>{BLIM}° 保留 {len(idx)} | 剔除 {60-len(idx)}")

Dm = np.array([[ang(V[i], V[j]) for j in range(60)] for i in range(60)])
np.fill_diagonal(Dm, 999)
E_all = [(i, j) for i in range(60) for j in range(i+1, 60) if Dm[i, j] <= 28.0]
lens = np.array([Dm[i, j] for i, j in E_all])
ispent_all = lens >= (lens.min()+lens.max())/2

# 子樣本邊：兩端皆保留
keep_pair = [(i, j) for (i, j), sp in zip(E_all, ispent_all) if KEEP[i] and KEEP[j]]
pent_sub = np.array([sp for (i, j), sp in zip(E_all, ispent_all) if KEEP[i] and KEEP[j]], bool)
pent_sub = np.array([ispent_all[k] for k, (i, j) in enumerate(E_all) if KEEP[i] and KEEP[j]], bool)
print(f"邊: 全部 {len(E_all)} (五邊形 {ispent_all.sum()}) | 子樣本 {len(keep_pair)} "
      f"(五邊形 {pent_sub.sum()} / 其他 {(~pent_sub).sum()})")

# 對角線子樣本
G = nx.Graph(); G.add_nodes_from(range(60)); G.add_edges_from(E_all)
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
pents = [f for f in faces if len(f) == 5]
diag_all = sorted({tuple(sorted((f[k], f[(k+m) % 5]))) for f in pents for k in range(5) for m in (2, 3)})
diag_sub = [(i, j) for i, j in diag_all if KEEP[i] and KEEP[j]]
print(f"對角線: 全部 {len(diag_all)} | 子樣本 {len(diag_sub)}")

sig = np.radians(SIGMA)/(2*np.sqrt(2*np.log(2)))


def load(fn, folder):
    p = os.path.join(folder, fn)
    if not os.path.exists(p):
        return None
    m = hp.read_map(p, field=0, verbose=False)
    if hp.get_nside(m) != NS:
        m = hp.ud_grade(m, NS)
    return hp.remove_dipole(hp.smoothing(m, sigma=sig))*1e6


def stats_sub(T):
    """只在此子樣本上計算"""
    ad = np.array([abs(T[i]-T[j]) for i, j in keep_pair])
    s7 = ad[~pent_sub].mean() - ad[pent_sub].mean() if pent_sub.sum() and (~pent_sub).sum() else np.nan
    s3 = -np.mean([abs(T[i]-T[j]) for i, j in diag_sub]) if diag_sub else np.nan
    s2v = []
    for f in pents:
        if all(KEEP[k] for k in f):
            s2v.append(np.mean([abs(T[f[k]]-T[f[(k+1) % 5]]) for k in range(5)]))
    s2 = -np.mean(s2v) if s2v else np.nan
    return np.array([s2, s3, s7]), len(s2v)


print("\n=== ① RAW 頻率 SED（高緯子樣本）===")
rows = []
PIX = hp.ang2pix(NS, gal.l.deg, gal.b.deg, lonlat=True)
for name, fn, folder in [
        ("SMICA", "smica2.fits", P14),
        ("100GHz", "HFI_SkyMap_100_2048_R3.01_full.fits", HFI),
        ("143GHz", "HFI_SkyMap_143_2048_R3.01_full.fits", HFI),
        ("217GHz", "HFI_SkyMap_217_2048_R3.01_full.fits", HFI),
        ("353GHz", "HFI_SkyMap_353_2048_R3.01_full.fits", HFI)]:
    M = load(fn, folder)
    if M is None:
        print(f"  {name}: 缺檔"); continue
    T = M[PIX]
    st, nfull = stats_sub(T)
    rows.append((name, st, np.std(T[idx])))
    print(f"  {name:>7}: rms(高緯) {np.std(T[idx]):7.1f} μK | S2 {st[0]:+8.2f} S3 {st[1]:+8.2f} "
          f"S7 {st[2]:+7.2f} | 完整五邊形 {nfull}")

print("\n=== ② 高緯子樣本之 GRF null（僅 SMICA）===")
M = load("smica2.fits", P14)
T = M[PIX]
obs, nfull = stats_sub(T)
cl = hp.anafast(M, lmax=3*NS-1)
lmax = len(cl)-1
P = V[idx]
n = len(idx)
Dsub = np.array([[ang(P[i], P[j]) for j in range(n)] for i in range(n)])
np.fill_diagonal(Dsub, 0.0)
x = np.cos(np.radians(Dsub))
C = np.zeros((n, n))
P2 = np.ones_like(x); C += (2*0+1)/(4*math.pi)*cl[0]*P2
P1 = x;               C += (2*1+1)/(4*math.pi)*cl[1]*P1
for l in range(2, lmax+1):
    Pl = ((2*l-1)*x*P1 - (l-1)*P2)/l
    C += (2*l+1)/(4*math.pi)*cl[l]*Pl
    P2, P1 = P1, Pl
C = (C+C.T)/2 + np.eye(n)*1e-12
sd = np.sqrt(np.diag(C))
print(f"  協方差 sanity: sqrt(C_ii) {sd.min():.2f}–{sd.max():.2f} (map rms {np.std(T[idx]):.2f})")

draws = rng.multivariate_normal(np.zeros(n), C, size=NMC)
full = np.zeros((NMC, 60))
full[:, idx] = draws
null = []
for b in range(0, NMC, 5000):
    chunk = full[b:b+5000]
    st = np.array([stats_sub(t)[0] for t in chunk])
    null.append(st)
null = np.vstack(null)
ok = ~np.isnan(null).any(1)
null = null[ok]
z = (obs - null.mean(0))/null.std(0)
print(f"  null: S2 {null[:,0].mean():+.2f}±{null[:,0].std():.2f} | "
      f"S3 {null[:,1].mean():+.2f}±{null[:,1].std():.2f} | S7 {null[:,2].mean():+.2f}±{null[:,2].std():.2f}")
print(f"  z: S2 {z[0]:+.2f} | S3 {z[1]:+.2f} | S7 {z[2]:+.2f}")

lines = ["# 92 — ER2：高緯子樣本（|b|>20°）", "",
         f"節點 {len(idx)}/60；邊 {len(keep_pair)}/{len(E_all)}（五邊形 {pent_sub.sum()}）；對角線 {len(diag_sub)}/{len(diag_all)}", "",
         "## ① RAW SED（高緯）", "| 圖 | rms(μK) | S2 | S3 | S7 |", "|:--|--:|--:|--:|--:|"]
for name, st, r in rows:
    lines.append(f"| {name} | {r:.1f} | {st[0]:+.2f} | {st[1]:+.2f} | {st[2]:+.2f} |")
lines += ["", "## ② GRF null（SMICA，高緯）", "",
          f"z: S2 {z[0]:+.2f} | S3 {z[1]:+.2f} | S7 {z[2]:+.2f}"]
open(os.path.join(DATA, "er2_highlat_sed.txt"), "w").write("\n".join(lines)+"\n")
print("\nwrote data/er2_highlat_sed.txt")