#!/usr/bin/env python3
"""16_verify_orbit_provenance.py — a5_nodes.txt 係咪真 A₅ orbit?
================================================================
決定性測試: 由 cold spot 位置重新生成 A₅ orbit (60 元素), 比較:
  (a) δ3 分佈 (單一 orbit ⟹ 必須 invariant)
  (b) 邊長分佈
  (c) 逐點對比現存 a5_nodes.txt
"""
import os, math
import numpy as np
from collections import Counter

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NODES = os.path.join(BASE, "..", "cmb_cold_spot", "data", "a5_nodes.txt")

phi = (1+5**0.5)/2; ip = 1/phi
verts = [(sx,sy,sz) for sx in (-1,1) for sy in (-1,1) for sz in (-1,1)]
for sx in (-1,1):
    for sy in (-1,1):
        verts.append((0, sx*ip, sy*phi))
        verts.append((sx*ip, sy*phi, 0))
        verts.append((sx*phi, 0, sy*ip))
Vn = np.array([np.array(v)/np.linalg.norm(v) for v in verts])
faces = []
for sx in (-1,1):
    for sy in (-1,1):
        faces.append((0, sx, sy*phi)); faces.append((sx, sy*phi, 0)); faces.append((sx*phi, 0, sy))
Fn = np.array([np.array(v)/np.linalg.norm(v) for v in faces])

def rot(axis, ang):
    a = np.asarray(axis, float); a = a/np.linalg.norm(a)
    c, s = math.cos(ang), math.sin(ang)
    K = np.array([[0,-a[2],a[1]],[a[2],0,-a[0]],[-a[1],a[0],0]])
    return np.eye(3) + s*K + (1-c)*K@K

g1 = rot(Fn[0], 2*math.pi/5)
g2 = rot(Vn[0], 2*math.pi/3)
group = [np.eye(3)]; seen = {tuple(np.eye(3).flatten().round(10))}; q = [np.eye(3)]
while q:
    M = q.pop(0)
    for gen in (g1, g2):
        N = gen @ M
        k = tuple(N.flatten().round(10))
        if k not in seen:
            seen.add(k); group.append(N); q.append(N)
print(f"群大小: {len(group)}")

# cold spot (ICRS)
ra, dec = 48.30, -20.44
v_cs = np.array([math.cos(math.radians(dec))*math.cos(math.radians(ra)),
                 math.cos(math.radians(dec))*math.sin(math.radians(ra)),
                 math.sin(math.radians(dec))])
v_cs /= np.linalg.norm(v_cs)

# 純 A₅ orbit (無 ± 去重)
orbit = [M @ v_cs for M in group]
uniq = []
for v in orbit:
    if not any(np.allclose(v, u, atol=1e-9) for u in uniq):
        uniq.append(v)
print(f"A₅ orbit (純, 無 ± 去重): {len(uniq)} 點")

def d3_of(v):
    return min(math.degrees(math.acos(float(np.clip(v@a, -1, 1)))) for a in Vn)
def d5_of(v):
    return min(math.degrees(math.acos(float(np.clip(v@a, -1, 1)))) for a in Fn)

d3s = [d3_of(v) for v in uniq]
d5s = [d5_of(v) for v in uniq]
print(f"\n[A] 純 A₅ orbit 嘅 δ3: 相異值 {len(set(round(x,6) for x in d3s))} 個")
print(f"    {sorted(set(round(x, 6) for x in d3s))}")
print(f"    → {'✅ invariant (單一 orbit 應然)' if len(set(round(x,6) for x in d3s))==1 else '❌ 唔 invariant'}")
print(f"    純 orbit δ5: 相異值 {len(set(round(x,6) for x in d5s))} 個 → {sorted(set(round(x,6) for x in d5s))[:3]}")

# 現存 a5_nodes
pts = []
for ln in open(NODES):
    o = ln.split()
    if len(o) < 2: continue
    r, d = math.radians(float(o[0])), math.radians(float(o[1]))
    pts.append((math.cos(d)*math.cos(r), math.cos(d)*math.sin(r), math.sin(d)))
P = np.array(pts)
d3_file = [d3_of(p) for p in P]
print(f"\n[B] 現存 a5_nodes.txt 嘅 δ3: 相異值 {len(set(round(x,6) for x in d3_file))} 個")
print(f"    {sorted(set(round(x, 6) for x in d3_file))}")
print(f"    → {'❌ 唔 invariant ⟹ 唔係單一 A₅ orbit' if len(set(round(x,6) for x in d3_file))>1 else '✅ invariant'}")

# 逐點比對: 現存 60 點有幾多喺純 orbit 內
match = 0
for p in P:
    if any(np.allclose(p, u, atol=1e-4) for u in uniq):
        match += 1
print(f"\n[C] 現存 60 點中有 {match}/60 點對應純 A₅ orbit 嘅點")
if match < 60:
    print("    ⟹ 現存 a5_nodes 含非 orbit 點!")
    # 樣本
    for i, p in enumerate(P[:6]):
        best = min(math.degrees(math.acos(float(np.clip(p@u, -1, 1)))) for u in uniq)
        print(f"    節點 {i}: 距最近純-orbit 點 = {best:.4f}°")

# 邊長分佈對比
def nn_stats(A):
    n = len(A); out = []
    for i in range(n):
        out.append(min(math.degrees(math.acos(float(np.clip(A[i]@A[j], -1, 1))))
                       for j in range(n) if j != i))
    return min(out), max(out), sum(out)/n

print(f"\n[D] 邊長對比:")
print(f"    純 A₅ orbit : min={nn_stats(np.array(uniq))[0]:.6f} max={nn_stats(np.array(uniq))[1]:.6f} mean={nn_stats(np.array(uniq))[2]:.6f}")
print(f"    現存 a5_nodes: min={nn_stats(P)[0]:.6f} max={nn_stats(P)[1]:.6f} mean={nn_stats(P)[2]:.6f}")

# 現存節點 0 同 cold spot 差幾多
d0 = math.degrees(math.acos(float(np.clip(P[0]@v_cs, -1, 1))))
print(f"\n[E] a5_nodes[0] vs cold spot (48.30,-20.44): 差 {d0:.4f}°")