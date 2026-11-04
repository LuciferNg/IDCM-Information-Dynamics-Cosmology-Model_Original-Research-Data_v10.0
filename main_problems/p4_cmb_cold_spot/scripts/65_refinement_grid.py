#!/usr/bin/env python3
"""
65 — 內生細化網格：圖 subdivision 產生新採樣點（零外部規格）
==============================================================
細化規則（內生，無新參數）:
  level-0: 60 節點, Ising 自旋 s = ±1（BFS 錨定著色）
  level-1: 120 邊中點, s_mid = (s_i + s_j)/2 ∈ {−1, 0, +1}
           ⟹ s = 0 者 = **域壁（domain wall）** = 32 條阻挫邊之中點
           s = ±1 者 = 同色邊中點（內部點）
  幾何: 中點距端點 13.05° ≫ σ=2° ⟹ 獨立採樣

檢驗（結構預言，非事後）:
  P1 域壁應該係溫度過渡區 ⟹ |T_mid − (T_i+T_j)/2| 較大
  P2 域壁兩端溫差應該較小（已知：阻挫邊 |ΔT| 低）
  P3 細化樣本 (180 點) 之自旋-溫度關係是否提供新信息

level-2 再細化: 每條細分邊再取中點 → 360 點（s 值 ∈ {−1,−0.5,0,0.5,1}）
"""
import math, os
import numpy as np
import healpy as hp
from astropy.coordinates import SkyCoord
import astropy.units as u
from collections import deque

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
DATA = os.path.join(os.path.dirname(HERE), "data")
rng = np.random.default_rng(650)
SIGMA = 2.0


def ang(a, b):
    return math.degrees(math.acos(max(-1.0, min(1.0, float(np.dot(a, b))))))


def nrmv(v):
    v = np.atleast_2d(v)
    return v/np.linalg.norm(v, axis=1, keepdims=True)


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
s0 = 2*col - 1                          # ±1
print(f"level-0: 60 節點, s=+1 {int((s0>0).sum())} / s=−1 {int((s0<0).sum())}")
print(f"  邊 120: 同色 {sum(1 for i,j in E if s0[i]==s0[j])}, 域壁 {sum(1 for i,j in E if s0[i]!=s0[j])}")

# ---------- level-1 ----------
mids, s1, parent = [], [], []
for k, (i, j) in enumerate(E):
    m = V[i]+V[j]
    mids.append(m/np.linalg.norm(m))
    s1.append((s0[i]+s0[j])/2)
    parent.append((i, j))
mids = np.array(mids); s1 = np.array(s1)
print(f"\nlevel-1: 120 中點, s_mid ∈ {{−1,0,+1}} 分佈 "
      f"{{−1: {int((s1==-1).sum())}, 0: {int((s1==0).sum())}, +1: {int((s1==1).sum())}}}")
seg = np.array([ang(V[i], V[j]) for i, j in E])
print(f"  中點距端點 = {seg.mean()/2:.4f}° ≫ σ={SIGMA}° ⟹ 獨立採樣")

# ---------- CMB ----------
m = hp.read_map(os.path.join(BASE, "main_problems/p14_global_routing_table/data/planck_pr3/smica2.fits"),
                field=0, verbose=False)
ns = hp.get_nside(m)
sig = np.radians(SIGMA)/(2*np.sqrt(2*np.log(2)))
m_s = hp.remove_dipole(hp.smoothing(m, sigma=sig))
del m


def Tof(vecs):
    ra_ = np.degrees(np.arctan2(vecs[:, 1], vecs[:, 0])) % 360
    dec_ = np.degrees(np.arcsin(np.clip(vecs[:, 2], -1, 1)))
    g = SkyCoord(ra=ra_*u.deg, dec=dec_*u.deg, frame='icrs').galactic
    return m_s[hp.ang2pix(ns, g.l.deg, g.b.deg, lonlat=True)]*1e6


T0 = Tof(V)
Tm = Tof(mids)
print(f"\nT: 節點 std {T0.std():.2f}, 中點 std {Tm.std():.2f} μK")

# ---------- P1: 域壁梯度 ----------
dev = np.array([abs(Tm[k] - (T0[i]+T0[j])/2) for k, (i, j) in enumerate(E)])
wall = (s1 == 0)
print(f"\n[P1] 中點偏離兩端平均 |T_mid − (T_i+T_j)/2|")
print(f"  域壁 (s=0, n={int(wall.sum())}): {dev[wall].mean():.2f} ± {dev[wall].std():.2f} μK")
print(f"  內部 (s=±1, n={int((~wall).sum())}): {dev[~wall].mean():.2f} ± {dev[~wall].std():.2f} μK")
obs = dev[wall].mean() - dev[~wall].mean()
nl = []
for _ in range(2000):
    p_ = rng.permutation(wall)
    nl.append(dev[p_].mean() - dev[~p_].mean())
