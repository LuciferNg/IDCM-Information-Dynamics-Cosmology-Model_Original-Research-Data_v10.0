#!/usr/bin/env python3
"""
67 — RID 面鄰接幾何：四邊形的四個角屬哪個五邊形？共邊五邊形 vs 正規五邊形
================================================================================
調律者問: 「四邊形兩邊的三角形，是否相當於兩個五邊形共用其中四只角？
           這種共邊五邊形和正規五邊形有共同結構嗎？」

先驗事實: RID vertex figure = 3.4.5.4
  每個頂點屬於恰 1 個三角形 + 1 個五邊形 + 2 個四邊形
  ⟹ 兩個五邊形不可能共用頂點

本 script 實測:
  A. 面鄰接圖（62 面）
  B. 每個四邊形的 4 個角分屬幾個不同五邊形
  C. 五邊形↔五邊形 在面圖上的最短距離分佈
  D. 五邊形幾何正規性（球面等邊？等角？）vs 平面正五邊形
  E. 「四邊形+三角形」鏈是否連接兩個五邊形（即用戶所稱「共邊」）
"""
import math, os, itertools
from collections import Counter, defaultdict, deque
import numpy as np

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
import networkx as nx


def ang(a, b):
    return math.degrees(math.acos(max(-1.0, min(1.0, float(np.dot(a, b))))))


d = np.loadtxt(os.path.join(DATA, "a5_nodes.txt"))
ra, dec = np.radians(d[:, 0]), np.radians(d[:, 1])
V = np.array([[math.cos(b)*math.cos(a), math.cos(b)*math.sin(a), math.sin(b)] for a, b in zip(ra, dec)])
Dm = np.array([[ang(V[i], V[j]) for j in range(60)] for i in range(60)])
np.fill_diagonal(Dm, 999)
E = [(i, j) for i in range(60) for j in range(i+1, 60) if Dm[i, j] <= 28.0]
G = nx.Graph(); G.add_nodes_from(range(60)); G.add_edges_from(E)
pl, emb = nx.check_planarity(G)
faces, seen = [], set()
for e0, e1 in G.edges():
    for a, b in ((e0, e1), (e1, e0)):
        if (a, b) in seen: continue
        f = emb.traverse_face(a, b)
        for k in range(len(f)): seen.add((f[k], f[(k+1) % len(f)]))
        faces.append(list(f))

tris = [f for f in faces if len(f) == 3]
quads = [f for f in faces if len(f) == 4]
pents = [f for f in faces if len(f) == 5]
print(f"面: Δ{len(tris)} □{len(quads)} ⬠{len(pents)} = {len(faces)}")

# ---------- 頂點 → 面歸屬 ----------
v2f = defaultdict(list)
for idx, f in enumerate(faces):
    for v in f:
        v2f[v].append(idx)
print(f"\n[A] 頂點-面關聯: 每頂點屬 {dict(Counter(len(v2f[v]) for v in range(60)))} 個面")
vtypes = Counter()
for v in range(60):
    kinds = tuple(sorted(len(faces[i]) for i in v2f[v]))
    vtypes[kinds] += 1
print(f"  頂點之面型組合: {dict(vtypes)}  (3,4,4,5 = vertex figure 3.4.5.4)")

# ---------- 面鄰接圖 ----------
FG = nx.Graph()
FG.add_nodes_from(range(len(faces)))
for a, b in itertools.combinations(range(len(faces)), 2):
    if len(set(faces[a]) & set(faces[b])) == 2:
        FG.add_edge(a, b)
print(f"\n面鄰接圖: {FG.number_of_nodes()} 節點, {FG.number_of_edges()} 邊")

kinds = ["%d" % len(f) for f in faces]
nb_kind = defaultdict(Counter)
for a in range(len(faces)):
    for b in FG.neighbors(a):
        nb_kind[len(faces[a])][len(faces[b])] += 1
print(f"  鄰接面型統計（面型 → 鄰面型分佈）:")
for k in (3, 4, 5):
    tot = sum(nb_kind[k].values())
    print(f"    {k}-面: {dict(nb_kind[k])}  (平均 {tot/ (len(tris) if k==3 else len(quads) if k==4 else len(pents)):.2f} 鄰)")

# ---------- B. 四邊形 4 角所屬五邊形 ----------
pidx = {i: k for k, i in enumerate(range(len(faces)))}
def face_kind(i): return len(faces[i])
def pents_of_vertex(v):
    return [i for i in v2f[v] if len(faces[i]) == 5]

print(f"\n[B] 每個四邊形的 4 個角分屬幾個不同五邊形")
dist = Counter()
detail = []
for qi in range(len(faces)):
    if len(faces[qi]) != 4: continue
    ps = set()
    for v in faces[qi]:
        ps.update(pents_of_vertex(v))
    dist[len(ps)] += 1
    detail.append((qi, len(ps), sorted(ps)))
print(f"  分屬五邊形個數分佈: {dict(sorted(dist.items()))}")
print(f"  例: 四邊形 {detail[0][0]} 的 4 角屬 {detail[0][1]} 個五邊形 {detail[0][2]}")

# 四邊形頂點所屬五邊形之逐一
print(f"  逐四邊形（前 5）: ")
for qi, n, ps in detail[:5]:
    vs = faces[qi]
    per = [pents_of_vertex(v) for v in vs]
    print(f"    □{qi}: 頂點 {vs} → 五邊形 {per}")

