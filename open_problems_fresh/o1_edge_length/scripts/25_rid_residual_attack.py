#!/usr/bin/env python3
"""25_rid_residual_attack.py — O1 殘留 A/B/C 攻堅（RID 軸集）

A. 3-5 軸角（RID 軸集下）
B. 群角距離譜完整分類（RID 87 個相異值）
C. MR5 / MR6 以 RID 87 值重立

方法：由 a5_nodes 自身導出軸集 → 生成 A₅ 旋轉群（閉包）→ 按群元素階分類角距離。
"""
import numpy as np
from collections import Counter
from itertools import product

BASE = __file__.rsplit("/scripts/", 1)[0]
P4 = BASE + "/../../main_problems/p4_cmb_cold_spot/data"


def load(name):
    pts = []
    for line in open(P4 + "/" + name, encoding="utf-8"):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        a = line.replace(",", " ").split()
        ra, dec = float(a[0]), float(a[1])
        r, d = np.radians(ra), np.radians(dec)
        pts.append([np.cos(d) * np.cos(r), np.cos(d) * np.sin(r), np.sin(d)])
    return np.array(pts)


X = load("a5_nodes.txt")
U = X / np.linalg.norm(X, axis=1, keepdims=True)
A = np.degrees(np.arccos(np.clip(U @ U.T, -1, 1)))
np.fill_diagonal(A, 999)

ra, dec = 48.2999, -20.4373
r, d = np.radians(ra), np.radians(dec)
vcs = np.array([np.cos(d) * np.cos(r), np.cos(d) * np.sin(r), np.sin(d)])

short_m = (A > 26.05) & (A < 26.12)
long_m = (A > 26.15) & (A < 26.20)

# ── 軸集 ──
adjL = [set(np.where(long_m[i])[0].tolist()) for i in range(60)]
c5 = set()
for a in range(60):
    for b in adjL[a]:
        for c in adjL[b] - {a}:
            for dd in adjL[c] - {a, b}:
                for e in adjL[dd] - {a, b, c}:
                    if a in adjL[e] and len({a, b, c, dd, e}) == 5:
                        c5.add(frozenset([a, b, c, dd, e]))
C5 = np.array([U[sorted(s)].mean(axis=0) for s in c5])
C5 /= np.linalg.norm(C5, axis=1, keepdims=True)

adjS = [set(np.where(short_m[i])[0].tolist()) for i in range(60)]
c3 = set()
for a in range(60):
    for b in adjS[a]:
        for c in adjS[b] - {a}:
            if a in adjS[c] and len({a, b, c}) == 3:
                c3.add(frozenset([a, b, c]))
C3 = np.array([U[sorted(s)].mean(axis=0) for s in c3])
C3 /= np.linalg.norm(C3, axis=1, keepdims=True)

print("=" * 72)
print("A. 3-5 軸角（RID）")
print("=" * 72)
ang35 = np.degrees(np.arccos(np.clip(C3 @ C5.T, -1, 1)))
print(f"  3-fold 軸 {len(C3)} × 5-fold 軸 {len(C5)} 角距：min={ang35.min():.6f}  max={ang35.max():.6f}")
uniq35 = sorted(set(np.round(ang35.ravel(), 4)))
print(f"  相異值 ({len(uniq35)}): {uniq35[:8]}")

# ── 精確 A₅ 群：ConvexHull 取 12 個五邊形面心 ──
from scipy.spatial import ConvexHull

hull = ConvexHull(U)
faces_by_size = {}
for simp in hull.simplices:
    sz = len(simp)
    faces_by_size.setdefault(sz, []).append(frozenset(simp.tolist()))
print(f"  ConvexHull simplices 尺寸: { {k: len(v) for k, v in faces_by_size.items()} }")

# 五邊形面：由 5-cycle（長邊子圖）＋面中心方向 = hull 面中心
pent_centers = []
for cyc in c5:
    v = U[sorted(cyc)].mean(axis=0)
    pent_centers.append(v / np.linalg.norm(v))
P5 = np.array(pent_centers)
print(f"  五邊形面心（由長邊 5-cycle）= {len(P5)}")


def rot_local(axis, deg):
    a = np.radians(deg)
    k = axis / np.linalg.norm(axis)
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * (K @ K)


# 由理想 RID（a5_nodes_rid.txt）生精確群
def load2(name):
    return load(name)


Xr = load2("a5_nodes_rid.txt")
Ur = Xr / np.linalg.norm(Xr, axis=1, keepdims=True)
Ar = np.degrees(np.arccos(np.clip(Ur @ Ur.T, -1, 1)))
np.fill_diagonal(Ar, 999)
nnr = Ar.min(axis=1)
adjR = [set(np.where(Ar[i] < nnr[i] + 0.5)[0].tolist()) - {i} for i in range(60)]
c5r = set()
for a in range(60):
    for b in adjR[a]:
        for c in adjR[b] - {a}:
            for dd in adjR[c] - {a, b}:
                for e in adjR[dd] - {a, b, c}:
                    if a in adjR[e] and len({a, b, c, dd, e}) == 5:
                        c5r.add(frozenset([a, b, c, dd, e]))
