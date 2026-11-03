#!/usr/bin/env python3
"""20_residual_mr4_mr5.py — 推 MR4（19.4682° 身份）+ MR5（37 個角距離分類）
============================================================================
MR4: 真 A₅ orbit 最近鄰 19.468188878198° 由邊個群元素產生？其軸係咩類型？
MR5: 真 A₅ 群作用於冷斑嘅 37 個相異角距離，按群元素階（order）分類。
"""
import os, math
from mpmath import mp, mpf, acos, cos, sin, sqrt, pi, degrees, radians
from collections import defaultdict

mp.dps = 40
_acos = acos
def acos(x):
    x = mpf(x)
    return _acos(max(mpf(-1), min(mpf(1), x)))

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

phi = (1 + sqrt(5)) / 2
ip = 1 / phi

# ── dodecahedron 幾何 ──
verts = [(sx, sy, sz) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
for sx in (-1, 1):
    for sy in (-1, 1):
        verts.append((0, sx * ip, sy * phi))
        verts.append((sx * ip, sy * phi, 0))
        verts.append((sx * phi, 0, sy * ip))
V = [tuple(mpf(c) / sqrt(sum(mpf(x) ** 2 for x in v)) for c in v) for v in verts]

EDGE = min(degrees(acos(sum(a * b for a, b in zip(V[i], V[j]))))
           for i in range(20) for j in range(i + 1, 20))
adj = [[j for j in range(20) if j != i and
        abs(degrees(acos(sum(a * b for a, b in zip(V[i], V[j])))) - EDGE) < mpf("1e-30")]
       for i in range(20)]
fs = set()
for st in range(20):
    def dfs(path):
        if len(path) == 5:
            if path[0] in adj[path[-1]]: fs.add(tuple(sorted(path)))
            return
        for w in adj[path[-1]]:
            if w in path or w < st: continue
            if len(path) >= 2 and w in adj[path[-2]]: continue
            dfs(path + [w])
    dfs([st])
faces = sorted(fs)
Fc = []
for f in faces:
    m = [sum(V[v][c] for v in f) / 5 for c in range(3)]
    n = sqrt(sum(x * x for x in m)); Fc.append(tuple(x / n for x in m))

# 2-fold 軸 = 邊中點（30 條）
E2 = []
for i in range(20):
    for j in adj[i]:
        if j > i:
            m = [(V[i][c] + V[j][c]) / 2 for c in range(3)]
            n = sqrt(sum(x * x for x in m)); E2.append(tuple(x / n for x in m))
print(f"頂點(3-fold) {len(V)} | 真面心(5-fold) {len(Fc)} | 邊中點(2-fold) {len(E2)}")

# ── 真 A₅ 群 + 每個元素嘅軸／階 ──
def rot(axis, a):
    nn = sqrt(sum(x * x for x in axis)); ax = [x / nn for x in axis]
    c, s = cos(a), sin(a)
    x, y, z = ax
    return [[c + x*x*(1-c), x*y*(1-c) - z*s, x*z*(1-c) + y*s],
            [y*x*(1-c) + z*s, c + y*y*(1-c), y*z*(1-c) - x*s],
            [z*x*(1-c) - y*s, z*y*(1-c) + x*s, c + z*z*(1-c)]]
def mv(M, v): return tuple(sum(M[i][j] * v[j] for j in range(3)) for i in range(3))
def mm(A, B): return [[sum(A[i][k] * B[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
def key(M): return tuple(tuple(mp.mpf(str(round(float(x), 10))) for x in r) for r in M)

g1 = rot(Fc[0], 2 * pi / 5)
g2 = rot(V[0], 2 * pi / 3)
I3 = [[mpf(1), mpf(0), mpf(0)], [mpf(0), mpf(1), mpf(0)], [mpf(0), mpf(0), mpf(1)]]
seen = {key(I3)}; group = [I3]; q = [I3]
while q:
    M = q.pop(0)
    for gen in (g1, g2):
        N = mm(gen, M); k = key(N)
        if k not in seen:
            seen.add(k); group.append(N); q.append(N)
print(f"真 A₅ 群: {len(group)} 元素")

def order_of(M):
    cur = M
    for n in range(1, 7):
        if key(cur) == key(I3): return n
        cur = mm(cur, M)
    return -1

def axis_of(M):
    """旋轉軸：M 嘅 eigenvalue 1 對應 eigenvector（用 trace 近似 + 數值解）"""
    tr = sum(M[i][i] for i in range(3))
    c = (tr - 1) / 2
    if abs(c - 1) < mpf("1e-25"):
        return None, mpf(0)          # identity
    ang = acos(c)
    # 軸方向：反對稱部分
    ax = [(M[2][1] - M[1][2]) / (2 * sin(ang)),
          (M[0][2] - M[2][0]) / (2 * sin(ang)),
          (M[1][0] - M[0][1]) / (2 * sin(ang))]
    n = sqrt(sum(x * x for x in ax))
    return tuple(x / n for x in ax), degrees(ang)

def ang(u, w): return degrees(acos(sum(a * b for a, b in zip(u, w))))

# 冷斑
v_cs = (cos(radians(mpf("-20.4373"))) * cos(radians(mpf("48.2999"))),
        cos(radians(mpf("-20.4373"))) * sin(radians(mpf("48.2999"))),
        sin(radians(mpf("-20.4373"))))
n = sqrt(sum(x * x for x in v_cs)); v_cs = tuple(x / n for x in v_cs)

# ── 逐群元素分類 ──
print("\n" + "=" * 96)
print("MR4/MR5: 真 A₅ 群 60 元素作用於冷斑 — 角距離 / 階 / 軸類型")
print("=" * 96)
print(f"{'#':>3} {'角距離(°)':>16} {'階':>3} {'旋轉角':>9} {'軸型':>12} {'軸→最近頂點':>12} {'軸→最近面心':>12}")

def axis_type(ax):
    if ax is None: return "identity", mpf(0), mpf(0)
    d3a = min(ang(ax, v) for v in V)
    d5a = min(ang(ax, f) for f in Fc)
    d2a = min(ang(ax, e) for e in E2)
    best = min([(d3a, "3-fold(頂點)"), (d5a, "5-fold(面心)"), (d2a, "2-fold(邊中點)")])
    return best[1], d3a, d5a

rows = []
for i, M in enumerate(group):
    w = mv(M, v_cs); nw = sqrt(sum(x * x for x in w)); w = tuple(x / nw for x in w)
    a = ang(v_cs, w)
    o = order_of(M)
    ax, alpha = axis_of(M)
    at, d3a, d5a = axis_type(ax)
    rows.append((i, a, o, alpha, at, d3a, d5a))

rows.sort(key=lambda r: r[1])
for i, a, o, alpha, at, d3a, d5a in rows[:14]:
    print(f"{i:>3} {mp.nstr(a, 12):>16} {o:>3} {mp.nstr(alpha, 7):>9} {at:>12} "
          f"{mp.nstr(d3a, 6):>12} {mp.nstr(d5a, 6):>12}")

# ── MR4: 最近鄰 19.4682 由邊個元素產生 ──
print("\n" + "=" * 96)
print("MR4 判定：最近鄰 19.468188878198° 之群元素身份")
print("=" * 96)
target = rows[1][1]  # rows[0] 係 identity (a=0)，rows[1] 係最近鄰
i0, a0, o0, al0, at0, d3a0, d5a0 = rows[1]
print(f"  角距離 = {mp.nstr(a0, 15)}°")
print(f"  群元素 #{i0}  階 = {o0}  旋轉角 α = {mp.nstr(al0, 9)}°")
print(f"  軸類型 = {at0}（軸→最近頂點 {mp.nstr(d3a0, 6)}°, 軸→最近面心 {mp.nstr(d5a0, 6)}°）")
# 同階元素有幾個、角距離是否全同
same_order = [r for r in rows if r[2] == o0 and r[1] > mpf("0.01")]
print(f"  同階（{o0}）非單位元素數 = {len(same_order)}")
print(f"  該階角距離值 = {sorted(set(mp.nstr(r[1], 10) for r in same_order))}")

# 對照：若軸 = 最近頂點且 α = ?
d3 = min(ang(v_cs, v) for v in V)
d5 = min(ang(v_cs, f) for f in Fc)
d2 = min(ang(v_cs, e) for e in E2)
print(f"\n  冷斑 δ3 = {mp.nstr(d3, 12)}°  δ5 = {mp.nstr(d5, 12)}°  δ2 = {mp.nstr(d2, 12)}°")
for name, dlt, alphas in [("繞頂點軸", d3, [mpf(120)]),
                          ("繞面心軸", d5, [mpf(72), mpf(144)]),
                          ("繞邊中點軸", d2, [mpf(180)])]:
    for al in alphas:
        pred = degrees(acos(cos(radians(dlt))**2 + sin(radians(dlt))**2 * cos(radians(al))))
        flag = "✅ 命中" if abs(pred - a0) < mpf("0.01") else ""
        print(f"    {name} α={mp.nstr(al,5)}° ⟹ 預測 {mp.nstr(pred, 10)}°  {flag}")

# ── MR5: 37 個角距離按階分類 ──
print("\n" + "=" * 96)
print("MR5：37 個相異角距離按群元素階分類")
print("=" * 96)
by_order = defaultdict(set)
for i, a, o, alpha, at, d3a, d5a in rows:
    if a > mpf("0.01"):
        by_order[o].add(mp.nint(a * mpf(10)**8))
print(f"{'階':>3} {'元素數(非單位)':>16} {'相異角距離數':>14}  角距離值")
tot = 0
for o in sorted(by_order):
    vals = sorted(by_order[o])
    cnt = len([r for r in rows if r[2] == o and r[1] > mpf("0.01")])
    print(f"{o:>3} {cnt:>16} {len(vals):>14}  {[mp.nstr(mpf(v)/mpf(10)**8, 8) for v in vals]}")
    tot += len(vals)
print(f"\n相異角距離總數 = {tot}（L2 group_angle_distinct_count = 37）")
# 軌道-穩定子核對：階 o 之元素，角距離應成對出現（g 同 g⁻¹ 同角）
print("\n自洽核對：")
print(f"  群階 60 = 1(identity) + Σ(非單位元素) = 1 + {len(rows)-1}")
print(f"  各階元素數合計 = {sum(len([r for r in rows if r[2]==o]) for o in by_order)} + 1 = "
      f"{sum(len([r for r in rows if r[2]==o]) for o in by_order)+1}")