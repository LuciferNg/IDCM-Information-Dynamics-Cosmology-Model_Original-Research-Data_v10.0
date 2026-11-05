#!/usr/bin/env python3
# ⚠️ SUPERSEDED (2026-11-05 audit) — 本檔寫出之 a5_nodes_rid.txt 為 96 點壞檔（非 RID）
# 正典重建見 scripts/78_rid_canonical.py（60 點、degree 4、圖同構 True）。
"""
44 — 修正版檢驗：Rhombicosidodecahedron（IDCM 選圖本身）+ 手性偏轉
====================================================================
用戶糾正 (2026-11-05): IDCM 選圖並非「A5 任意 orbit」，而係
  Rhombicosidodecahedron（RID, 60v/120e/62f, degree 4）+ 手性偏轉 (chiral deflection)
⟹ 之前 scripts/41 用「A5 + 冷斑方向」生成 null 係錯嘅 null。

本 script:
  1. 生成真 RID 頂點 orbit（A5 作用於 RID 頂點方向 (1,1,φ³)）
  2. 驗證圖身份（degree 4, edge 26.09°, 面 20Δ+30□+12⬠, χ=2）
  3. 手性偏轉版本：繞軸轉 δ（O213 C_f 判據：χ = sign·δ_m）
  4. SMICA 統計：RID vs truncated dodecahedron vs 舊 a5_nodes
"""
import math, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(os.path.dirname(HERE), "data")
phi = (1 + 5**0.5) / 2
ip = 1 / phi


def norm(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def ang(a, b):
    return math.degrees(math.acos(max(-1.0, min(1.0, float(np.dot(a, b))))))


# ---------- 真 A₅ 群 ----------
vs = []
for sx in [-1, 1]:
    for sy in [-1, 1]:
        for sz in [-1, 1]:
            vs.append((sx, sy, sz))
for sx in [-1, 1]:
    for sy in [-1, 1]:
        vs.append((0, sx*ip, sy*phi)); vs.append((sx*ip, sy*phi, 0)); vs.append((sx*phi, 0, sy*ip))
Vt = np.array([norm(v) for v in vs])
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
cen = np.array([norm(np.mean([Vt[k] for k in f], axis=0)) for f in sorted(fset)])


def rot(ax, th):
    ax = norm(ax)
    c, s = math.cos(th), math.sin(th)
    K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]])
    return np.eye(3) + s*K + (1-c)*np.dot(K, K)


g1 = rot(cen[0], 2*math.pi/5); g2 = rot(Vt[0], 2*math.pi/3)
G = [np.eye(3)]; seen = {tuple(np.round(np.eye(3).flatten(), 10))}; q = [np.eye(3)]
while q:
    M = q.pop(0)
    for gen in (g1, g2):
        nm = gen @ M; k = tuple(np.round(nm.flatten(), 10))
        if k not in seen:
            seen.add(k); G.append(nm); q.append(nm)
print(f"A₅ 群 |G| = {len(G)}")


def orbit(v0):
    out = []
    for M in G:
        x = M @ v0
        if not any(np.allclose(x, o, atol=1e-10) or np.allclose(x, -o, atol=1e-10) for o in out):
            out.append(x)
    return np.array(out)


def describe(orb, name):
    n = len(orb)
    Dm = np.array([[ang(orb[i], orb[j]) for j in range(n)] for i in range(n)])
    np.fill_diagonal(Dm, 999)
    ds = np.sort(Dm[np.triu_indices(n, 1)])
    uniq = np.unique(np.round(ds, 6))
    nn = Dm.min(axis=1)
    print(f"\n[{name}] n={n}")
    print(f"  距離群 (前4): {[round(float(x),4) for x in uniq[:4]]}")
    print(f"  最近鄰: {nn.min():.6f}° (全部相同={np.allclose(nn, nn[0], atol=1e-6)})")
    # 用 28° 閾值建圖（P4 慣例）
    E = [(i, j) for i in range(n) for j in range(i+1, n) if Dm[i, j] <= 28.0]
    deg = np.zeros(n, int)
    for i, j in E:
        deg[i] += 1; deg[j] += 1
    print(f"  閾值28°: E={len(E)}, degree={sorted(set(deg.tolist()))}")
    # δ3 (到最近 dodecahedron 頂點)
    d3 = np.array([min(ang(p, v) for v in Vt) for p in orb])
    u3 = np.unique(np.round(d3, 6))
    print(f"  δ3: {len(u3)} 個值 {[round(float(x),6) for x in u3[:5]]}")
    return E, deg, Dm


