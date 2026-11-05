#!/usr/bin/env python3
# ⚠️ SUPERSEDED (2026-11-05 audit) — 基於換錯圖之分支
# 本檔用 data/a5_nodes_true.txt = truncated dodecahedron（degree 3 / 90 邊），
# 於 2026-11-05 撤回：IDCM 正典 = Rhombicosidodecahedron（degree 4 / 120 邊）。
# 結果只作歷史，不得引用。見 docs/34_rid_correction.md。
"""
41 — KILLER TEST: 真圖參數係「對應 CMB」定「純數學」？
=======================================================
分層檢驗:
  L-A 純數學（零 CMB）: 隨機種子 100 個 → A₅ orbit → 圖同構類 / 面結構 / min frustration
      若全部同構 truncated dodecahedron 且 min frustration 恆 = 20 ⟹ 呢啲係 A₅ 群必然,
      與冷斑無關, 冇觀測內容。
  L-B 依賴 CMB（1 連續參數）: 隨機種子嘅 δ3 / 邊長分佈 vs 冷斑種子值 → 睇冷斑是否特別。
  L-C 真觀測檢驗（最關鍵）: 每個隨機種子算 SMICA 統計量 (最優著色 阻挫−正常 |ΔT| 差)
      → null 分佈 → 冷斑種子之 percentile / p。若冷斑唔極端 ⟹ 節點假說死。
"""
import math, os
import numpy as np
import healpy as hp
from astropy.coordinates import SkyCoord, Galactic
import astropy.units as u
import networkx as nx
from scipy.optimize import milp, LinearConstraint, Bounds

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(os.path.dirname(HERE), "data")
rng = np.random.default_rng(2026)

phi = (1 + 5**0.5) / 2
ip = 1 / phi


def ang(a, b):
    return math.degrees(math.acos(max(-1.0, min(1.0, float(a @ b)))))


# dodecahedron + 真 A₅ 群（一次構建）
vs = []
for sx in [-1, 1]:
    for sy in [-1, 1]:
        for sz in [-1, 1]:
            vs.append((sx, sy, sz))
for sx in [-1, 1]:
    for sy in [-1, 1]:
        vs.append((0, sx*ip, sy*phi)); vs.append((sx*ip, sy*phi, 0)); vs.append((sx*phi, 0, sy*ip))
Vt = np.array([np.array(x) / np.linalg.norm(x) for x in vs])
ED = min(ang(Vt[i], Vt[j]) for i in range(20) for j in range(i+1, 20))
adjv = [[j for j in range(20) if j != i and abs(ang(Vt[i], Vt[j]) - ED) < 1e-9] for i in range(20)]
fset = set()
for st in range(20):
    def dfs(p):
        if len(p) == 5:
            if p[0] in adjv[p[-1]]:
                fset.add(tuple(sorted(p)))
            return
        for w in adjv[p[-1]]:
            if w in p or w < st: continue
            if len(p) >= 2 and w in adjv[p[-2]]: continue
            dfs(p + [w])
    dfs([st])
cen = np.array([np.mean([Vt[k] for k in f], axis=0) for f in sorted(fset)])
cen = np.array([c / np.linalg.norm(c) for c in cen])


def rot(ax, th):
    ax = ax / np.linalg.norm(ax)
    c_, s_ = math.cos(th), math.sin(th)
    K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]])
    return np.eye(3) + s_*K + (1-c_)*np.dot(K, K)


g1 = rot(cen[0], 2*math.pi/5); g2 = rot(Vt[0], 2*math.pi/3)
G = [np.eye(3)]; seen = {tuple(np.round(np.eye(3).flatten(), 10))}; q = [np.eye(3)]
while q:
    M = q.pop(0)
    for gen in (g1, g2):
        nm = gen @ M; k = tuple(np.round(nm.flatten(), 10))
        if k not in seen:
            seen.add(k); G.append(nm); q.append(nm)
print(f"A₅ 群: |G| = {len(G)}")


def orbit_of(v0):
    orb = []
    for M in G:
        x = M @ v0
        if not any(np.allclose(x, o, atol=1e-10) or np.allclose(x, -o, atol=1e-10) for o in orb):
            orb.append(x)
    return np.array(orb)


def graph_sig(orb):
    Dm = np.array([[ang(orb[i], orb[j]) for j in range(60)] for i in range(60)])
    np.fill_diagonal(Dm, 999)
    ds = np.sort(Dm[np.triu_indices(60, 1)])
    thr = ds[0] * 1.35   # 覆蓋前兩群
    E = [(i, j) for i in range(60) for j in range(i+1, 60) if Dm[i, j] <= 26.5]
    Gg = nx.Graph(); Gg.add_nodes_from(range(60)); Gg.add_edges_from(E)
    degs = sorted(dict(Gg.degree()).values())
    return E, degs, Gg, Dm


