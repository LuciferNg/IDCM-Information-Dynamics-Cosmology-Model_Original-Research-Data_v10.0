#!/usr/bin/env python3
# ⚠️ SUPERSEDED (2026-11-05 audit) — 基於換錯圖之分支
# 本檔用 data/a5_nodes_true.txt = truncated dodecahedron（degree 3 / 90 邊），
# 於 2026-11-05 撤回：IDCM 正典 = Rhombicosidodecahedron（degree 4 / 120 邊）。
# 結果只作歷史，不得引用。見 docs/34_rid_correction.md。
"""
36 — AA1/AA2: 真圖 (truncated dodecahedron) 最優 2-著色 + SMICA 統計重檢
=========================================================================
scripts/34 用 BFS 貪心（非最優）。本 script 用精確 ILP max-cut:
  對 2-著色 c: 阻挫邊 = 同色邊 = E - cut(c)
  min frustration ⟺ max cut
錨定約束 (節點0 = 冷) 下求 max-cut，並對 60 個錨點各求一次（錨點唯一性）。

輸出 data/optimal_coloring_stats.txt
"""
import math, os
import numpy as np
import healpy as hp
from astropy.coordinates import SkyCoord
import astropy.units as u
import networkx as nx
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import lil_matrix

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(os.path.dirname(HERE), "data")
rng = np.random.default_rng(42)

nodes = np.loadtxt(os.path.join(DATA, "a5_nodes_true.txt"))
ra, dec = np.radians(nodes[:, 0]), np.radians(nodes[:, 1])
V = np.array([[math.cos(d) * math.cos(r), math.cos(d) * math.sin(r), math.sin(d)] for r, d in zip(ra, dec)])


def ang(a, b):
    return math.degrees(math.acos(max(-1.0, min(1.0, float(a @ b)))))


D = np.array([[ang(V[i], V[j]) for j in range(60)] for i in range(60)])
np.fill_diagonal(D, 999)
edges = [(i, j) for i in range(60) for j in range(i + 1, 60) if D[i, j] <= 26.5]
NE = len(edges)
print(f"真 orbit 圖: V=60, E={NE}")


def maxcut_ilp(fix_node=None):
    """精確 max-cut。fix_node: (node, value) 錨定約束。"""
    # vars: x_0..x_59 (0/1), z_0..z_{NE-1} (= x_i AND x_j)
    n = 60 + NE
    c = np.zeros(n)
    for k, (i, j) in enumerate(edges):
        c[60 + k] = 2.0           # minimize 2*z - x_i - x_j  ⟺ maximize cut
    c[:60] = 0.0
    for i, j in edges:
        c[i] -= 1.0
        c[j] -= 1.0

    rows = []
    ub = []
    lb = []
    # z_ij >= x_i + x_j - 1
    for k, (i, j) in enumerate(edges):
        r = np.zeros(n)
        r[60 + k] = 1.0
        r[i] = -1.0
        r[j] = -1.0
        rows.append(r)
        lb.append(-1.0)
        ub.append(0.0)
        # z_ij >= 0, z_ij <= x_i, z_ij <= x_j
        r2 = np.zeros(n); r2[60 + k] = 1.0; r2[i] = -1.0
        rows.append(r2); lb.append(-np.inf); ub.append(0.0)
        r3 = np.zeros(n); r3[60 + k] = 1.0; r3[j] = -1.0
        rows.append(r3); lb.append(-np.inf); ub.append(0.0)
    A = np.array(rows)
    cons = [LinearConstraint(A, lb, ub)]
    if fix_node is not None:
        nd, val = fix_node
        r = np.zeros(n); r[nd] = 1.0
        cons.append(LinearConstraint(r.reshape(1, -1), val, val))
    res = milp(c=c, constraints=cons, integrality=np.ones(n),
               bounds=Bounds(np.zeros(n), np.ones(n)))
    x = np.round(res.x[:60]).astype(int)
    cut = sum(1 for i, j in edges if x[i] != x[j])
    return x, cut, res.fun


# ---- 無約束 ----
x0, cut0, _ = maxcut_ilp()
print(f"無約束 max-cut = {cut0}/{NE}, min frustration = {NE-cut0}")

# ---- 錨定節點 0 = 冷 (0) ----
xa, cuta, _ = maxcut_ilp((0, 0))
print(f"錨定節點0 max-cut = {cuta}/{NE}, min frustration = {NE-cuta}")
print(f"錨定著色: 冷={int((xa==0).sum())}, 熱={int((xa==1).sum())}")

# ---- 60 錨點 ----
cuts_anchor = []
for a in range(60):
    _, ca, _ = maxcut_ilp((a, 0))
    cuts_anchor.append(ca)
