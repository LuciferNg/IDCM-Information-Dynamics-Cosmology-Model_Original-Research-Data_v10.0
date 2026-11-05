#!/usr/bin/env python3
# ⚠️ SUPERSEDED (2026-11-05 audit) — 基於換錯圖之分支
# 本檔用 data/a5_nodes_true.txt = truncated dodecahedron（degree 3 / 90 邊），
# 於 2026-11-05 撤回：IDCM 正典 = Rhombicosidodecahedron（degree 4 / 120 邊）。
# 結果只作歷史，不得引用。見 docs/34_rid_correction.md。
"""
37 — AA3/AA4 結構推導：兩群邊長之幾何身份 + 無對徑點定理
==========================================================
AA3: 19.468175° 是否 = 2δ2（δ2 = 節點到最近 2-fold 軸）；
     26.091352° 是否 = arccos((3cos²δ3−1)/2)（docs/23 之式）
AA4: −v ∉ orbit 之群論證明（A₅ ⊂ SO(3)，det(−I) = −1）
"""
import math, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(os.path.dirname(HERE), "data")
nodes = np.loadtxt(os.path.join(DATA, "a5_nodes_true.txt"))
ra, dec = np.radians(nodes[:, 0]), np.radians(nodes[:, 1])
V = np.array([[math.cos(d) * math.cos(r), math.cos(d) * math.sin(r), math.sin(d)] for r, d in zip(ra, dec)])


def ang(a, b):
    return math.degrees(math.acos(max(-1.0, min(1.0, float(a @ b)))))


D = np.array([[ang(V[i], V[j]) for j in range(60)] for i in range(60)])
np.fill_diagonal(D, 999)
edges = [(i, j) for i in range(60) for j in range(i + 1, 60) if D[i, j] <= 26.5]

# 三類距離群
ds = np.sort(D[np.triu_indices(60, 1)])
uniq = np.unique(np.round(ds, 6))
print("距離群:", [round(float(x), 6) for x in uniq[:6]])

d19 = uniq[0]
d26 = uniq[1]

# 2-fold 軸 = matching 邊中點（19.468 群）
ax2 = []
for i, j in edges:
    if abs(D[i, j] - d19) < 1e-4:
        m = (V[i] + V[j]) / np.linalg.norm(V[i] + V[j])
        ax2 += [m, -m]
d2 = min(min(ang(V[0], a), ang(V[0], -a)) for a in ax2)
print(f"\nAA3a: δ2 (節點0 → 最近 2-fold 軸) = {d2:.9f}°")
print(f"      2δ2                = {2*d2:.9f}°")
print(f"      實測 19.468 群      = {d19:.9f}°   差 = {abs(2*d2-d19):.2e}°")

# 3-fold 軸 = dodecahedron 頂點
phi = (1 + 5**0.5) / 2
inv_phi = 1 / phi
verts = []
for sx in [-1, 1]:
    for sy in [-1, 1]:
        for sz in [-1, 1]:
            verts.append((sx, sy, sz))
for sx in [-1, 1]:
    for sy in [-1, 1]:
        verts.append((0, sx * inv_phi, sy * phi))
        verts.append((sx * inv_phi, sy * phi, 0))
        verts.append((sx * phi, 0, sy * inv_phi))
Vt = np.array([np.array(v) / np.linalg.norm(v) for v in verts])
d3 = min(ang(V[0], v) for v in Vt)
print(f"\nAA3b: δ3 (節點0 → 最近 3-fold 頂點) = {d3:.9f}°")
pred26 = math.degrees(math.acos((3 * math.cos(math.radians(d3))**2 - 1) / 2))
print(f"      arccos((3cos²δ3−1)/2)  = {pred26:.9f}°")
print(f"      實測 26.091 群           = {d26:.9f}°   差 = {abs(pred26-d26):.2e}°")

# 三角形面邊長一致性
tr = [D[i, j] for i, j in edges if abs(D[i, j] - d26) < 1e-4]
print(f"\nAA3c: 26.091 群 {len(tr)} 條, min/max = {min(tr):.9f}/{max(tr):.9f} (單值 ⟹ 20 個等邊球面三角形)")

# 三角形內角（球面）
A = math.degrees(math.acos((math.cos(math.radians(d26)) - math.cos(math.radians(d26))**2) / math.sin(math.radians(d26))**2))
print(f"      球面等邊三角形內角 A = {A:.6f}° (歐氏 60°)")

# AA4: 無對徑點
maxang = max(ang(V[i], V[j]) for i in range(60) for j in range(i + 1, 60))
best = [(i, j) for i in range(60) for j in range(i + 1, 60) if abs(ang(V[i], V[j]) - maxang) < 1e-6]
print(f"\nAA4: orbit 最大角距 = {maxang:.9f}°（對徑需 180°）, 達成對數 = {len(best)}")
print("     證明: 若 −v ∈ orbit ⟹ ∃M∈A₅: Mv = −v。穩定子 trivial ⟹ M = −I。")
print("           但 det(−I₃) = −1，而 A₅ ⊂ SO(3) 全部 det = +1 ⟹ 矛盾 ∎")

lines = [
    "# 37 — AA3/AA4 結構推導",
    f"距離群前四: {[round(float(x),9) for x in uniq[:4]]}",
    f"AA3a δ2 = {d2:.9f}°; 2δ2 = {2*d2:.9f}°; 實測 19.468 群 = {d19:.9f}°; 差 {abs(2*d2-d19):.2e}° ⟹ 19.468175 = 2δ2",
    f"AA3b δ3 = {d3:.9f}°; arccos((3cos²δ3−1)/2) = {pred26:.9f}°; 實測 26.091 = {d26:.9f}°; 差 {abs(pred26-d26):.2e}° ⟹ 26.091352 = arccos((3cos²δ3−1)/2)",
    f"AA3c 26.091 群單值 ({len(tr)} 條) ⟹ 20 個等邊球面三角形, 內角 {A:.6f}°",
    f"AA4 orbit 最大角距 = {maxang:.9f}° (< 180°), 對徑對數 = {len(best)}",
    "AA4 證明: −v ∈ orbit ⟹ Mv = −v, 穩定子 trivial ⟹ M = −I; det(−I₃) = −1 ∉ SO(3) ⊃ A₅ ∎",
    "註: δ2/δ3 之 closed form（φ 表達）未找到 — 禁止 φ-power 凑數, 留作開放項",
]
with open(os.path.join(DATA, "aa3_aa4_structure.txt"), "w") as f:
    f.write("\n".join(lines) + "\n")
print("\nwrote data/aa3_aa4_structure.txt")