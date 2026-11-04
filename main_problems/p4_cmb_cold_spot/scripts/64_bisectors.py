#!/usr/bin/env python3
"""
64 — 次級結構：角平分線（頂點 → 對邊中點）
=============================================
調律者: 「對角線之間還有角平分線等次級結構」

幾何:
  五邊形    頂點 → 對邊中點（apothem 方向之延長），長度 h/a = √(5+2√5)/2 = 1.53884
            = φ·sin72° ⟹ **含 φ**
  四邊形    頂點 → 對邊中點，長度 = h/a = 1.000（正方形高 = 邊長）
            ⟹ 不含 φ（√2 系在對角線，中線=邊）
  三角形    頂點 → 對邊中點（中線），h/a = √3/2 = 0.8660 ⟹ √3 系

本 script 檢驗：φ 系（五邊形角平分線）是否有 CMB 信號、√3/√2 系是否無。
方法: 頂點溫度 vs 對邊中點溫度（中點為獨立採樣點，距頂點 ~17°）
"""
import math, os
import numpy as np
import healpy as hp
from astropy.coordinates import SkyCoord
import astropy.units as u
from collections import deque
import networkx as nx

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
DATA = os.path.join(os.path.dirname(HERE), "data")
EXT = os.path.join(DATA, "external")
rng = np.random.default_rng(640)
SIGMA = 2.0
phi = (1 + 5**0.5)/2


def ang(a, b):
    return math.degrees(math.acos(max(-1.0, min(1.0, float(np.dot(a, b))))))


def nrm(v):
    return v/np.linalg.norm(v, axis=-1, keepdims=True) if v.ndim > 1 else v/np.linalg.norm(v)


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

