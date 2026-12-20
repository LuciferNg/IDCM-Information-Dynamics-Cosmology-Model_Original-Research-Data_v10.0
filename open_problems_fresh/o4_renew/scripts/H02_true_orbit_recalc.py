#!/usr/bin/env python3
"""
H02_true_orbit_recalc.py — O4 真 A₅ orbit 全量重算 (audit-verify 2026-11-05)
============================================================================
觸發: register handoff O1/edge-length + P4 (2026-11-04) 指控 a5_nodes.txt
      非真 A₅ orbit (錯 5-fold 軸 (0,±1,±φ)) → 真檔 a5_nodes_true.txt

O4 全鏈建基於 a5_nodes.txt 之圖身份 = Rhombicosidodecahedron
(60v/120e/degree4/62面/阻挫32/最近鄰26.09°)
真 orbit = Truncated dodecahedron (60v/90e/degree3/32面=20Δ+12十邊形/
最近鄰 19.468175°×30 + 26.091352°×60)

本 script 在真 orbit 下逐項重算 O4 全部結論量:
  T1 圖結構 (degree / edges / faces / 最近鄰群)
  T2 Laplacian 譜 → λ₂ vs φ⁻²=0.381966 (O4 核心數學結論)
  T3 BFS 層 profile (Fibonacci ladder 基礎)
  T4 阻挫 / 2-著色可行性
  T5 ΔE=0 節點集 (SMICA 壓制結論)
  T6 SMICA 節點溫度 / 冷斑 rank / z (觀測結論)

只讀外部檔案, 輸出寫 o4_renew/data/
"""
import os
import sys
import math
import json
from collections import defaultdict, deque

import numpy as np

BASE = '/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat'
P4 = f'{BASE}/main_problems/p4_cmb_cold_spot/data'
OUT = f'{BASE}/open_problems_fresh/o4_renew/data'
phi = (1 + 5 ** 0.5) / 2
PHI2 = phi ** -2
T_CMB = 2.72548

def load_nodes(path):
    rows = []
    with open(path) as f:
        for ln in f:
            s = ln.strip()
            if not s or s.startswith('#'):
                continue
            parts = s.split()
            if len(parts) >= 2:
                rows.append((float(parts[0]), float(parts[1])))
    return np.array(rows)

def vecs_from(ra, dec):
    r = np.radians(ra); d = np.radians(dec)
    return np.column_stack([np.cos(d) * np.cos(r), np.cos(d) * np.sin(r), np.sin(d)])

def angdist_matrix(V):
    c = np.clip(V @ V.T, -1, 1)
    return np.degrees(np.arccos(c))

def build_graph(D, thr):
    n = len(D)
    adj = defaultdict(set)
    edges = []
    for i in range(n):
        for j in range(i + 1, n):
            if D[i, j] < thr:
                adj[i].add(j); adj[j].add(i); edges.append((i, j))
    return adj, edges

def bfs_profile(adj, n, src=0):
    dist = {src: 0}
    q = deque([src])
    while q:
        u = q.popleft()
        for v in sorted(adj[u]):
            if v not in dist:
                dist[v] = dist[u] + 1
                q.append(v)
    layers = defaultdict(int)
    for i in range(n):
        layers[dist.get(i, -1)] += 1
    return dist, [layers.get(d, 0) for d in range(max(dist.values()) + 1)]

def maxcut_greedy(adj, n, edges, tries=200, seed=0):
    rng = np.random.default_rng(seed)
    best = -1; best_set = None
    for _ in range(tries):
        s = rng.integers(0, 2, n)
        for _ in range(200):
            changed = False
            for u in rng.permutation(n):
                cur = sum(1 for v in adj[u] if s[u] != s[v])
                s[u] = 1 - s[u]
                new = sum(1 for v in adj[u] if s[u] != s[v])
                if new >= cur:
                    if new > cur: changed = True
                else:
                    s[u] = 1 - s[u]
            if not changed:
                break
        cut = sum(1 for u, v in edges if s[u] != s[v])
        if cut > best:
            best = cut; best_set = s.copy()
    return best, best_set

