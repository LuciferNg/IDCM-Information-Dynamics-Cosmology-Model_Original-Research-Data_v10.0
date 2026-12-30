#!/usr/bin/env python3
"""27_mr6_rid_rescan.py — MR6 重做：RID 角距離譜之物理身份掃描（858 檢驗 + null）
================================================================================
殘留：`25` 判「MR6 原判死屬 truncated ⟹ RID 值集待重做」。
本輪重做兩套值集：
  A. 理想 RID（|G|=60）37 值（階2 15/15 · 階3 20/10 · 階5 24/12）
  B. 實際 a5_nodes（chiral 偏轉）59 對 → 48 值
方法同 `21`：143 事前指定池 × 6 讀法 = 858 檢驗；2000 次 null（隨機 37 角）。
前設判定：命中必須顯著 > null p95 才有物理身份；否則維持 🔴 判死。
"""
import os
import numpy as np
from collections import Counter
from mpmath import mp, mpf, sqrt, cos, sin, pi

mp.dps = 40
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P4 = BASE + "/../../main_problems/p4_cmb_cold_spot/data"
phi = (1 + sqrt(5)) / 2
ip = 1 / phi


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
vcs = np.array([np.cos(np.radians(-20.4373)) * np.cos(np.radians(48.2999)),
                np.cos(np.radians(-20.4373)) * np.sin(np.radians(48.2999)),
                np.sin(np.radians(-20.4373))])
iv = int(np.argmin(np.degrees(np.arccos(np.clip(U @ vcs, -1, 1)))))
d0 = np.sort(A[iv][A[iv] < 900])
ACT = np.array(sorted(set(np.round(d0, 4).tolist())))
# 理想 RID 角譜：由 a5_nodes_rid.txt 自生群（同 scripts/25 方法，零硬編碼數值）
from scipy.spatial import ConvexHull


def rot_local(axis, deg):
    a = np.radians(deg)
    k = axis / np.linalg.norm(axis)
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * (K @ K)


Xr = load("a5_nodes_rid.txt")
Ur = Xr / np.linalg.norm(Xr, axis=1, keepdims=True)
hullr = ConvexHull(Ur)
_groups = {}
for _i, eq in enumerate(hullr.equations):
    _groups.setdefault(tuple(np.round(eq, 4)), []).append(_i)
_fv = []
for _k, _idxs in _groups.items():
    _vs = set()
    for _i in _idxs:
        _vs.update(hullr.simplices[_i].tolist())
    _fv.append(frozenset(_vs))
_n5 = [_f for _f in _fv if len(_f) == 5]
_gens = [rot_local(Ur[sorted(f)].mean(axis=0), 72) for f in _n5]
_seen = {tuple(np.round(np.eye(3).ravel(), 6))}
_grp = [np.eye(3)]
_fr = [np.eye(3)]
while _fr:
    _nx = []
    for G in _fr:
        for R in _gens:
            M = R @ G
            kk = tuple(np.round(M.ravel(), 6))
            if kk not in _seen:
                _seen.add(kk)
                _grp.append(M)
                _nx.append(M)
    _fr = _nx
_ang = []
for M in _grp:
    a = float(np.degrees(np.arccos(np.clip((M @ vcs) @ vcs, -1, 1))))
    if a > 0.01:
        _ang.append(round(a, 4))
IDEAL = np.array(sorted(set(_ang)))
print(f"  理想 RID 群 |G|={len(_grp)}")
print("=" * 78)
print("O1 27 — MR6 重做（RID 角距離譜物理身份掃描）")
print("=" * 78)
print(f"  理想 RID 值集: {len(IDEAL)} 值 ｜ 實際 a5_nodes: {len(ACT)} 值")

