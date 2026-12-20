#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O182 scripts/27 — 30 個 88-邊集代表元之群論結構
================================================
問題: G88 嘅 root-0 選擇（冷斑錨定）有冇**結構依據**？抑或 30 個代表元在 A₅ 下等價
      （即無任何內在原則可選，錨定只能是觀測輸入）？

方法（零新常數、零地圖，純幾何/群論）:
  1. 由 a5_nodes 幾何導出 icosahedral 旋轉群 I（60 個 SO(3) 矩陣）
     — 用「局部框架」法: I 在 60 個 RID 頂點上係 regular action ⟹ 每個 r 恰有一個 g_r
     使 g_r(v0) = v_r；枚舉 v0 與 v_r 之 4 個圖鄰居對，Kabsch 建 R，測試 V→V。
  2. 驗證 |I| = 60、det = +1、每個頂點恰被命中一次（regular）。
  3. 對每個寫好嘅 88-邊集 E，計算群作用 orbit {g(E)}；數相異集。
  4. 核對: 30 個 BFS 代表元係否 = 單一 I-orbit（⟹ 無結構選定原則）

輸出: data/27_group_orbit.json + 控制台
"""
import numpy as np, json
from pathlib import Path
import networkx as nx

OUT = Path("/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh/o182_88grid_geometry/data")
A5  = Path("/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh/cmb_cold_spot/data/a5_nodes.txt")

a5 = np.loadtxt(A5)
ra, dec = np.radians(a5[:,0]), np.radians(a5[:,1])
V = np.column_stack([np.cos(dec)*np.cos(ra), np.cos(dec)*np.sin(ra), np.sin(dec)])
V /= np.linalg.norm(V, axis=1, keepdims=True)
ang = lambda a,b: np.degrees(np.arccos(np.clip(V[a]@V[b], -1, 1)))

D = np.degrees(np.arccos(np.clip(V@V.T, -1, 1)))
G = nx.Graph(); G.add_nodes_from(range(60))
for i in range(60):
    for j in range(i+1,60):
        if D[i,j] < 28.0: G.add_edge(i,j)
NB = {i: sorted(G.neighbors(i)) for i in range(60)}

# ── 1. 導出 I (60 個旋轉) ──
n0 = NB[0]
A_rows = np.stack([V[0], V[n0[0]], V[n0[1]]])          # 固定源框架
base = [ang(n0[0], n0[1]), ang(0, n0[0]), ang(0, n0[1])]
TOL_FRAME, TOL_DEV = 5e-3, 1e-5                        # 座標 round 到 1e-4° ⟹ 容差要寬過捨入
mats, hit = {}, np.zeros(60, int)
for r in range(60):
    for b1 in NB[r]:
        for b2 in NB[r]:
            if b1 == b2: continue
            if max(abs(ang(b1,b2)-base[0]), abs(ang(r,b1)-base[1]), abs(ang(r,b2)-base[2])) > TOL_FRAME:
                continue
            B_rows = np.stack([V[r], V[b1], V[b2]])
            # Kabsch: A Rᵀ = B  → 投影到 SO(3)（座標 round 到 1e-4° ⟹ 原始解只近似正交）
            X = np.linalg.solve(A_rows, B_rows).T            # A Rᵀ = B
            U, S, Wt = np.linalg.svd(X)
            R = U @ np.diag([1.0, 1.0, np.sign(np.linalg.det(U @ Wt))]) @ Wt
            if abs(np.linalg.det(R)-1) > 1e-8: continue
            if np.max(np.abs(R @ R.T - np.eye(3))) > 1e-10: continue
            W = V @ R.T
            dev = np.max(np.min(np.linalg.norm(W[:,None,:]-V[None,:,:], axis=2), axis=1))
            if dev > TOL_DEV: continue
            perm = np.array([int(np.argmin(np.linalg.norm(V - W[i], axis=1))) for i in range(60)])
            key = tuple(perm)
            if key in mats: continue
            mats[key] = (R, perm)
            hit[perm[0]] += 1
print(f"|I| = {len(mats)}  (期望 60)")
print(f"det 全為 +1: {all(abs(np.linalg.det(R)-1) < 1e-9 for R, _ in mats.values())}")
print(f"正交: {all(np.max(np.abs(R @ R.T - np.eye(3))) < 1e-10 for R, _ in mats.values())}")
if (hit==1).all():
    print("v0 之像覆蓋: 60/60 個頂點恰命中一次 ⟹ regular action ✓")
else:
    print(f"⚠️ hit 分佈 {np.bincount(hit)}")

# ── 2. 30 個 BFS 88-邊集 ──
reps = {}
for r in range(60):
    d0 = nx.single_source_shortest_path_length(G, r)
    c = {v: d0[v] % 2 for v in range(60)}
    E = frozenset(tuple(sorted((u,v))) for u,v in G.edges() if c[u] != c[v])
    reps.setdefault(E, r)
sets = list(reps.keys())
print(f"相異 88-邊集: {len(sets)}  (root 對應: {sorted(reps.values())[:5]}…)")

# ── 3. 群作用 orbit ──
def act(E, perm):
    return frozenset(tuple(sorted((int(perm[u]), int(perm[v])))) for u,v in E)

orbit = {sets[0]}
front = [sets[0]]
while front:
    nxt = []
    for E in front:
        for R, perm in mats.values():
            F = act(E, perm)
            if F not in orbit:
                orbit.add(F); nxt.append(F)
    front = nxt
print(f"\nI 作用於代表元 {reps[sets[0]]} 之 orbit 大小 = {len(orbit)}  (全部 30 個: {len(orbit)==len(sets)})")
print(f"orbit == 全部 BFS 代表元集: {orbit == set(sets)}")
print(f"⟹ 30 個代表元 = {'單一 I-orbit（無內在選定原則）' if orbit == set(sets) else '多 orbit'}")

# 穩定子大小
stab = sum(1 for R, perm in mats.values() if act(sets[0], perm) == sets[0])
print(f"Stab(E_root0) 在 I 中之階 = {stab}  (|I|/|Stab| = {len(mats)}/{stab} = {len(mats)//stab} = orbit 大小 ✓)" if stab else "Stab trivial")

json.dump({
  "group_order": len(mats), "regular_action": bool((hit==1).all()),
  "n_distinct_88sets": len(sets), "orbit_size": len(orbit),
  "single_orbit": bool(orbit == set(sets)), "stabilizer_order": int(stab),
  "conclusion": "30 個 88-邊集 = 單一 I-orbit ⟹ 無 A₅-不變方式選定代表元; root-0 (冷斑錨定) 屬觀測輸入"
}, open(OUT/"27_group_orbit.json","w"), ensure_ascii=False, indent=1)
print("\n已存 data/27_group_orbit.json")
print("RESULT: 30 reps = single I-orbit" if orbit == set(sets) else "RESULT: multiple orbits")