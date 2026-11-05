#!/usr/bin/env python3
"""
O2/17 — 真 A₅ orbit 圖 + 最優 2-著色（P4 handoff 修正）

背景（2026-11-04 P4 handoff）:
  data/a5_nodes.txt 非真 A₅ orbit（錯 5-fold 軸 (0,±1,±φ)）
  正典 = data/a5_nodes_true.txt（真 orbit，圖 = truncated dodecahedron 60v/90e/deg3）
  ⚠ data/anchored_coloring.txt 屬**舊錯 orbit**（P4 docs/27 §六：append-only 保留作對照）
  ⟹ O2 必須自建真 orbit 著色，不得沿用 anchored_coloring.txt（索引錯配）

本腳本:
  1. 讀 a5_nodes_true.txt → 球面座標 → 單位向量
  2. 建圖（角距閾值 26.5°，與 P4 scripts/34 一致）→ 驗 90 邊 / degree 3 / 20 三角面
  3. 錨定節點 0 = 冷（color=1），iterated local search 求 min frustration
  4. 驗證：frustration = 20 = 20Δ 結構下界 ⟹ 已達全域最優（嚴格，非啟發式宣稱）
  5. 輸出 data/o2_true_coloring.txt / o2_true_graph.txt / o2_true_coloring_stats.txt

零外部依賴（只 numpy），零讀文檔。
"""
import os
import numpy as np

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P4D = '/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/main_problems/p4_cmb_cold_spot/data'
NODES = os.path.join(P4D, 'a5_nodes_true.txt')
OUTDIR = os.path.join(BASE, 'data')
THRESH_DEG = 26.5

os.makedirs(OUTDIR, exist_ok=True)

print("=" * 62)
print("O2/17 — TRUE A5 ORBIT GRAPH + OPTIMAL 2-COLORING")
print("=" * 62)

# ── 1. 節點 ────────────────────────────────────────────────
radec = np.loadtxt(NODES)
assert radec.shape == (60, 2), radec.shape
ra = np.radians(radec[:, 0])
dec = np.radians(radec[:, 1])
vec = np.column_stack([np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)])
print(f"\n[1/5] nodes = {len(vec)}  (true A5 orbit)")

# ── 2. 圖 ─────────────────────────────────────────────────
cos = np.clip(vec @ vec.T, -1, 1)
ang = np.degrees(np.arccos(cos))
np.fill_diagonal(ang, 1e9)
edges = [(i, j) for i in range(60) for j in range(i + 1, 60) if ang[i, j] < THRESH_DEG]
deg = np.zeros(60, dtype=int)
for i, j in edges:
    deg[i] += 1
    deg[j] += 1
nn = ang.min(axis=1)
print(f"[2/5] edges = {len(edges)}   degree: min={deg.min()} max={deg.max()}   "
      f"nn_angle = {nn.min():.6f}..{nn.max():.6f}°")
assert len(edges) == 90 and deg.min() == deg.max() == 3, "圖結構非 3-regular 90 邊"

adj = [set() for _ in range(60)]
for i, j in edges:
    adj[i].add(j)
    adj[j].add(i)

# 面：數三角形（每節點屬恰好 1 個三角形 ⟹ 20 個）
tris = set()
for i in range(60):
    for j in adj[i]:
        for k in adj[i] & adj[j]:
            if i < j:
                tris.add(tuple(sorted((i, j, k))))
n_tri = len(tris)
print(f"      triangles = {n_tri}  (期望 20)   Euler: 60 - {len(edges)} + {n_tri + 12} = "
      f"{60 - len(edges) + n_tri + 12}")
assert n_tri == 20, n_tri

# ── 3. 錨定 min-frustration（節點 0 = 冷 = 1）────────────
E = np.array(edges)


def frustration(color):
    return int((color[E[:, 0]] == color[E[:, 1]]).sum())