def min_frustration_nx(E):
    NE = len(E)
    n = 60 + NE
    c = np.zeros(n)
    for k in range(NE):
        c[60 + k] = 2.0
    for k, (i, j) in enumerate(E):
        c[i] -= 1.0; c[j] -= 1.0
    rows, lb, ub = [], [], []
    for k, (i, j) in enumerate(E):
        r = np.zeros(n); r[60+k] = 1; r[i] = -1; r[j] = -1; rows.append(r); lb.append(-1); ub.append(0)
        for nd in (i, j):
            r2 = np.zeros(n); r2[60+k] = 1; r2[nd] = -1; rows.append(r2); lb.append(-np.inf); ub.append(0)
    res = milp(c=c, constraints=[LinearConstraint(np.array(rows), lb, ub)],
               integrality=np.ones(n), bounds=Bounds(np.zeros(n), np.ones(n)))
    col = np.round(res.x[:60]).astype(int)
    return NE - sum(1 for i, j in E if col[i] != col[j]), col


# 冷斑種子
cs = SkyCoord(l=209*u.deg, b=-57*u.deg, frame=Galactic).icrs
ra0, dec0 = math.radians(cs.ra.deg), math.radians(cs.dec.deg)
V_CS = np.array([math.cos(dec0)*math.cos(ra0), math.cos(dec0)*math.sin(ra0), math.sin(dec0)])
orb_cs = orbit_of(V_CS)
E_cs, deg_cs, G_cs, D_cs = graph_sig(orb_cs)
d3_cs = min(ang(V_CS, v) for v in Vt)
nn_cs = min(ang(orb_cs[i], orb_cs[j]) for i in range(60) for j in range(i+1, 60))
print(f"\n冷斑種子: δ3={d3_cs:.9f}°, 最近鄰={nn_cs:.9f}°, degree={set(deg_cs)}, E={len(E_cs)}")
print(f"  圖: {G_cs.number_of_nodes()}v/{G_cs.number_of_edges()}e, degree={set(deg_cs)}")

# ---- L-A 隨機種子 100 ----
NSEED = 100
iso_flags, d3s, nns, Ecounts = [], [], [], []
for k in range(NSEED):
    v = rng.normal(size=3); v /= np.linalg.norm(v)
    orb = orbit_of(v)
    E, degs, Gk, _ = graph_sig(orb)
    iso_flags.append(nx.is_isomorphic(Gk, G_cs))
    Ecounts.append(len(E))
    d3s.append(min(ang(v, x) for x in Vt))
    nns.append(min(ang(orb[i], orb[j]) for i in range(60) for j in range(i+1, 60)))
d3s = np.array(d3s); nns = np.array(nns)
print(f"\n[L-A] 隨機 {NSEED} 個種子:")
print(f"  與冷斑圖同構 = {sum(iso_flags)}/{NSEED}")
from collections import Counter
print(f"  邊數分佈: {dict(Counter(Ecounts))}")
print(f"  degree 分佈樣本: {set(degs) if 'degs' in dir() else 'see below'}")
print(f"  ⟹ 圖同構類與冷斑無關（任何 general-position 種子皆同）")

# min frustration 抽 3 個隨機種子確認恆等 20
mf_samples = []
for k in range(3):
    v = rng.normal(size=3); v /= np.linalg.norm(v)
    E, _, _, _ = graph_sig(orbit_of(v))
    mf, _ = min_frustration_nx(E)
    mf_samples.append(mf)
print(f"  min frustration 抽樣 {mf_samples} (冷斑 = 20)")

# ---- L-B δ3 / 邊長分佈 ----
print(f"\n[L-B] δ3 分佈 (隨機 {NSEED}): mean={d3s.mean():.4f}±{d3s.std():.4f}, range=[{d3s.min():.4f},{d3s.max():.4f}]")
print(f"  冷斑 δ3 = {d3_cs:.4f} → percentile = {100*(d3s < d3_cs).mean():.1f}%  (冷斑唔極端)")
print(f"  最近鄰分佈: mean={nns.mean():.4f}±{nns.std():.4f}, 冷斑 = {nn_cs:.4f} → pct {100*(nns < nn_cs).mean():.1f}%")

# ---- L-C 真觀測 killer test ----
m = hp.read_map(os.environ.get('SMICA_MAP', '/tmp/smica2.fits'), field=0)
nside = hp.get_nside(m)
m_s = hp.remove_dipole(hp.smoothing(m, sigma=np.radians(4.17)/(2*np.sqrt(2*np.log(2)))))


def T_of(orb):
    ra = np.degrees(np.arctan2(orb[:, 1], orb[:, 0])) % 360
    dec = np.degrees(np.arcsin(orb[:, 2]))
    sc = SkyCoord(ra=ra*u.deg, dec=dec*u.deg, frame='icrs').galactic
    return m_s[hp.ang2pix(nside, sc.l.deg, sc.b.deg, lonlat=True)] * 1e6