# ---------- C. 五邊形 ↔ 五邊形 面圖距離 ----------
pent_nodes = [i for i in range(len(faces)) if len(faces[i]) == 5]
print(f"\n[C] 12 個五邊形之面圖距離")
dists = Counter()
for a, b in itertools.combinations(pent_nodes, 2):
    dists[nx.shortest_path_length(FG, a, b)] += 1
print(f"  距離分佈: {dict(sorted(dists.items()))}")
print(f"  (共 {len(list(itertools.combinations(pent_nodes,2)))} 對)")

# ---------- E. 四邊形+三角形 鏈是否連接兩個五邊形 ----------
print(f"\n[E] 兩個五邊形之間的面鏈（最短路徑）")
a, b = pent_nodes[0], pent_nodes[1]
path = nx.shortest_path(FG, a, b)
print(f"  ⬠{a} → ⬠{b}: 路徑長度 {len(path)-1}, 面型序列 {[len(faces[i]) for i in path]}")
seqs = Counter()
for a, b in itertools.combinations(pent_nodes, 2):
    p = nx.shortest_path(FG, a, b)
    seqs[tuple(len(faces[i]) for i in p)] += 1
print(f"  所有五邊形對之最短路徑面型序列:")
for s, n in seqs.most_common():
    print(f"    {s}: {n} 對")

# ---------- 四邊形的邊鄰接（哪兩條邊鄰五邊形、哪兩條鄰三角形）----------
edge2faces = defaultdict(list)
for idx, f in enumerate(faces):
    n = len(f)
    for k in range(n):
        edge2faces[tuple(sorted((f[k], f[(k+1) % n])))].append(idx)
print(f"\n[B2] 四邊形的 4 條邊各鄰什麼面")
pat = Counter()
for qi in range(len(faces)):
    if len(faces[qi]) != 4: continue
    vs = faces[qi]; n = 4
    kinds_ = []
    for k in range(n):
        ek = tuple(sorted((vs[k], vs[(k+1) % n])))
        others = [i for i in edge2faces[ek] if i != qi]
        kinds_.append(sorted(len(faces[i]) for i in others))
    pat[tuple(tuple(x) for x in kinds_)] += 1
print(f"  邊鄰面型組合分佈: {dict(pat)}")
for qi in [1, 2, 9]:
    if len(faces[qi]) != 4: continue
    vs = faces[qi]; n = 4
    outs = []
    for k in range(n):
        ek = tuple(sorted((vs[k], vs[(k+1) % n])))
        outs.append((ek, [len(faces[i]) for i in edge2faces[ek] if i != qi]))
    print(f"    □{qi}: {outs}")

# ---------- D. 五邊形幾何正規性 ----------
print(f"\n[D] 五邊形幾何（球面）vs 平面正五邊形")
for k, f in enumerate(pents[:3]):
    vs = f
    n = 5
    side = [ang(V[vs[i]], V[vs[(i+1) % n]]) for i in range(n)]
    diag = [ang(V[vs[i]], V[vs[(i+2) % n]]) for i in range(n)]
    # 球面內角（用球面三角）
    def sphere_angle(pv, qv, rv):
        # 在 pv 處的角
        u = qv-np.dot(qv, pv)*pv; u /= np.linalg.norm(u)
        w = rv-np.dot(rv, pv)*pv; w /= np.linalg.norm(w)
        return math.degrees(math.acos(max(-1, min(1, float(np.dot(u, w))))))
    angs = [sphere_angle(V[vs[i]], V[vs[(i-1) % n]], V[vs[(i+1) % n]]) for i in range(n)]
    print(f"  ⬠{f}: 邊長 {np.mean(side):.4f}° (std {np.std(side):.4f}), "
          f"對角 {np.mean(diag):.4f}°, 內角 {np.mean(angs):.3f}° (std {np.std(angs):.3f})")
    print(f"     弦長比 對角/邊 = {2*math.sin(math.radians(np.mean(diag)/2))/(2*math.sin(math.radians(np.mean(side)/2))):.6f}"
          f" vs φ={((1+5**0.5)/2):.6f}; 內角和 {sum(angs):.3f}° (平面 540°)")

# 全局：五邊形之邊長是否全等
all_side = []
for f in pents:
    n = 5
    all_side += [ang(V[f[i]], V[f[(i+1) % n]]) for i in range(n)]
print(f"\n  全部 12 個五邊形邊長: {np.min(all_side):.4f}–{np.max(all_side):.4f}° (mean {np.mean(all_side):.4f})")

lines = ["# 67 — RID 面鄰接與五邊形結構",
         f"面: Δ{len(tris)} □{len(quads)} ⬠{len(pents)}",
         f"頂點面型組合: {dict(vtypes)}",
         f"面鄰接: 3-面 {dict(nb_kind[3])}, 4-面 {dict(nb_kind[4])}, 5-面 {dict(nb_kind[5])}",
         f"四邊形 4 角所屬五邊形個數: {dict(sorted(dist.items()))}",
         f"五邊形↔五邊形面圖距離: {dict(sorted(dists.items()))}",
         f"五邊形對最短路徑面型序列: {[(s, n) for s, n in seqs.most_common()]}",
         f"五邊形邊長: {np.min(all_side):.4f}–{np.max(all_side):.4f}°"]
with open(os.path.join(DATA, "rid_face_adjacency.txt"), "w") as fh:
    fh.write("\n".join(lines)+"\n")
print("\nwrote data/rid_face_adjacency.txt")