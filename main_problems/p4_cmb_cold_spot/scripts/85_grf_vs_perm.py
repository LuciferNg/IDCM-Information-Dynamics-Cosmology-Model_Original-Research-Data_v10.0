#!/usr/bin/env python3
"""
85 — 「2.51σ 能否排除背景／儀器雜訊？」
==========================================
用戶質疑：不到 3σ，很難排除背景噪聲或儀器雜訊。本檔分兩件事實測：

A. 儀器＋分量分離方法雜訊之**直接量化**
   取 SEVEM 與 NILC（同信號、不同方法/權重）之差 D=(A−B)/√2。
   D 中 CMB 信號相消，只剩「方法差 + 儀器噪聲」。
   在 D 上計 S7/S2/S3 ⟹ 若 ≪ 觀測值，則儀器/方法雜訊不足以產生信號。

B. **GRF null（物理正確之 null）**
   permutation null 破壞空間相關，會低估漲落。正確 null = 「同一 C_ℓ 的另一個宇宙」。
   用 map 自身 C_ℓ 建 60 節點解析協方差
        C_ij = Σ_l (2l+1)/(4π) C_l P_l(cos γ_ij)
   抽 10^5 個 GRF 實現 → S2/S3/S7 之分佈 → 重算 z。

輸出: data/grf_vs_perm.txt
"""
import math, os
import numpy as np
import healpy as hp
from astropy.coordinates import SkyCoord
import astropy.units as u
import networkx as nx

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
DATA = os.path.join(os.path.dirname(HERE), "data")
rng = np.random.default_rng(850)
SIGMA = 2.0
NS = 512
NMC = 100000

PL = {"SMICA": "smica2.fits", "SEVEM": "sevem.fits", "NILC": "nilc.fits"}
P14 = os.path.join(BASE, "main_problems/p14_global_routing_table/data/planck_pr3")


def ang(a, b):
    return math.degrees(math.acos(max(-1.0, min(1.0, float(np.dot(a, b))))))


d = np.loadtxt(os.path.join(DATA, "a5_nodes.txt"))
ra, dec = np.radians(d[:, 0]), np.radians(d[:, 1])
V = np.array([[math.cos(b)*math.cos(a), math.cos(b)*math.sin(a), math.sin(b)] for a, b in zip(ra, dec)])
Dm = np.array([[ang(V[i], V[j]) for j in range(60)] for i in range(60)])
np.fill_diagonal(Dm, 999)
E = [(i, j) for i in range(60) for j in range(i+1, 60) if Dm[i, j] <= 28.0]
lens = np.array([Dm[i, j] for i, j in E])
ispent = lens >= (lens.min()+lens.max())/2

G = nx.Graph(); G.add_nodes_from(range(60)); G.add_edges_from(E)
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

gal = SkyCoord(ra=d[:, 0]*u.deg, dec=d[:, 1]*u.deg, frame='icrs').galactic
PIX = hp.ang2pix(NS, gal.l.deg, gal.b.deg, lonlat=True)
sig = np.radians(SIGMA)/(2*np.sqrt(2*np.log(2)))


def load(fn):
    m = hp.read_map(os.path.join(P14, fn), field=0, verbose=False)
    m = hp.remove_dipole(hp.smoothing(m, sigma=sig))
    out = hp.ud_grade(m, NS)*1e6
    del m
    return out


def stats(T):
    ad = np.array([abs(T[i]-T[j]) for i, j in E])
    s2 = -np.mean([np.mean([abs(T[f[k]]-T[f[(k+1) % 5]]) for k in range(5)]) for f in pents])
    s3 = -np.mean([abs(T[i]-T[j]) for i, j in diag])
    s7 = ad[~ispent].mean() - ad[ispent].mean()
    return np.array([s2, s3, s7])


print("=== 讀圖 ===")
M = {k: load(v) for k, v in PL.items()}
for k, m in M.items():
    print(f"  {k}: rms {m.std():.2f} μK")

obs = stats(M["SMICA"][PIX])
print(f"\n觀測（SMICA, nside {NS}）: S2 {obs[0]:+.2f} S3 {obs[1]:+.2f} S7 {obs[2]:+.2f} μK")

# ---------- A. 儀器＋方法雜訊 ----------
print("\n=== A. 儀器＋方法雜訊（差圖）===")
rows = []
for a, b in [("SEVEM", "NILC"), ("SMICA", "NILC"), ("SMICA", "SEVEM")]:
    Dm_ = (M[a]-M[b])/math.sqrt(2)
    sd = stats(Dm_[PIX])
    rows.append((f"{a}−{b}", sd, Dm_.std()))
    print(f"  {f'{a}−{b}':>14}: rms {Dm_.std():6.2f} μK | S2 {sd[0]:+7.2f} S3 {sd[1]:+7.2f} S7 {sd[2]:+7.2f}")
ratio = np.mean([abs(r[1][2]) for r in rows])/abs(obs[2])
print(f"  ⟹ S7 之差圖/觀測 = {ratio*100:.1f}%")

