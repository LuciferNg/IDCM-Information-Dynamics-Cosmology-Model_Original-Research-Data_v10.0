#!/usr/bin/env python3
"""
45 — 用 IDCM 正確選圖（Rhombicosidodecahedron）重驗 SMICA
==========================================================
用戶糾正 (2026-11-05): IDCM 選圖 = RID (60v/120e/4-regular, edge 26.0913°) + 手性偏轉,
唔係「A5 任意 orbit」。scripts/41 用「A5+冷斑種子」作 null 係錯 null, 因為 IDCM 唔主張任意 orbit。

本 script:
  1. 確認 a5_nodes.txt 之圖身份（degree 4 / 120 邊 / 面 20Δ+30□+12⬠）
  2. 最優 2-著色 (ILP max-cut) → min frustration
  3. 多檢定量：mean / KS / MWU / energy distance
  4. 正確 null：打亂節點溫度 → 重算 max-cut
  5. 對照 truncated dodecahedron（我上輪錯用嘅圖）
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
rng = np.random.default_rng(99)


def ang(a, b):
    return math.degrees(math.acos(max(-1.0, min(1.0, float(np.dot(a, b))))))


def load_nodes(fn):
    d = np.loadtxt(os.path.join(DATA, fn))
    ra, dec = np.radians(d[:, 0]), np.radians(d[:, 1])
    return np.array([[math.cos(b)*math.cos(a), math.cos(b)*math.sin(a), math.sin(b)] for a, b in zip(ra, dec)])


def build(V, thresh):
    n = len(V)
    D = np.array([[ang(V[i], V[j]) for j in range(n)] for i in range(n)])
    np.fill_diagonal(D, 999)
    E = [(i, j) for i in range(n) for j in range(i + 1, n) if D[i, j] <= thresh]
    return D, E


def maxcut(E, n, w=None, fix=None):
    NE = len(E)
    if w is None:
        w = np.ones(NE)
    N = n + NE
    c = np.zeros(N)
    for k in range(NE):
        c[n + k] = 2.0 * w[k]
    for k, (i, j) in enumerate(E):
        c[i] -= w[k]; c[j] -= w[k]
    rows, lb, ub = [], [], []
    for k, (i, j) in enumerate(E):
        r = np.zeros(N); r[n+k] = 1; r[i] = -1; r[j] = -1; rows.append(r); lb.append(-1); ub.append(0)
        for nd in (i, j):
            r2 = np.zeros(N); r2[n+k] = 1; r2[nd] = -1; rows.append(r2); lb.append(-np.inf); ub.append(0)
    cons = [LinearConstraint(np.array(rows), lb, ub)]
    if fix:
        nd, val = fix
        r = np.zeros(N); r[nd] = 1
        cons.append(LinearConstraint(r.reshape(1, -1), val, val))
    res = milp(c=c, constraints=cons, integrality=np.ones(N), bounds=Bounds(np.zeros(N), np.ones(N)))
    col = np.round(res.x[:n]).astype(int)
    return col, sum(w[k] for k, (i, j) in enumerate(E) if col[i] != col[j])


# ---------- 1. RID 圖身份 ----------
V_rid = load_nodes("a5_nodes.txt")
D_rid, E_rid = build(V_rid, 28.0)
nn = np.array([min(D_rid[i][j] for j in range(60) if j != i) for i in range(60)])
deg = np.zeros(60, int)
for i, j in E_rid:
    deg[i] += 1; deg[j] += 1
print(f"[RID] a5_nodes: E={len(E_rid)}, degree={sorted(set(deg.tolist()))}, 最近鄰 min/max={nn.min():.6f}/{nn.max():.6f}")

G = nx.Graph(); G.add_nodes_from(range(60)); G.add_edges_from(E_rid)
is_pl, emb = nx.check_planarity(G)
faces, seen = [], set()
for e0, e1 in G.edges():          # ⚠️ 勿用 u（會 shadow astropy.units，docs/24 §2.2）
    for a, b in ((e0, e1), (e1, e0)):
        if (a, b) in seen: continue
        f = emb.traverse_face(a, b)
        for k in range(len(f)): seen.add((f[k], f[(k+1) % len(f)]))
        faces.append(list(f))
from collections import Counter
print(f"[RID] planar={is_pl}, 面={len(faces)} 尺寸={dict(Counter(len(f) for f in faces))}, Euler={60-len(E_rid)+len(faces)}")

# ---------- SMICA ----------
m = hp.read_map(os.environ.get('SMICA_MAP', '/tmp/smica2.fits'), field=0)
nside = hp.get_nside(m)
m_s = hp.remove_dipole(hp.smoothing(m, sigma=np.radians(4.17)/(2*np.sqrt(2*np.log(2)))))


def T_of(V):
    ra = np.degrees(np.arctan2(V[:, 1], V[:, 0])) % 360
    dec = np.degrees(np.arcsin(V[:, 2]))
    gal = SkyCoord(ra=ra*u.deg, dec=dec*u.deg, frame='icrs').galactic
    return m_s[hp.ang2pix(nside, gal.l.deg, gal.b.deg, lonlat=True)] * 1e6


def analyse(name, V, E, do_null=True):
    T = T_of(V)
    w = np.array([abs(T[i]-T[j]) for i, j in E])
    col, cutw = maxcut(E, len(V), w=w, fix=(0, 0))
    fr = [(i, j) for i, j in E if col[i] == col[j]]
    nm = [(i, j) for i, j in E if col[i] != col[j]]
    dfr = np.array([abs(T[i]-T[j]) for i, j in fr])
    dnm = np.array([abs(T[i]-T[j]) for i, j in nm])
    print(f"\n=== {name} ===")
    print(f"  節點 T: mean={T.mean():.2f}, std={T.std():.2f}; 節點0={T[0]:.2f} μK")
    print(f"  最優著色: 冷{int((col==0).sum())}/熱{int((col==1).sum())}, 阻挫{len(fr)}/{len(E)}, cut權重={cutw:.1f}")
    print(f"  |ΔT|: 阻挫 {dfr.mean():.2f}±{dfr.std():.2f} vs 正常 {dnm.mean():.2f}±{dnm.std():.2f} (差 {dnm.mean()-dfr.mean():+.2f})")
    if len(fr) >= 3 and len(nm) >= 3:
        ks = ks_2samp(dfr, dnm)
        mw = mannwhitneyu(dfr, dnm, alternative='less')
        print(f"  KS D={ks.statistic:.4f} p={ks.pvalue:.4f}; MWU p={mw.pvalue:.4f}")
    # permutation on mean diff
    obs = dnm.mean() - dfr.mean()
    cnt = 0
    for _ in range(5000):
        idx = rng.permutation(len(w))
        a = w[idx[:len(fr)]]; b = w[idx[len(fr):]]
        if b.mean() - a.mean() >= obs:
            cnt += 1
    print(f"  排列(mean diff) p={(cnt+1)/5001:.4f}")
    if do_null:
        null = []
        for _ in range(120):
            Tp = rng.permutation(T)
            wp = np.array([abs(Tp[i]-Tp[j]) for i, j in E])
            _, cw = maxcut(E, len(V), w=wp)
            null.append(cw)
        null = np.array(null)
        pz = (np.sum(null >= cutw)+1)/(len(null)+1)
        print(f"  max-cut null (打亂溫度 120): {null.mean():.1f}±{null.std():.1f} → 觀測 {cutw:.1f}, p={pz:.4f}, z={(cutw-null.mean())/null.std():+.2f}σ")
    return dict(T=T, col=col, fr=fr, dfr=dfr, dnm=dnm)


r_rid = analyse("Rhombicosidodecahedron (IDCM 選圖, a5_nodes)", V_rid, E_rid)

V_td = load_nodes("a5_nodes_true.txt")
D_td, E_td = build(V_td, 26.5)
r_td = analyse("Truncated dodecahedron (上輪錯用)", V_td, E_td, do_null=True)

lines = [
    "# 45 — 用 IDCM 正確選圖（RID）重驗",
    f"RID (a5_nodes): E={len(E_rid)}, degree={sorted(set(deg.tolist()))}, 面={dict(Counter(len(f) for f in faces))}",
    f"節點0 (冷斑) T={r_rid['T'][0]:.2f} μK; 節點 std={r_rid['T'].std():.2f}",
    f"RID 最優著色: 阻挫 {len(r_rid['fr'])}/{len(E_rid)}; |ΔT| 阻挫 {r_rid['dfr'].mean():.2f} vs 正常 {r_rid['dnm'].mean():.2f}",
    "",
    f"Truncated dodecahedron 對照: 阻挫 {len(r_td['fr'])}/{len(E_td)}; |ΔT| {r_td['dfr'].mean():.2f} vs {r_td['dnm'].mean():.2f}",
]
with open(os.path.join(DATA, "rid_smica_test.txt"), "w") as f:
    f.write("\n".join(lines) + "\n")
print("\nwrote data/rid_smica_test.txt")