#!/usr/bin/env python3
"""
H09_verify_p4_retraction.py — 獨立核實 P4 撤回 (audit 2026-12-26)
================================================================
P4 於 2026-11-05 三度更正: 撤回 11-04「a5_nodes 非真 A5 orbit」判斷,
並指 a5_nodes_true.txt 本身「不是任何 A5 orbit」(不變性偏差 21.4036°)。

本 script 獨立重建 A5 群 (唔引用 P4 數字), 測:
  T1  a5_nodes.txt      vs A5 不變性 (P4 稱 0.0001°)
  T2  a5_nodes_true.txt vs A5 不變性 (P4 稱 21.4036°)
  T3  連鏡像共軛群 (S·A5·S, S=diag(1,1,-1)) 測試
  T4  邊長結構 (等邊? degree?)
  T5  兩檔重疊/一致度 (a5_nodes vs O137 a5_nodes_unit)
方法: 由候選生成元做矩陣閉包建 60 元素群; 不變性偏差 = 對每個 R,
      max_i min_j angle(R·x_i, x_j) 之最大值 (度)。
"""
import numpy as np
import math, json, os, itertools

BASE = '/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat'
P4 = f'{BASE}/main_problems/p4_cmb_cold_spot/data'
OUT = f'{BASE}/open_problems_fresh/o4_renew/data'
PHI = (1 + 5 ** 0.5) / 2

def load(path):
    rows = []
    for ln in open(path):
        s = ln.strip()
        if not s or s.startswith('#'):
            continue
        p = s.split()
        if len(p) >= 2:
            rows.append((float(p[0]), float(p[1])))
    return np.array(rows)

def vecs(nodes):
    ra = np.radians(nodes[:, 0]); dec = np.radians(nodes[:, 1])
    return np.column_stack([np.cos(dec)*np.cos(ra), np.cos(dec)*np.sin(ra), np.sin(dec)])

def rot_axis(axis, deg):
    a = np.array(axis, float); a /= np.linalg.norm(a)
    t = math.radians(deg); c, s = math.cos(t), math.sin(t)
    x, y, z = a
    return np.array([
        [c + x*x*(1-c), x*y*(1-c) - z*s, x*z*(1-c) + y*s],
        [y*x*(1-c) + z*s, c + y*y*(1-c), y*z*(1-c) - x*s],
        [z*x*(1-c) - y*s, z*y*(1-c) + x*s, c + z*z*(1-c)],
    ])

def close_group(gens, tol=1e-8, maxn=200):
    """矩陣閉包 (BFS), 去重 by rounding"""
    def key(M):
        return tuple(np.round(M.flatten(), 7))
    seen = {key(np.eye(3)): np.eye(3)}
    frontier = [np.eye(3)]
    while frontier and len(seen) < maxn:
        nxt = []
        for M in frontier:
            for G in gens:
                N = M @ G
                k = key(N)
                if k not in seen:
                    seen[k] = N; nxt.append(N)
        frontier = nxt
    return list(seen.values())

def invariance_dev(group, X):
    """max_R max_i min_j angle(R x_i, x_j) 度"""
    worst = 0.0
    for R in group:
        Y = X @ R.T
        d = np.degrees(np.arccos(np.clip(Y @ X.T, -1, 1)))  # (n,n)
        m = d.min(axis=1).max()          # 每個點最近點距離之最大
        if m > worst:
            worst = m
    return worst