cuts_anchor = np.array(cuts_anchor)
print(f"60 錨點 max-cut: min={cuts_anchor.min()}, max={cuts_anchor.max()}, 相同值數={len(set(cuts_anchor.tolist()))}")

# ---- SMICA ----
m = hp.read_map(os.environ.get('SMICA_MAP', '/tmp/smica2.fits'), field=0)
nside = hp.get_nside(m)
fwhm = np.radians(4.17)
m_s = hp.remove_dipole(hp.smoothing(m, sigma=fwhm / (2 * np.sqrt(2 * np.log(2)))))
sc = SkyCoord(ra=nodes[:, 0] * u.deg, dec=nodes[:, 1] * u.deg, frame='icrs')
gal = sc.galactic
pix = hp.ang2pix(nside, gal.l.deg, gal.b.deg, lonlat=True)
T = m_s[pix] * 1e6
print(f"節點溫度 std={T.std():.2f}, 節點0={T[0]:.2f} μK")

dT = np.array([abs(T[i] - T[j]) for i, j in edges])


def stats(color):
    fr = [abs(T[i] - T[j]) for i, j in edges if color[i] == color[j]]
    nm = [abs(T[i] - T[j]) for i, j in edges if color[i] != color[j]]
    if not fr or not nm:
        return None
    return np.mean(fr), np.mean(nm), len(fr)


for label, col in (("BFS 貪心(34)", None), ("最優 max-cut(錨0)", xa), ("無約束最優", x0)):
    if col is None:
        continue
    fr, nm, nfr = stats(col)
    print(f"{label}: 阻挫 {nfr} 條 mean={fr:.2f}; 正常 mean={nm:.2f}; 差={nm-fr:+.2f} μK")

fr, nm, nfr = stats(xa)
obs = nm - fr
# 排列檢驗
cnt = 0
diffs = np.empty(10000)
for k in range(10000):
    idx = rng.permutation(NE)
    d = dT[idx[nfr:]].mean() - dT[idx[:nfr]].mean()
    diffs[k] = d
    if d >= obs:
        cnt += 1
p_perm = (cnt + 1) / 10001
print(f"排列檢驗(最優著色): p={p_perm:.4f}, 觀測={obs:+.2f}, {obs/diffs.std():.2f}σ")

# 隨機著色對照 (同 冷/熱 比例)
nc = int((xa == 0).sum())
rand = np.empty(5000)
for k in range(5000):
    idx = rng.permutation(60)
    c = np.ones(60, int)
    c[idx[:nc]] = 0
    same = [abs(T[i] - T[j]) for i, j in edges if c[i] == c[j]]
    rand[k] = np.mean(same)
z_sh = (fr - rand.mean()) / rand.std()
print(f"隨機著色({nc}/{60-nc}): {rand.mean():.2f}±{rand.std():.2f}; 最優={fr:.2f}; z={z_sh:+.2f}σ")

# 錨點 0 vs 其他錨點最優解之 |ΔT| 比較
best = []
for a in range(60):
    _, ca, _ = maxcut_ilp((a, 0))
    best.append(ca)
best = np.array(best)

lines = [
    "# 36 — 真圖最優 2-著色 (ILP max-cut) + SMICA 重檢",
    f"圖: V=60 E={NE} degree 3 (truncated dodecahedron)",
    f"無約束 max-cut = {cut0}, min frustration = {NE-cut0}  (結構下界: 20 個三角形各 ≥1 = 20)",
    f"錨定節點0 max-cut = {cuta}, min frustration = {NE-cuta}, 冷/熱 = {int((xa==0).sum())}/{int((xa==1).sum())}",
    f"60 錨點 max-cut 值域 [{cuts_anchor.min()}, {cuts_anchor.max()}] 相異值 {len(set(cuts_anchor.tolist()))} 個",
    f"錨定最優著色 |ΔT|: 阻挫({nfr}) {fr:.2f} vs 正常 {nm:.2f} 差 {obs:+.2f} μK",
    f"排列檢驗 p={p_perm:.4f} ({obs/diffs.std():.2f}σ)",
    f"隨機著色 z={z_sh:+.2f}σ",
    f"節點0 T={T[0]:.2f} μK; 節點 std={T.std():.2f}",
    f"對照 scripts/34 (BFS 貪心): 阻挫 24, z=+1.14σ, p=0.7525",
]
with open(os.path.join(DATA, "optimal_coloring_stats.txt"), "w") as f:
    f.write("\n".join(lines) + "\n")
print("wrote data/optimal_coloring_stats.txt")