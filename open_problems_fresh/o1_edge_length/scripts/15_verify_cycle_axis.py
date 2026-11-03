#!/usr/bin/env python3
"""15_verify_cycle_axis.py — 驗證 20×3 / 12×5 分解對應軸
=========================================================
假設: 每個 3-cycle 嘅 3 個節點共用同一個最近 3-fold 軸 (dodecahedron 頂點)
      每個 5-cycle 嘅 5 個節點共用同一個最近 5-fold 軸 (dodecahedron 面)
驗證: 逐 cycle 檢查軸一致性 + 軸集合覆蓋 (20 個頂點全用? 12 個面全用?)
"""
import os, math
import numpy as np
from collections import Counter, defaultdict

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NODES = os.path.join(BASE, "..", "cmb_cold_spot", "data", "a5_nodes.txt")

pts = []
for ln in open(NODES):
    o = ln.split()
    if len(o) < 2: continue
    ra, dec = math.radians(float(o[0])), math.radians(float(o[1]))
    pts.append((math.cos(dec)*math.cos(ra), math.cos(dec)*math.sin(ra), math.sin(dec)))
P = np.array(pts); n = len(P)

phi = (1+5**0.5)/2; inv_phi = 1/phi
verts = [(sx,sy,sz) for sx in (-1,1) for sy in (-1,1) for sz in (-1,1)]
for sx in (-1,1):
    for sy in (-1,1):
        verts.append((0, sx*inv_phi, sy*phi))
        verts.append((sx*inv_phi, sy*phi, 0))
        verts.append((sx*phi, 0, sy*inv_phi))
Vn = np.array([np.array(v)/np.linalg.norm(v) for v in verts])
faces = []
for sx in (-1,1):
    for sy in (-1,1):
        faces.append((0, sx, sy*phi)); faces.append((sx, sy*phi, 0)); faces.append((sx*phi, 0, sy))
Fn = np.array([np.array(v)/np.linalg.norm(v) for v in faces])

# 每個節點嘅最近 3-fold (頂點 idx) 同 5-fold (面 idx)
near3 = [int(np.argmax([P[i] @ a for a in Vn])) for i in range(n)]
near5 = [int(np.argmax([P[i] @ a for a in Fn])) for i in range(n)]
d3 = [math.degrees(math.acos(float(np.clip(P[i] @ Vn[near3[i]], -1, 1)))) for i in range(n)]
d5 = [math.degrees(math.acos(float(np.clip(P[i] @ Fn[near5[i]], -1, 1)))) for i in range(n)]
print(f"δ3 範圍: {min(d3):.6f} – {max(d3):.6f}  (全部節點到最近頂點同距?)")
print(f"δ5 範圍: {min(d5):.6f} – {max(d5):.6f}")

D = np.zeros((n, n))
for i in range(n):
    for j in range(i+1, n):
        c = float(np.clip(P[i] @ P[j], -1, 1))
        D[i, j] = D[j, i] = math.degrees(math.acos(c))
SHORT = (D > 0) & (D < 26.13)
LONG  = (D > 26.13) & (D < 27.0)

def cycles(adjm):
    seen, out = set(), []
    for s in range(n):
        if s in seen: continue
        path = [s]; seen.add(s); prev, cur = None, s
        while True:
            nxt = [int(w) for w in np.where(adjm[cur])[0] if w != prev]
            if not nxt: break
            nx = nxt[0]
            if nx == path[0] or nx in seen:
                out.append(path); break
            path.append(nx); seen.add(nx); prev, cur = cur, nx
    return out

cs, cl = cycles(SHORT), cycles(LONG)
print(f"\n=== 20 個 3-cycle: 對應 3-fold 軸? ===")
ok3 = 0
ax3 = set()
for c in cs:
    idxs = set(near3[v] for v in c)
    if len(idxs) == 1:
        ok3 += 1; ax3 |= idxs
    else:
        print(f"  ❌ cycle {c}: 用到多個頂點軸 {idxs}")
print(f"  {ok3}/{len(cs)} 個 3-cycle 共用單一 3-fold 軸")
print(f"  用到相異頂點軸: {len(ax3)} / 20  (全部用完? {len(ax3)==20})")
missing = set(range(20)) - ax3
print(f"  未用到頂點: {sorted(missing) if missing else '無'}")

print(f"\n=== 12 個 5-cycle: 對應 5-fold 軸? ===")
ok5 = 0
ax5 = set()
for c in cl:
    idxs = set(near5[v] for v in c)
    if len(idxs) == 1:
        ok5 += 1; ax5 |= idxs
    else:
        print(f"  ❌ cycle {c}: 用到多個面軸 {idxs}")
print(f"  {ok5}/{len(cl)} 個 5-cycle 共用單一 5-fold 軸")
print(f"  用到相異面軸: {len(ax5)} / 12  (全部用完? {len(ax5)==12})")
missing5 = set(range(12)) - ax5
print(f"  未用到面: {sorted(missing5) if missing5 else '無'}")

# 每個軸有幾個節點 (應該 3 / 5)
c3 = Counter(near3); c5 = Counter(near5)
print(f"\n每個 3-fold 軸嘅節點數分佈: {dict(Counter(c3.values()))}  (期望全部 3)")
print(f"每個 5-fold 軸嘅節點數分佈: {dict(Counter(c5.values()))}  (期望全部 5)")

print(f"""
=== 判定 ===
{'✅' if ok3==len(cs) and len(ax3)==20 else '❌'} 3-cycle ↔ 3-fold 軸 (dodecahedron 頂點) 一一對應
{'✅' if ok5==len(cl) and len(ax5)==12 else '❌'} 5-cycle ↔ 5-fold 軸 (dodecahedron 面) 一一對應
⟹ 60 節點 = 20 頂點 × 3 (每個頂點 3 個 flag) = 12 面 × 5 (每個面 5 個 flag)
   = dodecahedron 嘅 vertex-face incidence 集合, A₅ 自由傳遞作用 (60 = |A₅|)
圖論身份 = A₅ 對 dodecahedron (vertex,face)-incidence 之 orbit graph
          3-cycle = vertex 穩定子 Z₃ 之 coset;  5-cycle = face 穩定子 Z₅ 之 coset
""")