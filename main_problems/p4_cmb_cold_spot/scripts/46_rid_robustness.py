#!/usr/bin/env python3
"""
46 — RID robustness：最優著色解不唯一時，阻挫邊統計是否穩健？
==============================================================
script 45 顯示 RID 圖下阻挫邊 |ΔT| = 17.18 vs 正常 60.39 (p<0.001)。
但 ILP max-cut 最優解可能不唯一 ⟹ 必須檢驗所有最優解之統計分佈。

方法:
  A. BFS 錨定著色（docs/22 原方法，節點0=冷）
  B. ILP max-cut (fix 節點0=冷)
  C. 120 個隨機微擾權重 (w + ε·U) 之 max-cut ⟹ 解分佈
  D. 每個解之 阻挫−正常 |ΔT| 差、KS p、以及「阻挫 mean < 正常 mean」成立率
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
rng = np.random.default_rng(2026)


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
print(f"RID 圖: V=60, E={NE}")

m = hp.read_map(os.environ.get('SMICA_MAP', '/tmp/smica2.fits'), field=0)
nside = hp.get_nside(m)
m_s = hp.remove_dipole(hp.smoothing(m, sigma=np.radians(4.17)/(2*np.sqrt(2*np.log(2)))))
gal = SkyCoord(ra=d[:, 0]*u.deg, dec=d[:, 1]*u.deg, frame='icrs').galactic
T = m_s[hp.ang2pix(nside, gal.l.deg, gal.b.deg, lonlat=True)] * 1e6
w = np.array([abs(T[i]-T[j]) for i, j in E])
print(f"節點 T: std={T.std():.2f}, 節點0={T[0]:.2f} μK")


def stats_of(col):
    fr = np.array([w[k] for k, (i, j) in enumerate(E) if col[i] == col[j]])
    nm = np.array([w[k] for k, (i, j) in enumerate(E) if col[i] != col[j]])
    if len(fr) < 3 or len(nm) < 3:
        return None
    return dict(nfr=len(fr), mfr=fr.mean(), mnm=nm.mean(), diff=nm.mean()-fr.mean(),
                ks=ks_2samp(fr, nm).statistic, ksp=ks_2samp(fr, nm).pvalue)


def maxcut_weight(wvec, fix=(0, 0), jitter=None):
    wv = wvec.copy()
    if jitter is not None:
        wv = wv + jitter
    N = 60 + NE
    c = np.zeros(N)
    for k in range(NE):
        c[60 + k] = 2.0 * wv[k]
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


# A. BFS 錨定（docs/22 原方法）
col_bfs = np.full(60, -1, int)
col_bfs[0] = 0
q = deque([0])
while q:
    i = q.popleft()
    for j in adj[i]:
        if col_bfs[j] < 0:
            col_bfs[j] = 1 - col_bfs[i]
            q.append(j)
s = stats_of(col_bfs)
print(f"\n[A] BFS 錨定: 冷{int((col_bfs==0).sum())}/熱{int((col_bfs==1).sum())}, 阻挫{s['nfr']}")
print(f"    |ΔT| 阻挫 {s['mfr']:.2f} vs 正常 {s['mnm']:.2f} → 差 {s['diff']:+.2f}, KS p={s['ksp']:.5f}")

# B. ILP 最優
col_ilp = maxcut_weight(w)
sB = stats_of(col_ilp)
print(f"\n[B] ILP max-cut (fix 0=冷): 冷{int((col_ilp==0).sum())}/熱{int((col_ilp==1).sum())}, 阻挫{sB['nfr']}")
print(f"    |ΔT| 阻挫 {sB['mfr']:.2f} vs 正常 {sB['mnm']:.2f} → 差 {sB['diff']:+.2f}, KS p={sB['ksp']:.5f}")

# C. 微擾權重（探測最優解流形）
diffs, ksp, nfrs = [], [], []
for _ in range(120):
    jit = rng.normal(scale=0.02*max(w.mean(), 1e-9), size=NE)
    c = maxcut_weight(w, jitter=jit)
    st = stats_of(c)
    if st:
        diffs.append(st['diff']); ksp.append(st['ksp']); nfrs.append(st['nfr'])
diffs = np.array(diffs); ksp = np.array(ksp); nfrs = np.array(nfrs)
print(f"\n[C] 120 個微擾最優解:")
print(f"    阻挫數分佈: {dict(zip(*np.unique(nfrs, return_counts=True)))}")
print(f"    Δ(正常−阻挫): mean={diffs.mean():+.2f}±{diffs.std():.2f}, min={diffs.min():+.2f}, max={diffs.max():+.2f}")
print(f"    方向為正 (阻挫<正常) 比率: {100*(diffs>0).mean():.1f}%")
print(f"    KS p<0.05 比率: {100*(ksp<0.05).mean():.1f}%; KS p<0.001 比率: {100*(ksp<0.001).mean():.1f}%")

lines = [
    "# 46 — RID robustness（最優解不唯一）",
    f"圖: V=60 E={NE} (RID, 28° 閾值)",
    f"節點0 冷斑 = {T[0]:.2f} μK; 節點 std={T.std():.2f}",
    "",
    f"[A] BFS 錨定: 冷{int((col_bfs==0).sum())}/熱{int((col_bfs==1).sum())}, 阻挫{s['nfr']}, |ΔT| 阻挫{s['mfr']:.2f} vs 正常{s['mnm']:.2f}, KS p={s['ksp']:.5f}",
    f"[B] ILP max-cut: 冷{int((col_ilp==0).sum())}/熱{int((col_ilp==1).sum())}, 阻挫{sB['nfr']}, |ΔT| 阻挫{sB['mfr']:.2f} vs 正常{sB['mnm']:.2f}, KS p={sB['ksp']:.5f}",
    f"[C] 120 微擾最優解: 阻挫數 {dict(zip(*np.unique(nfrs, return_counts=True)))}",
    f"    Δmean={diffs.mean():+.2f}±{diffs.std():.2f} (min {diffs.min():+.2f}, max {diffs.max():+.2f})",
    f"    阻挫<正常 比率 {100*(diffs>0).mean():.1f}%; KS p<0.05 比率 {100*(ksp<0.05).mean():.1f}%",
]
with open(os.path.join(DATA, "rid_robustness.txt"), "w") as f:
    f.write("\n".join(lines) + "\n")
print("\nwrote data/rid_robustness.txt")