# ---------- 角平分線: (頂點, 對邊中點) ----------
def bisectors(fl, n):
    """對每個頂點 k, 對邊 = (k+n//2, k+n//2+1) mod n; 中點 = 兩者中點
       奇 n（五邊形）: 「對邊」= 與頂點相對的那條邊 (k+(n+1)//2, k+(n+1)//2+1)"""
    out = []
    for f in fl:
        for k in range(n):
            if n % 2 == 0:
                j1, j2 = f[(k+n//2) % n], f[(k+n//2+1) % n]
            else:
                j1, j2 = f[(k+(n+1)//2) % n], f[(k+(n+1)//2+1) % n]
            mid = nrm(V[j1]+V[j2])
            out.append((f[k], j1, j2, mid))
    return out


bis_p = bisectors(pents, 5)
bis_q = bisectors(quads, 4)
bis_t = bisectors(tris, 3)
print(f"\n角平分線: 五邊形 {len(bis_p)} 條 (12×5), 四邊形 {len(bis_q)} (30×4), 三角形 {len(bis_t)} (20×3)")

# 幾何長度
def seg_len(pairs, mid_idx=3):
    return np.array([ang(V[p[0]], p[mid_idx]) for p in pairs])


Lp = seg_len(bis_p); Lq = seg_len(bis_q); Lt = seg_len(bis_t)
Elen = np.array([Dm[i, j] for i, j in E]).mean()


def chord(deg):
    return 2*np.sin(np.radians(deg)/2)


print(f"邊長 {Elen:.4f}°")
print(f"五邊形角平分線 {Lp.mean():.4f}° → 弦長比 {chord(Lp.mean())/chord(Elen):.6f} "
      f"(φ·sin72° = {phi*math.sin(math.radians(72)):.6f})")
print(f"四邊形中線     {Lq.mean():.4f}° → 弦長比 {chord(Lq.mean())/chord(Elen):.6f} (1.0)")
print(f"三角形中線     {Lt.mean():.4f}° → 弦長比 {chord(Lt.mean())/chord(Elen):.6f} (√3/2={math.sqrt(3)/2:.6f})")

# ---------- CMB ----------
m = hp.read_map(os.path.join(BASE, "main_problems/p14_global_routing_table/data/planck_pr3/smica2.fits"),
                field=0, verbose=False)
ns = hp.get_nside(m)
gal = SkyCoord(ra=d[:, 0]*u.deg, dec=d[:, 1]*u.deg, frame='icrs').galactic
sig = np.radians(SIGMA)/(2*np.sqrt(2*np.log(2)))
m_s = hp.remove_dipole(hp.smoothing(m, sigma=sig))
del m
T = m_s[hp.ang2pix(ns, gal.l.deg, gal.b.deg, lonlat=True)]*1e6


def Tvec(vecs):
    ra_ = np.degrees(np.arctan2(vecs[:, 1], vecs[:, 0])) % 360
    dec_ = np.degrees(np.arcsin(np.clip(vecs[:, 2], -1, 1)))
    g = SkyCoord(ra=ra_*u.deg, dec=dec_*u.deg, frame='icrs').galactic
    return m_s[hp.ang2pix(ns, g.l.deg, g.b.deg, lonlat=True)]*1e6


mids_p = np.array([p[3] for p in bis_p])
mids_q = np.array([p[3] for p in bis_q])
mids_t = np.array([p[3] for p in bis_t])
Tm_p = Tvec(mids_p); Tm_q = Tvec(mids_q); Tm_t = Tvec(mids_t)


def dT_bis(pairs, Tm):
    return np.array([abs(T[p[0]] - Tm[k]) for k, p in enumerate(pairs)])


print(f"\n[CMB |ΔT|]（頂點 vs 對邊中點，σ={SIGMA}°）")
res = {}
for nm_, pairs, Tm in (("五邊形(φ)", bis_p, Tm_p), ("四邊形(√2系)", bis_q, Tm_q), ("三角形(√3系)", bis_t, Tm_t)):
    a = dT_bis(pairs, Tm)
    nl = []
    for _ in range(600):
        Tp = rng.permutation(T)
        nl.append(np.mean([abs(Tp[p[0]] - Tm[k]) for k, p in enumerate(pairs)]))
    nl = np.array(nl)
    z = (a.mean()-nl.mean())/nl.std()
    p = (np.sum(nl <= a.mean())+1)/601
    res[nm_] = (a.mean(), nl.mean(), nl.std(), z, p)
    print(f"  {nm_:>12}: {a.mean():7.2f} vs null {nl.mean():7.2f}±{nl.std():.2f} → z={z:+.2f}, p={p:.4f}")

# 同色率（頂點色 vs 最近頂點色）
print(f"\n[著色] 對邊中點歸屬最近頂點之同色率:")
for nm_, pairs in (("五邊形", bis_p), ("四邊形", bis_q), ("三角形", bis_t)):
    same = []
    for p in pairs:
        j = int(np.argmax(V @ p[3]))
        same.append(col[p[0]] == col[j])
    print(f"  {nm_}: {np.mean(same):.4f}")

lines = ["# 64 — 角平分線（次級結構）",
         f"五邊形 {len(bis_p)}, 四邊形 {len(bis_q)}, 三角形 {len(bis_t)}",
         f"弦長比: 五邊 {chord(Lp.mean())/chord(Elen):.4f} (φ·sin72={phi*math.sin(math.radians(72)):.4f}), "
         f"四邊 {chord(Lq.mean())/chord(Elen):.4f}, 三角 {chord(Lt.mean())/chord(Elen):.4f}",
         "", "| 面型 | 觀測 | null | z | p |", "|:--|:--|:--|:--|:--|"]
lines += [f"| {k} | {v[0]:.2f} | {v[1]:.2f}±{v[2]:.2f} | {v[3]:+.2f} | {v[4]:.4f} |" for k, v in res.items()]
with open(os.path.join(DATA, "bisector_test.txt"), "w") as f:
    f.write("\n".join(lines)+"\n")
print("\nwrote data/bisector_test.txt")