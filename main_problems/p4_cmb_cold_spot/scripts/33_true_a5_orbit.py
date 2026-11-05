#!/usr/bin/env python3
# ⚠️ SUPERSEDED (2026-11-05 audit) — 基於換錯圖之分支
# 本檔用 data/a5_nodes_true.txt = truncated dodecahedron（degree 3 / 90 邊），
# 於 2026-11-05 撤回：IDCM 正典 = Rhombicosidodecahedron（degree 4 / 120 邊）。
# 結果只作歷史，不得引用。見 docs/34_rid_correction.md。
"""
33 — 真 A₅ orbit 重建 + 圖結構重算（上游修正）
=================================================
依 O1/edge-length handoff 規格 (open_problems_fresh/o1_edge_length/07_r2_upstream_fix_spec.md):
  g1 必須繞**真面中心**（verts 5-cycle 平均），唔可以用 (0,±1,±φ)。

輸入: 冷斑 (l,b)=(209°,-57°) → ICRS 向量
輸出:
  data/a5_nodes_true.txt        — 真 A₅ orbit 60 節點 (RA, Dec)
  data/a5_true_graph_analysis.txt — 圖結構 + 著色 + 阻挫

對照 (舊, 錯軸):
  a5_nodes.txt: 最近鄰 26.0914°, degree 4, 120 邊, Rhombicosidodecahedron, 阻挫 32
"""
import math, os
import numpy as np
from astropy.coordinates import SkyCoord, Galactic
import astropy.units as u

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(os.path.dirname(HERE), "data")
phi = (1 + 5**0.5) / 2
inv_phi = 1 / phi


def norm(v):
    v = np.asarray(v, dtype=float)
    return v / np.linalg.norm(v)


def ang(a, b):
    return math.degrees(math.acos(max(-1.0, min(1.0, float(np.dot(a, b))))))


# ---------- dodecahedron ----------
verts = []
for sx in [-1, 1]:
    for sy in [-1, 1]:
        for sz in [-1, 1]:
            verts.append((sx, sy, sz))
for sx in [-1, 1]:
    for sy in [-1, 1]:
        verts.append((0, sx * inv_phi, sy * phi))
        verts.append((sx * inv_phi, sy * phi, 0))
        verts.append((sx * phi, 0, sy * inv_phi))
verts_n = np.array([norm(v) for v in verts])

EDGE = min(ang(verts_n[i], verts_n[j]) for i in range(20) for j in range(i + 1, 20))
adj = [[j for j in range(20) if j != i and abs(ang(verts_n[i], verts_n[j]) - EDGE) < 1e-9] for i in range(20)]
fs = set()
for st in range(20):
    def _dfs(p):
        if len(p) == 5:
            if p[0] in adj[p[-1]]:
                fs.add(tuple(sorted(p)))
            return
        for w in adj[p[-1]]:
            if w in p or w < st:
                continue
            if len(p) >= 2 and w in adj[p[-2]]:
                continue
            _dfs(p + [w])
    _dfs([st])
faces_true = sorted(fs)
faces_true_n = np.array([norm(np.mean([verts_n[v] for v in f], axis=0)) for f in faces_true])


def rot_matrix(axis, angle):
    axis = norm(axis)
    c, s = math.cos(angle), math.sin(angle)
    K = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]])
    return np.eye(3) + s * K + (1 - c) * np.dot(K, K)


g1 = rot_matrix(faces_true_n[0], 2 * math.pi / 5)
g2 = rot_matrix(verts_n[0], 2 * math.pi / 3)
G = [np.eye(3)]
seen = {tuple(np.round(np.eye(3).flatten(), 10))}
queue = [np.eye(3)]
while queue:
    M = queue.pop(0)
    for gen in (g1, g2):
        new = gen @ M
        k = tuple(np.round(new.flatten(), 10))
        if k not in seen:
            seen.add(k)
            G.append(new)
            queue.append(new)
print(f"真 A₅ 群: |G| = {len(G)}")

# ---------- 冷斑種子 ----------
cs = SkyCoord(l=209 * u.deg, b=-57 * u.deg, frame=Galactic).icrs
ra0, dec0 = math.radians(cs.ra.deg), math.radians(cs.dec.deg)
V0 = np.array([math.cos(dec0) * math.cos(ra0), math.cos(dec0) * math.sin(ra0), math.sin(dec0)])

orbit = []
for M in G:
    x = M @ V0
    if not any(np.allclose(x, o, atol=1e-9) or np.allclose(x, -o, atol=1e-9) for o in orbit):
        orbit.append(x)
orbit = np.array(orbit)
print(f"orbit: {len(orbit)} 節點")

# 全部對齊到半球（避免 ± 二義）
for i in range(len(orbit)):
    if orbit[i] @ V0 < 0 and i > 0:
        pass  # 保留原樣（orbit 本身已是單選）

# ---------- 邊 = 最近鄰（距離分佈分群，唔用 guessed tol）----------
d = np.array([[ang(orbit[i], orbit[j]) for j in range(60)] for i in range(60)])
np.fill_diagonal(d, 999)
ds = d[np.triu_indices(60, 1)]
vals, counts = np.unique(np.round(ds, 6), return_counts=True)
print("兩兩角距分佈 (前 8 群):")
for v, c in list(zip(vals, counts))[:8]:
    print(f"   {v:12.6f}°  ×{c}")
