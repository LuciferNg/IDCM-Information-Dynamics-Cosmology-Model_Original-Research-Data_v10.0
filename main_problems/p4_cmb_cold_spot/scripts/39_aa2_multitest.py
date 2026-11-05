#!/usr/bin/env python3
# ⚠️ SUPERSEDED (2026-11-05 audit) — 基於換錯圖之分支
# 本檔用 data/a5_nodes_true.txt = truncated dodecahedron（degree 3 / 90 邊），
# 於 2026-11-05 撤回：IDCM 正典 = Rhombicosidodecahedron（degree 4 / 120 邊）。
# 結果只作歷史，不得引用。見 docs/34_rid_correction.md。
"""
39 — AA2 深化 + AB3/O4 等級重做
================================
AA2: 用多種檢定量重測「阻挫邊 |ΔT| 偏低」是否真無信號:
  (a) mean 差 + 排列
  (b) Kolmogorov-Smirnov
  (c) Energy distance (per-mille scale)
  (d) Mann-Whitney U
  (e) max-cut 權重分佈: 隨機 2-著色 cut 權重 vs 最優解之 percentile
AB3/O4: 節點溫度 vs 圖距離 (BFS from node 0) 層級結構 (Fibonacci 等級重做)
"""
import math, os
import numpy as np
import healpy as hp
from astropy.coordinates import SkyCoord
import astropy.units as u
import networkx as nx
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.stats import ks_2samp, mannwhitneyu

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(os.path.dirname(HERE), "data")
rng = np.random.default_rng(7)

nodes = np.loadtxt(os.path.join(DATA, "a5_nodes_true.txt"))
ra, dec = np.radians(nodes[:, 0]), np.radians(nodes[:, 1])
V = np.array([[math.cos(d) * math.cos(r), math.cos(d) * math.sin(r), math.sin(d)] for r, d in zip(ra, dec)])


def ang(a, b):
    return math.degrees(math.acos(max(-1.0, min(1.0, float(a @ b)))))


D = np.array([[ang(V[i], V[j]) for j in range(60)] for i in range(60)])
np.fill_diagonal(D, 999)
E = [(i, j) for i in range(60) for j in range(i + 1, 60) if D[i, j] <= 26.5]
NE = len(E)
G = nx.Graph(); G.add_nodes_from(range(60)); G.add_edges_from(E)

# 最優著色
def maxcut(fix=None):
    n = 60 + NE
    c = np.zeros(n)
    for k, (i, j) in enumerate(E):
        c[60+k] = 2.0; c[i] -= 1.0; c[j] -= 1.0
    rows, lb, ub = [], [], []
    for k, (i, j) in enumerate(E):
        r = np.zeros(n); r[60+k] = 1; r[i] = -1; r[j] = -1; rows.append(r); lb.append(-1); ub.append(0)
        for nd in (i, j):
            r2 = np.zeros(n); r2[60+k] = 1; r2[nd] = -1; rows.append(r2); lb.append(-np.inf); ub.append(0)
    cons = [LinearConstraint(np.array(rows), lb, ub)]
    if fix:
        nd, val = fix; r = np.zeros(n); r[nd] = 1
        cons.append(LinearConstraint(r.reshape(1, -1), val, val))
    res = milp(c=c, constraints=cons, integrality=np.ones(n), bounds=Bounds(np.zeros(n), np.ones(n)))
    return np.round(res.x[:60]).astype(int)

col = maxcut((0, 0))
fr_idx = [(i, j) for i, j in E if col[i] == col[j]]
nm_idx = [(i, j) for i, j in E if col[i] != col[j]]

m = hp.read_map(os.environ.get('SMICA_MAP', '/tmp/smica2.fits'), field=0)
nside = hp.get_nside(m)
fwhm = np.radians(4.17)
m_s = hp.remove_dipole(hp.smoothing(m, sigma=fwhm / (2 * np.sqrt(2 * np.log(2)))))
sc = SkyCoord(ra=nodes[:, 0] * u.deg, dec=nodes[:, 1] * u.deg, frame='icrs')
gal = sc.galactic
T = m_s[hp.ang2pix(nside, gal.l.deg, gal.b.deg, lonlat=True)] * 1e6

dT_fr = np.array([abs(T[i] - T[j]) for i, j in fr_idx])
dT_nm = np.array([abs(T[i] - T[j]) for i, j in nm_idx])
print(f"著色: 冷{int((col==0).sum())}/熱{int((col==1).sum())}, 阻挫 {len(fr_idx)}, 正常 {len(nm_idx)}")
print(f"|ΔT|: 阻挫 {dT_fr.mean():.2f}±{dT_fr.std():.2f}; 正常 {dT_nm.mean():.2f}±{dT_nm.std():.2f}")

