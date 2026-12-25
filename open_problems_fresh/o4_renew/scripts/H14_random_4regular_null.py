#!/usr/bin/env python3
"""
H14_random_4regular_null.py — O4-7 攻堅 (2026-12-26)
===================================================
原開放問題：O4-7 「隨機 4-regular 圖對照未做（現有對照係唔連通圖）」。

做法：configuration model 生成 60 節點 4-regular 隨機圖（連通者才計），
      N 次 Monte-Carlo，求 λ₂ 分佈，量 RID 實測 λ₂ = φ⁻² = 0.381966 之位置/尾概率。
同時報：random 圖 λ₂ vs φ⁻² 之距離，以及「|λ₂−φ⁻²|<1e-6」命中率（0 期望）。
"""
import numpy as np
import json, sys

BASE = '/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat'
P4 = f'{BASE}/main_problems/p4_cmb_cold_spot/data'
OUT = f'{BASE}/open_problems_fresh/o4_renew/data'
N = 10000
PHI2INV = (3 - 5 ** 0.5) / 2      # φ⁻² = 0.3819660112501051

def load_adj(nm='a5_nodes.txt'):
    rows = []
    for ln in open(f'{P4}/{nm}', encoding='utf-8'):
        s = ln.strip()
        if not s or s.startswith('#'):
            continue
        a = s.replace(',', ' ').split()
        ra, dec = np.radians(float(a[0])), np.radians(float(a[1]))
        rows.append([np.cos(dec)*np.cos(ra), np.cos(dec)*np.sin(ra), np.sin(dec)])
    X = np.array(rows)
    X /= np.linalg.norm(X, axis=1, keepdims=True)
    D = np.degrees(np.arccos(np.clip(X @ X.T, -1, 1)))
    np.fill_diagonal(D, 999.0)
    thr = D.min(axis=1).max() * 1.01
    return (D < thr)

def random_4regular(n=60, d=4, rng=None):
    """configuration model + 去自環/重邊重試；返回 bool adjacency 或 None"""
    stubs = np.repeat(np.arange(n), d)
    rng.shuffle(stubs)
    A = np.zeros((n, n), dtype=bool)
    ok = True
    for i in range(0, len(stubs), 2):
        a, b = stubs[i], stubs[i + 1]
        if a == b or A[a, b]:
            ok = False
            break
        A[a, b] = A[b, a] = True
    return A if ok else None

def lap_lambda2(A):
    """第二小 Laplacian 特徵值（+ 連通性）"""
    deg = A.sum(axis=1).astype(float)
    L = np.diag(deg) - A.astype(float)
    w = np.linalg.eigvalsh(L)
    if w[1] < 1e-9:                      # 唔連通
        return None
    return w[1]

def main():
    print("=" * 74)
    print(f"H14: 隨機 4-regular null test (N={N})")
    print("=" * 74)
    rng = np.random.default_rng(20261226)
    A_rid = load_adj()
    lam2_rid = lap_lambda2(A_rid)
    print(f"\nRID 實測: λ₂ = {lam2_rid:.15f}  (φ⁻² = {PHI2INV:.15f}, 差 {abs(lam2_rid-PHI2INV):.2e})")

    vals, tries = [], 0
    while len(vals) < N and tries < N * 20:
        tries += 1
        A = random_4regular(rng=rng)
        if A is None:
            continue
        A2 = A.copy()
        # 連通性檢查（快速 BFS）
        seen = np.zeros(60, bool); stack = [0]; seen[0] = True
        while stack:
            u = stack.pop()
            for v in np.where(A2[u])[0]:
                if not seen[v]:
                    seen[v] = True; stack.append(v)
        if not seen.all():
            continue
        l2 = lap_lambda2(A2)
        if l2 is not None:
            vals.append(l2)
    arr = np.array(vals)
    print(f"\n有效樣本: {len(arr)} / {N}   (tries {tries})")
    print(f"λ₂ 分佈: mean={arr.mean():.6f} std={arr.std():.6f} "
          f"min={arr.min():.6f} max={arr.max():.6f}")
    q = np.percentile(arr, [1, 5, 50, 95, 99])
    print(f"percentiles 1/5/50/95/99: {q.round(5).tolist()}")
    # 位置
    pct = (arr < lam2_rid).mean() * 100
    print(f"\nRID λ₂ = {lam2_rid:.6f} 在隨機分佈之百分位 = {pct:.2f}%")
    print(f"  ⟹ {'RID λ₂ 係低端（強社群結構）' if pct < 5 else 'RID λ₂ 落於隨機範圍內'}")
    # 精確巧合
    hits = int((np.abs(arr - PHI2INV) < 1e-6).sum())
    print(f"|λ₂ − φ⁻²| < 1e-6 命中: {hits} / {len(arr)}")
    # z-score
    z = (lam2_rid - arr.mean()) / arr.std()
    print(f"RID λ₂ 之 z-score = {z:.2f}")
    # 隨機圖 λ₂ 可唔可能等於 (3−√5)/2？代數論：隨機整數矩陣譜為代數整數，
    # 但 (3−√5)/2 之共軛 (3+√5)/2 必須同時出現 ⟹ 需 trace/charpoly 因式匹配
    print("\n代數判準：若 λ = (3−√5)/2 為譜成員，則其共軛 (3+√5)/2 = 2.618 必亦為譜成員（整係數 charpoly）")
    conj = (3 + 5 ** 0.5) / 2
    rng_has = []
    cnt = 0
    for _ in range(200):
        A = random_4regular(rng=rng)
        if A is None:
            continue
        deg = A.sum(axis=1).astype(float)
        L = np.diag(deg) - A.astype(float)
        w = np.linalg.eigvalsh(L)
        if abs(w[1]) < 1e-9:
            continue
        if np.abs(w - conj).min() < 1e-6:
            cnt += 1
    print(f"  200 個隨機圖中含共軛 2.618 者: {cnt}")

    out = {'N': len(arr), 'rid_lambda2': float(lam2_rid), 'phi_inv2': PHI2INV,
           'mean': float(arr.mean()), 'std': float(arr.std()),
           'min': float(arr.min()), 'max': float(arr.max()),
           'percentiles': {str(p): float(v) for p, v in zip([1, 5, 50, 95, 99], q)},
           'rid_percentile': float(pct), 'z': float(z),
           'exact_hits_1e-6': hits, 'conj_2618_in_200': cnt}
    with open(f'{OUT}/H14_random_4regular_null.json', 'w') as f:
        json.dump(out, f, indent=2, ensure_ascii=False)
    print(f"\n✅ 已存 data/H14_random_4regular_null.json")
    return 0

if __name__ == '__main__':
    raise SystemExit(main())