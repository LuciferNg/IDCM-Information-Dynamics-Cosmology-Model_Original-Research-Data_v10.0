#!/usr/bin/env python3
"""
32 — 上游輸入身份審計：a5_nodes 是否真 A₅ orbit？
====================================================
觸發: register handoff O1/edge-length → P4 (2026-11-04T03:18)
  來源: open_problems_fresh/o1_edge_length/07_r2_upstream_fix_spec.md
  指控: scripts/08,09 用 (0,±1,±φ) 作 5-fold 軸 → g1 非對稱操作
        → 「A₅」群非真 A₅ → a5_nodes 60 點非真 A₅ orbit

驗收判準 (規格 §4):
  1. min_j ang(verts_n[i], 真faces_n[j]) 對所有 i = 單一值 37.377368140650°
  2. g1 作用後保持頂點數 = 20/20
  3. a5_nodes δ3 (冷斑到最近頂點) = 單一值 15.108515743685°

輸出: data/a5_identity_audit.txt
"""
import math, os
import numpy as np
from astropy.coordinates import SkyCoord, Galactic
import astropy.units as u

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(os.path.dirname(HERE), "data")

phi = (1 + 5**0.5) / 2
inv_phi = 1 / phi


def norm(v):
    v = np.asarray(v, dtype=float)
    return v / np.linalg.norm(v)


def ang(a, b):
    return math.degrees(math.acos(max(-1.0, min(1.0, float(np.dot(a, b))))))


# ---------- verts (同 08/09 約定) ----------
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
verts_n = np.array([norm(v) for v in verts])
print(f"verts: {len(verts_n)} 點, |v| min/max = {np.linalg.norm(verts_n,axis=1).min():.12f}/{np.linalg.norm(verts_n,axis=1).max():.12f}")

# ---------- 現行 (錯) 面中心 ----------
faces_bad = []
for sx in [-1, 1]:
    for sy in [-1, 1]:
        faces_bad.append((0, sx, sy * phi))
        faces_bad.append((sx, sy * phi, 0))
        faces_bad.append((sx * phi, 0, sy))
faces_bad_n = np.array([norm(v) for v in faces_bad])

# ---------- 真面中心: verts 5-cycle 平均 ----------
EDGE = min(ang(verts_n[i], verts_n[j]) for i in range(20) for j in range(i + 1, 20))
adj = [[j for j in range(20) if j != i and abs(ang(verts_n[i], verts_n[j]) - EDGE) < 1e-9] for i in range(20)]
print(f"dodecahedron 邊角 = {EDGE:.9f}° (expect 41.810314896°)")

faces_set = set()
for st in range(20):
    def _dfs(p):
        if len(p) == 5:
            if p[0] in adj[p[-1]]:
                faces_set.add(tuple(sorted(p)))
            return
        for w in adj[p[-1]]:
            if w in p or w < st:
                continue
            if len(p) >= 2 and w in adj[p[-2]]:
                continue
            _dfs(p + [w])
    _dfs([st])
faces_true = sorted(faces_set)
faces_true_n = np.array([norm(np.mean([verts_n[v] for v in f], axis=0)) for f in faces_true])
print(f"真 5-cycle 面: {len(faces_true)} (expect 12)")

# ---------- 判準 1 & 2 ----------
rows = []
# 判準1a: 錯面中心 距真面中心 / 距頂點
d_bad_to_true = [min(ang(b, t) for t in faces_true_n) for b in faces_bad_n]
d_bad_to_vert = [min(ang(b, v) for v in verts_n) for b in faces_bad_n]
print(f"\n[判準1] 錯面中心 (0,±1,±φ): 距最近真面心 min/max = {min(d_bad_to_true):.4f}/{max(d_bad_to_true):.4f}°  (規格: 26.5651)")
print(f"         距最近頂點 min/max = {min(d_bad_to_vert):.4f}/{max(d_bad_to_vert):.4f}°  (規格: 10.8123)")
# 判準1b: 真面中心 距最近頂點
d_true_to_vert = [min(ang(t, v) for v in verts_n) for t in faces_true_n]
print(f"         真面心距最近頂點 min/max = {min(d_true_to_vert):.12f}/{max(d_true_to_vert):.12f}°  (規格: 37.377368140650 單一值)")