# (b) KS
ks = ks_2samp(dT_fr, dT_nm)
print(f"(b) KS: D={ks.statistic:.4f}, p={ks.pvalue:.4f}")
# (d) Mann-Whitney
mw = mannwhitneyu(dT_fr, dT_nm, alternative='less')
print(f"(d) MWU (fr<nm): U={mw.statistic:.1f}, p={mw.pvalue:.4f}")

# (c) Energy distance
def energy_dist(x, y, nperm=2000):
    def ed(a, b):
        return 2 * np.mean(np.abs(a[:, None] - b[None, :])) - np.mean(np.abs(a[:, None] - a[None, :])) - np.mean(np.abs(b[:, None] - b[None, :]))
    obs = ed(x, y)
    allv = np.concatenate([x, y])
    nx = len(x)
    cnt = 0
    for _ in range(nperm):
        idx = rng.permutation(len(allv))
        if ed(allv[idx[:nx]], allv[idx[nx:]]) <= obs:
            cnt += 1
    return obs, (cnt + 1) / (nperm + 1)

ed_obs, ed_p = energy_dist(dT_fr, dT_nm)
print(f"(c) Energy distance = {ed_obs:.3f}, p = {ed_p:.4f}")

# (e) max-cut 權重分佈（權重 = Σ 異色邊 |ΔT|，越大越好）
w = np.array([abs(T[i] - T[j]) for i, j in E])
best_cut = w[[k for k, (i, j) in enumerate(E) if col[i] != col[j]]].sum()
rand_cuts = np.empty(5000)
for k in range(5000):
    c = rng.integers(0, 2, 60)
    rand_cuts[k] = sum(w[m] for m, (i, j) in enumerate(E) if c[i] != c[j])
pct = (rand_cuts < best_cut).mean()
print(f"(e) 最優 cut 權重 = {best_cut:.1f} μK; 隨機 5000 次 mean={rand_cuts.mean():.1f}±{rand_cuts.std():.1f}; percentile={100*pct:.1f}%")

# AB3/O4: BFS 層級
levels = nx.single_source_shortest_path_length(G, 0)
lvl = np.array([levels[i] for i in range(60)])
print(f"\nBFS 層級 (from node 0): 直徑={lvl.max()}, 各層節點數={[int((lvl==k).sum()) for k in range(lvl.max()+1)]}")
for k in range(lvl.max() + 1):
    sel = T[lvl == k]
    print(f"  L{k}: n={len(sel):2d}, mean={sel.mean():+7.2f}, std={sel.std():5.2f} μK, |T| mean={np.abs(sel).mean():6.2f}")
# 層級 vs |T| 相關
from scipy.stats import spearmanr, pearsonr
rho, prho = spearmanr(lvl, np.abs(T))
print(f"  層級 vs |T|: Spearman rho={rho:+.3f} (p={prho:.3f})")
# 圖距離 vs 角距
angd = np.array([ang(V[0], V[i]) for i in range(60)])
r2, p2 = pearsonr(lvl, angd)
print(f"  圖距離 vs 節點0角距: Pearson r={r2:+.3f} (p={p2:.2e})")

lines = [
    "# 39 — AA2 深化 + AB3/O4 等級重做",
    f"著色: 冷{int((col==0).sum())}/熱{int((col==1).sum())}; 阻挫 {len(fr_idx)}, 正常 {len(nm_idx)}",
    f"|ΔT|: 阻挫 {dT_fr.mean():.2f}±{dT_fr.std():.2f}; 正常 {dT_nm.mean():.2f}±{dT_nm.std():.2f}",
    f"(a) mean 差 = {dT_nm.mean()-dT_fr.mean():+.2f} μK (docs/30: p=0.3419)",
    f"(b) KS D={ks.statistic:.4f}, p={ks.pvalue:.4f}",
    f"(c) Energy distance={ed_obs:.3f}, p={ed_p:.4f}",
    f"(d) Mann-Whitney U p={mw.pvalue:.4f} (one-sided fr<nm)",
    f"(e) 最優 cut 權重 {best_cut:.1f}; 隨機 mean {rand_cuts.mean():.1f}±{rand_cuts.std():.1f}; percentile {100*pct:.1f}%",
    f"O4 BFS 直徑={lvl.max()}; 層級節點數 {[int((lvl==k).sum()) for k in range(lvl.max()+1)]}",
    f"O4 層級 vs |T| Spearman rho={rho:+.3f} (p={prho:.3f})",
    f"圖距離 vs 角距 Pearson r={r2:+.3f} (p={p2:.2e})",
]
with open(os.path.join(DATA, "aa2_multitest.txt"), "w") as f:
    f.write("\n".join(lines) + "\n")
print("\nwrote data/aa2_multitest.txt")