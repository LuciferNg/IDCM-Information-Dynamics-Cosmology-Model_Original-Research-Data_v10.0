#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O182 scripts/25 — Handoff 核對（O1 + P4，2026-11-05）
=====================================================
獨立核對 register 推送至 O182 嘅 5 條 handoff 之關鍵主張：
  A. 檔案身份 (P4 vs O182: a5_nodes / anchored_coloring)
  B. a5_nodes 圖身份 = Rhombicosidodecahedron (4-正則/120邊/20△30□12⬠/χ=2)
  C. a5_nodes = 精確 I-軌道? (由檔案第 0 點生成)
  D. 距離譜 vs canonical 等邊 RID (chiral 偏轉差)
  E. O182 g88 檔 = 88 異色邊中點?
  F. 飽和 2-著色非唯一性 (60 BFS 根 → ? 個相異 88-邊集)
  G. 120 邊 orbit 結構 (I / Ih 各 2 × 60)

唔寫入任何非 O182 檔案；只讀。
"""
import numpy as np, math, itertools, hashlib, json
from fractions import Fraction as F
from pathlib import Path
import networkx as nx

BASE = Path("/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat")
O182 = BASE / "open_problems_fresh/o182_88grid_geometry"
CMB  = BASE / "open_problems_fresh/cmb_cold_spot"
P4   = BASE / "main_problems/p4_cmb_cold_spot"

ok = 0; tot = 0
def chk(name, cond, detail=""):
    global ok, tot
    tot += 1
    if cond: ok += 1
    print(f"  [{'PASS' if cond else 'FAIL'}] {name} {detail}")

def md5(p):
    return hashlib.md5(Path(p).read_bytes()).hexdigest()

print("="*74); print("  A. 檔案身份 (P4 vs O182)"); print("="*74)
h_a5_p4, h_a5_o = md5(P4/"data/a5_nodes.txt"), md5(CMB/"data/a5_nodes.txt")
h_col_p4, h_col_o = md5(P4/"data/anchored_coloring.txt"), md5(CMB/"data/anchored_coloring.txt")
chk("A1: a5_nodes.txt 同一檔", h_a5_p4 == h_a5_o, f"({h_a5_p4[:12]}…)")
chk("A2: anchored_coloring.txt 同一檔", h_col_p4 == h_col_o, f"({h_col_p4[:12]}…)")

print("\n"+"="*74); print("  B. a5_nodes 圖身份"); print("="*74)
a5 = np.loadtxt(CMB/"data/a5_nodes.txt")
ra, dec = np.radians(a5[:,0]), np.radians(a5[:,1])
V = np.column_stack([np.cos(dec)*np.cos(ra), np.cos(dec)*np.sin(ra), np.sin(dec)])
D = np.degrees(np.arccos(np.clip(V@V.T, -1, 1)))
G = nx.Graph(); G.add_nodes_from(range(60))
for i in range(60):
    for j in range(i+1,60):
        if D[i,j] < 28.0: G.add_edge(i,j)
deg = set(dict(G.degree()).values())
plan, emb = nx.check_planarity(G)
face_set = {tuple(sorted(emb.traverse_face(u,v))) for u,v in G.edges()}
from collections import Counter
fsz = Counter(len(f) for f in face_set)
tri = sum(nx.triangles(G).values())//3
chk("B1: 4-正則 / 120 邊", deg == {4} and G.number_of_edges() == 120,
    f"(deg {sorted(deg)}, E {G.number_of_edges()})")
chk("B2: planar / 62 面 = 20△+30□+12⬠ / χ=2",
    plan and len(face_set) == 62 and tri == 20 and (fsz[4], fsz[5]) == (30,12),
    f"(planar {plan}, F {len(face_set)}, tri {tri}, 4:{fsz[4]} 5:{fsz[5]})")
nn = [D[i, j] for i in range(60) for j in G.neighbors(i)]
chk("B3: 最近鄰單值 26.0913–26.0914°", max(min(D[i,j] for j in G.neighbors(i)) for i in range(60))
    - min(min(D[i,j] for j in G.neighbors(i)) for i in range(60)) < 1e-3,
    f"(全部邊 {min(nn):.4f}–{max(nn):.4f}°)")

print("\n"+"="*74); print("  C. a5_nodes = 精確 I-軌道?"); print("="*74)
phi = (1+5**0.5)/2
def rot(ax, ang):
    ax = np.asarray(ax,float); ax = ax/np.linalg.norm(ax)
    c, s_ = math.cos(ang), math.sin(ang)
    K = np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]])
    return np.eye(3) + s_*K + (1-c)*K@K
g1, g2 = rot([0,1,phi], 2*math.pi/5), rot([1,1,1], 2*math.pi/3)
grp = [np.eye(3)]; seen = {tuple(np.round(np.eye(3).ravel(),12))}; i = 0
while i < len(grp):
    M = grp[i]; i += 1
    for g in (g1,g2):
        N = g@M; k = tuple(np.round(N.ravel(),12))
        if k not in seen: seen.add(k); grp.append(N)
Igen = np.array(grp)
orb = []
for M in Igen:
    w = M@V[0]
    if not any(np.allclose(w,o,atol=1e-9) for o in orb): orb.append(w)
O = np.array(orb)
dev = max(float(np.min(np.arccos(np.clip(V@w,-1,1)))) for w in O)
chk("C1: 由檔案第 0 點生成 60 點 orbit", len(O) == 60, f"({len(O)})")
chk("C2: 軌道 = 檔案 (max dev < 1e-3°)", math.degrees(dev) < 1e-3,
    f"(max dev {math.degrees(dev):.6f}°)")
chk("C3: I_gen 群階 = 60 (有效 A5 複本)", len(Igen) == 60, f"({len(Igen)})")

print("\n"+"="*74); print("  D. 幾何 vs canonical 等邊 RID"); print("="*74)
def q(a,b): return (F(a),F(b))
BASES = [[q(1,0),q(1,0),q(2,1)],
         [q(F(3,2),F(1,2)),q(F(1,2),F(1,2)),q(1,1)],
         [q(F(5,2),F(1,2)),q(0,0),q(F(3,2),F(1,2))]]
ex = []
for base in BASES:
    for perm in (base,(base[1],base[2],base[0]),(base[2],base[0],base[1])):
        nz = [i for i in range(3) if perm[i] != (F(0),F(0))]
        for sg in itertools.product((1,-1), repeat=len(nz)):
            v = list(perm)
            for j,i in enumerate(nz):
                if sg[j] < 0: v[i] = (-v[i][0], -v[i][1])
            if tuple(v) not in [tuple(x) for x in ex]: ex.append(tuple(v))
Vex = np.array([[float(a)+float(b)*math.sqrt(5) for a,b in v] for v in ex])
Vex /= np.linalg.norm(Vex, axis=1, keepdims=True)
s_obs = np.sort(D[0])          # 檔案第 0 點距離譜
Dex = np.degrees(np.arccos(np.clip(Vex@Vex.T,-1,1)))
s_rid = np.sort(Dex[0])        # canonical RID 第 0 點距離譜
chk("D1: 距離譜 ≠ canonical RID (差 > 5°)", np.abs(s_obs-s_rid).max() > 5.0,
    f"(max |Δ| {np.abs(s_obs-s_rid).max():.3f}°; 2×2.6722 = 5.344°)")

print("\n"+"="*74); print("  E. O182 g88 檔 = 88 異色邊中點?"); print("="*74)
col = {}
for ln in (CMB/"data/anchored_coloring.txt").read_text().splitlines():
    if ln.startswith("#") or not ln.strip(): continue
    p = ln.split(); col[int(p[0])] = int(p[3])
E88 = [(u,v) for u,v in G.edges() if col[u] != col[v]]
E32 = [(u,v) for u,v in G.edges() if col[u] == col[v]]
M88 = np.array([(V[u]+V[v])/2 for u,v in E88]); M88 /= np.linalg.norm(M88, axis=1, keepdims=True)
g88 = np.loadtxt(O182/"data/g88_nodes.txt")
rr,dd = np.radians(g88[:,0]), np.radians(g88[:,1])
Vg = np.column_stack([np.cos(dd)*np.cos(rr), np.cos(dd)*np.sin(rr), np.sin(dd)])
dev88 = max(float(np.min(np.arccos(np.clip(M88@w,-1,1)))) for w in Vg)
chk("E1: 88 / 32 分割", len(E88) == 88 and len(E32) == 32, f"({len(E88)}/{len(E32)})")
chk("E2: g88_nodes.txt = 88 中點 (max dev < 1e-3°)", math.degrees(dev88) < 1e-3,
    f"(max dev {math.degrees(dev88):.6f}°)")

print("\n"+"="*74); print("  F. 飽和 2-著色非唯一性"); print("="*74)
sets = set()
for r in range(60):
    d0 = nx.single_source_shortest_path_length(G, r)
    c = {v: d0[v] % 2 for v in range(60)}
    sets.add(frozenset(tuple(sorted((u,v))) for u,v in G.edges() if c[u] != c[v]))
chk("F1: 60 BFS 根 → 30 個相異 88-邊集 (非唯一)", len(sets) == 30, f"({len(sets)})")
chk("F2: 每個 88-邊集皆 88 條", all(len(s) == 88 for s in sets), "")

print("\n"+"="*74); print("  G. 120 邊 orbit 結構"); print("="*74)
# Ih = 幾何對稱群 of Vex
def sym_mats(P, tol=1e-9):
    Q = np.asarray(P,float); Q = Q/np.linalg.norm(Q,axis=1,keepdims=True); n = len(Q)
    S = Q@Q.T; best = (-1.0, None)
    for i in range(min(n,20)):
        for j in range(n):
            for k in range(n):
                if len({i,j,k}) < 3: continue
                Pp = np.array([Q[i],Q[j],Q[k]]).T; d = abs(np.linalg.det(Pp))
                if d > best[0]: best = (d,(i,j,k,Pp,S[i,j],S[i,k],S[j,k]))
    _, (i0,i1,i2,P1,s01,s02,s12) = best
    P1i = np.linalg.inv(P1); res = []
    for a in range(n):
        for b in [b for b in range(n) if abs(S[a,b]-s01) < tol]:
            for c in [c for c in range(n) if abs(S[a,c]-s02) < tol and abs(S[b,c]-s12) < tol]:
                O_ = np.array([Q[a],Q[b],Q[c]]).T@P1i
                if not np.allclose(O_@O_.T, np.eye(3), atol=1e-7): continue
                if max(float(np.min(1.0-Q@w)) for w in (O_@Q.T).T) < tol:
                    if not any(np.abs(O_-R).max() < 1e-7 for R in res): res.append(O_)
    return np.array(res)
Ih = sym_mats(Vex)
chk("G1: canonical RID |Sym| = 120", len(Ih) == 120, f"({len(Ih)})")
Gc = nx.Graph(); Gc.add_nodes_from(range(60))
for i in range(60):
    for j in range(i+1,60):
        if Dex[i,j] < 28.0: Gc.add_edge(i,j)
perms = []
for M in Ih:
    W = (M@Vex.T).T
    perms.append(tuple(int(np.argmin(np.arccos(np.clip(Vex@w,-1,1)))) for w in W))
seen_e = set(); orbs = []
for u,v in Gc.edges():
    e = tuple(sorted((u,v)))
    if e in seen_e: continue
    o = {tuple(sorted((p[u],p[v]))) for p in perms}
    orbs.append(o); seen_e |= o
chk("G2: 120 邊 = 2 個 Ih-orbit × 60", len(orbs) == 2 and all(len(o)==60 for o in orbs),
    f"({len(orbs)} 軌道, {[len(o) for o in orbs]})")

print(f"\nRESULT: {ok}/{tot} PASS")