def rot_matrix(axis, angle):
    axis = norm(axis)
    c, s = math.cos(angle), math.sin(angle)
    K = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]])
    return np.eye(3) + s * K + (1 - c) * np.dot(K, K)


def preserved(axis):
    M = rot_matrix(axis, 2 * math.pi / 5)
    kept = sum(1 for v in verts_n if min(ang(np.dot(M, v), w) for w in verts_n) < 1e-6)
    return kept


print(f"\n[判準2] 繞錯軸 (0,1,φ) 轉 72° 保持頂點: {preserved(np.array([0, 1, phi]))}/20  (規格: 2/20)")
print(f"         繞真面心轉 72° 保持頂點: {preserved(faces_true_n[0])}/20  (規格: 20/20)")

# ---------- 群生成 ----------
def build_group(g1, g2):
    group = [np.eye(3)]
    seen = {tuple(np.round(np.eye(3).flatten(), 10))}
    queue = [np.eye(3)]
    while queue:
        M = queue.pop(0)
        for gen in (g1, g2):
            new = gen @ M
            key = tuple(np.round(new.flatten(), 10))
            if key not in seen:
                seen.add(key)
                group.append(new)
                queue.append(new)
    return group


v_cs = SkyCoord(l=209 * u.deg, b=-57 * u.deg, frame=Galactic).icrs
ra_r, dec_r = math.radians(v_cs.ra.deg), math.radians(v_cs.dec.deg)
V_CS = np.array([math.cos(dec_r) * math.cos(ra_r), math.cos(dec_r) * math.sin(ra_r), math.sin(dec_r)])

g1_bad = rot_matrix(faces_bad_n[0], 2 * math.pi / 5)
g2 = rot_matrix(verts_n[0], 2 * math.pi / 3)
G_bad = build_group(g1_bad, g2)
g1_true = rot_matrix(faces_true_n[0], 2 * math.pi / 5)
G_true = build_group(g1_true, g2)
print(f"\n群大小: 錯軸 |G| = {len(G_bad)}, 真軸 |G| = {len(G_true)}  (expect 60/60)")

# 群是否保持頂點集?
def group_preserves_verts(G):
    for M in G:
        for v in verts_n:
            if min(ang(M @ v, w) for w in verts_n) > 1e-6:
                return False
    return True

print(f"群保持頂點集: 錯軸 = {group_preserves_verts(G_bad)}, 真軸 = {group_preserves_verts(G_true)}")

# ---------- orbit ----------
def orbit_of(G, v):
    out = []
    for M in G:
        x = M @ v
        if not any(np.allclose(x, o, atol=1e-7) or np.allclose(x, -o, atol=1e-7) for o in out):
            out.append(x)
    return np.array(out)


orb_bad = orbit_of(G_bad, V_CS)
orb_true = orbit_of(G_true, V_CS)
print(f"orbit 大小: 現行 = {len(orb_bad)}, 真 = {len(orb_true)}")

# ---------- δ3 分佈 ----------
def delta3_stats(orbit):
    d = [min(ang(o, v) for v in verts_n) for o in orbit]
    d = np.array(d)
    # cluster to 1e-6 deg
    vals, counts = np.unique(np.round(d, 6), return_counts=True)
    return d, vals, counts


print("\n[判準3] δ3 = 節點到最近頂點 (3-fold 軸)")
for label, orb in (("現行 a5_nodes orbit", orb_bad), ("真 A₅ orbit", orb_true)):
    d, vals, counts = delta3_stats(orb)
    print(f"  {label}: {len(orb)} 節點, {len(vals)} 個不同 δ3 值")
    for v, c in zip(vals, counts):
        print(f"     δ3 = {v:12.6f}°  ×{c}")
    print(f"     min/max = {d.min():.9f}/{d.max():.9f}")