nl = np.array(nl)
p1 = (np.sum(nl >= obs)+1)/2001
print(f"  差 = {obs:+.2f}; null {nl.mean():+.2f}±{nl.std():.2f}; p={p1:.4f}, z={(obs-nl.mean())/nl.std():+.2f}")

# ---------- P2: 域壁 vs 內部 中點溫度離散 ----------
print(f"\n[P2] 中點 |T_mid − mean(T)|")
c = np.abs(Tm - T0.mean())
print(f"  域壁 {c[wall].mean():.2f} vs 內部 {c[~wall].mean():.2f}")
obs2 = c[wall].mean()-c[~wall].mean()
nl2 = []
for _ in range(2000):
    p_ = rng.permutation(wall)
    nl2.append(c[p_].mean()-c[~p_].mean())
nl2 = np.array(nl2)
print(f"  差 = {obs2:+.2f}; p={(np.sum(nl2>=obs2)+1)/2001:.4f}, z={(obs2-nl2.mean())/nl2.std():+.2f}")

# ---------- P3: 自旋-溫度關係（180 點）----------
print(f"\n[P3] 細化樣本 180 點之自旋-溫度關係")
Tall = np.r_[T0, Tm]
sAll = np.r_[s0, s1]
for sv in (-1.0, 0.0, 1.0):
    sel = sAll == sv
    print(f"  s={sv:+.1f}: n={int(sel.sum()):3d}, T mean {Tall[sel].mean():8.2f}, std {Tall[sel].std():6.2f}")
from scipy.stats import spearmanr, pearsonr
r_all = pearsonr(sAll, Tall)
print(f"  Pearson(s, T) = {r_all.statistic:+.4f} (p={r_all.pvalue:.4f})")
# null
nrl = []
for _ in range(2000):
    nrl.append(pearsonr(sAll, rng.permutation(Tall)).statistic)
nrl = np.array(nrl)
print(f"  null {nrl.mean():+.4f}±{nrl.std():.4f}; z={(r_all.statistic-nrl.mean())/nrl.std():+.2f}")

# ---------- level-2 ----------
print(f"\n[level-2] 再細化: 每細分邊取中點")
sub_pts, sub_s = [], []
for k, (i, j) in enumerate(E):
    mi = mids[k]
    for a_, b_ in ((V[i], mi), (mi, V[j])):
        mm = a_+b_
        sub_pts.append(mm/np.linalg.norm(mm))
        sub_s.append((s0[i]+s1[k])/2 if np.allclose(a_, V[i]) else (s1[k]+s0[j])/2)
sub_pts = np.array(sub_pts); sub_s = np.array(sub_s)
print(f"  240 新點, s ∈ {sorted(set(np.round(sub_s, 2)))}")
Ts2 = Tof(sub_pts)
for sv in sorted(set(np.round(sub_s, 2))):
    sel = np.round(sub_s, 2) == sv
    print(f"    s={sv:+.2f}: n={int(sel.sum()):3d}, T mean {Ts2[sel].mean():8.2f} ± {Ts2[sel].std():6.2f}")
r2 = pearsonr(sub_s, Ts2)
print(f"  Pearson(s, T) = {r2.statistic:+.4f} (p={r2.pvalue:.4f})")

lines = ["# 65 — 內生細化網格（圖 subdivision）",
         f"level-0: 60 節點 s=±1 (同色邊 {sum(1 for i,j in E if s0[i]==s0[j])}, 域壁 {sum(1 for i,j in E if s0[i]!=s0[j])})",
         f"level-1: 120 中點 s∈{{−1,0,+1}}, 中點距端點 {seg.mean()/2:.2f}°",
         f"level-2: 240 細分點",
         "", "[P1] 中點偏離兩端平均:",
         f"  域壁 {dev[wall].mean():.2f} vs 內部 {dev[~wall].mean():.2f} → 差 {obs:+.2f}, p={p1:.4f}, z={(obs-nl.mean())/nl.std():+.2f}",
         f"[P2] 中點 |T−mean|: 域壁 {c[wall].mean():.2f} vs 內部 {c[~wall].mean():.2f} → p={(np.sum(nl2>=obs2)+1)/2001:.4f}",
         f"[P3] 180 點 Pearson(s,T) = {r_all.statistic:+.4f}, z={(r_all.statistic-nrl.mean())/nrl.std():+.2f}",
         f"[level-2] 240 點 Pearson(s,T) = {r2.statistic:+.4f} (p={r2.pvalue:.4f})"]
with open(os.path.join(DATA, "refinement_grid.txt"), "w") as f:
    f.write("\n".join(lines)+"\n")
print("\nwrote data/refinement_grid.txt")