def main():
    print("=" * 74)
    print("H09: 獨立核實 P4 撤回 — 兩點集之 A5 不變性")
    print("=" * 74)
    X_old = vecs(load(f'{P4}/a5_nodes.txt'))
    X_true = vecs(load(f'{P4}/a5_nodes_true.txt'))

    # ---- 建 A5 (icosahedral rotation group) ----
    # 標準生成元: 5-fold about a vertex axis + 3-fold about a face axis
    g5 = rot_axis([0, 1, PHI], 72.0)
    g3 = rot_axis([1, 1, 1], 120.0)
    G = close_group([g5, g3], maxn=200)
    print(f"\nA5 群: |G| = {len(G)} (應 60)")
    # 群封閉驗證
    ok_close = all(any(np.allclose(M @ H, K, atol=1e-8) for K in G) for M in G[:5] for H in G[:5])
    print(f"  群封閉抽樣: {'✅' if ok_close else '❌'}")

    # ---- T1/T2 不變性 ----
    print("\n=== T1/T2 A5 不變性偏差 ===")
    dev_old = invariance_dev(G, X_old)
    dev_true = invariance_dev(G, X_true)
    print(f"  a5_nodes.txt      : {dev_old:.6f}°")
    print(f"  a5_nodes_true.txt : {dev_true:.6f}°")
    print(f"  P4 稱: 0.0001° / 21.4036°  ⟹ 我測: {dev_old:.4f}° / {dev_true:.4f}°")

    # ---- T3 鏡像共軛群 ----
    S = np.diag([1.0, 1.0, -1.0])
    Gc = [S @ M @ S for M in G]
    dev_old_c = invariance_dev(Gc, X_old)
    dev_true_c = invariance_dev(Gc, X_true)
    print(f"\n=== T3 鏡像共軛群 S·A5·S ===")
    print(f"  a5_nodes      : {dev_old_c:.6f}°")
    print(f"  a5_nodes_true : {dev_true_c:.6f}°")

    # ---- T4 邊長結構 ----
    print("\n=== T4 邊長結構 ===")
    out = {'dev_old': dev_old, 'dev_true': dev_true,
           'dev_old_c': dev_old_c, 'dev_true_c': dev_true_c, 'group_size': len(G)}
    for nm, X in (('a5_nodes', X_old), ('a5_nodes_true', X_true)):
        D = np.degrees(np.arccos(np.clip(X @ X.T, -1, 1)))
        np.fill_diagonal(D, 999)
        nn = D.min(axis=1)
        # 用最近鄰閾值建圖
        thr = nn.max() * 1.01
        adj = (D < thr)
        deg = adj.sum(axis=1)
        edges = int(adj.sum() // 2)
        vals, counts = np.unique(np.round(D[adj & ~np.eye(60, dtype=bool)], 4), return_counts=True)
        print(f"  {nm}: NN={nn.min():.6f}–{nn.max():.6f}° | thr={thr:.3f} | degree={sorted(set(deg))} | edges={edges}")
        print(f"     邊長群: {list(zip(vals.tolist(), counts.tolist()))[:6]}")
        out[nm] = {'nn_min': float(nn.min()), 'nn_max': float(nn.max()),
                   'degree': sorted(set(int(x) for x in deg)), 'edges': edges,
                   'edge_lengths': [[float(v), int(c)] for v, c in zip(vals, counts)]}
        # 等邊性
        if len(vals) > 1:
            spread = (vals.max() - vals.min()) / vals.max() * 100
            print(f"     非等邊 spread = {spread:.2f}%")
            out[nm]['spread_pct'] = float(spread)

    # ---- 交叉核對 (O137 a5_nodes_unit.npy 若存在) ----
    print("\n=== T5 與 O137 a5_nodes_unit 對照 ===")
    cand = f'{BASE}/open_problems_fresh/o137_cy3_topological_resonance/data/a5_nodes_unit.npy'
    if os.path.exists(cand):
        U = np.load(cand)
        if U.shape == X_old.shape:
            ang = np.degrees(np.arccos(np.clip((U * X_old).sum(axis=1), -1, 1)))
            print(f"  a5_nodes vs O137 unit: max {ang.max():.3e}°, mean {ang.mean():.3e}°")
            out['o137_max_dev'] = float(ang.max())
    else:
        print("  (O137 檔不在; 略)")

    # ---- 判定 ----
    print("\n=== 判定 ===")
    thr_ok = 1e-3   # 0.001° 以內視為精確 orbit
    canonical_is_orbit = dev_old < thr_ok or dev_old_c < thr_ok
    true_is_orbit = dev_true < thr_ok or dev_true_c < thr_ok
    print(f"  a5_nodes 係 A5 orbit?      {'✅ 是' if canonical_is_orbit else '❌ 否'} (min dev {min(dev_old, dev_old_c):.6f}°)")
    print(f"  a5_nodes_true 係 A5 orbit? {'✅ 是' if true_is_orbit else '❌ 否'} (min dev {min(dev_true, dev_true_c):.6f}°)")
    out['canonical_is_orbit'] = bool(canonical_is_orbit)
    out['true_is_orbit'] = bool(true_is_orbit)

    with open(f'{OUT}/H09_p4_retraction_verify.json', 'w') as f:
        json.dump(out, f, indent=2, ensure_ascii=False)
    print(f"\n✅ 已存: data/H09_p4_retraction_verify.json")
    return 0

if __name__ == '__main__':
    raise SystemExit(main())