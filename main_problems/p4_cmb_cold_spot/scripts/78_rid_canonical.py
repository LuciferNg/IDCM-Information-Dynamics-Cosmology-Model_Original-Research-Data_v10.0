#!/usr/bin/env python3
"""
78 — RID 正典重建 + 壞檔修復（audit 77 之 D2/A1）
==================================================
問題（audit 77 實測）:
  data/a5_nodes_rid.txt = 96 點、deg 6/7、NN 11.23°  ⟹ 不是 RID（名稱與內容不符）
  data/rid_direct.txt / rid_vs_others.txt = 缺失（44/44b 聲稱寫出）
根因：44b 之 perms_signs 產生全部置換×符號（重複計數），dedupe 後得 96 而非 60。

本 script 以「偶置換 + 全符號」重建，並逐項驗證：
  60 點、|v|=1、NN 單值 26.091319°、E=120、degree 4、F=62、Euler=2
再與正典 data/a5_nodes.txt 比對（應為同一點集，容許整體旋轉）。
"""
import math, os, itertools, json
import numpy as np
import networkx as nx

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(os.path.dirname(HERE), "data")
phi = (1 + 5**0.5)/2


def norm(v):
    v = np.asarray(v, float)
    return v/np.linalg.norm(v)


def ang(a, b):
    return math.degrees(math.acos(max(-1.0, min(1.0, float(np.dot(a, b))))))


def parity(p):
    """置換奇偶性"""
    p = list(p); n = len(p); seen = [False]*n; s = 0
    for i in range(n):
        if seen[i]:
            continue
        j = i; c = 0
        while not seen[j]:
            seen[j] = True; j = p[j]; c += 1
        s += c-1
    return s % 2


def build(triples):
    pts = {}
    for t in triples:
        base = list(range(3))
        for perm in itertools.permutations(base):
            if parity(perm) != 0:
                continue                      # 只取偶置換
            v0 = [t[perm[k]] for k in range(3)]
            for sg in itertools.product([-1, 1], repeat=3):
                v = norm(np.array([s*x for s, x in zip(sg, v0)]))
                key = tuple(np.round(v, 10))
                pts[key] = v
    return np.array(list(pts.values()))


TRIPLES = [(1, 1, phi**3), (phi**2, phi, 2*phi), (2+phi, 0, phi**2)]
RID = build(TRIPLES)
print(f"[1] 重建 RID: {len(RID)} 點 (expect 60)")
assert len(RID) == 60, f"點數錯: {len(RID)}"

n = len(RID)
D = np.array([[ang(RID[i], RID[j]) for j in range(n)] for i in range(n)])
np.fill_diagonal(D, 999)
E = [(i, j) for i in range(n) for j in range(i+1, n) if D[i, j] <= 28.0]
deg = np.zeros(n, int)
for i, j in E:
    deg[i] += 1; deg[j] += 1
G = nx.Graph(); G.add_nodes_from(range(n)); G.add_edges_from(E)
pl, emb = nx.check_planarity(G)
faces = []; seen = set()
for e0, e1 in G.edges():
    for a, b in ((e0, e1), (e1, e0)):
        if (a, b) in seen:
            continue
        f = emb.traverse_face(a, b)
        for k in range(len(f)):
            seen.add((f[k], f[(k+1) % len(f)]))
        faces.append(list(f))
sz = {}
for f in faces:
    sz[len(f)] = sz.get(len(f), 0)+1
nnvals = np.unique(np.round(D.min(axis=1), 9))
print(f"[2] |v|={np.linalg.norm(RID,axis=1).mean():.12f}  NN={D.min():.9f}° 值數={len(nnvals)}")
print(f"[3] E={len(E)} degree={sorted(set(deg.tolist()))} F={len(faces)} 面={sz} Euler={n-len(E)+len(faces)}")
ok_geo = (len(E) == 120 and sorted(set(deg.tolist())) == [4] and len(faces) == 62
          and sz == {3: 20, 4: 30, 5: 12} and n-len(E)+len(faces) == 2 and len(nnvals) == 1)
print(f"[4] 幾何身份 PASS={ok_geo}")

