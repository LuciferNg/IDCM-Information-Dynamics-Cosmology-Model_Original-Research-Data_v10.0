#!/usr/bin/env python3
"""
62 — 對角線本體論檢驗：對角線是否比邊更基本？
================================================
用戶洞察 (2026-11-05): 除三角形外都有對角線（四邊形每角 3 條、五邊形每角 4 條），
對角線之間還有角平分線等次級結構 —— 「理論上應該線才是本體嗎？」

幾何預期:
  四邊形 30 個 × 2 條對角線 = 60
  五邊形 12 個 × 5 條對角線 = 60
  三角形 0 條
  ⟹ 對角線總數 = 120 = 邊數（對偶！）

  五邊形對角線/邊長 = φ（黃金比例）⟹ 與 IDCM x²+x−1=0 直接相連

本 script:
  1. 建對角線集（球面幾何）
  2. 檢驗 φ 比例
  3. 統計：對角線兩端溫差 vs 邊溫差
  4. 著色：對角線兩端同色比例
  5. 若對角線信號 > 邊信號 ⟹ 支持「線（二階關係）為本體」
"""
import math, os
import numpy as np
import healpy as hp
from astropy.coordinates import SkyCoord
import astropy.units as u
from collections import deque, Counter, defaultdict
import networkx as nx

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
DATA = os.path.join(os.path.dirname(HERE), "data")
rng = np.random.default_rng(620)
SIGMA = 2.0
phi = (1 + 5**0.5)/2


def ang(a, b):
    return math.degrees(math.acos(max(-1.0, min(1.0, float(np.dot(a, b))))))


d = np.loadtxt(os.path.join(DATA, "a5_nodes.txt"))
ra, dec = np.radians(d[:, 0]), np.radians(d[:, 1])
V = np.array([[math.cos(b)*math.cos(a), math.cos(b)*math.sin(a), math.sin(b)] for a, b in zip(ra, dec)])
Dm = np.array([[ang(V[i], V[j]) for j in range(60)] for i in range(60)])
np.fill_diagonal(Dm, 999)
E = [(i, j) for i in range(60) for j in range(i+1, 60) if Dm[i, j] <= 28.0]
adj = {i: set() for i in range(60)}
for i, j in E:
    adj[i].add(j); adj[j].add(i)
col = np.full(60, -1, int); col[0] = 0; q = deque([0])
while q:
    i = q.popleft()
    for j in adj[i]:
        if col[j] < 0:
            col[j] = 1-col[i]; q.append(j)

G = nx.Graph(); G.add_nodes_from(range(60)); G.add_edges_from(E)
pl, emb = nx.check_planarity(G)
faces, seen = [], set()
for e0, e1 in G.edges():
    for a, b in ((e0, e1), (e1, e0)):
        if (a, b) in seen: continue
        f = emb.traverse_face(a, b)
        for k in range(len(f)): seen.add((f[k], f[(k+1) % len(f)]))
        faces.append(list(f))
tris = [f for f in faces if len(f) == 3]
quads = [f for f in faces if len(f) == 4]
pents = [f for f in faces if len(f) == 5]
print(f"面: Δ{len(tris)} □{len(quads)} ⬠{len(pents)}")

# ---------- 1. 對角線集 ----------
diag_q, diag_p = [], []
for f in quads:
    n = 4
    for k in range(n):
        a_, b_ = f[k], f[(k+2) % n]
        diag_q.append(tuple(sorted((a_, b_))))
diag_q = sorted(set(diag_q))
for f in pents:
    n = 5
    for k in range(n):
        for m in (2, 3):
            a_, b_ = f[k], f[(k+m) % n]
            diag_p.append(tuple(sorted((a_, b_))))
diag_p = sorted(set(diag_p))
print(f"\n對角線: 四邊形 {len(diag_q)} 條, 五邊形 {len(diag_p)} 條, 合計 {len(diag_q)+len(diag_p)}")
print(f"邊數 {len(E)}; 對角線/邊 = {len(diag_q)+len(diag_p)}/{len(E)} = {(len(diag_q)+len(diag_p))/len(E):.4f}")

# 幾何：邊長 vs 對角線長
Elen = np.array([Dm[i, j] for i, j in E])
Qlen = np.array([Dm[i, j] for i, j in diag_q])
Plen = np.array([Dm[i, j] for i, j in diag_p])
print(f"\n邊長: {Elen.min():.4f}–{Elen.max():.4f}° (mean {Elen.mean():.4f})")
print(f"四邊形對角線: {Qlen.min():.4f}–{Qlen.max():.4f}° (mean {Qlen.mean():.4f})")
print(f"五邊形對角線: {Plen.min():.4f}–{Plen.max():.4f}° (mean {Plen.mean():.4f})")

