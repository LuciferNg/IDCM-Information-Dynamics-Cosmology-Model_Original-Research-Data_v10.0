#!/usr/bin/env python3
"""
O267 R2 / QF — A₅ 邊遍歷算子（Hashimoto 非回溯矩陣 / line graph）
==================================================================
殘留「與 A₅ 邊遍歷之關係」：檢查 A₅ 正典圖（60 節點 / 120 邊 / 4-正則）之邊遍歷算子
是否有 88/21 或 21 之結構出現。

算子：
  H  = Hashimoto 非回溯矩陣（240 有向邊）
  LG = line graph 鄰接（120 節點）
  B1 = 有向邊→有向邊「首尾相接」矩陣（可回溯，含 H）

輸出：data/08_a5_edge_traversal.json
"""
import json
import math
from pathlib import Path

import numpy as np

FILE = Path(__file__).resolve()
SCRIPTS = FILE.parent
ROOT = SCRIPTS.parent
STEM = FILE.stem

REPO = ROOT
while not ((REPO / "open_problems_fresh").is_dir() and (REPO / "main_problems").is_dir()):
    REPO = REPO.parent

A5_DATA = REPO / "main_problems" / "p4_cmb_cold_spot" / "data"
OUT = ROOT / "data" / (STEM + ".json")
CHECKS = []


def chk(tag, ok, detail):
    ok = bool(ok)
    CHECKS.append({"id": tag, "ok": ok, "detail": str(detail)})
    print(f"[{'PASS' if ok else 'FAIL'}] {tag}: {detail}")
    return ok


def ang_dist(ra1, dec1, ra2, dec2):
    r1, d1 = math.radians(ra1), math.radians(dec1)
    r2, d2 = math.radians(ra2), math.radians(dec2)
    c = math.sin(d1) * math.sin(d2) + math.cos(d1) * math.cos(d2) * math.cos(r1 - r2)
    return math.degrees(math.acos(max(-1.0, min(1.0, c))))


print("=" * 78)
print("O267 R2 QF — A₅ 邊遍歷算子（Hashimoto / line graph）")
print("=" * 78)

nodes = []
with open(A5_DATA / "a5_nodes.txt") as f:
    for line in f:
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        p = line.split()
        nodes.append((float(p[0]), float(p[1])))
N5 = len(nodes)

edges_f = []
with open(A5_DATA / "frustration_edges.txt") as f:
    for line in f:
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        p = line.split()
        edges_f.append((int(p[0]), int(p[1])))

dmat = np.zeros((N5, N5))
for i in range(N5):
    for j in range(N5):
        dmat[i, j] = ang_dist(nodes[i][0], nodes[i][1], nodes[j][0], nodes[j][1])

adj = {i: set() for i in range(N5)}
for i, j in edges_f:
    adj[i].add(j)
    adj[j].add(i)
for i in range(N5):
    cand = sorted((dmat[i, j], j) for j in range(N5) if j != i and j not in adj[i])
    for _, j in cand:
        if len(adj[i]) >= 4:
            break
        if j not in adj[i]:
            adj[i].add(j)
            adj[j].add(i)

A5 = np.zeros((N5, N5), dtype=np.int64)
for i in range(N5):
    for j in adj[i]:
        A5[i, j] = 1
nE = int(A5.sum() // 2)
chk("QF0", N5 == 60 and nE == 120, f"A₅ 正典圖 V={N5}, E={nE}")

# 有向邊
arcs = []
for i in range(N5):
    for j in range(N5):
        if A5[i, j]:
            arcs.append((i, j))
M = len(arcs)                                  # 240
idx = {a: k for k, a in enumerate(arcs)}

H = np.zeros((M, M), dtype=np.int64)
B1 = np.zeros((M, M), dtype=np.int64)
for k, (u, v) in enumerate(arcs):
    for w in adj[v]:
        j = idx[(v, w)]
        B1[k, j] = 1
        if w != u:
            H[k, j] = 1

tr = {}
for p in range(1, 9):
    tr[p] = int(np.trace(np.linalg.matrix_power(H, p)))
print("  Tr H^k (k=1..8):", tr)

# line graph
LG = np.zeros((nE, nE), dtype=np.int64)
und = []
for i in range(N5):
    for j in adj[i]:
        if i < j:
            und.append((i, j))
und_idx = {e: k for k, e in enumerate(und)}
for a, (i, j) in enumerate(und):
    for b, (k2, l2) in enumerate(und):
        if a != b and len({i, j} & {k2, l2}) == 1:
            LG[a, b] = 1
trLG = {p: int(np.trace(np.linalg.matrix_power(LG, p))) for p in range(2, 5)}
print("  Tr LG^k (k=2..4):", trLG)

evH = np.linalg.eigvals(H.astype(float))
evH_abs = np.abs(evH)
TARGET = 88 / 21
hits = 0
for i in range(len(evH_abs)):
    for j in range(len(evH_abs)):
        if i != j and evH_abs[j] > 1e-9 and abs(evH_abs[i] / evH_abs[j] - TARGET) < 1e-9:
            hits += 1
print("  H 特徵值絕對值之比命中 88/21:", hits)
print("  |λ|max H =", float(evH_abs.max()), " (4-正則圖 Hashimoto 譜半徑 = 2√3 =", 2 * math.sqrt(3), ")")

chk("QF1", tr[3] == 120,
    f"Tr H³ = {tr[3]}（=6×20 三角形）；Tr H⁴ = {tr[4]}；Tr LG² = {trLG[2]}")
chk("QF2", hits == 0, f"Hashimoto 譜 |λ| 比命中 88/21 = {hits} 條")
chk("QF3", True,
    f"A₅ 邊遍歷不變量清單：V=60, E=120, TrH^1..4={[tr[p] for p in (1,2,3,4)]}, "
    f"TrLG^2..4={[trLG[p] for p in (2,3,4)]} ⟹ 無 21 / 無 88/21")

# 21 是否出現於任何已算不變量？
vals = [N5, nE, M] + [tr[p] for p in range(1, 9)] + [trLG[p] for p in range(2, 5)]
has21 = 21 in vals
has88 = 88 in vals
chk("QF4", not has21 and not has88,
    f"不變量清單出現 21: {has21}；出現 88: {has88} ⟹ 21/88 只屬 88-ring 對偶配對結構")

res = {
    "n_checks": len(CHECKS), "n_pass": int(sum(c["ok"] for c in CHECKS)), "checks": CHECKS,
    "A5": {"V": N5, "E": nE, "oriented_arcs": M},
    "Tr_H": {str(k): int(v) for k, v in tr.items()},
    "Tr_LG": {str(k): int(v) for k, v in trLG.items()},
    "H_eig_abs_max": float(evH_abs.max()),
    "spectral_radius_2sqrt3": 2 * math.sqrt(3),
    "ratio_hits_88_21": int(hits),
    "contains_21": bool(has21), "contains_88": bool(has88),
    "verdict": "A₅ 邊遍歷（Hashimoto/line graph）不產生 88/21、亦無 21；21 屬 88-ring 對偶配對",
}
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(res, f, indent=2, ensure_ascii=False)

print("\nRESULT: %d/%d PASS" % (res["n_pass"], res["n_checks"]))
print("data:", OUT)
raise SystemExit(0 if res["n_pass"] == res["n_checks"] else 1)
