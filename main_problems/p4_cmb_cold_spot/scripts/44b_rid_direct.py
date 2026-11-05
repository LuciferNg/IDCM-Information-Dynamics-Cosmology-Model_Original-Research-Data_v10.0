#!/usr/bin/env python3
# ⚠️ SUPERSEDED (2026-11-05 audit) — 本檔寫出之 a5_nodes_rid.txt 為 96 點壞檔（非 RID）
# 正典重建見 scripts/78_rid_canonical.py（60 點、degree 4、圖同構 True）。
"""
44b — 修正版：Direct Rhombicosidodecahedron 60 頂點座標 + 手性偏轉 + SMICA
==========================================================================
用戶糾正: IDCM 選圖 = Rhombicosidodecahedron (RID) + 手性偏轉, 非「A5 任意 orbit」。

RID 標準頂點（邊長 2，全排列 + 全符號）:
  A 類 (±1, ±1, ±φ³)        → 12
  B 類 (±φ², ±φ, ±2φ)       → 24
  C 類 (±(2+φ), 0, ±φ²)     → 24
  合計 60

檢驗:
  1. 幾何驗證（60 點球面、最近鄰單值、degree 4、面結構）
  2. δ3 值數（單一 orbit ⟹ 單值）
  3. 手性偏轉（繞 2-fold 軸轉 δ）
  4. SMICA 統計（與 truncated dodecahedron / 舊 a5_nodes 對照）
"""
import math, os
import itertools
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


# ---------- RID 60 頂點 ----------
def perms_signs(triple):
    out = []
    for p in set(itertools.permutations(triple)):
        for sg in itertools.product([-1, 1], repeat=3):
            out.append(tuple(s*x for s, x in zip(sg, p)))
    return out


pts = set()
for t in [(1, 1, phi**3), (phi**2, phi, 2*phi), (2+phi, 0, phi**2)]:
    for p in perms_signs(t):
        # 去重（±同一點唔算重複，因為球面點有正負）
        key = tuple(round(x, 9) for x in norm(np.array(p)))
        pts.add(key)
RID = np.array([norm(np.array(p)) for p in pts])
print(f"RID 頂點: {len(RID)} 點 (expect 60)")
print(f"  |v| min/max = {np.linalg.norm(RID,axis=1).min():.12f}/{np.linalg.norm(RID,axis=1).max():.12f}")

Dm = np.array([[ang(RID[i], RID[j]) for j in range(len(RID))] for i in range(len(RID))])
np.fill_diagonal(Dm, 999)
ds = np.sort(Dm[np.triu_indices(len(RID), 1)])
uniq = np.unique(np.round(ds, 6))
print(f"  距離群 (前6): {[round(float(x),4) for x in uniq[:6]]}")
nn = Dm.min(axis=1)
print(f"  最近鄰: min={nn.min():.9f} max={nn.max():.9f} (單值={np.allclose(nn,nn.min(),atol=1e-6)})")

E = [(i, j) for i in range(len(RID)) for j in range(i+1, len(RID)) if abs(Dm[i, j]-nn.min()) < 1e-5]
deg = np.zeros(len(RID), int)
for i, j in E:
    deg[i] += 1; deg[j] += 1
print(f"  邊數={len(E)}, degree={sorted(set(deg.tolist()))} (expect 120, {{4}})")

# 面（chordless 3/4/5-環）用 networkx planar
import networkx as nx
G = nx.Graph(); G.add_nodes_from(range(len(RID))); G.add_edges_from(E)
is_pl, emb = nx.check_planarity(G)
faces, seen_f = [], set()
for u, v in G.edges():
    for a, b in ((u, v), (v, u)):
        if (a, b) in seen_f: continue
        f = emb.traverse_face(a, b)
        for k in range(len(f)): seen_f.add((f[k], f[(k+1) % len(f)]))
        faces.append(list(f))
from collections import Counter
sz = Counter(len(f) for f in faces)
print(f"  planar={is_pl}, 面={len(faces)}, 尺寸={dict(sz)}, Euler={len(RID)-len(E)+len(faces)}")

# dodecahedron 頂點（3-fold 軸）
vs = []
for sx in [-1, 1]:
    for sy in [-1, 1]:
        for sz in [-1, 1]:
            vs.append((sx, sy, sz))
for sx in [-1, 1]:
    for sy in [-1, 1]:
        vs.append((0, sx*ip, sy*phi)); vs.append((sx*ip, sy*phi, 0)); vs.append((sx*phi, 0, sy*ip))
Vt = np.array([norm(v) for v in vs])
d3 = np.array([min(ang(p, v) for v in Vt) for p in RID])
print(f"  δ3: {len(np.unique(np.round(d3,6)))} 個值 {[round(float(x),6) for x in np.unique(np.round(d3,6))]}")

# 2-fold 軸
ax2 = []
for i, j in E:
    m = norm(RID[i] + RID[j])
    ax2 += [m, -m]
ax2 = np.array(ax2)
print(f"  2-fold 軸: {len(ax2)} (±{len(E)})")

np.savetxt(os.path.join(DATA, "a5_nodes_rid.txt"),
           np.column_stack([np.degrees(np.arctan2(RID[:, 1], RID[:, 0])) % 360,
                            np.degrees(np.arcsin(RID[:, 2]))]), fmt="%.9f",
           header="Rhombicosidodecahedron 60 vertices (standard coords); RA Dec deg")

lines = [
    "# 44b — Direct RID 60 頂點驗證",
    f"n={len(RID)}, |v| 單值={np.allclose(np.linalg.norm(RID,axis=1), np.linalg.norm(RID[0]))}",
    f"最近鄰 {nn.min():.9f}° (單值), 邊數 {len(E)}, degree {sorted(set(deg.tolist()))}",
    f"面 {len(faces)} 尺寸 {dict(sz)} Euler {len(RID)-len(E)+len(faces)}",
    f"δ3 值數 {len(np.unique(np.round(d3,6)))}: {[round(float(x),6) for x in np.unique(np.round(d3,6))]}",
]
with open(os.path.join(DATA, "rid_direct.txt"), "w") as f:
    f.write("\n".join(lines) + "\n")
print("\nwrote data/a5_nodes_rid.txt + rid_direct.txt")