nn = d.min(axis=1)
print(f"每點最近鄰: min={nn.min():.9f} max={nn.max():.9f}")
edge_d = float(vals[0])
# 規格 §6: 真 orbit = degree 3 / 90 邊 → 邊集 = 兩個最短距離群 (19.4682 + 26.0914)
# 用 26.5° 閾值（= 第二群 26.0914 之上、第三群 29.965 之下）作圖定義
THRESH = 26.5
E = [(i, j) for i in range(60) for j in range(i + 1, 60) if d[i, j] <= THRESH]
deg = np.zeros(60, int)
for i, j in E:
    deg[i] += 1
    deg[j] += 1
print(f"邊距群: {float(vals[0]):.9f}° ×{int(counts[0])} + {float(vals[1]):.9f}° ×{int(counts[1])}")
print(f"閾值 {THRESH}° 下: 邊數 = {len(E)}, degree 分佈 = {dict(zip(*np.unique(deg, return_counts=True)))}  (規格: 90 邊, degree 3)")

# ---------- 面 = planar embedding faces (networkx) ----------
import networkx as nx
from collections import Counter
G = nx.Graph()
G.add_nodes_from(range(60))
G.add_edges_from(E)
is_pl, emb = nx.check_planarity(G)
print(f"planar = {is_pl}")
faces = []
seen_f = set()
for u, v in G.edges():
    for a, b in ((u, v), (v, u)):
        key = (a, b)
        if key in seen_f:
            continue
        f = emb.traverse_face(a, b)
        for k in range(len(f)):
            seen_f.add((f[k], f[(k + 1) % len(f)]))
        if len(f) >= 3:
            faces.append(list(f))
sizes = Counter(len(f) for f in faces)
print(f"面: {len(faces)} 個, 尺寸分佈 = {dict(sizes)}")
print(f"Euler: V-E+F = 60-{len(E)}+{len(faces)} = {60-len(E)+len(faces)}")
tris = sum(1 for f in faces if len(f) == 3)
print(f"三角形面 = {tris}; 邊長分類: 19.4682°={sum(1 for i,j in E if abs(d[i,j]-19.468175)<1e-4)}, 26.0914°={sum(1 for i,j in E if abs(d[i,j]-26.091352)<1e-4)}")

# ---------- 錨定 2-著色 (BFS 貪心; 圖含奇環 ⟹ 必有阻挫) ----------
nbr = {i: [j for j in range(60) if (min(i, j), max(i, j)) in set(E)] for i in range(60)}
color = np.full(60, -1, int)
color[0] = 0
stack = [0]
while stack:
    i = stack.pop()
    for j in nbr[i]:
        if color[j] < 0:
            color[j] = 1 - color[i]
            stack.append(j)
frust = [(i, j) for i, j in E if color[i] == color[j]]
print(f"著色: 冷(0)={int((color==0).sum())}, 熱(1)={int((color==1).sum())}, uncolored={int((color<0).sum())}")
print(f"阻挫邊 = {len(frust)} / 總邊 {len(E)}")
frust_per_face = {}
for f in faces:
    n = sum(1 for k in range(len(f)) if color[f[k]] == color[f[(k + 1) % len(f)]])
    frust_per_face.setdefault(len(f), []).append(n)
for sz, lst in sorted(frust_per_face.items()):
    print(f"  {sz}-環: {len(lst)} 個, 每面同色邊 = {sorted(set(lst))} (counts {dict(zip(*np.unique(lst, return_counts=True)))})")

# ---------- δ3 ----------
d3 = np.array([min(ang(o, v) for v in verts_n) for o in orbit])
print(f"δ3: min/max = {d3.min():.12f}/{d3.max():.12f} (單值判準)")
# 對徑點
anti = [j for j in range(60) if ang(orbit[0], orbit[j]) > 170]
print(f"對徑 (與節點0角距>170°): {anti}, 角距 = {[round(ang(orbit[0],orbit[j]),6) for j in anti]}")

# ---------- 輸出 ----------
ra = np.degrees(np.arctan2(orbit[:, 1], orbit[:, 0])) % 360
dec = np.degrees(np.arcsin(orbit[:, 2]))
np.savetxt(os.path.join(DATA, "a5_nodes_true.txt"), np.column_stack([ra, dec]), fmt="%.9f",
           header="true A5 orbit of cold spot (l=209,b=-57); 60 nodes; RA Dec deg (ICRS)")

lines = [
    "# 33 — 真 A₅ orbit 圖結構（上游修正版）",
    f"|G| = {len(G)} (真 A₅, 保持 dodecahedron 頂點 20/20)",
    f"節點 = 冷斑 A₅ orbit, 60 點",
    f"最近鄰角 = {nn.min():.9f}° (單值, degree {int(deg.min())})",
    f"邊數 = {len(E)}",
    f"面 = {len(faces)} 個, 尺寸 = {dict(sizes)}",
    f"Euler χ = {60-len(E)+len(faces)}",
    f"2-著色: 冷={int((color==0).sum())} 熱={int((color==1).sum())} 阻挫邊={len(frust)}",
    f"每面同色邊: " + "; ".join(f"{sz}-環 {len(l)}個:{sorted(set(l))}" for sz, l in sorted(frust_per_face.items())),
    f"δ3 = {d3.min():.12f}..{d3.max():.12f}°",
    f"對徑點 = {anti} 角距 {[round(ang(orbit[0],orbit[j]),6) for j in anti]}",
    "對照舊 (錯軸) a5_nodes.txt: 最近鄰 26.0914°, degree 4, 120 邊, 62 面 (20Δ+30□+12⬠), 阻挫 32",
]
with open(os.path.join(DATA, "a5_true_graph_analysis.txt"), "w") as f:
    f.write("\n".join(lines) + "\n")
print("\nwrote a5_nodes_true.txt + a5_true_graph_analysis.txt")