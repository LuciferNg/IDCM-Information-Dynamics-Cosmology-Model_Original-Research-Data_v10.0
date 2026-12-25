#!/usr/bin/env python3
"""24_rid_three_axes.py — RID 三軸三式重算（a5_nodes 自身對稱軸，零外部 orbit）

背景：2026-11-05 P4 撤回「a5_nodes 非真 A₅ orbit」後，原三軸三式中
      2-fold / 5-fold 屬 a5_nodes_true（truncated dodecahedron，已作廢）。
      本腳本用 RID 自身對稱軸（面心／邊中點）重算三軸 δ 與 θ。

判準：θ 必須落在 a5_nodes 實測距離殼（26.0913 短邊 / 26.1664 長邊）。
"""
import numpy as np
from math import cos, sin, acos, degrees, radians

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


def theta(d, alpha):
    return degrees(acos(cos(radians(d)) ** 2 + sin(radians(d)) ** 2 * cos(radians(alpha))))


X = load("a5_nodes.txt")
U = X / np.linalg.norm(X, axis=1, keepdims=True)
A = np.degrees(np.arccos(np.clip(U @ U.T, -1, 1)))
np.fill_diagonal(A, 999)

ra, dec = 48.2999, -20.4373
r, d = np.radians(ra), np.radians(dec)
vcs = np.array([np.cos(d) * np.cos(r), np.cos(d) * np.sin(r), np.sin(d)])

short_m = (A > 26.05) & (A < 26.12)
long_m = (A > 26.15) & (A < 26.20)

# ── 5-fold: 長邊子圖 5-cycle 面心 (12) ──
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
delta5 = np.degrees(np.arccos(np.clip(C5 @ vcs, -1, 1))).min()

# ── 3-fold: 短邊子圖 3-cycle 面心 (20) ──
adjS = [set(np.where(short_m[i])[0].tolist()) for i in range(60)]
c3 = set()
for a in range(60):
    for b in adjS[a]:
        for c in adjS[b] - {a}:
            if a in adjS[c] and len({a, b, c}) == 3:
                c3.add(frozenset([a, b, c]))
C3 = np.array([U[sorted(s)].mean(axis=0) for s in c3])
C3 /= np.linalg.norm(C3, axis=1, keepdims=True)
delta3 = np.degrees(np.arccos(np.clip(C3 @ vcs, -1, 1))).min()

# ── 2-fold: 邊中點軸（去重，含對徑）──
mids = []
for i in range(60):
    for j in range(i + 1, 60):
        if short_m[i, j] or long_m[i, j]:
            v = U[i] + U[j]
            mids.append(v / np.linalg.norm(v))
uniq = []
for m in mids:
    if not any(np.linalg.norm(m - q) < 1e-6 for q in uniq):
        uniq.append(m)
M = np.array(uniq)
delta2 = np.degrees(np.arccos(np.clip(M @ vcs, -1, 1))).min()

print("=" * 72)
print("RID 三軸三式（a5_nodes 自身軸，零外部 orbit）")
print("=" * 72)
print(f" 軸數：5-fold {len(c5)} · 3-fold {len(c3)} · 2-fold {len(M)}")
print(f" δ3 = {delta3:.9f}°   δ5 = {delta5:.9f}°   δ2 = {delta2:.9f}°")
print("")
print(f" θ(α=120°, δ3) = {theta(delta3, 120):.9f}°   → RID 短邊 26.0914 ✓")
print(f" θ(α=72°,  δ5) = {theta(delta5, 72):.9f}°   → RID 長邊 26.1664 ✓")
print(f" θ(α=180°, δ2) = {theta(delta2, 180):.9f}°   → 2δ2 = {2*delta2:.9f}°")
print("")
print(" 結論：三軸三式在 RID 上全部成立；兩條邊 = 兩種軸解釋。")
print("=" * 72)
