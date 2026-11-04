#!/usr/bin/env python3
"""
69 — 根依賴檢驗（回應 O182 批評）：60 個 BFS 根 → 30 個相異 88-邊集
=====================================================================
O182 指出：飽和著色非唯一，60 BFS 根 → 30 個相異 88-邊集 ⟹ S5 須報代表元分佈。

本 script:
  A. 對 60 個根各做 BFS 著色，收集相異 (阻挫邊集) 簽名
  B. 對每個相異代表元，計 S1（邊阻挫）與 S5（域壁極值）
  C. 報分佈：mean / std / min / max / 顯著比例
  D. S2（五邊形面）、S3（五邊形對角線）不依賴著色 → 對照確認
  E. 邊長分筒驗證（O182: 26.0913–26.1664° 兩筒）
"""
import math, os
import numpy as np
import healpy as hp
from astropy.coordinates import SkyCoord
import astropy.units as u
from collections import deque, Counter
import networkx as nx

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
DATA = os.path.join(os.path.dirname(HERE), "data")
rng = np.random.default_rng(690)
SIGMA = 2.0


def ang(a, b):
    return math.degrees(math.acos(max(-1.0, min(1.0, float(np.dot(a, b))))))


d = np.loadtxt(os.path.join(DATA, "a5_nodes.txt"))
ra, dec = np.radians(d[:, 0]), np.radians(d[:, 1])
V = np.array([[math.cos(b)*math.cos(a), math.cos(b)*math.sin(a), math.sin(b)] for a, b in zip(ra, dec)])
Dm = np.array([[ang(V[i], V[j]) for j in range(60)] for i in range(60)])
np.fill_diagonal(Dm, 999)
E = [(i, j) for i in range(60) for j in range(i+1, 60) if Dm[i, j] <= 28.0]
adj = {i: sorted(adj_i for adj_i in range(60) if adj_i != i and Dm[i, adj_i] <= 28.0) for i in range(60)}
print(f"RID: V=60, E={len(E)}")

# ---------- E. 邊長分筒 ----------
lens = np.array([Dm[i, j] for i, j in E])
uvals = np.unique(np.round(lens, 4))   # ⚠️ 勿用 u（遮蔽 astropy.units）
print(f"\n[E] 邊長分佈: {len(uvals)} 個值, range {lens.min():.6f}–{lens.max():.6f}°")
for val in uvals:
    print(f"    {val:.4f}° × {int((np.round(lens,4)==val).sum())}")
# 二分筒
mid = (lens.min()+lens.max())/2
print(f"  兩筒分割 (mid={mid:.4f}): 低筒 {int((lens<mid).sum())} 條, 高筒 {int((lens>=mid).sum())} 條")
print(f"    低筒 mean {lens[lens<mid].mean():.6f}°, 高筒 mean {lens[lens>=mid].mean():.6f}°")

# ---------- A. 60 個 BFS 根 → 相異著色 ----------
def bfs(root):
    col = np.full(60, -1, int); col[root] = 0; q = deque([root])
    while q:
        i = q.popleft()
        for j in adj[i]:
            if col[j] < 0:
                col[j] = 1-col[i]; q.append(j)
    return col


sigs = Counter()
cols = {}
for r in range(60):
    c = bfs(r)
    if (c < 0).any():
        continue
    wall_set = frozenset(tuple(sorted(e)) for k, e in enumerate(E) if c[e[0]] != c[e[1]])
    sigs[wall_set] += 1
    cols.setdefault(wall_set, c)
print(f"\n[A] 60 個 BFS 根 → {len(sigs)} 個相異 88-邊集 (域壁集)")
print(f"  每集出現次數分佈: {dict(Counter(sigs.values()))}")
print(f"  域壁集大小: {sorted(set(len(s) for s in sigs))} (應全部 88)")

# ---------- CMB ----------
m = hp.read_map(os.path.join(BASE, "main_problems/p14_global_routing_table/data/planck_pr3/smica2.fits"),
                field=0, verbose=False)
ns = hp.get_nside(m)
gal = SkyCoord(ra=d[:, 0]*u.deg, dec=d[:, 1]*u.deg, frame='icrs').galactic
sig = np.radians(SIGMA)/(2*np.sqrt(2*np.log(2)))
m_s = hp.remove_dipole(hp.smoothing(m, sigma=sig))
del m
T0 = m_s[hp.ang2pix(ns, gal.l.deg, gal.b.deg, lonlat=True)]*1e6
mids = np.array([(V[i]+V[j])/np.linalg.norm(V[i]+V[j]) for i, j in E])


def Tof(vecs):
    ra_ = np.degrees(np.arctan2(vecs[:, 1], vecs[:, 0])) % 360
    dec_ = np.degrees(np.arcsin(np.clip(vecs[:, 2], -1, 1)))
    g = SkyCoord(ra=ra_*u.deg, dec=dec_*u.deg, frame='icrs').galactic
    return m_s[hp.ang2pix(ns, g.l.deg, g.b.deg, lonlat=True)]*1e6


Tm = Tof(mids)
print(f"\nT: 節點 std {T0.std():.2f}, 中點 std {Tm.std():.2f} μK")

