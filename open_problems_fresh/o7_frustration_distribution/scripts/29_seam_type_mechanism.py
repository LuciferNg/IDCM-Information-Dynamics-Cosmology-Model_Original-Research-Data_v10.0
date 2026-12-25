#!/usr/bin/env python3
"""
O7 — 29_seam_type_mechanism.py (2026-12-25)
====================================================================
殘留攻堅 R1: docs/11 🟡「面型混合 (10 單型 + 10 混合) — 機制唔明」

假設: 單型 ⇔ 縫合線長度 1 (trivial) — 長度分佈 10×1+8×2+2×3 係
      飽和著色家族不變量 → 機制 = 長度分佈本身。
測 (30 個 BFS 飽和著色):
  S1 每個著色: 單型數 = 10, 長度分佈 (10,8,2) 家族不變
  S2 單型 ⇔ 長度 1 (iff)
  S3 所有長度 ≥2 縫合線必定混合型
  S4 計數恆等: ΣL=32, Σ(L−1)=12 connectors, #seams=20
"""
import numpy as np
from pathlib import Path
from collections import Counter, defaultdict, deque
import re

ROOT = Path("/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh")
DATA = ROOT / "cmb_cold_spot/data"

results = []
def check(name, cond, detail=""):
    results.append(bool(cond))
    print(f"  [{'PASS' if cond else 'FAIL'}] {name}" + (f" — {detail}" if detail else ""))

print("=" * 76)
print("  O7 — 縫合線單型/混合 機制 (29)")
print("=" * 76)

nodes = np.loadtxt(DATA / "a5_nodes.txt")
ra, dec = np.radians(nodes[:, 0]), np.radians(nodes[:, 1])
V = np.column_stack([np.cos(dec)*np.cos(ra), np.cos(dec)*np.sin(ra), np.sin(dec)])
G = V @ V.T
dist = np.arccos(np.clip(G, -1, 1))
edges = [(i, j) for i in range(60) for j in range(i+1, 60) if dist[i, j] < np.radians(28.0)]
adj = defaultdict(set)
for a, b in edges:
    adj[a].add(b); adj[b].add(a)

# face type of each edge
edge_type = {}
for line in (DATA / "faces.txt").read_text().splitlines():
    if line.startswith("#") or not line.strip(): continue
    mm = re.search(r"\[([^\]]+)\]", line)
    vs = [int(x) for x in mm.group(1).split(',')]
    if len(vs) == 3:
        for k in range(3):
            edge_type[tuple(sorted((vs[k], vs[(k+1) % 3])))] = 'tri'
    elif len(vs) == 5:
        for k in range(5):
            edge_type[tuple(sorted((vs[k], vs[(k+1) % 5])))] = 'pent'

# 30 BFS colorings
def bfs_coloring(root):
    c = {root: 0}; q = deque([root])
    while q:
        u = q.popleft()
        for w in adj[u]:
            if w not in c:
                c[w] = 1 - c[u]; q.append(w)
    return tuple(c[i] for i in range(60))

seen = set(); fam = []
for r in range(60):
    c = bfs_coloring(r)
    if c in seen or tuple(1-x for x in c) in seen: continue
    seen.add(c); seen.add(tuple(1-x for x in c))
    fam.append(c)
print(f"  family: {len(fam)}")
check("S0: 30 個相異飽和著色", len(fam) == 30, f"{len(fam)}")

lengths_hist = Counter()
single_cnt = Counter()
iff_ok = True; mix_ok = True; count_ok = True
for ci, c in enumerate(fam):
    fs = set()
    for (a, b) in edges:
        if c[a] == c[b]: fs.add((a, b))
    # components (seams) via frust adjacency
    fadj = defaultdict(set)
    fdeg = Counter()
    for (a, b) in fs:
        fadj[a].add(b); fadj[b].add(a)
        fdeg[a] += 1; fdeg[b] += 1
    seen_v = set(); seam_len = []; seam_single = []
    for v in list(fdeg):
        if v in seen_v: continue
        comp = []; q = deque([v]); seen_v.add(v)
        while q:
            u = q.popleft(); comp.append(u)
            for w in fadj[u]:
                if w not in seen_v: seen_v.add(w); q.append(w)
        se = [tuple(sorted((x, y))) for x in comp for y in comp if x < y and tuple(sorted((x, y))) in fs]
        seam_len.append(len(se))
        seam_single.append(len({edge_type[e] for e in se}) == 1)
    lengths_hist[tuple(sorted(seam_len))] += 1
    single_cnt[sum(seam_single)] += 1
    for L, s in zip(seam_len, seam_single):
        if s != (L == 1): iff_ok = False
        if L >= 2 and s: mix_ok = False
    if sum(seam_len) != 32 or sum(L-1 for L in seam_len) != 12 or len(seam_len) != 20:
        count_ok = False

print(f"  長度分佈 (sorted): {dict(lengths_hist)}")
print(f"  單型數: {dict(single_cnt)}")
check("S1a: 長度分佈 (10×1+8×2+2×3) 家族不變", set(lengths_hist) == {tuple([1]*10 + [2]*8 + [3]*2)}, f"{list(lengths_hist)[0] if len(lengths_hist)==1 else lengths_hist}")
check("S1b: 單型數 = 10, 家族不變", set(single_cnt) == {10}, f"{dict(single_cnt)}")
check("S2: 單型 ⇔ 長度 1 (iff, 全部家族)", iff_ok)
check("S3: 所有長度≥2 縫合線必定混合型", mix_ok)
check("S4: ΣL=32, Σ(L−1)=12 connectors, #seams=20", count_ok)

print("\n" + "=" * 76)
print(f"  結果: {sum(results)}/{len(results)} PASS")
print("=" * 76)