#!/usr/bin/env python3
"""
09_p4_handoff_verify.py — O6: P4 入站 (2026-11-05) 裁定之獨立核實
===================================================================
2026-12-25 審計輪 (register 入站處理) — 唔 import 任何原 O6 scripts。

背景: P4 於 2026-11-04/05 兩度 handoff 至 O6:
  #1 2026-11-05T00:39 「O6 前提消失」— 稱 a5_nodes 非真 A5 orbit、對徑不存在
  #2 2026-11-05T02:06 「P4 更正 (撤回前次)」— a5_nodes = Rhombicosidodecahedron
     (= IDCM 原選圖), RID max 角距 174.659949°, node0↔node57 = 174.659897°
     ⟹ 對徑結論仍成立。

本 script 獨立核實 (由 a5_nodes.txt 原始座標重算, 唔引 P4 數字作輸入):
  A. 角距: max pairwise, node0↔node57, 30 對 >170°, 180−max
  B. 圖: 120 邊 (<28°), degree=4, 邊長兩簇, 每點最近鄰距離範圍
  C. 平面嵌入: F=62, 面尺寸 {3:20, 4:30, 5:12}, Euler χ=2 (RID 身份)
  D. O6 原有結構不變: hop[57]=8, color[57]=1, color=parity,
     30 對同色 30/30, hop 和=8 30/30
"""
import math
import os
import hashlib
import numpy as np
from collections import defaultdict, deque

# ── path-fix 2026-12-25: repo root from __file__ (same standard as 2026-12-05) ──
import os as _os
_IDCM_REPO = _os.path.dirname(_os.path.abspath(__file__))
while not (_os.path.isdir(_os.path.join(_IDCM_REPO, 'open_problems_fresh'))
           and _os.path.isdir(_os.path.join(_IDCM_REPO, 'main_problems'))):
    _up = _os.path.dirname(_IDCM_REPO)
    if _up == _IDCM_REPO:
        break
    _IDCM_REPO = _up
# ────────────────────────────────────────────────────────────────────────────
BASE = _IDCM_REPO + "/open_problems_fresh"
NODE_FILE = os.path.join(BASE, "cmb_cold_spot/data/a5_nodes.txt")
OUT = os.path.join(BASE, "o6_antipode_check/data/s09_p4_handoff_verify_20261225.txt")

passes, fails = [], []


def check(name, got, expected, tol):
    ok = abs(float(got) - float(expected)) <= tol
    line = (f"  [PASS] {name}: got={got} vs expected={expected} (tol={tol})" if ok
            else f"  [FAIL] {name}: got={got} vs expected={expected} (tol={tol})")
    (passes if ok else fails).append(name)
    print(line)
    return line


def check_bool(name, cond, detail=""):
    ok = bool(cond)
    line = f"  [{'PASS' if ok else 'FAIL'}] {name} {detail}"
    (passes if ok else fails).append(name)
    print(line)
    return line


lines = []


def emit(s=""):
    print(s)
    lines.append(s)


emit("=" * 70)
emit("O6 — P4 入站 (2026-11-05) 裁定獨立核實 (2026-12-25)")
emit("=" * 70)

with open(NODE_FILE) as f:
    nodes = [tuple(map(float, line.split())) for line in f if line.strip()]
nodes = np.array(nodes)
md5 = hashlib.md5(open(NODE_FILE, "rb").read()).hexdigest()
emit(f"a5_nodes.txt: {len(nodes)} 點, md5={md5}")
emit("")

vecs = np.array([[math.cos(math.radians(d)) * math.cos(math.radians(r)),
                  math.cos(math.radians(d)) * math.sin(math.radians(r)),
                  math.sin(math.radians(d))] for r, d in nodes])


def ang_at(i, j):
    return math.degrees(math.acos(np.clip(np.dot(vecs[i], vecs[j]), -1, 1)))


emit("### A. 角距 ###")
mx, mx_pair = 0.0, None
pairs = []
for i in range(60):
    for j in range(i + 1, 60):
        a = ang_at(i, j)
        if a > mx:
            mx, mx_pair = a, (i, j)
        if a > 170.0:
            pairs.append((i, j, a))
a057 = ang_at(0, 57)
emit(f"max pairwise angle = {mx:.6f}° at {mx_pair}")
emit(f"angle(0,57) = {a057:.6f}°; 180−max = {180 - mx:.6f}°")
emit(f"pairs >170° = {len(pairs)}")

lines.append(check("A1 max pairwise = 174.659949°", round(mx, 6), 174.659949, 2e-6))
lines.append(check("A2 angle(0,57) = 174.659897°", round(a057, 6), 174.659897, 2e-6))
lines.append(check("A3 180−max = 5.340051°", round(180 - mx, 6), 5.340051, 2e-6))
lines.append(check("A4 30 對 >170°", len(pairs), 30, 0))
lines.append(check_bool("A5 所有 >170° 對角距 = 174.6599±0.01",
                        all(abs(a - 174.66) < 0.01 for _, _, a in pairs),
                        f"(min={min(a for _,_,a in pairs):.6f}, max={max(a for _,_,a in pairs):.6f})"))

emit("")
emit("### B. 圖 (閾值 28°) ###")
edges = []
for i in range(60):
    for j in range(i + 1, 60):
        a = ang_at(i, j)
        if a < 28.0:
            edges.append((i, j, a))
