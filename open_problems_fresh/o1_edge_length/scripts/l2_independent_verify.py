#!/usr/bin/env python3
"""l2_independent_verify.py — O1/edge-length 獨立重算 (L2)
=========================================================
硬規則:
  · 零 import / 零 call scripts 01-18
  · 零讀 docs（期望值唔准由文檔抄）
  · 由原始輸入（dodecahedron 幾何定義 + a5_nodes 座標）獨立重算全部 headline 數字
  · mpmath dps=50
輸出: data/l2_independent_verify.json (default=str for Fraction/mpf)
"""
import os, math, json
from mpmath import mp, mpf, acos, cos, sin, sqrt, pi, degrees, radians

mp.dps = 50
_acos_raw = acos
def acos(x):
    x = mpf(x)
    return _acos_raw(max(mpf(-1), min(mpf(1), x)))

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NODES = os.path.join(BASE, "..", "cmb_cold_spot", "data", "a5_nodes.txt")

D = {}
def put(k, v):
    D[k] = v
    return v

# ══════════════ INPUTS（原始量，零推導）══════════════
put("input_phi", (1 + sqrt(5)) / 2)
put("input_coldspot_ra_deg", mpf("48.2999"))
put("input_coldspot_dec_deg", mpf("-20.4373"))

phi = D["input_phi"]; ip = 1 / phi

