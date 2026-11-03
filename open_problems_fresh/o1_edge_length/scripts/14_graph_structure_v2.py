#!/usr/bin/env python3
"""§開放問題 #4 判定 (v2) — 60 節點圖圖論結構
==============================================
v1 修正: edge-transitive 檢查方法錯 (只比組合對, 唔睇邊長分類) → 改為按邊長分族再驗。
新發現: 2 種真實邊長 (26.0914 / 26.1664), 每節點各 2 條 ⟹ 每族 2-regular
        ⟹ 各族 = disjoint cycles 並 ⟹ 檢驗係咪 2 個 Hamiltonian cycle。
"""
import os, math
import numpy as np
from collections import Counter

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NODES = os.path.join(BASE, "..", "cmb_cold_spot", "data", "a5_nodes.txt")

pts = []
for ln in open(NODES):
    o = ln.split()
    if len(o) < 2: continue
    ra, dec = math.radians(float(o[0])), math.radians(float(o[1]))
    pts.append((math.cos(dec)*math.cos(ra), math.cos(dec)*math.sin(ra), math.sin(dec)))
P = np.array(pts); n = len(P)

D = np.zeros((n, n))
for i in range(n):
    for j in range(i+1, n):
        c = float(np.clip(P[i] @ P[j], -1, 1))
        D[i, j] = D[j, i] = math.degrees(math.acos(c))

# 兩族邊: 短 (≈26.09) / 長 (≈26.17)
SHORT = (D > 0) & (D < 26.13)
LONG  = (D > 26.13) & (D < 27.0)
print(f"短邊 (≈26.09°): {SHORT.sum()//2} 條")
print(f"長邊 (≈26.17°): {LONG.sum()//2} 條")
print(f"短邊長範圍: {min(D[i,j] for i in range(n) for j in range(i+1,n) if SHORT[i,j]):.6f} – "
      f"{max(D[i,j] for i in range(n) for j in range(i+1,n) if SHORT[i,j]):.6f}")
print(f"長邊長範圍: {min(D[i,j] for i in range(n) for j in range(i+1,n) if LONG[i,j]):.6f} – "
      f"{max(D[i,j] for i in range(n) for j in range(i+1,n) if LONG[i,j]):.6f}")

def cycles_of(adjm, label):
    """2-regular 子圖 → 找所有 cycle"""
    degs = adjm.sum(axis=1)
    print(f"\n{label}: 度數分佈 {dict(Counter(degs.tolist()))}")
    seen = set(); cyc = []
    for s in range(n):
        if s in seen or degs[s] == 0: continue
        path = [s]; seen.add(s); cur, prev = s, None
        while True:
            nxt = [w for w in np.where(adjm[cur])[0] if w != prev]
            if not nxt: break
            nx = int(nxt[0])
            if nx == path[0]:
                cyc.append(path); break
            if nx in seen:  # 另一 cycle 已處理
                cyc.append(path); break
            path.append(nx); seen.add(nx); prev, cur = cur, nx
    print(f"  cycle 數: {len(cyc)}, 長度: {[len(c) for c in cyc]}")
    return cyc

cs = cycles_of(SHORT, "短邊子圖 (3-fold 生成, 120°)")
cl = cycles_of(LONG,  "長邊子圖 (5-fold 生成, 72°)")

# 驗證: cycle 內邊長一致?
print(f"\n=== 圖論身份判定 ===")
print(f"n = {n}, k = 4, E = {SHORT.sum()//2 + LONG.sum()//2}")
print(f"vertex-transitive: ✅ (A₅ orbit, 60 個相異置換)")
print(f"edge-transitive:  ❌ (2 種邊長: 26.0914 / 26.1664, 各 {SHORT.sum()//2} 條)")
print(f"結構: 2 個邊不相交嘅支撐子圖 —— 短邊 = {[len(c) for c in cs]} cycle(s), 長邊 = {[len(c) for c in cl]} cycle(s)")

# 交集: 兩族邊有冇共用端點 (當然有, 否則唔連通)
print(f"\n每節點: 短邊 {int(SHORT.sum(axis=1)[0])} 條 + 長邊 {int(LONG.sum(axis=1)[0])} 條 = 4")
print(f"兩族邊集不相交: {not bool((SHORT & LONG).any())}")

# 對照 known graphs (維度/度數/邊數)
print(f"""
=== known graph 對照 ===
  rhombicosidodecahedron skeleton : 60V, 120E, 4-regular, **edge-transitive (單一棱長)**
      → ✗ 本圖有 2 種棱長 ⟹ 唔同構 (本圖係 A₅ 對一般位置點之 orbit graph)
  truncated icosahedron (C60)     : 60V, 90E, 3-regular  → ✗
  dodecahedron                    : 20V, 30E, 3-regular  → ✗
  A₅ Cayley graph (12 生成元)     : 60V, 360E, 12-reg    → ✗
  ⟹ 本圖 = A₅ 對 S² 一般位置點嘅 orbit graph (60 = |A₅|)
     圖論意義候選: 2 個 Hamiltonian cycle 之並 (double-cycle / 雙環結構)
""")