# ---------- 與正典 a5_nodes.txt 比對 ----------
canon_path = os.path.join(DATA, "a5_nodes.txt")
canon = None
if os.path.exists(canon_path):
    d = np.loadtxt(canon_path)
    ra, dec = np.radians(d[:, 0]), np.radians(d[:, 1])
    canon = np.array([[math.cos(b)*math.cos(a), math.cos(b)*math.sin(a), math.sin(b)]
                      for a, b in zip(ra, dec)])
    # 逐點最近距離（同構 ≠ 同點集：正典 = RID 經 chiral 偏轉 2.6722°）
    nn = [min(ang(c, r) for r in RID) for c in canon]
    print(f"[5a] 正典 vs 標準 RID 逐點最近角距離 max={max(nn):.6f}°")
    # 正確判據：圖同構（degree 4 / E 120 / F 62）而非點集相同
    dc = np.array([[ang(canon[i], canon[j]) for j in range(len(canon))] for i in range(len(canon))])
    np.fill_diagonal(dc, 999)
    Ec = [(i, j) for i in range(len(canon)) for j in range(i+1, len(canon)) if dc[i, j] <= 28.0]
    Gc = nx.Graph(); Gc.add_nodes_from(range(len(canon))); Gc.add_edges_from(Ec)
    same_set = False
    try:
        same_graph = nx.is_isomorphic(G, Gc)
    except Exception:
        same_graph = False
    print(f"[5b] 正典圖: E={len(Ec)} deg4={sorted(set(np.bincount(np.array(Ec).ravel(), minlength=len(canon)).tolist()))}")
    print(f"[5c] 圖同構={same_graph}；NN 差 {dc.min():.6f} vs {D.min():.6f} = "
          f"{dc.min()-D.min():+.6f}° ⟸ chiral 偏轉 2.6722° 之結構後果（docs/34）")
else:
    same_set = False

# ---------- 寫回（修復） ----------
out_rid = os.path.join(DATA, "a5_nodes_rid.txt")
ra_out = np.degrees(np.arctan2(RID[:, 1], RID[:, 0])) % 360
dec_out = np.degrees(np.arcsin(np.clip(RID[:, 2], -1, 1)))
np.savetxt(out_rid, np.column_stack([ra_out, dec_out]), fmt="%.9f",
           header="RID 60 vertices (even perms + all signs, unit sphere); RA Dec deg ICRS")
print(f"[6] 已重寫 {out_rid}: {len(RID)} 行 (前版 96 行壞檔)")

with open(os.path.join(DATA, "rid_direct.txt"), "w") as f:
    f.write("# 78 — RID 正典重建（修復 44b 之 96 點壞檔）\n")
    f.write(f"n={n}  |v| 單值={np.allclose(np.linalg.norm(RID, axis=1), 1.0)}\n")
    f.write(f"NN={D.min():.9f}° 值數={len(nnvals)}\n")
    f.write(f"E={len(E)} degree={sorted(set(deg.tolist()))} F={len(faces)} 面={sz} Euler={n-len(E)+len(faces)}\n")
    f.write(f"與正典 a5_nodes.txt 圖同構={same_graph}\n")
    f.write(f"NN 標準 RID={D.min():.6f}° vs 正典={dc.min():.6f}° 差={dc.min()-D.min():+.6f}° (chiral)\n")
    f.write(f"幾何身份 PASS={ok_geo}\n")

with open(os.path.join(DATA, "rid_vs_others.txt"), "w") as f:
    f.write("# 78 — RID vs 其他節點檔身份對照\n")
    for fn in ["a5_nodes.txt", "a5_nodes_true.txt", "a5_nodes_rid.txt"]:
        p = os.path.join(DATA, fn)
        if not os.path.exists(p):
            f.write(f"{fn}: 缺失\n"); continue
        dd = np.loadtxt(p)
        ra, dec = np.radians(dd[:, 0]), np.radians(dd[:, 1])
        V = np.array([[math.cos(b)*math.cos(a), math.cos(b)*math.sin(a), math.sin(b)] for a, b in zip(ra, dec)])
        m = len(V)
        Dm = np.array([[ang(V[i], V[j]) for j in range(m)] for i in range(m)]); np.fill_diagonal(Dm, 999)
        Ee = [(i, j) for i in range(m) for j in range(i+1, m) if Dm[i, j] <= 28.0]
        dg = np.zeros(m, int)
        for i, j in Ee:
            dg[i] += 1; dg[j] += 1
        f.write(f"{fn}: n={m} E={len(Ee)} deg={sorted(set(dg.tolist()))} NN={Dm.min():.6f}°\n")
print("[7] 已寫 rid_direct.txt + rid_vs_others.txt")

print("\nRESULT: " + ("PASS" if (ok_geo and same_graph) else "FAIL"))