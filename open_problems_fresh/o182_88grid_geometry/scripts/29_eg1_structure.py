#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O182 scripts/29 — EG1 規格 (I): 結構部分（無地圖）
==================================================
回應 P4 2026-11-06 handoff 四問中的 ①②④：
  ① 對 30 個代表元不變的統計量
  ② 不依賴 BFS 根之「透明邊」判準
  ④ 88 格之幾何不變量

核心：120 條邊有兩個 I-不變類（60 三角邊 + 60 五邊邊）⟹ 全 120／T60／P60 皆 root-free。
      88 格 = 每個類各取 4/5（40T + 48P）—— 計數不變，但**具體子集**由著色選定。

輸出: data/29_eg1_structure.json
"""
import numpy as np, json, itertools
from pathlib import Path
import networkx as nx

OUT = Path("/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh/o182_88grid_geometry/data")
A5  = Path("/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh/cmb_cold_spot/data/a5_nodes.txt")

a5 = np.loadtxt(A5)
ra, dec = np.radians(a5[:,0]), np.radians(a5[:,1])
V = np.column_stack([np.cos(dec)*np.cos(ra), np.cos(dec)*np.sin(ra), np.sin(dec)])
V /= np.linalg.norm(V, axis=1, keepdims=True)
D = np.degrees(np.arccos(np.clip(V@V.T, -1, 1)))

G = nx.Graph(); G.add_nodes_from(range(60))
for i in range(60):
    for j in range(i+1,60):
        if D[i,j] < 28.0: G.add_edge(i,j)
E = set(tuple(sorted(e)) for e in G.edges())
print(f"圖: {len(E)} 邊, 度 {sorted(set(dict(G.degree()).values()))}")

# ── 邊類：三角邊 (在某 3-cycle) vs 五邊邊 (其餘) ──
tri_edges = set()
for a,b,c in itertools.combinations(range(60), 3):
    if G.has_edge(a,b) and G.has_edge(b,c) and G.has_edge(a,c):
        for e in [(a,b),(b,c),(a,c)]: tri_edges.add(tuple(sorted(e)))
print(f"3-cycle 頂點三元組 = {sum(1 for a,b,c in itertools.combinations(range(60),3) if G.has_edge(a,b) and G.has_edge(b,c) and G.has_edge(a,c))} 個 (期望 20 個三角面)")
T_edges = tri_edges & E
P_edges = E - T_edges
print(f"三角邊 |T| = {len(T_edges)} (期望 60);  五邊邊 |P| = {len(P_edges)} (期望 60)")
assert len(T_edges) == 60 and len(P_edges) == 60

# 每條三角邊恰在一個 3-cycle；五邊邊不在任何 3-cycle
print(f"T ⊂ E: {T_edges <= E};  T ∩ P = ∅: {not (T_edges & P_edges)}")

# ── 30 個 BFS 88-邊集 ──
reps = {}
for r in range(60):
    d0 = nx.single_source_shortest_path_length(G, r)
    c = {v: d0[v] % 2 for v in range(60)}
    E88 = frozenset(tuple(sorted((u,v))) for u,v in G.edges() if c[u] != c[v])
    reps.setdefault(E88, r)
sets = list(reps.keys())
print(f"\n相異 88-邊集 = {len(sets)};  每集大小 = {sorted(set(len(s) for s in sets))}")

# ── ① union / intersection ──
U = frozenset().union(*sets)
I = frozenset(sets[0]).intersection(*sets[1:])
print(f"union |∪| = {len(U)} (120 ⟹ 全部邊都出現在某代表元);  intersection |∩| = {len(I)}")
Tc = [len(s & T_edges) for s in sets]; Pc = [len(s - T_edges) for s in sets]
print(f"每代表元組成: T = {sorted(set(Tc))}, P = {sorted(set(Pc))} (期望 40 / 48, root 無關)")
Fc_T = [len(T_edges - s) for s in sets]; Fc_P = [len(P_edges - s) for s in sets]
print(f"每代表元阻挫邊: T = {sorted(set(Fc_T))}, P = {sorted(set(Fc_P))} (期望 20 / 12)")

# ── ④ 幾何不變量 ──
def mid(es):
    M = np.array([(V[u]+V[v])/2 for u,v in es]); return M/np.linalg.norm(M, axis=1, keepdims=True)

allmid = mid(sorted(E))
Dm = np.degrees(np.arccos(np.clip(allmid@allmid.T, -1, 1)))
np.fill_diagonal(Dm, 999)
nn_all = Dm.min(axis=1)
Dvn = np.degrees(np.arccos(np.clip(allmid@V.T, -1, 1)))
d_node = Dvn.min(axis=1)
print(f"\n全 120 中點: NN = {nn_all.min():.4f}–{nn_all.max():.4f}° (median {np.median(nn_all):.4f})")
print(f"            到最近 60 節點 = {d_node.min():.4f}–{d_node.max():.4f}° (median {np.median(d_node):.4f})")

nn_by_rep, dnode_by_rep, tdeg = [], [], []
for s in sets:
    M = mid(sorted(s)); Ds = np.degrees(np.arccos(np.clip(M@M.T,-1,1))); np.fill_diagonal(Ds,999)
    nn_by_rep.append(float(Ds.min(axis=1).mean()))
    dnode_by_rep.append(float(np.degrees(np.arccos(np.clip(M@V.T,-1,1))).min(axis=1).max()))
    deg = {v: 0 for v in range(60)}
    for u,v in s: deg[u]+=1; deg[v]+=1
    tdeg.append(sorted(deg.values()))
print(f"每代表元 88 點平均 NN: {min(nn_by_rep):.4f}–{max(nn_by_rep):.4f}°")
print(f"每代表元 88 點到最近節點最大值: {min(dnode_by_rep):.4f}–{max(dnode_by_rep):.4f}°")
print(f"透明度分佈 (每代表元, sorted): {sorted(set(tuple(x) for x in tdeg))}")

# 不變類別的幾何
for name, es in [("T60", T_edges), ("P60", P_edges)]:
    M = mid(sorted(es)); Ds = np.degrees(np.arccos(np.clip(M@M.T,-1,1))); np.fill_diagonal(Ds,999)
    print(f"{name} 中點: NN = {Ds.min(axis=1).min():.4f}–{Ds.min(axis=1).max():.4f}°, "
          f"到最近節點 = {np.degrees(np.arccos(np.clip(M@V.T,-1,1))).min(axis=1).min():.4f}°")

json.dump({
  "n_edges": len(E), "n_tri_edges": len(T_edges), "n_pent_edges": len(P_edges),
  "n_distinct_88sets": len(sets),
  "union_size": len(U), "intersection_size": len(I),
  "per_rep_T": sorted(set(Tc)), "per_rep_P": sorted(set(Pc)),
  "per_rep_frustrated_T": sorted(set(Fc_T)), "per_rep_frustrated_P": sorted(set(Fc_P)),
  "midpoint_nn_range": [float(nn_all.min()), float(nn_all.max())],
  "midpoint_to_node_range": [float(d_node.min()), float(d_node.max())],
  "transparent_degree_multisets": sorted(set(tuple(x) for x in tdeg)),
  "invariant_classes": {"T60": sorted(map(list, T_edges)), "P60": sorted(map(list, P_edges))},
}, open(OUT/"29_eg1_structure.json","w"), indent=1)
print("\n已存 data/29_eg1_structure.json")
print("RESULT: EG1 structure 完成")