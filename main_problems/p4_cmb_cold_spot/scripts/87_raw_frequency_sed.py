#!/usr/bin/env python3
"""
87 — RAW 頻率圖之 SED 檢驗：信號係 CMB 定係前景？
=====================================================
用戶問：能否用「未用 ΛCDM 模型」嘅較 RAW 數據比較？

答案嘅要害唔在 ΛCDM —— 本 O 嘅 GRF null 已用 map 自身 C_ℓ（經驗譜，零模型）。
真正嘅模型依賴在**分量分離**（SMICA/NILC/Commander/SEVEM 各有 foreground 模型）。

所以本檔用**最 RAW 嘅 Planck 產品**：單頻 HFI 天圖（R3.01，nside 2048），
零分量分離、零 ΛCDM。

判據：CMB 在 K_CMB 單位下**所有頻率同溫**；前景有頻率 SED。
  → 若 S7(100) ≈ S7(143) ≈ S7(217) ≈ S7(353) ⟹ CMB
  → 若 S7 隨頻率上升（dust）或下降（sync） ⟹ 前景污染

輸入（他 O 只讀）:
  open_problems_fresh/o27_node47_foreground/data/HFI_SkyMap_{100,143,217,353}_2048_R3.01_full.fits
輸出: data/raw_frequency_sed.txt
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
HFI = os.path.join(BASE, "open_problems_fresh/o27_node47_foreground/data")
SIGMA = 2.0
NS = 1024                                   # 平衡解析度與速度（ℓ≲200 足夠）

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
GL, GB = gal.l.deg, gal.b.deg
print(f"節點銀緯範圍 |b|: {np.abs(GB).min():.1f} – {np.abs(GB).max():.1f}°；"
      f"|b|<20° 之節點數 {(np.abs(GB) < 20).sum()}/60")


def stats(T):
    ad = np.array([abs(T[i]-T[j]) for i, j in E])
    s2 = -np.mean([np.mean([abs(T[f[k]]-T[f[(k+1) % 5]]) for k in range(5)]) for f in pents])
    s3 = -np.mean([abs(T[i]-T[j]) for i, j in diag])
    s7 = ad[~ispent].mean() - ad[ispent].mean()
    return np.array([s2, s3, s7])


sig = np.radians(SIGMA)/(2*np.sqrt(2*np.log(2)))
PIX = None
rows = []
for nu in [100, 143, 217, 353]:
    p = os.path.join(HFI, f"HFI_SkyMap_{nu}_2048_R3.01_full.fits")
    if not os.path.exists(p):
        print(f"  {nu} GHz: 缺檔"); continue
    m = hp.read_map(p, field=0, verbose=False)
    if PIX is None:
        PIX = hp.ang2pix(NS, GL, GB, lonlat=True)
    m = hp.ud_grade(m, NS)
    m = hp.remove_dipole(hp.smoothing(m, sigma=sig))
    T = m[PIX]*1e6                                    # K_CMB → μK
    del m
    st = stats(T)
    rows.append((nu, T, st))
    print(f"  {nu:>3} GHz: map rms {np.std(T):8.1f} μK | S2 {st[0]:+8.2f} S3 {st[1]:+8.2f} S7 {st[2]:+7.2f}")

# 前景控制：同一頻率下，隨機 60 點（銀緯配對）之 S7
rng = np.random.default_rng(870)
print("\n=== 對照：隨機 60 點（同一頻率）之 S7 ===")
for nu, T, st in rows:
    vals = []
    for _ in range(300):
        idx = rng.choice(len(T), 60, replace=False) if len(T) >= 60 else np.arange(60)
    # 直接用隨機點建假的「同距離」邊不可行；改為 bootstrap 節點溫度（只作尺度參考）
    boot = [stats(rng.permutation(T))[2] for _ in range(200)]
    print(f"  {nu:>3} GHz: 節點值 permutation S7 SD = {np.std(boot):.2f} μK（僅參考）")

print("\n=== SED 判別 ===")
s7 = {nu: st[2] for nu, T, st in rows}
base = s7.get(143, np.nan)
for nu, T, st in rows:
    print(f"  {nu:>3} GHz: S7 {st[2]:+7.2f} μK | 相對 143 GHz = {st[2]/base:+.3f}")
print("  CMB 預期：100/143/217 同號同量級（≤±20%）；353 GHz 若 dust 主導應大幅上升")

lines = ["# 87 — RAW 頻率圖 SED 檢驗", "",
         f"σ={SIGMA}°, nside {NS}, 節點 |b| {np.abs(GB).min():.1f}–{np.abs(GB).max():.1f}°，"
         f"|b|<20 之節點 {(np.abs(GB) < 20).sum()}/60", "",
         "| ν (GHz) | map rms (μK) | S2 | S3 | S7 | S7/143 |", "|:--|:--|:--|:--|:--|:--|"]
for nu, T, st in rows:
    lines.append(f"| {nu} | {np.std(T):.1f} | {st[0]:+.2f} | {st[1]:+.2f} | {st[2]:+.2f} | {st[2]/base:+.3f} |")
open(os.path.join(DATA, "raw_frequency_sed.txt"), "w").write("\n".join(lines)+"\n")
print("\nwrote data/raw_frequency_sed.txt")