# ---------- 現行 data/a5_nodes.txt 對照 ----------
nodes = np.loadtxt(os.path.join(DATA, "a5_nodes.txt"))
RA, Dec = np.radians(nodes[:, 0]), np.radians(nodes[:, 1])
XYZ = np.array([[math.cos(d) * math.cos(r), math.cos(d) * math.sin(r), math.sin(d)] for r, d in zip(RA, Dec)])
d3_file = np.array([min(ang(p, v) for v in verts_n) for p in XYZ])
vals_f, cnt_f = np.unique(np.round(d3_file, 6), return_counts=True)
print(f"\na5_nodes.txt: {len(XYZ)} 節點, δ3 有 {len(vals_f)} 個不同值")
for v, c in zip(vals_f, cnt_f):
    print(f"   δ3 = {v:12.6f}°  ×{c}")

# 現行檔案 vs 兩個 orbit 嘅最大偏差
def max_match_dev(A, B):
    """每個 A 點到最近 B 點角距的最大值"""
    return max(min(ang(a, b) for b in B) for a in A)


print(f"\n最大匹配偏差:")
print(f"  a5_nodes vs 現行 orbit : {max_match_dev(XYZ, orb_bad):.9f}°")
print(f"  a5_nodes vs 真 A₅ orbit : {max_match_dev(XYZ, orb_true):.9f}°")
print(f"  真 orbit vs 現行 orbit  : {max_match_dev(orb_true, orb_bad):.9f}°")

# 真 orbit 最近鄰 (degree) — 規格 §6: 2δ2 = 19.468188878198°, degree 3, 90 邊
nn_true = sorted(min(ang(p, q) for q in orb_true if not np.allclose(p, q)) for p in orb_true)
nn_bad = sorted(min(ang(p, q) for q in orb_bad if not np.allclose(p, q)) for p in orb_bad)
print(f"\n最近鄰角: 真 orbit min/max = {nn_true[0]:.9f}/{nn_true[-1]:.9f} (規格 19.468188878198)")
print(f"          現行 orbit min/max = {nn_bad[0]:.9f}/{nn_bad[-1]:.9f}")

# ---------- 寫出 ----------
out = []
out.append("32 — 上游輸入身份審計 (a5_nodes 是否真 A₅ orbit)")
out.append(f"dodecahedron 邊角 = {EDGE:.9f}°")
out.append(f"真 5-cycle 面 = {len(faces_true)}")
out.append(f"判準1: 錯面心距真面心 = {min(d_bad_to_true):.6f}..{max(d_bad_to_true):.6f}° (規格 26.5651)")
out.append(f"       錯面心距頂點   = {min(d_bad_to_vert):.6f}..{max(d_bad_to_vert):.6f}° (規格 10.8123)")
out.append(f"       真面心距頂點   = {min(d_true_to_vert):.12f}..{max(d_true_to_vert):.12f}° (規格 37.377368140650)")
out.append(f"判準2: 錯軸轉72°保持 {preserved(np.array([0,1,phi]))}/20 (規格 2/20); 真軸 {preserved(faces_true_n[0])}/20 (規格 20/20)")
out.append(f"群: |G_bad|={len(G_bad)} preserves_verts={group_preserves_verts(G_bad)}; |G_true|={len(G_true)} preserves_verts={group_preserves_verts(G_true)}")
out.append(f"判準3 現行 orbit δ3 值群: {[round(float(v),6) for v in vals]}")
out.append(f"判準3 真 orbit δ3: {[round(float(v),9) for v in np.unique(np.round(delta3_stats(orb_true)[0],9))]}")
out.append(f"a5_nodes.txt δ3 值群: {[round(float(v),6) for v in vals_f]}")
out.append(f"偏差: a5_nodes vs 現行 orbit {max_match_dev(XYZ, orb_bad):.9f}°; vs 真 orbit {max_match_dev(XYZ, orb_true):.9f}°")
out.append(f"最近鄰: 真 {nn_true[0]:.9f}/{nn_true[-1]:.9f}; 現行 {nn_bad[0]:.9f}/{nn_bad[-1]:.9f}")
with open(os.path.join(DATA, "a5_identity_audit.txt"), "w") as f:
    f.write("\n".join(out) + "\n")
print("\nwrote data/a5_identity_audit.txt")