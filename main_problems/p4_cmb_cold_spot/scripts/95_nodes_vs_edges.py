#!/usr/bin/env python3
"""
95 — 讀節點 vs 讀邊線：信息量之分野
========================================
問題：「重點到底是閱讀節點，還是邊線？」

三個不同命题，必須分開：
  A. 讀**節點**（60 個位置取 T）          → 測量
  B. 用**邊線**把節點值相減（|ΔT|）        → 投影（同一 60 維向量之函數）
  C. 在**邊中點**實際採樣（120 個新位置）  → 新測量（可增信息）

本檔量化：
  ① 節點 vs 中點之空間相關（13.05° ≫ 相關長度 2.67° ⟹ 應近獨立）
  ② 中點是否重現 φ 信號（獨立檢驗）
  ③ 把「邊線組合」與「邊上採樣」之信息量分開報告

輸出: data/nodes_vs_edges.txt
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
P14 = os.path.join(BASE, "main_problems/p14_global_routing_table/data/planck_pr3")
SIGMA, NS, NMC = 2.0, 512, 50000
rng = np.random.default_rng(950)


def ang(a, b):
    return math.degrees(math.acos(max(-1.0, min(1.0, float(np.dot(a, b))))))


d = np.loadtxt(os.path.join(DATA, "a5_nodes.txt"))
ra, dec = np.radians(d[:, 0]), np.radians(d[:, 1])
V = np.array([[math.cos(b)*math.cos(a), math.cos(b)*math.sin(a), math.sin(b)]
              for a, b in zip(ra, dec)])
Dm = np.array([[ang(V[i], V[j]) for j in range(60)] for i in range(60)])
np.fill_diagonal(Dm, 999)
E = [(i, j) for i in range(60) for j in range(i+1, 60) if Dm[i, j] <= 28.0]
lens = np.array([Dm[i, j] for i, j in E])
ISP = lens >= (lens.min()+lens.max())/2

G = nx.Graph(); G.add_nodes_from(range(60)); G.add_edges_from(E)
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

# 中點（球面）
def midpoint(i, j):
    m = V[i] + V[j]
    return m/np.linalg.norm(m)


MIDS = np.array([midpoint(i, j) for i, j in E])          # 120 個中點
# 中點 → 邊索引
eidx = {tuple(sorted(e)): k for k, e in enumerate(E)}
# 面 → 中點環（依面頂點順序）
face_mid = []
for f in faces:
    ring = [eidx[tuple(sorted((f[k], f[(k+1) % len(f)])))] for k in range(len(f))]
    face_mid.append((len(f), ring))
print(f"節點 60 | 邊 120 | 中點 120 | 面 {len(faces)}")

# 節點-中點距離（應 13.05°）
dmin = min(ang(V[i], MIDS[k]) for k in range(120) for i in range(60))
print(f"節點↔中點 最近角距 = {dmin:.4f}°（≫ 平滑相關長度 ~2.67° ⟹ 近獨立）")

m = hp.read_map(os.path.join(P14, "smica2.fits"), field=0, verbose=False)
sig = np.radians(SIGMA)/(2*np.sqrt(2*np.log(2)))
m = hp.remove_dipole(hp.smoothing(m, sigma=sig))
M = hp.ud_grade(m, NS)*1e6
del m


def pix(Vs):
    r = np.degrees(np.arctan2(Vs[:, 1], Vs[:, 0])) % 360
    de = np.degrees(np.arcsin(np.clip(Vs[:, 2], -1, 1)))
    g = SkyCoord(ra=r*u.deg, dec=de*u.deg, frame='icrs').galactic
    return hp.ang2pix(NS, g.l.deg, g.b.deg, lonlat=True)


TN = M[pix(V)]
TM = M[pix(MIDS)]
print(f"\n讀數: 節點 60 (rms {TN.std():.2f} μK) | 中點 120 (rms {TM.std():.2f} μK)")

# ---- ① 節點 vs 中點相關（經驗）----
# 每條邊：兩端節點平均 vs 中點值
avg_end = np.array([(TN[i]+TN[j])/2 for i, j in E])
r_em = np.corrcoef(avg_end, TM)[0, 1]
print(f"① 邊兩端平均 vs 中點值: r = {r_em:+.3f}")
print("   （若 ≈0 ⟹ 中點是獨立讀數；若 ≈1 ⟹ 中點只是插值）")


# ---- ② 中點 φ 信號 ----
def mid_stats(T):
    """中點環統計：五邊形環上相鄰中點 |ΔT| vs 四邊形環"""
    def ring_mean(sz):
        vals = []
        for n, ring in face_mid:
            if n != sz:
                continue
            vals.append(np.mean([abs(T[ring[k]]-T[ring[(k+1) % n]]) for k in range(n)]))
        return np.mean(vals) if vals else np.nan
    return ring_mean(4) - ring_mean(5)     # >0 ⟹ 五邊形環較冷（同 S7 方向）


def node_stats(T):
    ad = np.array([abs(T[i]-T[j]) for i, j in E])
    return ad[~ISP].mean() - ad[ISP].mean()


obs_node = node_stats(TN)
obs_mid = mid_stats(TM)
print(f"\n② 節點 S7 = {obs_node:+.2f} μK（已知 +12.47）")
print(f"   中點環統計 = {obs_mid:+.2f} μK（五邊形環 vs 四邊形環）")

# GRF null（180 點聯合協方差）
P = np.vstack([V, MIDS])
n = 180
D = np.array([[ang(P[i], P[j]) for j in range(n)] for i in range(n)])
np.fill_diagonal(D, 0.0)
x = np.cos(np.radians(D))
cl = hp.anafast(M, lmax=3*NS-1)
lmax = len(cl)-1
C = np.zeros((n, n))
P2 = np.ones_like(x); C += (2*0+1)/(4*math.pi)*cl[0]*P2
P1 = x;               C += (2*1+1)/(4*math.pi)*cl[1]*P1
for l in range(2, lmax+1):
    Pl = ((2*l-1)*x*P1 - (l-1)*P2)/l
    C += (2*l+1)/(4*math.pi)*cl[l]*Pl
    P2, P1 = P1, Pl
C = (C+C.T)/2 + np.eye(n)*1e-12
print(f"\n協方差 sanity: sqrt(C_ii) = {np.sqrt(np.diag(C)).mean():.2f} (map rms {M.std():.2f})")

draws = rng.multivariate_normal(np.zeros(n), C, size=NMC)
nn = np.array([node_stats(t[:60]) for t in draws[:20000]])
mm = np.array([mid_stats(t[60:]) for t in draws[:20000]])
z_node = (obs_node-nn.mean())/nn.std()
z_mid = (obs_mid-mm.mean())/mm.std()
print(f"\n節點 S7: null {nn.mean():+.2f}±{nn.std():.2f} ⟹ z = {z_node:+.2f}σ")
print(f"中點環  : null {mm.mean():+.2f}±{mm.std():.2f} ⟹ z = {z_mid:+.2f}σ")

r_nm = np.corrcoef(nn, mm)[0, 1]
print(f"\n③ 兩統計量在 null 下之相關: r = {r_nm:+.3f}")
print("   （|r| 小 ⟹ 中點提供**獨立**信息）")

# 聯合
if abs(r_nm) < 0.95:
    dM2 = (z_node**2 - 2*r_nm*z_node*z_mid + z_mid**2)/(1-r_nm**2)
    from scipy.stats import chi2
    p = chi2.sf(dM2, 2)
    print(f"   2D 聯合: d_M²={dM2:.3f} p={p:.4f} z={float(np.sqrt(chi2.isf(p,1))):.2f}σ")

lines = ["# 95 — 讀節點 vs 讀邊線", "",
         f"節點 60, 中點 120；節點↔中點最近角距 {dmin:.2f}°（> 相關長度 2.67°）", "",
         f"① 邊兩端平均 vs 中點值  r = {r_em:+.3f}",
         f"② 節點 S7 = {obs_node:+.2f} μK, z = {z_node:+.2f}σ",
         f"   中點環統計 = {obs_mid:+.2f} μK, z = {z_mid:+.2f}σ",
         f"③ null 下兩者相關 r = {r_nm:+.3f}"]
open(os.path.join(DATA, "nodes_vs_edges.txt"), "w").write("\n".join(lines)+"\n")
print("\nwrote data/nodes_vs_edges.txt")