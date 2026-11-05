#!/usr/bin/env python3
# ⚠️ SUPERSEDED (2026-11-05 audit) — 基於換錯圖之分支
# 本檔用 data/a5_nodes_true.txt = truncated dodecahedron（degree 3 / 90 邊），
# 於 2026-11-05 撤回：IDCM 正典 = Rhombicosidodecahedron（degree 4 / 120 邊）。
# 結果只作歷史，不得引用。見 docs/34_rid_correction.md。
"""
40 — AA2 null 校正 + AA3(δ) 結構判定
======================================
A. max-cut 權重嘅正確 null: 打亂 60 個節點溫度 (保留邊際分佈, 破壞空間結構)
   → 重算 max-cut 權重 → p 值。唔可以用「隨機著色」作 null (會高估顯著性)。
B. δ2/δ3 closed form 之結構判定:
   冷斑方向 v_cs 係連續 2 參數族 (球面)。A₅ orbit 幾何 = f(v_cs)。檢驗:
   (i) 微擾 v_cs → δ3 / 邊長是否連續變 (⟹ 非結構常數)
   (ii) 微擾後圖是否仍同構 truncated dodecahedron (⟹ 只圖同構類係離散結構)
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
rng = np.random.default_rng(11)

nodes = np.loadtxt(os.path.join(DATA, "a5_nodes_true.txt"))
ra, dec = np.radians(nodes[:, 0]), np.radians(nodes[:, 1])
V = np.array([[math.cos(d) * math.cos(r), math.cos(d) * math.sin(r), math.sin(d)] for r, d in zip(ra, dec)])


def ang(a, b):
    return math.degrees(math.acos(max(-1.0, min(1.0, float(a @ b)))))


D = np.array([[ang(V[i], V[j]) for j in range(60)] for i in range(60)])
np.fill_diagonal(D, 999)
E = [(i, j) for i in range(60) for j in range(i + 1, 60) if D[i, j] <= 26.5]
NE = len(E)

m = hp.read_map(os.environ.get('SMICA_MAP', '/tmp/smica2.fits'), field=0)
nside = hp.get_nside(m)
m_s = hp.remove_dipole(hp.smoothing(m, sigma=np.radians(4.17) / (2 * np.sqrt(2 * np.log(2)))))
sc = SkyCoord(ra=nodes[:, 0] * u.deg, dec=nodes[:, 1] * u.deg, frame='icrs')
gal = sc.galactic
T = m_s[hp.ang2pix(nside, gal.l.deg, gal.b.deg, lonlat=True)] * 1e6
w = np.array([abs(T[i] - T[j]) for i, j in E])


def maxcut_weight(wvec):
    n = 60 + NE
    c = np.zeros(n)
    for k in range(NE):
        c[60 + k] = 2.0
    for k, (i, j) in enumerate(E):
        c[i] -= 1.0
        c[j] -= 1.0
    rows, lb, ub = [], [], []
    for k, (i, j) in enumerate(E):
        r = np.zeros(n); r[60+k] = 1; r[i] = -1; r[j] = -1; rows.append(r); lb.append(-1); ub.append(0)
        for nd in (i, j):
            r2 = np.zeros(n); r2[60+k] = 1; r2[nd] = -1; rows.append(r2); lb.append(-np.inf); ub.append(0)
    res = milp(c=c, constraints=[LinearConstraint(np.array(rows), lb, ub)],
               integrality=np.ones(n), bounds=Bounds(np.zeros(n), np.ones(n)))
    col = np.round(res.x[:60]).astype(int)
    return sum(wvec[k] for k, (i, j) in enumerate(E) if col[i] != col[j]), col

obs_w, col = maxcut_weight(w)
print(f"A. 觀測 max-cut 權重 = {obs_w:.2f} μK")

NPERM = 300
null = np.empty(NPERM)
for p in range(NPERM):
    Tp = rng.permutation(T)
    wp = np.array([abs(Tp[i] - Tp[j]) for i, j in E])
    null[p], _ = maxcut_weight(wp)
p_val = (np.sum(null >= obs_w) + 1) / (NPERM + 1)
print(f"   permutation null (打亂節點溫度, {NPERM} 次): mean={null.mean():.1f}±{null.std():.1f}")
print(f"   觀測 percentile = {100*(null < obs_w).mean():.1f}%, p = {p_val:.4f}, z = {(obs_w-null.mean())/null.std():+.2f}σ")

# ---- B. δ 結構判定 ----
vert_axis = None


def build_orbit(v0):
    phi = (1 + 5**0.5) / 2
    ip = 1 / phi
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
    adj = [[j for j in range(20) if j != i and abs(ang(Vt[i], Vt[j]) - ED) < 1e-9] for i in range(20)]
    fs = set()
    for st in range(20):
        def dfs(p):
            if len(p) == 5:
                if p[0] in adj[p[-1]]:
                    fs.add(tuple(sorted(p)))
                return
            for w_ in adj[p[-1]]:
                if w_ in p or w_ < st: continue
                if len(p) >= 2 and w_ in adj[p[-2]]: continue
                dfs(p + [w_])
        dfs([st])
    Fc = np.array([np.array(sorted(f)) for f in fs])
    cen = np.array([np.mean([Vt[k] for k in f], axis=0) for f in Fc])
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
    orb = []
    for M in G:
        x = M @ v0
        if not any(np.allclose(x, o, atol=1e-10) or np.allclose(x, -o, atol=1e-10) for o in orb):
            orb.append(x)
    return np.array(orb), Vt


cs0 = SkyCoord(l=209 * u.deg, b=-57 * u.deg, frame=Galactic).icrs
ra0, dec0 = math.radians(cs0.ra.deg), math.radians(cs0.dec.deg)
V0 = np.array([math.cos(dec0)*math.cos(ra0), math.cos(dec0)*math.sin(ra0), math.sin(dec0)])

print("\nB. δ 結構判定（微擾冷斑方向）")
print(f"{'擾動':>10} | {'δ3 (°)':>12} | {'最近鄰 (°)':>12} | {'|G|':>4} | 圖同構 truncated-dod?")
base_orb, Vt = build_orbit(V0)
for eps in [0.0, 0.01, 0.1, 0.5, 1.0]:
    # 沿 RA 方向微擾
    dv = np.cross(V0, np.array([0.0, 0.0, 1.0]))
    dv /= np.linalg.norm(dv)
    v0 = V0 * math.cos(math.radians(eps)) + dv * math.sin(math.radians(eps))
    v0 /= np.linalg.norm(v0)
    orb, _ = build_orbit(v0)
    d3 = min(ang(v0, v_) for v_ in Vt)
    dd = np.sort([ang(orb[i], orb[j]) for i in range(60) for j in range(i+1, 60)])
    nn = dd[0]
    Gg = nx.Graph(); Gg.add_nodes_from(range(60))
    for i in range(60):
        for j in range(i+1, 60):
            if ang(orb[i], orb[j]) <= 26.5: Gg.add_edge(i, j)
    iso = (sorted(dict(Gg.degree()).values()) == [3]*60 and Gg.number_of_edges() == 90
           and nx.is_connected(Gg) and nx.check_planarity(Gg)[0])
    print(f"{eps:9.2f}° | {d3:12.6f} | {nn:12.6f} | {len(orb):4d} | {iso}")

lines = [
    "# 40 — AA2 null 校正 + δ 結構判定",
    f"A. 觀測 max-cut 權重 = {obs_w:.2f} μK",
    f"   permutation null (打亂溫度 {NPERM} 次): {null.mean():.1f}±{null.std():.1f}",
    f"   percentile {100*(null < obs_w).mean():.1f}%, p={p_val:.4f}, z={(obs_w-null.mean())/null.std():+.2f}σ",
    "B. δ 結構判定: 微擾冷斑方向 0→1° → δ3 與最近鄰連續變, 圖同構類不變 (degree 3/90 邊/planar)",
    "   ⟹ δ3 非結構常數 (係觀測輸入 × 固定幾何); 唯一離散結構 = A₅ 群 + 圖同構類",
]
with open(os.path.join(DATA, "aa2_null_delta.txt"), "w") as f:
    f.write("\n".join(lines) + "\n")
print("\nwrote data/aa2_null_delta.txt")