# φ 檢驗（弦長比 = 球面 sin(角距/2) 比）
def chord(deg):
    return 2*np.sin(np.radians(deg)/2)
print(f"\n[φ 檢驗] 弦長比:")
print(f"  四邊形: 對角線/邊 = {chord(Qlen.mean())/chord(Elen.mean()):.6f} (√2={2**0.5:.6f})")
print(f"  五邊形: 對角線/邊 = {chord(Plen.mean())/chord(Elen.mean()):.6f} (φ={phi:.6f})")
print(f"  球面角比: 四邊形 {Qlen.mean()/Elen.mean():.6f}; 五邊形 {Plen.mean()/Elen.mean():.6f}")

# ---------- 2. 著色關係 ----------
def same_frac(pairs):
    return np.mean([col[i] == col[j] for i, j in pairs])

print(f"\n[著色] 同色比例:")
print(f"  邊       : {same_frac(E):.4f} ({int(same_frac(E)*len(E))}/{len(E)})")
print(f"  四邊形對角: {same_frac(diag_q):.4f} ({int(same_frac(diag_q)*len(diag_q))}/{len(diag_q)})")
print(f"  五邊形對角: {same_frac(diag_p):.4f} ({int(same_frac(diag_p)*len(diag_p))}/{len(diag_p)})")

# ---------- 3. 溫度統計 ----------
m = hp.read_map(os.path.join(BASE, "main_problems/p14_global_routing_table/data/planck_pr3/smica2.fits"),
                field=0, verbose=False)
ns = hp.get_nside(m)
gal = SkyCoord(ra=d[:, 0]*u.deg, dec=d[:, 1]*u.deg, frame='icrs').galactic
sig = np.radians(SIGMA)/(2*np.sqrt(2*np.log(2)))
T = hp.remove_dipole(hp.smoothing(m, sigma=sig))[hp.ang2pix(ns, gal.l.deg, gal.b.deg, lonlat=True)]*1e6
del m


def dT(pairs):
    return np.array([abs(T[i]-T[j]) for i, j in pairs])


print(f"\n[溫度 |ΔT|] σ={SIGMA}°")
for nm_, pairs in (("邊", E), ("四邊形對角", diag_q), ("五邊形對角", diag_p),
                   ("邊(合併對角)", E+diag_q+diag_p)):
    a = dT(pairs)
    print(f"  {nm_:>12}: mean {a.mean():7.2f}, median {np.median(a):7.2f} μK")


def ztest(pairs, nperm=800):
    a = dT(pairs)
    obs = a.mean()
    null = np.array([dT(pairs).mean() for _ in range(0)])  # placeholder
    nl = []
    for _ in range(nperm):
        Tp = rng.permutation(T)
        nl.append(np.mean([abs(Tp[i]-Tp[j]) for i, j in pairs]))
    nl = np.array(nl)
    return obs, nl.mean(), nl.std(), (obs-nl.mean())/nl.std(), (np.sum(np.abs(nl-nl.mean()) >= abs(obs-nl.mean()))+1)/(nperm+1)


print(f"\n[逐類與自身 null 比較]")
for nm_, pairs in (("邊", E), ("四邊形對角", diag_q), ("五邊形對角", diag_p)):
    o, mu, sd, z, p = ztest(pairs)
    print(f"  {nm_:>12}: {o:.2f} vs null {mu:.2f}±{sd:.2f} → z={z:+.2f}, p={p:.4f}")

# 對角線 vs 邊（直接比長度歸一化）
print(f"\n[對角 vs 邊 相對溫差]（除以各自 null 均值）")
for nm_, pairs in (("邊", E), ("四邊形對角", diag_q), ("五邊形對角", diag_p)):
    o, mu, sd, z, p = ztest(pairs, 400)
    print(f"  {nm_:>12}: obs/null = {o/mu:.4f}")

lines = ["# 62 — 對角線本體論檢驗",
         f"面: Δ{len(tris)} □{len(quads)} ⬠{len(pents)}",
         f"對角線: 四邊形 {len(diag_q)} + 五邊形 {len(diag_p)} = {len(diag_q)+len(diag_p)} (邊數 {len(E)})",
         f"弦長比: 四邊形 {chord(Qlen.mean())/chord(Elen.mean()):.4f}, 五邊形 {chord(Plen.mean())/chord(Elen.mean()):.4f} (φ={phi:.4f})",
         f"同色比例: 邊 {same_frac(E):.4f}, 四邊角 {same_frac(diag_q):.4f}, 五邊角 {same_frac(diag_p):.4f}"]
with open(os.path.join(DATA, "diagonal_ontology.txt"), "w") as f:
    f.write("\n".join(lines)+"\n")
print("\nwrote data/diagonal_ontology.txt")