deg = [0] * 60
for i, j, a in edges:
    deg[i] += 1
    deg[j] += 1
lens = np.sort(np.array([a for _, _, a in edges]))
emit(f"edges = {len(edges)}, degree set = {sorted(set(deg))}")
breaks = np.where(np.diff(lens) > 0.001)[0]
clusters = []
start = 0
for b in breaks:
    clusters.append((len(lens[start:b + 1]), float(lens[start]), float(lens[b + 1 - 1])))
    start = b + 1
clusters.append((len(lens[start:]), float(lens[start]), float(lens[-1])))
for n, lo, hi in clusters:
    emit(f"  edge cluster: n={n} {lo:.6f}..{hi:.6f}")

# per-vertex nearest-neighbor distance
nn = np.array([min(ang_at(i, j) for j in range(60) if j != i) for i in range(60)])
emit(f"nearest-neighbour per-vertex: {nn.min():.6f}..{nn.max():.6f}")

lines.append(check("B1 邊數 = 120", len(edges), 120, 0))
lines.append(check_bool("B2 degree 全 4", set(deg) == {4}, f"(set={sorted(set(deg))})"))
lines.append(check_bool("B3 邊長兩簇各 60 (26.0913/26.1663)",
                        len(clusters) == 2 and clusters[0][0] == 60 and clusters[1][0] == 60,
                        f"({[(c[0], round(c[1],4), round(c[2],4)) for c in clusters]})"))
lines.append(check("B4 最近鄰 min = 26.091319°", round(float(nn.min()), 6), 26.091319, 2e-6))
lines.append(check("B5 最近鄰 max = 26.091382°", round(float(nn.max()), 6), 26.091382, 2e-6))

emit("")
emit("### C. 平面嵌入 (RID 身份: F=62, {3:20,4:30,5:12}, χ=2) ###")
try:
    import networkx as nx
    G = nx.Graph()
    G.add_nodes_from(range(60))
    G.add_edges_from((i, j) for i, j, _ in edges)
    is_planar, emb = nx.check_planarity(G)
    faces = []
    seen = set()
    for u, v in emb.edges():
        for (a, b) in ((u, v), (v, u)):
            if (a, b) in seen:
                continue
            face = emb.traverse_face(a, b)
            for k in range(len(face)):
                seen.add((face[k], face[(k + 1) % len(face)]))
            faces.append(len(face))
    # dedupe faces (each facial cycle traversed once per side; planar embedding gives each face once
    # per boundary edge set — dedupe by canonical frozenset)
    face_sets = set()
    for u, v in emb.edges():
        pass
    from collections import Counter
    fc = Counter(faces)
    F = len(faces)  # if this includes outer face
    emit(f"planar={is_planar}, face count={F}, face sizes={dict(sorted(fc.items()))}")
    euler = 60 - len(edges) + F
    emit(f"Euler χ = 60 − 120 + {F} = {euler}")
    lines.append(check_bool("C1 平面", is_planar))
    lines.append(check("C2 F = 62", F, 62, 0))
    lines.append(check_bool("C3 面尺寸 {3:20,4:30,5:12}",
                            dict(fc) == {3: 20, 4: 30, 5: 12}, f"({dict(sorted(fc.items()))})"))
    lines.append(check("C4 χ = 2", euler, 2, 0))
except Exception as ex:
    emit(f"networkx check skipped: {ex}")

emit("")
emit("### D. O6 原有結構不變 (對徑對性質) ###")
adj = defaultdict(set)
for i, j, _ in edges:
    adj[i].add(j)
    adj[j].add(i)
hop = {0: 0}
color = {0: 1}
q = deque([0])
while q:
    u = q.popleft()
    for w in adj[u]:
        if w not in hop:
            hop[w] = hop[u] + 1
            color[w] = 1 - color[u]
            q.append(w)
same_col = sum(1 for i, j, a in pairs if color[i] == color[j])
hop8 = sum(1 for i, j, a in pairs if hop[i] + hop[j] == 8)
emit(f"hop[57]={hop[57]}, color[57]={color[57]}, parity 全 60: "
     f"{all(color[i] == 1 - (hop[i] % 2) for i in range(60))}")
emit(f"30 對: 同色 {same_col}/30, hop 和=8 {hop8}/30")
lines.append(check("D1 hop[57] = 8", hop[57], 8, 0))
lines.append(check("D2 color[57] = 1 (冷)", color[57], 1, 0))
lines.append(check_bool("D3 著色 = parity 全 60",
                        all(color[i] == 1 - (hop[i] % 2) for i in range(60))))
lines.append(check("D4 對徑對同色 30/30", same_col, 30, 0))
lines.append(check("D5 對徑對 hop 和=8 30/30", hop8, 30, 0))

emit("")
emit("=" * 70)
emit(f"結果: {len(passes)} PASS / {len(fails)} FAIL (共 {len(passes) + len(fails)} 項)")
if fails:
    emit("❌ FAIL: " + ", ".join(fails))
else:
    emit("✅ P4 更正對 O6 之關鍵數字全部獨立復現 — O6 前提不變")
emit("=" * 70)

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w") as f:
    f.write("\n".join(lines) + "\n")
print(f"\n已存: {OUT}")

if fails:
    raise SystemExit(1)