print(f"  理想 RID 5-cycle = {len(c5r)}")

# 由 ConvexHull 方程（法向 + offset）聚合共面三角形 → 真 62 面
hullr = ConvexHull(Ur)
eqs = hullr.equations
groups = {}
for i, eq in enumerate(eqs):
    key = tuple(np.round(eq, 4))
    groups.setdefault(key, []).append(i)
sizes = Counter(len(v) for v in groups.values())
print(f"  理想 RID 共面面聚合: {dict(sizes)}  （共 {len(groups)} 面）")

# 五邊形面（由聚合大小判定）
pent_keys = [k for k, v in groups.items() if len(v) >= 3]
# 直接用 hull.simplices：取所有點集（每面 vertices）
face_verts = []
for k, idxs in groups.items():
    vs = set()
    for i in idxs:
        vs.update(hullr.simplices[i].tolist())
    face_verts.append((k, frozenset(vs), len(vs)))
n5 = [fv for fv in face_verts if fv[2] == 5]
print(f"  五邊形面 = {len(n5)}")
gens = [rot_local(Ur[sorted(set(fv[1]))].mean(axis=0), 72) for fv in n5]
_seen = {tuple(np.round(np.eye(3).ravel(), 6))}
group = [np.eye(3)]
frontier = [np.eye(3)]
while frontier:
    nxt = []
    for G in frontier:
        for R in gens:
            M = R @ G
            key = tuple(np.round(M.ravel(), 6))
            if key not in _seen:
                _seen.add(key)
                group.append(M)
                nxt.append(M)
    frontier = nxt
print(f"  理想 RID |G| = {len(group)}")


def order_of(M):
    P = M.copy()
    for k in range(1, 7):
        if np.abs(P - np.eye(3)).max() < 1e-6:
            return k
        P = P @ M
    return None


print("  元素階分佈:", dict(sorted(Counter(order_of(M) for M in group).items())))

# ── B. 角距離譜（冷斑 = 節點 0；唔需要群閉包）──
print()
print("=" * 72)
print("B. 群角距離譜（冷斑 = a5_nodes[0]）")
print("=" * 72)
iv = int(np.argmin(np.degrees(np.arccos(np.clip(U @ vcs, -1, 1)))))
print(f"  冷斑最近節點 idx = {iv}（角距 {np.degrees(np.arccos(np.clip(U[iv] @ vcs, -1, 1))):.6f}°）")

d0 = np.sort(A[iv][A[iv] < 900])
c0 = Counter(np.round(d0, 4).tolist())
print(f"  59 個角距離 → {len(c0)} 個相異值")
for k in sorted(c0):
    print(f"    {k:<10} ×{c0[k]}")

# ── C. 階分類（理想 RID 精確群）──
print()
print("=" * 72)
print("C. 群角距離譜階分類（理想 RID |G|=60）")
print("=" * 72)
vr = vcs   # 用實際冷斑向量作起點（理想 RID 定向同實際冷斑有 8.75° 差）

by_order = {}
for M in group:
    o = order_of(M)
    if o == 1:
        continue
    y = M @ vr
    a = np.degrees(np.arccos(np.clip(y @ vr, -1, 1)))
    by_order.setdefault(o, []).append(a)

print()
for o in sorted(by_order):
    vals = sorted(set(np.round(by_order[o], 4)))
    print(f"  階 {o}: {len(by_order[o])} 元素 → {len(vals)} 相異值")
    print(f"      {[float(x) for x in vals]}")

allv = sorted(set(np.round([a for o in by_order for a in by_order[o]], 4)))
print(f"\n  全部相異角距離 = {len(allv)}")
print(f"  分類：階2(15/{len(set(np.round(by_order[2],4)))}) + 階3(20/{len(set(np.round(by_order[3],4)))}) + 階5(24/{len(set(np.round(by_order[5],4)))})")

print()
print("=" * 72)
print("D. MR5 / MR6 重立")
print("=" * 72)
print(f"  MR5 原判（truncated）：37 值 = 階2(15/15)+階3(20/10)+階5(24/12)")
print(f"  理想 RID：{len(allv)} 值（見上表）；實際 a5_nodes：{len(c0)} 值（冷斑起，chiral 偏轉分裂）")
print(f"  ⟹ 原 37 值屬 a5_nodes_true ⟹ 失效；RID 重立為上述值集")
print(f"  MR6：原判死（858 檢驗零命中）屬 truncated ⟹ RID 值集待重做")
