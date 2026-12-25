#!/usr/bin/env python3
"""
H15_a5_orbit_lambda2_scan.py — O4-14 攻堅 (2026-12-26)
=====================================================
O4-14: 「IDCM 為何揀 RID？」原狀態 🔴（零結構論證；文獻只記『用戶裁定 = RID + 手性偏轉』）。

本 script 換一個可算嘅問題：**在全部 A₅-不變 60 節點 4-regular 圖族中，
λ₂ = φ⁻² 係普遍定稀有？** 若稀有/唯一，則「λ₂ = φ⁻²」本身就係揀圖準則。

做法：
  1. 由 A₅ 群（H09 同一 60 元素矩陣閉包）作用於隨機 seed（S² 上均勻 + 有理方向）→ orbit
  2. 每個 orbit 取 60 個相異點，用最近鄰閾值建圖；只保留 degree 4 / 120 邊者
  3. 精確整數 Laplacian → λ₂（浮點 60×60 eigvalsh）
  4. 統計 λ₂ 分佈，量 |λ₂ − φ⁻²| < 1e-9 命中率
  5. 對照：RID 正典 λ₂
"""
import numpy as np
import math, json, os

BASE = '/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat'
P4 = f'{BASE}/main_problems/p4_cmb_cold_spot/data'
OUT = f'{BASE}/open_problems_fresh/o4_renew/data'
PHI = (1 + 5 ** 0.5) / 2
PHI_INV2 = (3 - 5 ** 0.5) / 2
NSEED = 2000

def rot_axis(axis, deg):
    a = np.array(axis, float); a /= np.linalg.norm(a)
    t = math.radians(deg); c, s = math.cos(t), math.sin(t)
    x, y, z = a
    return np.array([
        [c + x*x*(1-c), x*y*(1-c) - z*s, x*z*(1-c) + y*s],
        [y*x*(1-c) + z*s, c + y*y*(1-c), y*z*(1-c) - x*s],
        [z*x*(1-c) - y*s, z*y*(1-c) + x*s, c + z*z*(1-c)],
    ])

def build_a5():
    g5 = rot_axis([0, 1, PHI], 72.0)
    g3 = rot_axis([1, 1, 1], 120.0)
    def key(M): return tuple(np.round(M.flatten(), 8))
    seen = {key(np.eye(3)): np.eye(3)}
    frontier = [np.eye(3)]
    while frontier and len(seen) < 200:
        nxt = []
        for M in frontier:
            for G in (g5, g3):
                N = M @ G
                k = key(N)
                if k not in seen:
                    seen[k] = N; nxt.append(N)
        frontier = nxt
    return list(seen.values())

def orbit(G, seed):
    pts = []
    for R in G:
        p = R @ seed
        p = p / np.linalg.norm(p)
        if not any(np.linalg.norm(p - q) < 1e-7 for q in pts):
            pts.append(p)
    return np.array(pts) if len(pts) == 60 else None

def lap_l2(X):
    D = np.degrees(np.arccos(np.clip(X @ X.T, -1, 1)))
    np.fill_diagonal(D, 999.0)
    nn = D.min(axis=1)
    thr = nn.max() * 1.01
    A = (D < thr)
    deg = A.sum(axis=1)
    if len(set(deg.tolist())) != 1 or deg[0] != 4:
        return None, int(A.sum() // 2), sorted(set(deg.tolist()))
    L = np.diag(deg.astype(float)) - A.astype(float)
    w = np.linalg.eigvalsh(L)
    return w[1], int(A.sum() // 2), [4]

def load_rid():
    rows = []
    for ln in open(f'{P4}/a5_nodes.txt', encoding='utf-8'):
        s = ln.strip()
        if not s or s.startswith('#'):
            continue
        a = s.replace(',', ' ').split()
        ra, dec = np.radians(float(a[0])), np.radians(float(a[1]))
        rows.append([np.cos(dec)*np.cos(ra), np.cos(dec)*np.sin(ra), np.sin(dec)])
    X = np.array(rows)
    return X / np.linalg.norm(X, axis=1, keepdims=True)

def main():
    print("=" * 74)
    print(f"H15: A5-orbit 4-regular 掃描 (N={NSEED} seeds)")
    print("=" * 74)
    G = build_a5()
    print(f"A5 群: |G| = {len(G)}")
    rid = load_rid()
    l2_rid, e_rid, d_rid = lap_l2(rid)
    print(f"RID 正典: λ₂ = {l2_rid:.15f}  edges={e_rid}  degree={d_rid}")

    rng = np.random.default_rng(20261226)
    vals, valid, deg4 = [], 0, 0
    hits = 0
    tried = 0
    d4_samples = []          # (seed, spectrum) 供 O4-19 同構比對
    while tried < NSEED and valid < 800:
        tried += 1
        v = rng.normal(size=3)
        v /= np.linalg.norm(v)
        X = orbit(G, v)
        if X is None:
            continue
        valid += 1
        l2, ne, dg = lap_l2(X)
        if l2 is None:
            continue
        deg4 += 1
        vals.append(l2)
        Dm = np.degrees(np.arccos(np.clip(X @ X.T, -1, 1)))
        np.fill_diagonal(Dm, 999.0)
        Am = (Dm < Dm.min(axis=1).max() * 1.01)
        dg = Am.sum(axis=1).astype(float)
        Lm = np.diag(dg) - Am.astype(float)
        spec = np.linalg.eigvalsh(Lm)
        d4_samples.append({'seed': [float(t) for t in v], 'spectrum': [float(t) for t in spec]})
        if abs(l2 - PHI_INV2) < 1e-9:
            hits += 1
    arr = np.array(vals)
    print(f"\norbit 生成成功: {valid} / {tried}")
    print(f"其中 degree-4 (120 邊): {deg4}")
    if deg4:
        print(f"λ₂ 分佈: mean={arr.mean():.6f} std={arr.std():.6f} min={arr.min():.6f} max={arr.max():.6f}")
        print(f"percentiles 1/5/50/95/99: {np.percentile(arr,[1,5,50,95,99]).round(5).tolist()}")
        print(f"|λ₂ − φ⁻²| < 1e-9 命中: {hits} / {deg4}  ({hits/max(deg4,1)*100:.2f}%)")
        print(f"RID λ₂ 百分位 = {(arr < l2_rid).mean()*100:.2f}%")
        print(f"RID z-score = {(l2_rid - arr.mean())/arr.std():.2f}" if arr.std() > 0 else "")
    # 另：random seed 生成嘅 orbit 多數唔係 degree 4（因 seed 在一般位置 → 距離殼不規則）
    print("\n註：一般位置 seed 會令最近鄰閾值下 degree 不規則（唔係 uniform polyhedron），")
    print("    故 degree-4 命中者本身已屬「似 Archimedean」子族，比例可作稀有度量。")

    out = {'n_seeds': NSEED, 'orbit_ok': valid, 'degree4': deg4,
           'phi_inv2': PHI_INV2, 'rid_lambda2': float(l2_rid),
           'hits_1e-9': hits,
           'mean': float(arr.mean()) if deg4 else None,
           'std': float(arr.std()) if deg4 else None,
           'min': float(arr.min()) if deg4 else None,
           'max': float(arr.max()) if deg4 else None,
           'd4_spectra': d4_samples}
    with open(f'{OUT}/H15_a5_orbit_scan.json', 'w') as f:
        json.dump(out, f, indent=2, ensure_ascii=False)
    print(f"\n✅ 已存 data/H15_a5_orbit_scan.json")
    return 0

if __name__ == '__main__':
    raise SystemExit(main())