#!/usr/bin/env python3
"""
47 — 終極 null：打亂溫度後重跑同一優化流程
============================================
問題: RID 圖下 最優 2-著色 令 阻挫邊 |ΔT| (17.18) 遠低於 正常邊 (60.39), Δ=+43.21。
      呢個係真信號，定係「max-cut 優化器必然把低溫差邊推入同色組」之必然？
判別: 打亂 60 個節點溫度 → 重跑完全同一 max-cut 流程 → 計 Δ_null 分佈。
      若 Δ_null ≈ Δ_obs ⟹ optimization artifact（無信號）
      若 Δ_null ≈ 0 ⟹ 真信號
同場加測 BFS 錨定（docs/22 原方法）之對應 null。
"""
import math, os
import numpy as np
import healpy as hp
from astropy.coordinates import SkyCoord
import astropy.units as u
from collections import deque
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.stats import ks_2samp

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(os.path.dirname(HERE), "data")
rng = np.random.default_rng(777)


def ang(a, b):
    return math.degrees(math.acos(max(-1.0, min(1.0, float(np.dot(a, b))))))


d = np.loadtxt(os.path.join(DATA, "a5_nodes.txt"))
ra, dec = np.radians(d[:, 0]), np.radians(d[:, 1])
V = np.array([[math.cos(b)*math.cos(a), math.cos(b)*math.sin(a), math.sin(b)] for a, b in zip(ra, dec)])
D = np.array([[ang(V[i], V[j]) for j in range(60)] for i in range(60)])
np.fill_diagonal(D, 999)
E = [(i, j) for i in range(60) for j in range(i+1, 60) if D[i, j] <= 28.0]
NE = len(E)
adj = {i: set() for i in range(60)}
for i, j in E:
    adj[i].add(j); adj[j].add(i)

m = hp.read_map(os.environ.get('SMICA_MAP', '/tmp/smica2.fits'), field=0)
nside = hp.get_nside(m)
m_s = hp.remove_dipole(hp.smoothing(m, sigma=np.radians(4.17)/(2*np.sqrt(2*np.log(2)))))
gal = SkyCoord(ra=d[:, 0]*u.deg, dec=d[:, 1]*u.deg, frame='icrs').galactic
T = m_s[hp.ang2pix(nside, gal.l.deg, gal.b.deg, lonlat=True)] * 1e6


def maxcut_col(wv, fix=(0, 0)):
    N = 60 + NE
    c = np.zeros(N)
    for k in range(NE):
        c[60+k] = 2.0*wv[k]
    for k, (i, j) in enumerate(E):
        c[i] -= wv[k]; c[j] -= wv[k]
    rows, lb, ub = [], [], []
    for k, (i, j) in enumerate(E):
        r = np.zeros(N); r[60+k] = 1; r[i] = -1; r[j] = -1; rows.append(r); lb.append(-1); ub.append(0)
        for nd in (i, j):
            r2 = np.zeros(N); r2[60+k] = 1; r2[nd] = -1; rows.append(r2); lb.append(-np.inf); ub.append(0)
    cons = [LinearConstraint(np.array(rows), lb, ub)]
    if fix:
        nd, val = fix
        r = np.zeros(N); r[nd] = 1
        cons.append(LinearConstraint(r.reshape(1, -1), val, val))
    res = milp(c=c, constraints=cons, integrality=np.ones(N), bounds=Bounds(np.zeros(N), np.ones(N)))
    return np.round(res.x[:60]).astype(int)


def bfs_col(Tv):
    col = np.full(60, -1, int); col[0] = 0; q = deque([0])
    while q:
        i = q.popleft()
        for j in adj[i]:
            if col[j] < 0:
                col[j] = 1 - col[i]; q.append(j)
    return col


def delta(Tv, col):
    fr = np.array([abs(Tv[i]-Tv[j]) for i, j in E if col[i] == col[j]])
    nm = np.array([abs(Tv[i]-Tv[j]) for i, j in E if col[i] != col[j]])
    if len(fr) < 3 or len(nm) < 3:
        return np.nan, np.nan
    return nm.mean() - fr.mean(), ks_2samp(fr, nm).pvalue


# 觀測
col_opt = maxcut_col(np.array([abs(T[i]-T[j]) for i, j in E]))
d_obs, p_obs = delta(T, col_opt)
col_b = bfs_col(T)
d_obs_b, p_obs_b = delta(T, col_b)
print(f"[觀測] max-cut: Δ={d_obs:+.2f} (KS p={p_obs:.5f}), 阻挫 {sum(1 for i,j in E if col_opt[i]==col_opt[j])}")
print(f"[觀測] BFS    : Δ={d_obs_b:+.2f} (KS p={p_obs_b:.5f}), 阻挫 {sum(1 for i,j in E if col_b[i]==col_b[j])}")

# null: 打亂溫度
NPERM = 200
null_opt, null_bfs = [], []
for k in range(NPERM):
    Tp = rng.permutation(T)
    wp = np.array([abs(Tp[i]-Tp[j]) for i, j in E])
    c = maxcut_col(wp)
    a, _ = delta(Tp, c)
    null_opt.append(a)
    cb = bfs_col(Tp)
    b, _ = delta(Tp, cb)
    null_bfs.append(b)
null_opt = np.array(null_opt); null_bfs = np.array(null_bfs)

print(f"\n[NULL max-cut] Δ mean={null_opt.mean():+.2f}±{null_opt.std():.2f} (min {null_opt.min():+.2f}, max {null_opt.max():+.2f})")
print(f"   觀測 {d_obs:+.2f} → percentile {100*(null_opt < d_obs).mean():.1f}%; p={(np.sum(null_opt>=d_obs)+1)/(NPERM+1):.4f}")
print(f"[NULL BFS] Δ mean={null_bfs.mean():+.2f}±{null_bfs.std():.2f}")
print(f"   觀測 {d_obs_b:+.2f} → percentile {100*(null_bfs < d_obs_b).mean():.1f}%; p={(np.sum(null_bfs>=d_obs_b)+1)/(NPERM+1):.4f}")

lines = [
    "# 47 — 終極 null：打亂溫度後重跑同一優化流程（RID）",
    f"圖: V=60 E={NE} (RID)",
    f"觀測 max-cut: Δ={d_obs:+.2f}, KS p={p_obs:.5f}, 阻挫 {sum(1 for i,j in E if col_opt[i]==col_opt[j])}",
    f"觀測 BFS    : Δ={d_obs_b:+.2f}, KS p={p_obs_b:.5f}, 阻挫 {sum(1 for i,j in E if col_b[i]==col_b[j])}",
    f"NULL max-cut ({NPERM}): {null_opt.mean():+.2f}±{null_opt.std():.2f} ⟹ 觀測 percentile {100*(null_opt<d_obs).mean():.1f}%, p={(np.sum(null_opt>=d_obs)+1)/(NPERM+1):.4f}",
    f"NULL BFS    ({NPERM}): {null_bfs.mean():+.2f}±{null_bfs.std():.2f} ⟹ 觀測 percentile {100*(null_bfs<d_obs_b).mean():.1f}%, p={(np.sum(null_bfs>=d_obs_b)+1)/(NPERM+1):.4f}",
]
with open(os.path.join(DATA, "rid_final_null.txt"), "w") as f:
    f.write("\n".join(lines) + "\n")
print("\nwrote data/rid_final_null.txt")