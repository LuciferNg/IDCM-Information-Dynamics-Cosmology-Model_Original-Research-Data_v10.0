#!/usr/bin/env python3
"""
79 — 非溫度通道：E/B 模態（偏振）
====================================
用戶問：「有沒有非溫度數據？」有 —— Planck SMICA IQU 已含 Q/U（本地 2.0 GB）。

原理:
  T 與 E 的噪聲獨立（不同頻率加權、不同分量分離權重）。
  B 模態 = 天然對照組（原初 B ≈ 0；若網絡信號出現在 B，即為系統誤差）。
  統計量沿用著色無關之 S2（五邊形面）/ S3（五邊形對角線）/ S7（邊長兩筒）。

流程:
  IQU (nside 2048) → ud_grade 512 → 平滑 σ=2° → map2alm_spin(2) → E, B → 採樣 60 節點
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
rng = np.random.default_rng(790)
SIGMA = 2.0
NS = 512
LMAX = 256

MAP = os.environ.get(
    "SMICA_MAP",
    os.path.join(BASE, "main_problems/p14_global_routing_table/data/planck_pr3/smica2.fits"))


def ang(a, b):
    return math.degrees(math.acos(max(-1.0, min(1.0, float(np.dot(a, b))))))


d = np.loadtxt(os.path.join(DATA, "a5_nodes.txt"))
ra, dec = np.radians(d[:, 0]), np.radians(d[:, 1])
V = np.array([[math.cos(b)*math.cos(a), math.cos(b)*math.sin(a), math.sin(b)] for a, b in zip(ra, dec)])
Dm = np.array([[ang(V[i], V[j]) for j in range(60)] for i in range(60)])
np.fill_diagonal(Dm, 999)
E_edges = [(i, j) for i in range(60) for j in range(i+1, 60) if Dm[i, j] <= 28.0]
lens = np.array([Dm[i, j] for i, j in E_edges])
ispent = lens >= (lens.min()+lens.max())/2

G = nx.Graph(); G.add_nodes_from(range(60)); G.add_edges_from(E_edges)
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
dp = sorted({tuple(sorted((f[k], f[(k+m) % 5]))) for f in pents for k in range(5) for m in (2, 3)})

gal = SkyCoord(ra=d[:, 0]*u.deg, dec=d[:, 1]*u.deg, frame='icrs').galactic
PIX = hp.ang2pix(NS, gal.l.deg, gal.b.deg, lonlat=True)

print(f"讀 {MAP}")
m = hp.read_map(MAP, field=(0, 1, 2), verbose=False)
print(f"  nside {hp.get_nside(m[0])}, shape {m.shape}")
m = hp.ud_grade(m, NS)                     # (3, npix)：healpy 自動處理 leading dim（無 pol kwarg）
sig = np.radians(SIGMA)/(2*np.sqrt(2*np.log(2)))
m = hp.smoothing(m, sigma=sig, pol=True)
# remove_dipole 無 pol kwarg：只對 I 去偶極（Q/U 的偶極非標準做法）
print(f"  → nside {NS}, 平滑 σ={SIGMA}°")

I = hp.remove_dipole(m[0])*1e6
Q, U = m[1]*1e6, m[2]*1e6
alms = hp.map2alm_spin([Q, U], spin=2, lmax=LMAX)
almE, almB = alms[0], alms[1]
E = hp.alm2map(almE, NS, lmax=LMAX, verbose=False)
B = hp.alm2map(almB, NS, lmax=LMAX, verbose=False)
print(f"  E std {E.std():.3f} μK, B std {B.std():.3f} μK  (E>B 預期)")


def stats(T):
    ad = np.array([abs(T[i]-T[j]) for i, j in E_edges])
    s2 = -np.mean([np.mean([abs(T[f[k]]-T[f[(k+1) % 5]]) for k in range(5)]) for f in pents])
    s3 = -np.mean([abs(T[i]-T[j]) for i, j in dp])
    s7 = ad[~ispent].mean() - ad[ispent].mean()
    return np.array([s2, s3, s7])


LBL = ["S2 pent", "S3 pdiag", "S7 band"]
print(f"\n{'通道':>8} | " + " | ".join(f"{l:>9}" for l in LBL) + " |  z")
out = {}
for name, T in [("T", I), ("E", E), ("B", B)]:
    Tn = T[PIX]
    o = stats(Tn)
    nl = np.array([stats(rng.permutation(Tn)) for _ in range(800)])
    z = (o-nl.mean(0))/nl.std(0)
    out[name] = (o, z, nl)
    print(f"{name:>8} | " + " | ".join(f"{o[k]:+9.2f}" for k in range(3)) + " |  " + str(np.round(z, 2)))

# 2D 聯合（S2+S3），用各自 null 協方差
from scipy.stats import chi2
print(f"\n2D 聯合（S2+S3，各自 null 協方差）")
for name in ["T", "E", "B"]:
    o, z, nl = out[name]
    C = np.cov(nl[:, [0, 1]].T); mu = nl[:, [0, 1]].mean(0)
    Ci = np.linalg.inv(C)
    dM = float(np.sqrt((o[[0, 1]]-mu) @ Ci @ (o[[0, 1]]-mu)))
    p = chi2.sf(dM**2, 2)
    print(f"  {name}: d_M={dM:.3f}  p={p:.5f}  z={float(np.sqrt(chi2.isf(p,1))):.2f}σ")

# E/B 分離度：若 B 也有信號 → 系統誤差
print(f"\nE vs B 對照（若 B 同樣顯著 ⟹ 系統誤差而非宇宙信號）")
for k, l in enumerate(LBL):
    ze, zb = out["E"][1][k], out["B"][1][k]
    print(f"  {l}: E z={ze:+.2f}, B z={zb:+.2f}, 差={ze-zb:+.2f}")

lines = ["# 79 — 非溫度通道：E/B 模態", f"σ={SIGMA}°, nside {NS}, lmax {LMAX}",
         f"E std {E.std():.3f}, B std {B.std():.3f} μK", "",
         "| 通道 | S2 | S3 | S7 |", "|:--|:--|:--|:--|"]
for name in ["T", "E", "B"]:
    o = out[name][0]
    lines.append(f"| {name} | " + " | ".join(f"{o[k]:+.2f}" for k in range(3)) + " |")
lines += ["", "| 通道 | z(S2) | z(S3) | z(S7) |", "|:--|:--|:--|:--|"]
for name in ["T", "E", "B"]:
    z = out[name][1]
    lines.append(f"| {name} | " + " | ".join(f"{z[k]:+.2f}" for k in range(3)) + " |")
with open(os.path.join(DATA, "eb_modes.txt"), "w") as f:
    f.write("\n".join(lines)+"\n")
print("\nwrote data/eb_modes.txt")