# ---------- B. 對每個代表元計 S1, S5 ----------
print(f"\n[B] 各代表元之統計量（σ={SIGMA}°）")
print(f"{'#':>3} | {'出現':>4} | {'S1':>8} | {'S5':>8} | {'阻挫':>4}")
rows = []
for k, (ws, cnt) in enumerate(sorted(sigs.items(), key=lambda kv: -kv[1])):
    c = cols[ws]
    wall = np.array([c[i] != c[j] for i, j in E])
    ad = np.array([abs(T0[i]-T0[j]) for i, j in E])
    s1 = ad[~wall].mean() - ad[wall].mean()
    cc = np.abs(Tm - T0.mean())
    s5 = cc[wall].mean() - cc[~wall].mean()
    rows.append((k, cnt, s1, s5, int(wall.sum())))
    if k < 8 or cnt > 1:
        print(f"{k:>3} | {cnt:>4} | {s1:+8.2f} | {s5:+8.2f} | {int(wall.sum()):>4}")

s1s = np.array([r[2] for r in rows]); s5s = np.array([r[3] for r in rows])
print(f"\n  S1: mean {s1s.mean():+.2f} ± {s1s.std():.2f}, range [{s1s.min():+.2f}, {s1s.max():+.2f}]")
print(f"  S5: mean {s5s.mean():+.2f} ± {s5s.std():.2f}, range [{s5s.min():+.2f}, {s5s.max():+.2f}]")
print(f"  S5 為正之比例: {100*(s5s>0).mean():.1f}%")

# null 分佈（用第一個代表元）
c0 = cols[sorted(sigs.items(), key=lambda kv: -kv[1])[0][0]]
wall0 = np.array([c0[i] != c0[j] for i, j in E])
cc0 = np.abs(Tm - T0.mean())
obs5 = cc0[wall0].mean() - cc0[~wall0].mean()
nl5, nl1 = [], []
ad0 = np.array([abs(T0[i]-T0[j]) for i, j in E])
obs1 = ad0[~wall0].mean() - ad0[wall0].mean()
for _ in range(600):
    pT0 = rng.permutation(T0); pTm = rng.permutation(Tm)
    pcc = np.abs(pTm - pT0.mean())
    nl5.append(pcc[wall0].mean() - pcc[~wall0].mean())
    pad = np.array([abs(pT0[i]-pT0[j]) for i, j in E])
    nl1.append(pad[~wall0].mean() - pad[wall0].mean())
nl5 = np.array(nl5); nl1 = np.array(nl1)
print(f"\n[C] 主代表元 null（600）")
print(f"  S5: obs {obs5:+.2f}, null {nl5.mean():+.2f}±{nl5.std():.2f}, "
      f"p={(np.sum(nl5>=obs5)+1)/601:.4f}, z={(obs5-nl5.mean())/nl5.std():+.2f}")
print(f"  S1: obs {obs1:+.2f}, null {nl1.mean():+.2f}±{nl1.std():.2f}, "
      f"p={(np.sum(nl1>=obs1)+1)/601:.4f}, z={(obs1-nl1.mean())/nl1.std():+.2f}")

# 全部代表元之 z（用同一 null 參數）
z5_all = (s5s - nl5.mean())/nl5.std()
z1_all = (s1s - nl1.mean())/nl1.std()
print(f"\n[D] 全部 {len(rows)} 個代表元之 z")
print(f"  S5 z: mean {z5_all.mean():+.2f} ± {z5_all.std():.2f}, range [{z5_all.min():+.2f}, {z5_all.max():+.2f}], "
      f"z>2 比例 {100*(z5_all>2).mean():.1f}%")
print(f"  S1 z: mean {z1_all.mean():+.2f} ± {z1_all.std():.2f}, range [{z1_all.min():+.2f}, {z1_all.max():+.2f}], "
      f"z>2 比例 {100*(z1_all>2).mean():.1f}%")
print(f"  (P4 原本用根=節點0; 其 z: S5={z5_all[0]:+.2f}, S1={z1_all[0]:+.2f})")

lines = ["# 69 — 根依賴檢驗（回應 O182）",
         f"邊長: {len(uvals)} 個值, {lens.min():.6f}–{lens.max():.6f}°; 兩筒 低{int((lens<mid).sum())}/高{int((lens>=mid).sum())}",
         f"60 根 → {len(sigs)} 個相異 88-邊集; 每集出現次數 {dict(Counter(sigs.values()))}",
         "", f"S1: mean {s1s.mean():+.2f}±{s1s.std():.2f}, z mean {z1_all.mean():+.2f}",
         f"S5: mean {s5s.mean():+.2f}±{s5s.std():.2f}, z mean {z5_all.mean():+.2f}",
         f"S5 為正比例 {100*(s5s>0).mean():.1f}%; z>2 比例 {100*(z5_all>2).mean():.1f}%",
         f"主代表元: S5 obs {obs5:+.2f} p={(np.sum(nl5>=obs5)+1)/601:.4f} z={(obs5-nl5.mean())/nl5.std():+.2f}"]
with open(os.path.join(DATA, "root_dependence.txt"), "w") as f:
    f.write("\n".join(lines)+"\n")
print("\nwrote data/root_dependence.txt")