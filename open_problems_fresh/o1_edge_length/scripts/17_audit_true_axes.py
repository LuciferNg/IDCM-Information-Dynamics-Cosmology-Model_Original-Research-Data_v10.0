#!/usr/bin/env python3
"""17_audit_true_axes.py — 審計: 真正 dodecahedron 5-fold 軸
============================================================
發現: (0,±1,±φ) 距頂點 (0,1/φ,φ) 只有 10.77° ⟹ 唔係面中心
      g1 = 繞 (0,1,φ) 轉 72° 只保持 2/20 頂點 ⟹ 唔係 A₅ 對稱操作
本 script: 由 verts 鄰接圖重算真正 12 個面中心, 重算全部軸量, 對比文檔。
"""
import os, math
import numpy as np
from collections import Counter
from itertools import combinations

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
phi = (1 + 5**0.5) / 2
ip = 1 / phi

verts = [(sx, sy, sz) for sx in (-1,1) for sy in (-1,1) for sz in (-1,1)]
for sx in (-1,1):
    for sy in (-1,1):
        verts.append((0, sx*ip, sy*phi))
        verts.append((sx*ip, sy*phi, 0))
        verts.append((sx*phi, 0, sy*ip))
V = np.array([np.array(v)/np.linalg.norm(v) for v in verts])
n = 20

# 邊長角
EDGE = min(math.degrees(math.acos(float(np.clip(V[i]@V[j], -1, 1))))
           for i in range(n) for j in range(i+1, n))
adj = [[j for j in range(n) if j != i and
        abs(math.degrees(math.acos(float(np.clip(V[i]@V[j], -1, 1)))) - EDGE) < 1e-6]
       for i in range(n)]
print(f"邊長角 = {EDGE:.9f}°   degree = {set(len(a) for a in adj)}")

# ── 真正 12 個面中心: 找所有 5-cycle (每頂點 degree 3) ──
faces = set()
for start in range(n):
    def dfs(path):
        if len(path) == 5:
            if path[0] in adj[path[-1]]:
                faces.add(tuple(sorted(path)))
            return
        for w in adj[path[-1]]:
            if w in path or w < start:
                continue
            if len(path) >= 2 and w in adj[path[-2]]:
                continue
            dfs(path + [w])
    dfs([start])
faces = sorted(faces)
print(f"找到 5-cycle 面數: {len(faces)}  (dodecahedron 應 12)")
# 驗證每頂點屬 3 個面
cnt = Counter(v for f in faces for v in f)
print(f"每頂點屬幾個面: {set(cnt.values())}  (應 {{3}})")

Fc = np.array([np.mean([V[v] for v in f], axis=0) for f in faces])
Fc = np.array([f/np.linalg.norm(f) for f in Fc])

# ── 對比舊定義 (0,±1,±φ) ──
old_faces = []
for sx in (-1,1):
    for sy in (-1,1):
        old_faces.append((0, sx, sy*phi)); old_faces.append((sx, sy*phi, 0)); old_faces.append((sx*phi, 0, sy))
Fo = np.array([np.array(v)/np.linalg.norm(v) for v in old_faces])

print(f"\n=== 舊定義 (0,±1,±φ) 12 點 vs 真正面中心 ===")
for i in range(min(3, len(Fo))):
    best = min(math.degrees(math.acos(float(np.clip(Fo[i]@f, -1, 1)))) for f in Fc)
    print(f"  舊軸 {i}: 距最近真面中心 = {best:.4f}°")

print(f"\n=== 真面中心驗證 ===")
# 頂點到最近真面中心角 (應全部相等 = dodecahedron 頂點-面心角)
d_vf = [min(math.degrees(math.acos(float(np.clip(v@f, -1, 1)))) for f in Fc) for v in V]
print(f"頂點→最近真面中心: {sorted(set(round(x,6) for x in d_vf))}  (應單一值)")
# 舊定義同樣統計
d_vo = [min(math.degrees(math.acos(float(np.clip(v@f, -1, 1)))) for f in Fo) for v in V]
print(f"頂點→最近舊軸 (0,±1,±φ): {sorted(set(round(x,4) for x in d_vo))}")

