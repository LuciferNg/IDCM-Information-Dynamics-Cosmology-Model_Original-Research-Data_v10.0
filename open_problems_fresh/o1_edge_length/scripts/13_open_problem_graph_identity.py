#!/usr/bin/env python3
"""§開放問題 #4 初步判定 — 60 節點圖嘅圖論身份
================================================
問題: 邊長決定 degree-4 圖 — 有冇圖論意義?
做法: 由 a5_nodes.txt 建圖, 算度數/邊數/圖譜/自同構, 對照已知圖族。
判定: trivial (known graph) / 真開放 (需要 d_tensor 或 K_Chain 解釋)
"""
import os, math, itertools
import numpy as np

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NODES = os.path.join(BASE, "..", "cmb_cold_spot", "data", "a5_nodes.txt")

pts = []
for ln in open(NODES):
    o = ln.split()
    if len(o) < 2: continue
    ra, dec = math.radians(float(o[0])), math.radians(float(o[1]))
    pts.append((math.cos(dec)*math.cos(ra), math.cos(dec)*math.sin(ra), math.sin(dec)))
P = np.array(pts)
n = len(P)
print(f"節點數: {n}")

# 距離矩陣
D = np.zeros((n, n))
for i in range(n):
    for j in range(i+1, n):
        c = float(np.clip(P[i] @ P[j], -1, 1))
        D[i, j] = D[j, i] = math.degrees(math.acos(c))

# 邊: 最近鄰 (<27°) — 對應 26.09°/26.17°
A = (D > 0) & (D < 27.0)
adj = A.astype(int)
deg = adj.sum(axis=1)
print(f"\n度數分佈: {dict(zip(*np.unique(deg, return_counts=True)))}")
print(f"邊數: {adj.sum()//2}")
print(f"邊長種類: {sorted(set(round(D[i,j],4) for i in range(n) for j in range(i+1,n) if A[i,j]))}")

# 連通性
def bfs(s):
    seen, q = {s}, [s]
    while q:
        v = q.pop(0)
        for w in np.where(adj[v])[0]:
            if w not in seen:
                seen.add(int(w)); q.append(int(w))
    return seen
comp = bfs(0)
print(f"連通分量大小: {len(comp)} (n={n})")

# 圖譜
ev = np.linalg.eigvalsh(adj.astype(float))
ev_r = sorted(round(float(x), 6) for x in ev)
from collections import Counter
cnt = Counter(ev_r)
print(f"\n圖譜 (eigenvalue: 重數):")
for k in sorted(cnt): print(f"   {k:>10}: {cnt[k]}")
print(f"   trace (頂點數) = {sum(ev_r):.6f}  = {n}")
print(f"   Σλ² (2×邊數)  = {sum(x*x for x in ev_r):.6f}  = {2*adj.sum()//2*2//2*2}")

# 是否 vertex-transitive: 用 A5 旋轉作用檢查 orbit
phi = (1+5**0.5)/2
inv_phi = 1/phi
verts = [(sx,sy,sz) for sx in (-1,1) for sy in (-1,1) for sz in (-1,1)]
for sx in (-1,1):
    for sy in (-1,1):
        verts.append((0, sx*inv_phi, sy*phi))
        verts.append((sx*inv_phi, sy*phi, 0))
        verts.append((sx*phi, 0, sy*inv_phi))
Vn = np.array([np.array(v)/np.linalg.norm(v) for v in verts])
def rot(axis, ang):
    a = np.array(axis)/np.linalg.norm(axis)
    s, c = math.sin(ang), math.cos(ang)
    K = np.array([[0,-a[2],a[1]],[a[2],0,-a[0]],[-a[1],a[0],0]])
    return np.eye(3)+s*K+(1-c)*K@K
g1 = rot(Vn[0], 2*math.pi/3)
faces = []
for sx in (-1,1):
    for sy in (-1,1):
        faces.append((0, sx, sy*phi)); faces.append((sx, sy*phi, 0)); faces.append((sx*phi, 0, sy))
Fn = np.array([np.array(v)/np.linalg.norm(v) for v in faces])
g2 = rot(Fn[0], 2*math.pi/5)
grp, seen_k, q = [np.eye(3)], {tuple(np.eye(3).flatten().round(6))}, [np.eye(3)]
while q:
    M = q.pop(0)
    for gen in (g1, g2):
        N = gen @ M
        k = tuple(N.flatten().round(6))
        if k not in seen_k:
            seen_k.add(k); grp.append(N); q.append(N)
print(f"\nA₅ 群大小: {len(grp)}")

# vertex-transitive: 對每個 v, 群作用 orbit 大小
orbs = set()
for g in grp:
    Q = P @ g.T
    # 對映回節點編號
    idx = []
    for p in Q:
        d = np.abs(P - p).sum(axis=1)
        idx.append(int(np.argmin(d)))
    orbs.add(tuple(idx))
print(f"相異置換數: {len(orbs)}")
print(f"orbit of node0: {len(set(perm[0] for perm in orbs))} (60 = vertex-transitive)")
print(f"edge-transitive? 邊集在群作用下: {len(set(tuple(sorted((min(perm[i],perm[j]), max(perm[i],perm[j])) for i in range(n) for j in range(n) if adj[i,j])) for perm in list(orbs)[:20]))} 種")

# 圖論識別: 對照已知
print(f"""
=== 圖論身份判定 ===
度數 4, 邊數 {adj.sum()//2}, 連通 {len(comp)}/{n}
n=60, k=4 ⟹ 邊數 120
候選 known graphs:
  · 十二面體 flag graph (60 flags): degree 4? — dodecahedron 有 20V/30E/12F
      flags = 20×3 (vertex 有 3 面) = 60 ✓; 但 flag 鄰接通常 3 (唔係 4)
  · truncated icosahedron (C60 buckyball): 60V, degree 3 — 唔符 (degree 4)
  · icosidodecahedron: 30V, degree 4 — 唔符 (n=60)
  · rhombicosidodecahedron: 60V, degree 4 ✓✓ — 但本題節點係 A₅ orbit of generic point
      (一般位置 orbit = 60 = |A₅|), 而 rhombicosidodecahedron 頂點係 orbit of specific點
  · A₅ Cayley graph (生成集 12 元素): 60V, degree 12 — 唔符
  · 一般位置 orbit 圖 = "orbit graph" of A5 acting on S²
""")