def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 74)
    print("H02: O4 真 A₅ orbit 全量重算")
    print("=" * 74)

    old = load_nodes(f'{P4}/a5_nodes.txt')
    true = load_nodes(f'{P4}/a5_nodes_true.txt')
    print(f"\n舊 a5_nodes: {len(old)} 點 | 真 a5_nodes_true: {len(true)} 點")
    d00 = math.degrees(math.acos(np.clip(np.dot(vecs_from(*old[0])[0], vecs_from(*true[0])[0]), -1, 1)))
    print(f"node0 舊 vs 真 角距 = {d00:.9f}° (0 = 冷斑位置不變)")

    res = {'old': {}, 'true': {}}

    for tag, nodes in (('old', old), ('true', true)):
        V = vecs_from(nodes[:, 0], nodes[:, 1])
        D = angdist_matrix(V)
        np.fill_diagonal(D, 999.0)
        nn = D.min(axis=1)
        # 最近鄰群
        vals = np.sort(np.unique(np.round(D[np.triu_indices(len(nodes), 1)], 4)))
        res[tag]['nn_groups'] = [float(v) for v in vals[:6]]

        # T1: 圖結構 — 舊圖用 28° 復現 degree4; 真圖閾值 26.2° =
        #     19.468175°×30 (matching) + 26.091352°×60 = 90 邊 degree3 (P4 docs/27 §二)
        thr = 28.0 if tag == 'old' else 26.2
        adj, edges = build_graph(D, thr)
        deg = [len(adj[i]) for i in range(len(nodes))]
        res[tag]['thr'] = thr
        res[tag]['edges'] = len(edges)
        res[tag]['deg_set'] = sorted(set(deg))
        res[tag]['n_components'] = None

        # T2: Laplacian 譜
        n = len(nodes)
        A = np.zeros((n, n))
        for u, v in edges:
            A[u, v] = 1; A[v, u] = 1
        L = np.diag(A.sum(axis=1)) - A
        ev = np.sort(np.linalg.eigvalsh(L))
        lam1, lam2 = ev[0], ev[1]
        mult2 = int(np.sum(np.abs(ev - lam2) < 1e-9))
        res[tag]['lambda1'] = float(lam1)
        res[tag]['lambda2'] = float(lam2)
        res[tag]['lambda2_mult'] = mult2
        res[tag]['omega2'] = float(math.sqrt(max(lam2, 0)))
        res[tag]['spectrum_head'] = [float(x) for x in ev[:8]]

        # T3: BFS profile (from node 0)
        dist, prof = bfs_profile(adj, n)
        res[tag]['bfs_profile'] = prof
        res[tag]['diameter'] = max(dist.values())

        # T4: 阻挫 (2-著色衝突邊) + 最大割
        col = {0: 1}
        q = deque([0])
        while q:
            u = q.popleft()
            for v in sorted(adj[u]):
                if v not in col:
                    col[v] = 1 - col[u]
                    q.append(v)
        bip = len(col) == n
        frust = sum(1 for u, v in edges if bip and col[u] == col[v]) if bip else None
        cut, cset = maxcut_greedy(adj, n, edges, tries=60, seed=7)
        res[tag]['bipartite'] = bip
        res[tag]['frustration_2col'] = frust
        res[tag]['maxcut'] = cut
        res[tag]['cut_ratio'] = round(cut / len(edges), 6)

        # T5: ΔE=0 節點 (2-著色下 0 衝突邊之點)
        if bip:
            kcnt = np.zeros(n, dtype=int)
            for u, v in edges:
                if col[u] == col[v]:
                    kcnt[u] += 1; kcnt[v] += 1
            res[tag]['deltaE0_nodes'] = [int(i) for i in np.where(kcnt == 0)[0]]
            res[tag]['deltaE0_count'] = int(np.sum(kcnt == 0))
        else:
            res[tag]['deltaE0_nodes'] = None
            res[tag]['deltaE0_count'] = None

        res[tag]['adj'] = {int(k): sorted(int(x) for x in v) for k, v in adj.items()}
        res[tag]['nodes'] = nodes.tolist()
        res[tag]['col'] = {int(k): int(v) for k, v in col.items()}

    # ---- 逐項對比 ----
    print("\n=== T1 圖結構 ===")
    print(f"  最近鄰距離群 (前6):")
    print(f"    舊: {res['old']['nn_groups']}")
    print(f"    真: {res['true']['nn_groups']}")
    ok_deg_true3 = res['true']['deg_set'] == [3] and res['true']['edges'] == 90
    print(f"  真 orbit degree={res['true']['deg_set']} edges={res['true']['edges']} → "
          f"{'✅ degree3/90邊 (吻合 P4 指控)' if ok_deg_true3 else '❌ 異常'}")
    print(f"  舊 orbit degree={res['old']['deg_set']} edges={res['old']['edges']} "
          f"(O4 文檔聲稱 degree4/120邊)")

    print("\n=== T2 Laplacian λ₂ (O4 核心結論) ===")
    print(f"  φ⁻² = {PHI2:.12f}")
    for tag in ('old', 'true'):
        l2 = res[tag]['lambda2']
        print(f"  {tag:4s}: λ₂={l2:.12f} mult={res[tag]['lambda2_mult']} "
              f"|λ₂−φ⁻²|={abs(l2 - PHI2):.3e} ω₂={res[tag]['omega2']:.12f}")
    print(f"  真 orbit λ₂ = φ⁻² ? {'✅ 是' if abs(res['true']['lambda2'] - PHI2) < 1e-9 else '🔴 否 — O4 數學結論不轉移'}")

    print("\n=== T3 BFS 層 profile (Fibonacci ladder 基礎) ===")
    print(f"  舊: {res['old']['bfs_profile']} (O4 文檔: [1,4,8,11,12,11,8,4,1])")
    print(f"  真: {res['true']['bfs_profile']}")

    print("\n=== T4 阻挫 / 2-著色 ===")
    for tag in ('old', 'true'):
        print(f"  {tag:4s}: bipartite={res[tag]['bipartite']} "
              f"frustration={res[tag]['frustration_2col']} maxcut={res[tag]['maxcut']}"
              f"/{res[tag]['edges']} ratio={res[tag]['cut_ratio']}")
    print("  O4 文檔聲稱 阻挫=32 (Rhombicosidodeca 20Δ+12⬠)")

    print("\n=== T5 ΔE=0 節點集 ===")
    for tag in ('old', 'true'):
        print(f"  {tag:4s}: {res[tag]['deltaE0_count']} 個 {res[tag]['deltaE0_nodes']}")

    # ---- T6: SMICA 觀測 (真 orbit) ----
    print("\n=== T6 SMICA 觀測重算 (4.17° 平滑) ===")
    try:
        import healpy as hp
        from astropy.coordinates import SkyCoord
        import astropy.units as u
        from scipy import stats as st
        mpath = f'{BASE}/open_problems_fresh/o4_fib_motivation/data/maps/smica2.fits'
        m = hp.read_map(mpath, field=0)
        nside = hp.get_nside(m)
        sig = math.radians(4.17) / (2 * math.sqrt(2 * math.log(2)))
        ms = hp.remove_dipole(hp.smoothing(m, sigma=sig))
        for tag in ('old', 'true'):
            nodes = np.array(res[tag]['nodes'])
            sc = SkyCoord(ra=nodes[:, 0] * u.deg, dec=nodes[:, 1] * u.deg, frame='icrs')
            gal = sc.galactic
            pix = hp.ang2pix(nside, gal.l.deg, gal.b.deg, lonlat=True)
            T = ms[pix] * 1e6
            Tabs = np.abs(T)
            rank0 = int(st.rankdata(-Tabs)[0])
            others = np.delete(Tabs, 0)
            z = (T[0] - np.mean(T[1:])) / np.std(T[1:], ddof=1)
            res[tag]['node0_uK'] = float(T[0])
            res[tag]['node0_abs_rank'] = rank0
            res[tag]['mean_others'] = float(np.mean(T[1:]))
            res[tag]['std_others'] = float(np.std(T[1:], ddof=1))
            res[tag]['z_node0'] = float(z)
            print(f"  {tag:4s}: node0={T[0]:.2f} μK | |T| rank={rank0}/60 | "
                  f"others mean={np.mean(T[1:]):.2f}±{np.std(T[1:], ddof=1):.2f} | z={z:.3f}")
            # ΔE=0 組 vs 其餘
            if res[tag]['deltaE0_nodes']:
                g = np.array(res[tag]['deltaE0_nodes'])
                mask = np.zeros(60, bool); mask[g] = True
                r = np.mean(Tabs[mask]) / np.mean(Tabs[~mask])
                tt, pp = st.ttest_ind(Tabs[mask], Tabs[~mask], equal_var=False)
                res[tag]['dE0_ratio'] = float(r)
                res[tag]['dE0_p'] = float(pp)
                print(f"        ΔE=0 ({len(g)}): ratio={r:.3f} p={pp:.4f}")
    except Exception as e:
        print(f"  ⚠️ SMICA 重算失敗: {e}")

    # 儲存
    slim = {t: {k: v for k, v in res[t].items() if k not in ('adj', 'nodes', 'col')} for t in ('old', 'true')}
    with open(f'{OUT}/H02_true_orbit.json', 'w') as f:
        json.dump(slim, f, indent=2, ensure_ascii=False)
    with open(f'{OUT}/H02_true_orbit.txt', 'w') as f:
        f.write("H02 O4 true-orbit recalc (audit-verify 2026-11-05)\n")
        f.write(json.dumps(slim, indent=2, ensure_ascii=False))
    print(f"\n✅ 已存: data/H02_true_orbit.{{json,txt}}")
    return 0

if __name__ == '__main__':
    sys.exit(main())