# ── 3-fold / 5-fold 軸角 ──
# 頂點-面中心角 (3-fold 軸 vs 5-fold 軸)
a35 = min(math.degrees(math.acos(float(np.clip(V[0]@f, -1, 1)))) for f in Fc)
print(f"\n3-fold 軸 (頂點) 到最近真 5-fold 軸: {a35:.6f}°")
print(f"  文檔 03_delta_closure 寫: 37.3774°  → {'✅ 真軸吻合' if abs(a35-37.3774)<0.001 else '❌ 唔同'}")

# ── δ5 重算: cold spot 到真面中心 ──
ra, dec = 48.2999, -20.4373
v_cs = np.array([math.cos(math.radians(dec))*math.cos(math.radians(ra)),
                 math.cos(math.radians(dec))*math.sin(math.radians(ra)),
                 math.sin(math.radians(dec))])
v_cs /= np.linalg.norm(v_cs)
d3_true = min(math.degrees(math.acos(float(np.clip(v_cs@v, -1, 1)))) for v in V)
d5_true = min(math.degrees(math.acos(float(np.clip(v_cs@f, -1, 1)))) for f in Fc)
d5_old  = min(math.degrees(math.acos(float(np.clip(v_cs@f, -1, 1)))) for f in Fo)
print(f"\n=== 冷斑 (48.2999, -20.4373) ===")
print(f"δ3 (真頂點軸)        = {d3_true:.8f}°   (文檔 15.108516 → {'✅' if abs(d3_true-15.108516)<1e-5 else '❌'})")
print(f"δ5 (真 5-fold 軸)    = {d5_true:.8f}°")
print(f"δ5 (舊 (0,±1,±φ))     = {d5_old:.8f}°   (文檔 22.650938 → {'✅ 文檔用舊定義' if abs(d5_old-22.650938)<1e-5 else '❌'})")
print(f"\nδ3 + δ5(真) = {d3_true+d5_true:.6f}°   vs 3-5 軸角 {a35:.6f}°   差 {abs(d3_true+d5_true-a35):.6f}°")
print(f"δ3 + δ5(舊) = {d3_true+d5_old:.6f}°   (文檔 37.7595)")

# ── g1 正確版: 繞真面中心 72° ──
def rot(axis, ang):
    a = np.asarray(axis, float); a = a/np.linalg.norm(a)
    c, s = math.cos(ang), math.sin(ang)
    K = np.array([[0,-a[2],a[1]],[a[2],0,-a[0]],[-a[1],a[0],0]])
    return np.eye(3) + s*K + (1-c)*K@K

g1_true = rot(Fc[0], 2*math.pi/5)
keep = sum(1 for v in V if min(np.linalg.norm(g1_true@v-u) for u in V) < 1e-9)
print(f"\n=== g1 修正 ===")
print(f"繞真面中心 72°: 保持 {keep}/20 頂點  → {'✅ A₅ 元素' if keep==20 else '❌'}")
g1_old = rot(Fo[0], 2*math.pi/5)
keep_old = sum(1 for v in V if min(np.linalg.norm(g1_old@v-u) for u in V) < 1e-9)
print(f"繞舊 (0,1,φ) 72°: 保持 {keep_old}/20 頂點  → {'❌ 唔係對稱操作' if keep_old<20 else '✅'}")

# ── 真 A₅ 群 + 真 orbit 嘅 δ3 invariant?
g2 = rot(V[0], 2*math.pi/3)
group = [np.eye(3)]; seen = {tuple(np.eye(3).flatten().round(10))}; q = [np.eye(3)]
while q:
    M = q.pop(0)
    for gen in (g1_true, g2):
        N = gen @ M; k = tuple(N.round(10).flatten())
        if k not in seen:
            seen.add(k); group.append(N); q.append(N)
print(f"\n真 A₅ 群大小: {len(group)}")
orbit = []
for M in group:
    v = M @ v_cs
    if not any(np.allclose(v, u, atol=1e-9) for u in orbit):
        orbit.append(v)
d3o = [min(math.degrees(math.acos(float(np.clip(v@a, -1, 1)))) for a in V) for v in orbit]
d5o = [min(math.degrees(math.acos(float(np.clip(v@f, -1, 1)))) for f in Fc) for v in orbit]
print(f"真 orbit ({len(orbit)} 點) δ3 相異值: {sorted(set(round(x,6) for x in d3o))}")
print(f"真 orbit δ5 相異值: {sorted(set(round(x,6) for x in d5o))}")