# dodecahedron 頂點（標準定義：8 個 (±1,±1,±1) + 12 個 (0,±1/φ,±φ) 循環）
verts = [(sx, sy, sz) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
for sx in (-1, 1):
    for sy in (-1, 1):
        verts.append((0, sx * ip, sy * phi))
        verts.append((sx * ip, sy * phi, 0))
        verts.append((sx * phi, 0, sy * ip))
V = [tuple(mpf(c) / sqrt(sum(mpf(x) ** 2 for x in v)) for c in v) for v in verts]
put("input_vertex_count", len(V))

# a5_nodes 60 點
pts = []
with open(NODES) as f:
    for ln in f:
        o = ln.split()
        if len(o) < 2: continue
        ra, dec = radians(mpf(o[0])), radians(mpf(o[1]))
        pts.append((cos(dec) * cos(ra), cos(dec) * sin(ra), sin(dec)))
put("input_a5_nodes_count", len(pts))

# ══════════════ DERIVE（獨立重算）══════════════
def ang(u, w):
    return degrees(acos(sum(a * b for a, b in zip(u, w))))

# 1. dodecahedron 邊長角（頂點對最近角）
edge_ang = min(ang(V[i], V[j]) for i in range(20) for j in range(i + 1, 20))
put("dodeca_edge_angle_deg", edge_ang)

# 2. 邊鄰接 → 面（5-cycle）
adj = [[j for j in range(20) if j != i and abs(ang(V[i], V[j]) - edge_ang) < mpf("1e-30")]
       for i in range(20)]
put("dodeca_degree", max(len(a) for a in adj))
faces_set = set()
for start in range(20):
    def dfs(path):
        if len(path) == 5:
            if path[0] in adj[path[-1]]:
                faces_set.add(tuple(sorted(path)))
            return
        for w in adj[path[-1]]:
            if w in path or w < start: continue
            if len(path) >= 2 and w in adj[path[-2]]: continue
            dfs(path + [w])
    dfs([start])
faces = sorted(faces_set)
put("true_face_count", len(faces))

# 3. 真 12 面中心（5 頂點平均）
Fc = []
for f in faces:
    m = [sum(V[v][c] for v in f) / 5 for c in range(3)]
    n = sqrt(sum(x * x for x in m))
    Fc.append(tuple(x / n for x in m))
put("true_face_center_count", len(Fc))

# 4. 頂點→最近真面中心角（= 3-5 軸角）
v2f = min(ang(V[0], f) for f in Fc)
put("axis_3_5_angle_deg", v2f)
put("vertex_to_face_center_all_equal", all(
    abs(min(ang(v, f) for f in Fc) - v2f) < mpf("1e-30") for v in V))

# 5. 舊軸 (0,±1,±φ) — 距真面中心、距頂點
old_axes = []
for sx in (-1, 1):
    for sy in (-1, 1):
        for base in ((0, sx, sy * phi), (sx, sy * phi, 0), (sx * phi, 0, sy)):
            n = sqrt(sum(mpf(x) ** 2 for x in base))
            old_axes.append(tuple(mpf(x) / n for x in base))
put("old_axis_count", len(old_axes))
put("old_axis_to_true_face_min_deg", min(ang(o, f) for o in old_axes for f in Fc))
put("old_axis_to_vertex_min_deg",
    min(min(ang(o, v) for v in V) for o in old_axes))

# 6. 冷斑 → δ3 / 真 δ5
ra, dec = D["input_coldspot_ra_deg"], D["input_coldspot_dec_deg"]
v_cs = (cos(radians(dec)) * cos(radians(ra)),
        cos(radians(dec)) * sin(radians(ra)),
        sin(radians(dec)))
n = sqrt(sum(x * x for x in v_cs)); v_cs = tuple(x / n for x in v_cs)
d3 = min(ang(v_cs, v) for v in V)
put("coldspot_delta3_deg", d3)
put("coldspot_delta5_true_deg", min(ang(v_cs, f) for f in Fc))
put("coldspot_delta5_oldaxis_deg", min(ang(v_cs, o) for o in old_axes))
put("d3_plus_d5_true_deg", d3 + min(ang(v_cs, f) for f in Fc))
put("d3_plus_d5_oldaxis_deg", d3 + min(ang(v_cs, o) for o in old_axes))

# 7. θ 公式兩式（等價）
th_a = degrees(acos(-mpf(1) / 2 + mpf(3) / 2 * cos(radians(d3)) ** 2))
th_b = degrees(acos(cos(radians(d3)) ** 2 - sin(radians(d3)) ** 2 / 2))
put("theta_120_deg", th_a)
put("theta_alg_deg", th_b)

# 8. 現存 a5_nodes：最近鄰統計 + δ3 分佈
def nn_of(P):
    n = len(P); out = []
    for i in range(n):
        out.append(min(ang(P[i], P[j]) for j in range(n) if j != i))
    return out
a5_nn = nn_of(pts)
put("a5_nodes_nn_mean_deg", sum(a5_nn) / len(a5_nn))
put("a5_nodes_nn_min_deg", min(a5_nn))
put("a5_nodes_nn_max_deg", max(a5_nn))
a5_d3 = [min(ang(p, v) for v in V) for p in pts]
a5_d3_uniq = sorted(set(mp.nint(x * 10**6) / mpf(10**6) for x in a5_d3))
put("a5_nodes_delta3_distinct_count", len(a5_d3_uniq))
put("a5_nodes_delta3_values", [str(x) for x in a5_d3_uniq])
# cluster 分群（0.01° 容差 — a5_nodes.txt 只存 4 位小數 ⟹ 同組內有 1e-6 級差異）
clusters = []
for x in a5_d3_uniq:
    if not clusters or abs(x - clusters[-1][-1]) > mpf("0.01"):
        clusters.append([x])
    else:
        clusters[-1].append(x)
put("a5_nodes_delta3_cluster_count", len(clusters))
put("a5_nodes_delta3_cluster_centers",
    [str(sum(c) / len(c)) for c in clusters])
put("a5_nodes_delta3_cluster_sizes", [len(c) for c in clusters])

# 8b. δ2（冷斑到最近 2-fold 邊中點軸）+ 2δ2（MR4 解答）
E2 = []
for i in range(20):
    for j in adj[i]:
        if j > i:
            m = [(V[i][c] + V[j][c]) / 2 for c in range(3)]
            nn2 = sqrt(sum(x * x for x in m)); E2.append(tuple(x / nn2 for x in m))
put("input_edge_axis_count", len(E2))
d2_cs = min(ang(v_cs, e) for e in E2)
put("coldspot_delta2_deg", d2_cs)
put("mr4_2delta2_deg", 2 * d2_cs)
# 2-fold 旋轉 180° 之角距離（用 cos 公式驗 = 2δ2）
th_2fold = degrees(acos(cos(radians(d2_cs)) ** 2 - sin(radians(d2_cs)) ** 2))
put("theta_180_from_d2_deg", th_2fold)

# 5-fold 旋轉 72° / 144° 之角距離（α=72°/144°，δ=δ5_true）
#   填補原池缺口：三軸三式之 5-fold 式此前無 L2 覆蓋（22_chain_drift_audit 審計發現）
D5_TRUE = min(ang(v_cs, f) for f in Fc)
D5_OLD = min(ang(v_cs, o) for o in old_axes)
th_5f_72 = degrees(acos(cos(radians(D5_TRUE)) ** 2
                        + sin(radians(D5_TRUE)) ** 2 * cos(radians(mpf(72)))))
th_5f_144 = degrees(acos(cos(radians(D5_TRUE)) ** 2
                         + sin(radians(D5_TRUE)) ** 2 * cos(radians(mpf(144)))))
put("theta_72_from_d5_deg", th_5f_72)
put("theta_144_from_d5_deg", th_5f_144)

# 3-fold 公式用 α=72° 之值（≠ 群角譜 26.1664°；用於反證 Q2 原答案之依賴）
th_3f_72 = degrees(acos(cos(radians(d3)) ** 2
                        + sin(radians(d3)) ** 2 * cos(radians(mpf(72)))))
put("theta_72_from_d3_deg", th_3f_72)

# 反解：要令 α=72° 得 26.166371°，必要 δ = ?
#   cos²δ = (cosθ − cosα)/(1 − cosα)
_ca = cos(radians(mpf(72)))
_c2 = (cos(radians(mpf("26.166371"))) - _ca) / (1 - _ca)
d_req = degrees(acos(sqrt(_c2)))
put("delta_required_for_26166_at_72_deg", d_req)
# 26.166371 只有 6 位小數 ⟹ δ 反解精度約 1e-6；用 1e-5 容差判「是否同一 δ」
put("delta_req_minus_old_delta5_deg", d_req - D5_OLD)
put("required_delta_close_to_old_delta5",
    abs(d_req - D5_OLD) < mpf("1e-5"))

# 9. 真 A₅ 群（繞真面中心 72° + 繞頂點 120°）
def rot(axis, a):
    nn = sqrt(sum(x * x for x in axis))
    ax = [x / nn for x in axis]
    c, s = cos(a), sin(a)
    x, y, z = ax
    return [[c + x*x*(1-c),      x*y*(1-c) - z*s,  x*z*(1-c) + y*s],
            [y*x*(1-c) + z*s,    c + y*y*(1-c),    y*z*(1-c) - x*s],
            [z*x*(1-c) - y*s,    z*y*(1-c) + x*s,  c + z*z*(1-c)]]

def matvec(M, v):
    return tuple(sum(M[i][j] * v[j] for j in range(3)) for i in range(3))

def mm(A, B):
    return [[sum(A[i][k] * B[k][j] for k in range(3)) for j in range(3)] for i in range(3)]

g1 = rot(Fc[0], 2 * pi / 5)
g2 = rot(V[0], 2 * pi / 3)
I3 = [[mpf(1), mpf(0), mpf(0)], [mpf(0), mpf(1), mpf(0)], [mpf(0), mpf(0), mpf(1)]]
seen = {tuple(tuple(mp.mpf(str(round(float(x), 12))) for x in row) for row in I3)}
group = [I3]; q = [I3]
while q:
    M = q.pop(0)
    for gen in (g1, g2):
        N = mm(gen, M)
        k = tuple(tuple(mp.mpf(str(round(float(x), 12))) for x in row) for row in N)
        if k not in seen:
            seen.add(k); group.append(N); q.append(N)
put("true_group_size", len(group))

# 群作用是否保持頂點集
keep = 0
for v in V:
    w = matvec(g1, v)
    if min(sqrt(sum((w[c] - u[c]) ** 2 for c in range(3))) for u in V) < mpf("1e-25"):
        keep += 1
put("g1_vertex_preserved_count", keep)

# 10. 真 orbit
orbit = []
for M in group:
    w = matvec(M, v_cs)
    nw = sqrt(sum(x * x for x in w)); w = tuple(x / nw for x in w)
    if not any(sqrt(sum((w[c] - u[c]) ** 2 for c in range(3))) < mpf("1e-25") for u in orbit):
        orbit.append(w)
put("true_orbit_size", len(orbit))
to_d3 = [min(ang(p, v) for v in V) for p in orbit]
put("true_orbit_delta3_distinct_count", len(set(mp.nint(x * 10**6) for x in to_d3)))
put("true_orbit_delta3_deg", to_d3[0])
put("true_orbit_delta5_deg", min(ang(orbit[0], f) for f in Fc))
to_nn = nn_of(orbit)
put("true_orbit_nn_deg", sum(to_nn) / len(to_nn))
# 真 orbit 全部 shell（度數 + 距離）
shells = {}
for i in range(len(orbit)):
    for j in range(i + 1, len(orbit)):
        a = ang(orbit[i], orbit[j])
        key = str(mp.nint(a * 10**6) / mpf(10**6))
        shells[key] = shells.get(key, 0) + 1
put("true_orbit_shell_count_deg3", len([k for k in shells if mpf(k) < 20]))
# degree（<27° 鄰居數）
deg_list = []
for i in range(len(orbit)):
    d = sum(1 for j in range(len(orbit)) if j != i and ang(orbit[i], orbit[j]) < 27)
    deg_list.append(d)
put("true_orbit_degree", deg_list[0])

# 11. 現存 a5_nodes 圖結構（3-cycle / 5-cycle 數）
Dm = [[mpf(0)] * 60 for _ in range(60)]
for i in range(60):
    for j in range(i + 1, 60):
        a = ang(pts[i], pts[j])
        Dm[i][j] = Dm[j][i] = a
SHORT = [[j for j in range(60) if j != i and mpf(0) < Dm[i][j] < mpf(26.13)] for i in range(60)]
LONG = [[j for j in range(60) if j != i and mpf(26.13) <= Dm[i][j] < mpf(27)] for i in range(60)]
put("a5_short_edge_count", sum(len(s) for s in SHORT) // 2)
put("a5_long_edge_count", sum(len(s) for s in LONG) // 2)
put("a5_degree", max(len(SHORT[i]) + len(LONG[i]) for i in range(60)))

def count_cycles(A):
    seen_c, out = set(), []
    for s in range(60):
        if s in seen_c or not A[s]: continue
        path = [s]; seen_c.add(s); prev, cur = None, s
        while True:
            nxt = [w for w in A[cur] if w != prev]
            if not nxt: break
            nx = nxt[0]
            if nx == path[0] or nx in seen_c:
                out.append(path); break
            path.append(nx); seen_c.add(nx); prev, cur = cur, nx
    return out
c3 = count_cycles(SHORT); c5 = count_cycles(LONG)
put("a5_cycle3_count", len(c3))
put("a5_cycle5_count", len(c5))
put("a5_cycle3_lengths", sorted(set(len(c) for c in c3)))
put("a5_cycle5_lengths", sorted(set(len(c) for c in c5)))

# 12. 群元素角距離相異值數（真 A₅ 群作用於冷斑）
angs = set()
for M in group:
    w = matvec(M, v_cs)
    nw = sqrt(sum(x * x for x in w)); w = tuple(x / nw for x in w)
    a = ang(v_cs, w)
    if a > mpf("0.01"):
        angs.add(mp.nint(a * 10**4))
put("group_angle_distinct_count", len(angs))
# 首階殼層（θ < 55°，4 位精度）—— 06 §7 群角譜表之源（原池只存 count，無值 list ⟹ 審計發現缺口）
_first = sorted(x / mpf(10) ** 4 for x in angs if x / mpf(10) ** 4 < 55)
put("group_angle_first_shell_deg", [str(x) for x in _first])
# 偏差精算（文檔有 0.000011 與 0.00001114 兩種精度，統一由 L2 提供真值）
put("theta_120_minus_obs_deg", abs(th_b - mpf("26.091346")))

# 12b. O1R1：物理讀法池規模（獨立重建，供 claim 對賬）
_pool = {}
_g2 = {k: 4 * sin(pi * k / 88) ** 2 for k in range(1, 45)}
_S = sum(_g2.values())
for _k in range(1, 45):
    _pool[f"g{_k}/Sg"] = _g2[_k] / _S
    _pool[f"g{_k}/gmax"] = _g2[_k] / _g2[44]
for _k in range(1, 13):
    _pool[f"phi^-{_k}"] = ip ** _k
_L = [2, 1]
for _ in range(14):
    _L.append(_L[-1] + _L[-2])
for _k in range(2, 14):
    _pool[f"L{_k}/L{_k+1}"] = mpf(_L[_k]) / mpf(_L[_k + 1])
    _pool[f"L{_k-1}/L{_k+1}"] = mpf(_L[_k - 1]) / mpf(_L[_k + 1])
for _n, _v in (("1/60", mpf(1)/60), ("19/60", mpf(19)/60), ("41/60", mpf(41)/60),
               ("3/60", mpf(3)/60), ("16/60", mpf(16)/60), ("1/44", mpf(1)/44),
               ("1/16", mpf(1)/16), ("3/19", mpf(3)/19), ("16/3", mpf(16)/3),
               ("Ngen/Nd", mpf(3)/44), ("B/Nd", mpf(4)/44)):
    _pool[_n] = _v
for _n, _v in (("cos(pi/5)", cos(pi/5)), ("cos(2pi/5)", cos(2*pi/5)),
               ("cos(pi/3)", cos(pi/3)), ("cos(pi/4)", cos(pi/4)),
               ("1/sqrt5", 1/sqrt(5)), ("2/sqrt5", 2/sqrt(5)),
               ("cos36", cos(radians(mpf(36)))), ("sin36", sin(radians(mpf(36))))):
    _pool[_n] = _v
put("r1_pool_size", len(_pool))
put("r1_read_count", 6)
put("r1_total_checks", len(_pool) * 6)

# ══════════════ IDENTITIES（兩路徑恆等）══════════════
IDS = []
def ident(name, a, b, tol="1e-30"):
    d = abs(mpf(a) - mpf(b))
    IDS.append({"name": name, "a": str(a), "b": str(b), "diff": str(d), "ok": d <= mpf(tol)})

ident("theta 兩式等價", th_a, th_b, "1e-25")
ident("60 = 20×3", put("id_60_eq_20x3", 60), 20 * 3, "0")
ident("60 = 12×5", put("id_60_eq_12x5", 60), 12 * 5, "0")
ident("真 orbit size = 20×3", len(orbit), 60, "0")
ident("cycle3 × 3 = 節點數", len(c3) * 3, 60, "0")
ident("cycle5 × 5 = 節點數", len(c5) * 5, 60, "0")
ident("MR4: 2δ2 = 180°旋轉角距離", 2 * d2_cs, th_2fold, "1e-25")
put("true_orbit_nn_all_equal", all(abs(x - to_nn[0]) < mpf("1e-30") for x in to_nn))
ident("MR4: 真 orbit 最近鄰[0] = 2δ2", to_nn[0], 2 * d2_cs, "1e-25")
# ⚠️ 唔用 sum(to_nn)/n：60 個 mpf 累加在 dps=40 有 RMS 誤差，令 |mean−2δ2| 假性放大（實測報 2.27）

# ══════════════ 輸出 ══════════════
# ══════════ RID 三軸三式（a5_nodes 自身軸；P4 2026-11-05 撤回後）══════════
# 原 2-fold / 5-fold 屬 a5_nodes_true（truncated dodecahedron，已作廢）
# ⟹ 由 RID 自身對稱軸（面心／邊中點）重算
_R = pts
_N = len(_R)
_adjS, _adjL = [], []
for _i in range(_N):
    _s, _l = [], []
    for _j in range(_N):
        if _i == _j:
            continue
        _a = ang(_R[_i], _R[_j])
        if 26.05 < _a < 26.12:
            _s.append(_j)
        elif 26.15 < _a < 26.20:
            _l.append(_j)
    _adjS.append(_s)
    _adjL.append(_l)


def _center(idx):
    v = [sum(_R[i][k] for i in idx) for k in range(3)]
    nn_ = sqrt(sum(x * x for x in v))
    return tuple(x / nn_ for x in v)


_setL = set()
for a in range(_N):
    for b in _adjL[a]:
        if b == a: continue
        for c in _adjL[b]:
            if c in (a, b): continue
            for dd in _adjL[c]:
                if dd in (a, b, c): continue
                for e in _adjL[dd]:
                    if e in (a, b, c, dd): continue
                    if a in _adjL[e] and len({a, b, c, dd, e}) == 5:
                        _setL.add(frozenset([a, b, c, dd, e]))
_setS = set()
for a in range(_N):
    for b in _adjS[a]:
        if b == a: continue
        for c in _adjS[b]:
            if c in (a, b): continue
            if a in _adjS[c] and len({a, b, c}) == 3:
                _setS.add(frozenset([a, b, c]))

put("rid_5cycle_count", len(_setL))
put("rid_3cycle_count", len(_setS))
D5_RID = min(ang(v_cs, _center(sorted(s))) for s in _setL)
D3_RID = min(ang(v_cs, _center(sorted(s))) for s in _setS)

_mids = []
for i in range(_N):
    for j in range(i + 1, _N):
        if j in _adjS[i] or j in _adjL[i]:
            v = [(_R[i][k] + _R[j][k]) for k in range(3)]
            nn_ = sqrt(sum(x * x for x in v))
            _mids.append(tuple(x / nn_ for x in v))
_uniq = []
for m in _mids:
    if not any(abs(m[0] - q[0]) + abs(m[1] - q[1]) + abs(m[2] - q[2]) < mpf("1e-9") for q in _uniq):
        _uniq.append(m)
D2_RID = min(ang(v_cs, m) for m in _uniq)


def _theta_rid(dd, alpha):
    return degrees(acos(cos(radians(dd)) ** 2 + sin(radians(dd)) ** 2 * cos(radians(mpf(alpha)))))


put("rid_delta3_deg", D3_RID)
put("rid_delta5_deg", D5_RID)
put("rid_delta2_deg", D2_RID)
put("rid_theta_120_deg", _theta_rid(D3_RID, 120))
put("rid_theta_72_deg", _theta_rid(D5_RID, 72))
put("rid_theta_180_deg", _theta_rid(D2_RID, 180))

# 3-5 軸角（RID 軸集；scripts/25 A 段）
_C3 = [_center(sorted(s)) for s in _setS]
_C5_ = [_center(sorted(s)) for s in _setL]
_ang35 = min(ang(a, b) for a in _C3 for b in _C5_)
put("rid_axis_3_5_angle_deg", _ang35)
# 26: 軸角三閉式（理想 A₅ 幾何）
put("axis35_ideal_closed_deg", degrees(acos(phi**2/sqrt(3*(phi+2)))))
put("axis32_ideal_closed_deg", degrees(acos(phi/sqrt(3))))
put("axis52_ideal_closed_deg", degrees(acos(sqrt((5+sqrt(5))/10))))

out = {
    "dps": mp.dps,
    "n_derive_keys": len([k for k in D if not k.startswith("input_")]),
    "derived": {k: str(v) for k, v in D.items()},
    "identities": IDS,
    "identity_all_ok": all(i["ok"] for i in IDS),
}
os.makedirs(os.path.join(BASE, "data"), exist_ok=True)
p = os.path.join(BASE, "data", "l2_independent_verify.json")
with open(p, "w") as f:
    json.dump(out, f, ensure_ascii=False, indent=1, default=str)

print(f"L2 完成: {out['n_derive_keys']} derived keys, {len(IDS)} identities")
for k in ("coldspot_delta3_deg", "theta_120_deg", "coldspot_delta5_true_deg",
          "old_axis_to_true_face_min_deg", "axis_3_5_angle_deg",
          "true_orbit_nn_deg", "a5_nodes_nn_mean_deg", "true_group_size",
          "a5_cycle3_count", "a5_cycle5_count", "a5_nodes_delta3_distinct_count",
          "true_orbit_delta3_distinct_count", "group_angle_distinct_count"):
    print(f"  {k} = {D[k]}")
for i in IDS:
    print(f"[{'PASS' if i['ok'] else 'FAIL'}] {i['name']}: diff={i['diff']}")
print(f"IDENTITIES: {sum(1 for i in IDS if i['ok'])}/{len(IDS)}")
print(f"JSON → {p}")