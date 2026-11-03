#!/usr/bin/env python3
"""18_true_orbit_closure.py — 用真 A₅ 群重算邊長, 檢驗 O1 閉合是否更強
=======================================================================
背景 (scripts/16-17 發現):
  · (0,±1,±φ) 唔係 dodecahedron 面中心 (距真面中心 26.565°) ⟹ g1 錯軸
  · 現存 a5_nodes.txt 由錯群生成 ⟹ δ3 有 4 個值 (14.15/15.11/16.39/33.41)
  · 真 A₅ 群 (繞真面中心 72° + 繞頂點 120°) orbit: δ3 單一值 15.108516 ✅ invariant
本 script: 用真 orbit 量邊長, 對比公式預測, 判定閉合精度。
"""
import os, math
import numpy as np
from collections import Counter

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
phi = (1 + 5**0.5) / 2
ip = 1 / phi

verts = [(sx, sy, sz) for sx in (-1,1) for sy in (-1,1) for sz in (-1,1)]
for sx in (-1,1):
    for sy in (-1,1):
        verts.append((0, sx*ip, sy*phi)); verts.append((sx*ip, sy*phi, 0)); verts.append((sx*phi, 0, sy*ip))
V = np.array([np.array(v)/np.linalg.norm(v) for v in verts])

# 真 12 面中心 (5-cycle 平均)
EDGE = min(math.degrees(math.acos(float(np.clip(V[i]@V[j], -1, 1)))) for i in range(20) for j in range(i+1,20))
adj = [[j for j in range(20) if j != i and
        abs(math.degrees(math.acos(float(np.clip(V[i]@V[j], -1, 1)))) - EDGE) < 1e-6] for i in range(20)]
faces = set()
for start in range(20):
    def dfs(path):
        if len(path) == 5:
            if path[0] in adj[path[-1]]: faces.add(tuple(sorted(path)))
            return
        for w in adj[path[-1]]:
            if w in path or w < start: continue
            if len(path) >= 2 and w in adj[path[-2]]: continue
            dfs(path + [w])
    dfs([start])
Fc = np.array([np.mean([V[v] for v in f], axis=0) for f in sorted(faces)])
Fc = np.array([f/np.linalg.norm(f) for f in Fc])

def rot(axis, ang):
    a = np.asarray(axis, float); a = a/np.linalg.norm(a)
    c, s = math.cos(ang), math.sin(ang)
    K = np.array([[0,-a[2],a[1]],[a[2],0,-a[0]],[-a[1],a[0],0]])
    return np.eye(3) + s*K + (1-c)*K@K

g1 = rot(Fc[0], 2*math.pi/5)
g2 = rot(V[0], 2*math.pi/3)
group = [np.eye(3)]; seen = {tuple(np.eye(3).flatten().round(10))}; q = [np.eye(3)]
while q:
    M = q.pop(0)
    for gen in (g1, g2):
        N = gen @ M; k = tuple(N.round(10).flatten())
        if k not in seen:
            seen.add(k); group.append(N); q.append(N)
print(f"真 A₅ 群大小: {len(group)}")

ra, dec = 48.2999, -20.4373
v_cs = np.array([math.cos(math.radians(dec))*math.cos(math.radians(ra)),
                 math.cos(math.radians(dec))*math.sin(math.radians(ra)),
                 math.sin(math.radians(dec))])
v_cs /= np.linalg.norm(v_cs)

orbit = []
for M in group:
    v = M @ v_cs
    if not any(np.allclose(v, u, atol=1e-9) for u in orbit):
        orbit.append(v)
A = np.array(orbit)
print(f"真 orbit 點數: {len(A)}")
d3 = [min(math.degrees(math.acos(float(np.clip(v@a, -1, 1)))) for a in V) for v in A]
print(f"δ3 相異值: {sorted(set(round(x,9) for x in d3))}   ← 單一值 = 真 orbit")
print(f"δ3 = {d3[0]:.12f}°")

# ── 真 orbit 邊長 (最近鄰) ──
n = len(A)
D = np.zeros((n, n))
for i in range(n):
    for j in range(i+1, n):
        D[i, j] = D[j, i] = math.degrees(math.acos(float(np.clip(A[i]@A[j], -1, 1))))
nn = [min(D[i, j] for j in range(n) if j != i) for i in range(n)]
print(f"\n真 orbit 最近鄰邊長: min={min(nn):.12f} max={max(nn):.12f} mean={sum(nn)/n:.12f}")
print(f"相異值數: {len(set(round(x,9) for x in nn))}")

# ── 公式預測 (用真 δ3) ──
d3v = d3[0]
theta_pred = math.degrees(math.acos(math.cos(math.radians(d3v))**2
                                    - math.sin(math.radians(d3v))**2/2))
print(f"\n公式 θ = arccos(cos²δ3 − sin²δ3/2) = {theta_pred:.12f}°")
print(f"真 orbit 邊長 mean               = {sum(nn)/n:.12f}°")
dev = abs(theta_pred - sum(nn)/n)
print(f"偏差 = {dev:.3e}°   ({'✅ EXACT (浮點級)' if dev < 1e-9 else '⚠️ 有殘餘'})")

# ── 對比現存 a5_nodes ──
pts = []
for ln in open(os.path.join(BASE, "..", "cmb_cold_spot", "data", "a5_nodes.txt")):
    o = ln.split()
    if len(o) < 2: continue
    r, d = math.radians(float(o[0])), math.radians(float(o[1]))
    pts.append((math.cos(d)*math.cos(r), math.cos(d)*math.sin(r), math.sin(d)))
P = np.array(pts)
nn_old = []
for i in range(60):
    nn_old.append(min(math.degrees(math.acos(float(np.clip(P[i]@P[j], -1, 1))))
                      for j in range(60) if j != i))
print(f"\n=== 對比 ===")
print(f"真 orbit 邊長 (exact)          = {sum(nn)/n:.12f}°  (= 公式值)")
print(f"現存 a5_nodes 邊長 (錯群)      = {sum(nn_old)/60:.12f}°")
print(f"文檔記錄 (02_results / final)  = 26.09134600°")
print(f"差異 (文檔 vs 真)              = {abs(26.091346 - sum(nn)/n):.3e}°")
print(f"⟹ 文檔嘅「閉合偏差 0.000011°」= 錯群 artifact; 真 orbit 偏差 = {dev:.2e}°")

# ── 真 orbit 圖結構 ──
SHORT = (D > 0) & (D < 26.13)
LONG  = (D > 26.13) & (D < 27.0)
print(f"\n=== 真 orbit 圖結構 ===")
print(f"短邊: {SHORT.sum()//2} 條   長邊: {LONG.sum()//2} 條")
print(f"邊長種類: {sorted(set(round(D[i,j],6) for i in range(n) for j in range(i+1,n) if D[i,j]<27))}")
deg = ((D>0)&(D<27)).sum(axis=1)
print(f"degree: {dict(Counter(deg.tolist()))}")