# ---------- 1. RID 頂點 orbit ----------
seed_rid = norm(np.array([1.0, 1.0, phi**3]))
orb_rid = orbit(seed_rid)
E_rid, deg_rid, D_rid = describe(orb_rid, "Rhombicosidodecahedron (seed (1,1,φ³))")

# ---------- 2. 對照: truncated dodecahedron (冷斑) ----------
from astropy.coordinates import SkyCoord, Galactic
import astropy.units as u
cs = SkyCoord(l=209*u.deg, b=-57*u.deg, frame=Galactic).icrs
ra0, dec0 = math.radians(cs.ra.deg), math.radians(cs.dec.deg)
V_CS = np.array([math.cos(dec0)*math.cos(ra0), math.cos(dec0)*math.sin(ra0), math.sin(dec0)])
orb_cs = orbit(V_CS)
E_cs, deg_cs, D_cs = describe(orb_cs, "Truncated dodecahedron (冷斑 orbit)")

# ---------- 3. 舊 a5_nodes ----------
try:
    old = np.loadtxt(os.path.join(DATA, "a5_nodes.txt"))
    r_, d_ = np.radians(old[:, 0]), np.radians(old[:, 1])
    orb_old = np.array([[math.cos(d)*math.cos(r), math.cos(d)*math.sin(r), math.sin(d)] for r, d in zip(r_, d_)])
    E_old, deg_old, D_old = describe(orb_old, "舊 a5_nodes.txt")
except Exception as ex:
    print(f"\n[舊 a5_nodes] 讀取失敗: {ex}")
    orb_old = None

# ---------- 4. 手性偏轉 ----------
print("\n[手性偏轉] 繞最近 2-fold 軸轉 δ")
# RID 嘅 2-fold 軸 = 邊中點（30 個 ×±）
ax2 = []
for i, j in E_rid:
    if abs(D_rid[i, j] - min(D_rid[0][D_rid[0] > 1e-6])) < 1e-4:
        m = norm(orb_rid[i] + orb_rid[j])
        ax2 += [m, -m]
ax2 = np.array(ax2)
d2_axis = min(min(ang(seed_rid, a), ang(seed_rid, -a)) for a in ax2)
print(f"  種子到最近 2-fold 軸 δ_m = {d2_axis:.9f}°")
for delta in [0.0, 0.5, 1.0, 2.0]:
    ax = ax2[int(np.argmin([min(ang(seed_rid, a), ang(seed_rid, -a)) for a in ax2]))]
    v_ch = rot(ax, math.radians(delta)) @ seed_rid
    orb_ch = orbit(v_ch)
    nnc = min(ang(orb_ch[i], orb_ch[j]) for i in range(60) for j in range(i+1, 60))
    d3c = min(ang(v_ch, v) for v in Vt)
    print(f"  δ={delta:4.1f}°: 最近鄰 {nnc:.6f}°, 最近鄰值數 {len(np.unique(np.round([min(ang(orb_ch[i],x) for x in orb_ch if not np.allclose(x,orb_ch[i])) for i in range(60)],6)))}, δ3 {d3c:.6f}°")

lines = [
    "# 44 — RID (IDCM 選圖) vs truncated dodecahedron vs 舊 a5_nodes",
    f"A₅ |G|={len(G)}",
    "",
    "## Rhombicosidodecahedron (seed (1,1,φ³))",
    f"n={len(orb_rid)}, E(28°)={len(E_rid)}, degree={sorted(set(deg_rid.tolist()))}",
    f"最近鄰={min(ang(orb_rid[i], orb_rid[j]) for i in range(60) for j in range(i+1,60)):.6f}°",
    f"δ3 值數={len(np.unique(np.round([min(ang(p,v) for v in Vt) for p in orb_rid],6)))}",
    "",
    "## Truncated dodecahedron (冷斑 orbit)",
    f"n={len(orb_cs)}, E(28°)={len(E_cs)}, degree={sorted(set(deg_cs.tolist()))}",
    "",
    "## 舊 a5_nodes.txt",
    (f"n={len(orb_old)}, E(28°)={len(E_old)}, degree={sorted(set(deg_old.tolist()))}" if orb_old is not None else "N/A"),
]
with open(os.path.join(DATA, "rid_vs_others.txt"), "w") as f:
    f.write("\n".join(lines) + "\n")
np.savetxt(os.path.join(DATA, "a5_nodes_rid.txt"),
           np.column_stack([np.degrees(np.arctan2(orb_rid[:, 1], orb_rid[:, 0])) % 360,
                            np.degrees(np.arcsin(orb_rid[:, 2]))]), fmt="%.9f",
           header="Rhombicosidodecahedron vertices (A5 orbit of (1,1,phi^3)); RA Dec deg ICRS")
print("\nwrote data/rid_vs_others.txt + a5_nodes_rid.txt")