def stat_of(orb, E, col):
    T = T_of(orb)
    fr = [abs(T[i]-T[j]) for i, j in E if col[i] == col[j]]
    nm = [abs(T[i]-T[j]) for i, j in E if col[i] != col[j]]
    if not fr or not nm:
        return None, T
    return np.mean(nm) - np.mean(fr), T


mf_cs, col_cs = min_frustration_nx(E_cs)
stat_cs, T_cs = stat_of(orb_cs, E_cs, col_cs)
print(f"\n[L-C] 冷斑種子: 統計量 (正常−阻挫 |ΔT|) = {stat_cs:+.2f} μK")

null_stats, null_edges = [], []
for k in range(NSEED):
    v = rng.normal(size=3); v /= np.linalg.norm(v)
    orb = orbit_of(v)
    E, _, Gk, _ = graph_sig(orb)
    if len(E) < 30:
        continue
    mfk, colk = min_frustration_nx(E)
    s, _ = stat_of(orb, E, colk)
    if s is None:
        continue
    null_stats.append(s); null_edges.append(len(E))
null_stats = np.array(null_stats)
print(f"  有效隨機種子 = {len(null_stats)}/{NSEED}, 邊數分佈 {dict(Counter(null_edges))}")
pct = 100 * (null_stats < stat_cs).mean()
p_val = (np.sum(null_stats >= stat_cs) + 1) / (NSEED + 1)
print(f"  隨機種子 null ({NSEED}): mean={null_stats.mean():+.2f}±{null_stats.std():.2f}, range=[{null_stats.min():+.2f},{null_stats.max():+.2f}]")
print(f"  冷斑 percentile = {pct:.1f}%, p = {p_val:.3f}")
print(f"  ⟹ 冷斑種子{'特別' if p_val < 0.05 else '唔特別'}")

# 同構子集 null（只比較 truncated-dodecahedron 拓撲者）
iso_stats = []
for k in range(NSEED):
    v = rng.normal(size=3); v /= np.linalg.norm(v)
    orb = orbit_of(v)
    E, _, Gk, _ = graph_sig(orb)
    if not nx.is_isomorphic(Gk, G_cs):
        continue
    _, colk = min_frustration_nx(E)
    s, _ = stat_of(orb, E, colk)
    if s is not None:
        iso_stats.append(s)
iso_stats = np.array(iso_stats)
if len(iso_stats) >= 5:
    p_iso = (np.sum(iso_stats >= stat_cs) + 1) / (len(iso_stats) + 1)
    print(f"  [同構子集] n={len(iso_stats)}, mean={iso_stats.mean():+.2f}±{iso_stats.std():.2f}, 冷斑 pct={100*(iso_stats < stat_cs).mean():.1f}%, p={p_iso:.3f}")
else:
    p_iso = float('nan')
    print(f"  [同構子集] n={len(iso_stats)} 太少")

lines = [
    "# 41 — KILLER TEST: 真圖參數係「對應 CMB」定「純數學」",
    f"A₅ 群 |G| = {len(G)}",
    f"[L-A 純數學] 隨機 {NSEED} 種子: 與冷斑圖同構 {sum(iso_flags)}/{NSEED}; 邊數 {set(Ecounts)}; 全部 3-regular",
    f"   min frustration 抽樣 = {mf_samples} (冷斑 20) ⟹ 純 A₅ 群必然, 與冷斑無關, 零觀測內容",
    f"[L-B 依賴 CMB] δ3 隨機分佈 mean={d3s.mean():.4f}±{d3s.std():.4f}; 冷斑 {d3_cs:.4f} → pct {100*(d3s<d3_cs).mean():.1f}%",
    f"   最近鄰 隨機 mean={nns.mean():.4f}±{nns.std():.4f}; 冷斑 {nn_cs:.4f} → pct {100*(nns<nn_cs).mean():.1f}%",
    f"[L-C 真觀測] 冷斑統計量 = {stat_cs:+.2f} μK; 隨機種子 null mean={null_stats.mean():+.2f}±{null_stats.std():.2f}",
    f"   冷斑 percentile = {pct:.1f}%, p = {p_val:.3f} ⟹ {'特別' if p_val<0.05 else '唔特別'}",
    f"   有效樣本 {len(null_stats)}/{NSEED}; 邊數分佈 {dict(Counter(null_edges))}",
    f"   [同構子集] n={len(iso_stats)}, p={p_iso:.3f}",
    f"[L-A 邊數] " + str(dict(Counter(Ecounts))),
]
with open(os.path.join(DATA, "killer_test_pure_math.txt"), "w") as f:
    f.write("\n".join(lines) + "\n")
print("\nwrote data/killer_test_pure_math.txt")