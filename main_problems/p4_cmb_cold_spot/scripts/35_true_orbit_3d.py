#!/usr/bin/env python3
# ⚠️ SUPERSEDED (2026-11-05 audit) — 基於換錯圖之分支
# 本檔用 data/a5_nodes_true.txt = truncated dodecahedron（degree 3 / 90 邊），
# 於 2026-11-05 撤回：IDCM 正典 = Rhombicosidodecahedron（degree 4 / 120 邊）。
# 結果只作歷史，不得引用。見 docs/34_rid_correction.md。
"""
35 — 真 A₅ orbit 3D 模型（truncated dodecahedron）重建
========================================================
取代 scripts/29（基於錯 orbit）。輸入 data/a5_nodes_true.txt。
輸出:
  data/truncated_dodeca_3d.obj / _enantiomer_L.obj / _enantiomer_R.obj
  data/truncated_dodeca_chirality.txt
手性判據沿用 O213 scripts/10: δ_m = 種子到最近 2-fold 軸偏離; χ = sign·δ_m
"""
import math, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(os.path.dirname(HERE), "data")
nodes = np.loadtxt(os.path.join(DATA, "a5_nodes_true.txt"))
ra, dec = np.radians(nodes[:, 0]), np.radians(nodes[:, 1])
V = np.array([[math.cos(d) * math.cos(r), math.cos(d) * math.sin(r), math.sin(d)] for r, d in zip(ra, dec)])


def ang(a, b):
    return math.degrees(math.acos(max(-1.0, min(1.0, float(a @ b)))))


D = np.array([[ang(V[i], V[j]) for j in range(60)] for i in range(60)])
np.fill_diagonal(D, 999)
E = [(i, j) for i in range(60) for j in range(i + 1, 60) if D[i, j] <= 26.5]

import networkx as nx
G = nx.Graph()
G.add_nodes_from(range(60))
G.add_edges_from(E)
_, emb = nx.check_planarity(G)
faces, seen = [], set()
for u, v in G.edges():
    for a, b in ((u, v), (v, u)):
        if (a, b) in seen:
            continue
        f = emb.traverse_face(a, b)
        for k in range(len(f)):
            seen.add((f[k], f[(k + 1) % len(f)]))
        faces.append(f)
print(f"V={len(V)} E={len(E)} F={len(faces)}")
from collections import Counter
print("面尺寸:", dict(Counter(len(f) for f in faces)))

# ---- OBJ ----
def write_obj(path, verts, faces):
    with open(path, "w") as fh:
        fh.write("# truncated dodecahedron (true A5 orbit of CMB cold spot)\n")
        for v in verts:
            fh.write(f"v {v[0]:.9f} {v[1]:.9f} {v[2]:.9f}\n")
        for f in faces:
            fh.write("f " + " ".join(str(i + 1) for i in f) + "\n")


write_obj(os.path.join(DATA, "truncated_dodeca_3d.obj"), V, faces)
write_obj(os.path.join(DATA, "truncated_dodeca_enantiomer_R.obj"), V, faces)
write_obj(os.path.join(DATA, "truncated_dodeca_enantiomer_L.obj"), V, [list(reversed(f)) for f in faces])

# ---- 手性: 2-fold 軸 = 邊中點 (30) ----
ax2 = []
for i, j in E:
    if abs(D[i, j] - 19.468175) < 1e-3:   # matching edges → 2-fold axes
        m = V[i] + V[j]
        m /= np.linalg.norm(m)
        ax2 += [m, -m]
print(f"2-fold 軸: {len(ax2)} (±30)")

x0 = V[0]
devs = [min(ang(x0, a) for a in ax2)]
delta_m = min(devs)
devs2 = [min(min(ang(x0, a), ang(-x0, a)) for a in ax2)]
# improper 偏差: 鏡像 orbit 最優匹配
perm = list(range(60))
mirror_V = V * np.array([1, 1, -1])
resid = []
for i in range(60):
    resid.append(min(ang(mirror_V[i], V[j]) for j in range(60)))
print(f"δ_m (節點0 到最近 2-fold 軸) = {min(min(ang(x0,a),ang(x0,-a)) for a in ax2):.6f}°")
print(f"mirror(A5) 最大殘餘 = {max(resid):.6f}°")

lines = [
    "# 35 — 真 A₅ orbit 3D 模型 (truncated dodecahedron)",
    f"V={len(V)} E={len(E)} F={len(faces)} 面尺寸 {dict(Counter(len(f) for f in faces))}",
    f"Euler = {len(V)-len(E)+len(faces)}",
    f"邊距群: 19.468175°×30 (matching, 2-fold 軸) + 26.091352°×60 (三角面邊)",
    f"δ_m = {min(min(ang(x0,a),ang(x0,-a)) for a in ax2):.9f}°",
    f"mirror(A5) 最大殘餘 = {max(resid):.9f}°",
    "舊 scripts/29 版本 (rhombicosidodeca 62 面) 已作廢 — 基於錯 orbit",
]
with open(os.path.join(DATA, "truncated_dodeca_chirality.txt"), "w") as f:
    f.write("\n".join(lines) + "\n")
print("wrote truncated_dodeca_*.obj + truncated_dodeca_chirality.txt")