# ---------- B. GRF null ----------
print("\n=== B. GRF null（map 自身 C_ℓ，10^5 實現）===")
cl = hp.anafast(M["SMICA"], lmax=3*NS-1)
lmax = len(cl)-1
gam = Dm.copy()
np.fill_diagonal(gam, 0.0)
C = np.zeros((60, 60))
x = np.cos(np.radians(gam))
P_prev2 = np.ones_like(x)                      # P_0
C += (2*0 + 1)/(4*math.pi)*cl[0]*P_prev2
P_prev1 = x                                    # P_1
C += (2*1 + 1)/(4*math.pi)*cl[1]*P_prev1
for l in range(2, lmax + 1):
    Pl = ((2*l - 1)*x*P_prev1 - (l - 1)*P_prev2)/l
    C += (2*l + 1)/(4*math.pi)*cl[l]*Pl
    P_prev2, P_prev1 = P_prev1, Pl
C = (C+C.T)/2
C += np.eye(60)*1e-12
sd_ii = np.sqrt(np.diag(C))
print(f"  協方差 sanity: sqrt(C_ii) 範圍 {sd_ii.min():.2f} – {sd_ii.max():.2f} μK "
      f"(map rms {M['SMICA'].std():.2f})")

draws = rng.multivariate_normal(np.zeros(60), C, size=NMC)

def stats_batch(Tb):
    """Tb: (NMC, 60)"""
    ad = np.abs(Tb[:, [i for i, j in E]] - Tb[:, [j for i, j in E]])       # (NMC, 120)
    s7 = ad[:, ~ispent].mean(1) - ad[:, ispent].mean(1)
    s2 = np.zeros(len(Tb)); s3 = np.zeros(len(Tb))
    pent_idx = np.array([[f[k] for k in range(5)] for f in pents])          # (12,5)
    v = Tb[:, pent_idx]                                                     # (NMC,12,5)
    s2 = -np.abs(v - np.roll(v, -1, axis=2)).mean(axis=(1, 2))
    dg_i = np.array([i for i, j in diag]); dg_j = np.array([j for i, j in diag])
    s3 = -np.abs(Tb[:, dg_i] - Tb[:, dg_j]).mean(1)
    return np.stack([s2, s3, s7], axis=1)

grf = stats_batch(draws)
grf_mean, grf_sd = grf.mean(0), grf.std(0)
z_grf = (obs-grf_mean)/grf_sd
print(f"  GRF null: S2 {grf_mean[0]:+.2f}±{grf_sd[0]:.2f} | S3 {grf_mean[1]:+.2f}±{grf_sd[1]:.2f} "
      f"| S7 {grf_mean[2]:+.2f}±{grf_sd[2]:.2f}")
print(f"  ⟹ z(GRF): S2 {z_grf[0]:+.2f} | S3 {z_grf[1]:+.2f} | S7 {z_grf[2]:+.2f}")

# 聯合 (S2,S3) 用 GRF 自身協方差
C2 = np.cov(grf[:, :2].T)
Ci = np.linalg.inv(C2)
dM = float(np.sqrt((obs[:2]-grf_mean[:2]) @ Ci @ (obs[:2]-grf_mean[:2])))
from scipy.stats import chi2
p2d = chi2.sf(dM**2, 2)
z2d = float(np.sqrt(chi2.isf(p2d, 1)))
print(f"  2D 聯合 (S2,S3): d_M={dM:.3f}, p={p2d:.4f}, z={z2d:.2f}σ")

# permutation null（對照）
T0 = M["SMICA"][PIX]
perm = np.array([stats(rng.permutation(T0)) for _ in range(3000)])
z_perm = (obs-perm.mean(0))/perm.std(0)
C2p = np.cov(perm[:, :2].T); Cip = np.linalg.inv(C2p)
dMp = float(np.sqrt((obs[:2]-perm.mean(0)[:2]) @ Cip @ (obs[:2]-perm.mean(0)[:2])))
p2dp = chi2.sf(dMp**2, 2)
print(f"  permutation null（3000）: z(S2,S3,S7) = {np.round(z_perm,2)}, "
      f"2D z={float(np.sqrt(chi2.isf(p2dp,1))):.2f}σ")

lines = ["# 85 — 2.51σ 能否排除背景／儀器雜訊？", "",
         f"nside {NS}, σ={SIGMA}°, GRF 實現 {NMC}", "",
         f"觀測 SMICA: S2 {obs[0]:+.2f} | S3 {obs[1]:+.2f} | S7 {obs[2]:+.2f} μK", "",
         "## A 儀器＋方法雜訊（差圖）", "| 差 | rms | S2 | S3 | S7 |", "|:--|:--|:--|:--|:--|"]
for nm, sd, r in rows:
    lines.append(f"| {nm} | {r:.2f} μK | {sd[0]:+.2f} | {sd[1]:+.2f} | {sd[2]:+.2f} |")
lines += ["", f"S7 之差圖/觀測 = {ratio*100:.1f}%", "",
          "## B null 對比", "| null | S2 | S3 | S7 | 2D (S2,S3) |",
          "|:--|:--|:--|:--|:--|",
          f"| **GRF（正確）** | {z_grf[0]:+.2f}σ | {z_grf[1]:+.2f}σ | {z_grf[2]:+.2f}σ | **{z2d:.2f}σ** |",
          f"| permutation（舊） | {z_perm[0]:+.2f}σ | {z_perm[1]:+.2f}σ | {z_perm[2]:+.2f}σ | {float(np.sqrt(chi2.isf(p2dp,1))):.2f}σ |"]
open(os.path.join(DATA, "grf_vs_perm.txt"), "w").write("\n".join(lines)+"\n")
print("\nwrote data/grf_vs_perm.txt")