# ── 池（同 21：143 個事前指定無量綱量）──
P = {}
g_n = {k: 4 * sin(pi * k / 88) ** 2 for k in range(1, 45)}
Sg = sum(g_n.values())
for k in range(1, 45):
    P[f"γ_{k}/Σγ"] = g_n[k] / Sg
    P[f"γ_{k}/γ_max"] = g_n[k] / g_n[44]
for k in range(1, 13):
    P[f"φ^-{k}"] = ip ** k
L = [2, 1]
for _ in range(14):
    L.append(L[-1] + L[-2])
for k in range(2, 14):
    P[f"L_{k}/L_{k+1}"] = mpf(L[k]) / mpf(L[k + 1])
    P[f"L_{k-1}/L_{k+1}"] = mpf(L[k - 1]) / mpf(L[k + 1])
P.update({"1/60": mpf(1) / 60, "19/60": mpf(19) / 60, "41/60": mpf(41) / 60,
          "3/60": mpf(3) / 60, "16/60": mpf(16) / 60, "1/44": mpf(1) / 44,
          "1/16": mpf(1) / 16, "3/19": mpf(3) / 19, "16/3": mpf(16) / 3,
          "N_gen/N_d": mpf(3) / 44, "B/N_d": mpf(4) / 44,
          "cos(π/5)": cos(pi / 5), "cos(2π/5)": cos(2 * pi / 5), "cos(π/3)": cos(pi / 3),
          "cos(π/4)": cos(pi / 4), "1/√5": 1 / sqrt(5), "2/√5": 2 / sqrt(5),
          "cos36°": cos(pi / 5), "sin36°": sin(pi / 5)})
keys = list(P.keys())
PV = np.array([float(P[k]) for k in keys])
print(f"  池: {len(PV)} 個（同 21 ★）")

READS = [
    lambda t: np.cos(np.radians(t)),
    lambda t: np.sin(np.radians(t)),
    lambda t: np.cos(np.radians(t)) ** 2,
    lambda t: np.sin(np.radians(t)) ** 2,
    lambda t: t / 180,
    lambda t: 2 * np.sin(np.radians(t) / 2) ** 2,
]
TOL = 1e-6


def scan(angles):
    """回 (unique pairs count, hit list)"""
    pairs = set()
    hits = []
    for t in angles:
        for ri, rf in enumerate(READS):
            v = float(rf(float(t)))
            if v < 0 or v > 1:
                continue
            rel = np.abs(v - PV) / np.abs(PV)
            idx = np.where(rel < TOL)[0]
            for j in idx:
                pairs.add((ri, keys[j]))
                hits.append((float(t), ri, keys[j], float(rel[j])))
    return len(pairs), hits


for tag, AN in (("理想 RID 37 值", IDEAL), ("實際 a5_nodes 48 值", ACT)):
    n, hits = scan(AN)
    print(f"\n═══ {tag}: 命中 {n} 個（read×pool 去重）═══")
    for h in hits[:10]:
        print(f"  θ={h[0]:.4f}° read#{h[1]} {h[2]} rel={h[3]:.2e}")

# null
rng = np.random.default_rng(20261231)
NT = 2000
nullc = []
for _ in range(NT):
    rnd = rng.uniform(1, 179, size=len(IDEAL))
    c, _ = scan(rnd)
    nullc.append(c)
nullc = np.array(nullc)
real_n, _ = scan(IDEAL)
p = float((nullc >= real_n).mean())
print(f"\n═══ Null test（{NT} 次，37 角）═══")
print(f"  真命中 {real_n} ｜ null mean={nullc.mean():.2f} med={np.median(nullc):.0f} "
      f"p95={np.percentile(nullc,95):.0f} max={nullc.max()} ｜ p={p:.4f}")
print("\n" + "=" * 78)
if p < 0.01 and real_n > np.percentile(nullc, 95):
    print("判定：🟡 命中顯著 → 需逐項核身份")
else:
    print("判定：🔴 RID 值集同樣零身份（MR6 判死維持，非 truncated 產物）")
print("=" * 78)