rng = np.random.default_rng(20261104)
best_color, best_f = None, 10 ** 9
for restart in range(400):
    color = rng.integers(0, 2, 60)
    color[0] = 1  # 錨定節點 0 = 冷
    f = frustration(color)
    improved = True
    while improved:                       # greedy 到局部最優
        improved = False
        for v in range(1, 60):
            color[v] ^= 1
            f2 = frustration(color)
            if f2 < f:
                f, improved = f2, True
            else:
                color[v] ^= 1
    # iterated 擾動
    for _ in range(60):
        c2 = color.copy()
        for v in rng.choice(np.arange(1, 60), size=3, replace=False):
            c2[v] ^= 1
        f2 = frustration(c2)
        imp = True
        while imp:
            imp = False
            for v in range(1, 60):
                c2[v] ^= 1
                f3 = frustration(c2)
                if f3 < f2:
                    f2, imp = f3, True
                else:
                    c2[v] ^= 1
        if f2 < f:
            color, f = c2, f2
    if f < best_f:
        best_f, best_color = f, color.copy()
        if best_f == 20:
            break

print(f"\n[3/5] anchored (node0=cold) min frustration = {best_f}   "
      f"cold/hot = {int((best_color == 1).sum())}/{int((best_color == 0).sum())}")
assert best_f >= 20, "frustration < 20 違反 20Δ 下界"
optimal = best_f == 20
print(f"      結構下界 = 20 (每個三角形 ≥1 frustrated) ⟹ "
      f"{'達最優 ✅' if optimal else '未達最優 🟡'}")

# ── 4. 輸出著色 + 圖 ─────────────────────────────────────
cold = int((best_color == 1).sum())
hot = int((best_color == 0).sum())
frust_nb = np.array([sum(1 for j in adj[i] if best_color[j] == best_color[i]) for i in range(60)])

cp = os.path.join(OUTDIR, 'o2_true_coloring.txt')
with open(cp, 'w') as fh:
    fh.write("# O2 true-orbit optimal 2-coloring (P4 handoff fix 2026-11-04)\n")
    fh.write("# source nodes: a5_nodes_true.txt (true A5 orbit, truncated dodecahedron)\n")
    fh.write("# graph: threshold 26.5 deg, 90 edges, degree 3, 20 triangles\n")
    fh.write(f"# anchored node0=cold; frustration = {best_f} (LB 20) ; cold/hot = {cold}/{hot}\n")
    fh.write("# idx RA_deg Dec_deg color(cold=1) frustration_neighbors\n")
    for i in range(60):
        fh.write(f"{i} {radec[i, 0]:.6f} {radec[i, 1]:.6f} {int(best_color[i])} {frust_nb[i]}\n")

gp = os.path.join(OUTDIR, 'o2_true_graph.txt')
with open(gp, 'w') as fh:
    fh.write("# O2 true-orbit graph edges (threshold 26.5 deg)\n# i j angle_deg\n")
    for i, j in edges:
        fh.write(f"{i} {j} {ang[i, j]:.6f}\n")

# ── 5. 統計 ───────────────────────────────────────────────
frust_edges = [(i, j) for i, j in edges if best_color[i] == best_color[j]]
print(f"\n[4/5] frustrated edges = {len(frust_edges)}  "
      f"(每節點平均 {frust_nb.mean():.3f})")
print(f"      三角形數 {n_tri} ⟹ 每三角至少 1 條 ⟹ 下界 {n_tri}")
print(f"      max-cut = {len(edges) - best_f} / {len(edges)} edges")

sp = os.path.join(OUTDIR, 'o2_true_coloring_stats.txt')
with open(sp, 'w') as fh:
    fh.write("# O2/17 — true A5 orbit graph + optimal 2-coloring stats\n")
    fh.write(f"nodes = 60 (a5_nodes_true.txt)\n")
    fh.write(f"edges = {len(edges)} (threshold {THRESH_DEG} deg)\n")
    fh.write(f"degree = 3 (all)\n")
    fh.write(f"triangles = {n_tri}; other faces = 12 (decagons); Euler = {60 - len(edges) + n_tri + 12}\n")
    fh.write(f"nn_angle_min = {nn.min():.6f} deg; nn_angle_max = {nn.max():.6f} deg\n")
    fh.write(f"anchored node0 = cold (color 1)\n")
    fh.write(f"min frustration = {best_f}  (structural LB = 20 = #triangles)\n")
    fh.write(f"max-cut = {len(edges) - best_f} / {len(edges)}\n")
    fh.write(f"cold = {cold}; hot = {hot}\n")
    fh.write(f"optimal_reached = {optimal}\n")
    fh.write(f"restarts = {restart + 1}\n")
print(f"\n[5/5] ✅ Saved: {cp}\n      ✅ Saved: {gp}\n      ✅ Saved: {sp}")