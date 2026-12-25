#!/usr/bin/env python3
"""
O7 — 30_seam_group_type.py (2026-12-25)
====================================================================
殘留攻堅 R2: docs/10 🟡「群代數 → 位元寫入 未直接閉合 — 3A/5A 邊型係下一個
候選載體」之第一步: 位元 (縫合線) 嘅群代數型

  位元群代數型 := 縫合線路徑嘅群乘積 g_start⁻¹ g_end 之共軛類
          (path product of edge labels; A5 reconstruction as script 23)

  T1  30 個飽和著色家族: 位元型多重集 {3A:8, 5A:10, 2A:2} 不變
  T2  長度 ↔ 型對應: L1→自身類; L2→5A; L3→2A
  T3  路徑長度分佈 (10,8,2) 重複確認
"""
import numpy as np
from pathlib import Path
from collections import defaultdict, Counter, deque
import itertools

ROOT = Path("/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh")
DATA = ROOT / "cmb_cold_spot/data"

results = []
def check(name, cond, detail=""):
    results.append(bool(cond))
    print(f"  [{'PASS' if cond else 'FAIL'}] {name}" + (f" — {detail}" if detail else ""))

print("=" * 76)
print("  O7 — 位元群代數型 (30)")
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

# A5 labels (same as script 23/29)
ref = [0, 1, 2]
Gr = np.array([[G[a, b] for b in ref] for a in ref])
cand = []
for a, b, c in itertools.combinations(range(60), 3):
    for p in [(a,b,c),(a,c,b),(b,a,c),(b,c,a),(c,a,b),(c,b,a)]:
        if (abs(G[p[0],p[1]]-Gr[0,1])<1e-5 and abs(G[p[0],p[2]]-Gr[0,2])<1e-5 and abs(G[p[1],p[2]]-Gr[1,2])<1e-5):
            cand.append(p)
Aref_inv = np.linalg.inv(V[ref].T)
group=[]; seenk=set()
for p in cand:
    M = V[list(p)].T @ Aref_inv
    if not np.allclose(M @ M.T, np.eye(3), atol=1e-3): continue
    W = V @ M.T
    D = np.arccos(np.clip(W @ V.T, -1, 1))
    perm = np.argmin(D, axis=1)
    if D[np.arange(60), perm].max() > 5e-3 or len(set(perm.tolist())) != 60: continue
    key = tuple(np.round(M.ravel(), 5))
    if key in seenk: continue
    seenk.add(key); group.append((M, perm))
label = [None]*60
for M, perm in group: label[int(perm[0])] = M
assert all(x is not None for x in label)
phi=(1+5**0.5)/2; psi=(1-5**0.5)/2
TR=[3.0,-1.0,0.0,float(phi),float(psi)]
CN=['1A','2A','3A','5A','5B']
def dclass(A):
    t=float(np.trace(A)); return int(np.argmin([abs(t-x) for x in TR]))

def bfs_coloring(root):
    c = {root: 0}; q = deque([root])
    while q:
        u = q.popleft()
        for w in adj[u]:
            if w not in c:
                c[w] = 1 - c[u]; q.append(w)
    return c

fams=[]; seen=set()
for r in range(60):
    c = bfs_coloring(r)
    t = tuple(c[i] for i in range(60)); ti = tuple(1-c[i] for i in range(60))
    if t in seen or ti in seen: continue
    seen.add(t); seen.add(ti); fams.append(t)

def seams(col):
    frust = {(a,b) for (a,b) in edges if col[a]==col[b]}
    fadj=defaultdict(set)
    for a,b in frust: fadj[a].add(b); fadj[b].add(a)
    seen=set(); out=[]
    for v in fadj:
        if v in seen: continue
        comp=[]; q=deque([v]); seen.add(v)
        while q:
            u=q.popleft(); comp.append(u)
            for w in fadj[u]:
                if w not in seen: seen.add(w); q.append(w)
        ends=[x for x in comp if len(fadj[x])==1]
        start=ends[0]; path=[start]; prev=None; cur=start
        while True:
            nxt=[w for w in fadj[cur] if w!=prev]
            if not nxt: break
            prev,cur=cur,nxt[0]; path.append(cur)
        out.append(path)
    return out

multis = Counter(); len_prod = Counter(); lens = Counter()
for t in fams:
    col={i:t[i] for i in range(60)}
    ss = seams(col)
    mc = Counter()
    for p in ss:
        P = np.eye(3)
        for i in range(len(p)-1):
            P = P @ (label[p[i]].T @ label[p[i+1]])
        k = CN[dclass(P)]
        mc[k] += 1
        len_prod[(len(p)-1, k)] += 1
    multis[tuple(sorted(mc.items()))] += 1
    lens[tuple(sorted(len(p)-1 for p in ss))] += 1

print(f"  位元型多重集: {dict(multis)}")
for k,v in len_prod.items(): print("   len→type", k, v)
check("T1: 位元型多重集 30/30 不變 {3A:8, 5A:10, 2A:2}", set(multis) == {tuple([('2A',2),('3A',8),('5A',10)])}, f"{list(multis)[0]}")
ok_lp = True
for (L,k),v in len_prod.items():
    if L==1 and k in ('3A','5A'): continue
    if L==2 and k=='5A': continue
    if L==3 and k=='2A': continue
    ok_lp = False
check("T2: 長度↔型 (L1→自身類; L2→5A; L3→2A)", ok_lp, f"{dict(len_prod)}")
check("T3: 長度分佈 (10,8,2) 30/30", set(lens) == {tuple([1]*10+[2]*8+[3]*2)})

print("\n" + "=" * 76)
print(f"  結果: {sum(results)}/{len(results)} PASS")
print("=" * 76)