#!/usr/bin/env python3
"""
H11_orbit_identity_orientation_free.py
======================================
O1 回執 (2026-12-25 20:03) 稱「a5_nodes_true 亦係精確 A5 orbit (|G|=60, 傳遞 60/60)」,
與本 O H09 之「a5_nodes_true 不是任何 A5 orbit (偏差 21.4036°)」矛盾。

H09 只測「同一個 A5 orientation」(a5_nodes 所屬群 G)。
本 script 做 orientation-free 測試: 求 X 自身嘅 SO(3) 旋轉對稱群 G_X = {R: R·X = X},
判定 |G_X| 是否 = 60 (A5) —— 若是, X 就係「某個 A5 嘅 orbit」(orientation 自由)。
同時測 a5_nodes (RID, 對照組, 應 |G_X| ≥ 60).
"""
import numpy as np
import json, os, itertools
from math import degrees

BASE = '/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat'
P4 = f'{BASE}/main_problems/p4_cmb_cold_spot/data'
OUT = f'{BASE}/open_problems_fresh/o4_renew/data'

def load(nm):
    rows = []
    for ln in open(f'{P4}/{nm}', encoding='utf-8'):
        s = ln.strip()
        if not s or s.startswith('#'):
            continue
        a = s.replace(',', ' ').split()
        ra, dec = np.radians(float(a[0])), np.radians(float(a[1]))
        rows.append([np.cos(dec)*np.cos(ra), np.cos(dec)*np.sin(ra), np.sin(dec)])
    X = np.array(rows)
    return X / np.linalg.norm(X, axis=1, keepdims=True)

def angle_matrix(X):
    D = np.degrees(np.arccos(np.clip(X @ X.T, -1, 1)))
    np.fill_diagonal(D, 0.0)
    return D

def _frame(v1, v2):
    e1 = v1 / np.linalg.norm(v1)
    w = v2 - np.dot(v2, e1) * e1
    e2 = w / np.linalg.norm(w)
    e3 = np.cross(e1, e2)
    return np.column_stack([e1, e2, e3])

def find_rot_symmetries(X, tol_deg=1e-3):
    """G_X = {R in SO(3): R·X = X}. 用正交 frame (a -> ap, b -> bp), b 揀非對徑點。"""
    D = angle_matrix(X)
    a = 0
    # b: 揀距 a 最接近 90° 嘅點 (frame 最穩)
    b = int(np.argmin(np.abs(D[a] - 90.0)))
    print(f"  frame: a={a} b={b}  |a-b|={D[a,b]:.4f}°")
    F0 = _frame(X[a], X[b])
    syms = []
    for ap in range(60):
        for bp in range(60):
            if ap == bp:
                continue
            if abs(D[ap, bp] - D[a, b]) > 1e-2:
                continue
            Fp = _frame(X[ap], X[bp])
            R = Fp @ F0.T
            if np.linalg.det(R) <= 0:
                continue
            Y = X @ R.T
            dev = np.degrees(np.arccos(np.clip(Y @ X.T, -1, 1))).min(axis=1).max()
            if dev < tol_deg:
                syms.append(R)
    uniq = []
    for R in syms:
        if not any(np.allclose(R, S, atol=1e-5) for S in uniq):
            uniq.append(R)
    return uniq

def main():
    print("=" * 74)
    print("H11: orientation-free 對稱群測試")
    print("=" * 74)
    out = {}
    for nm, label in (('a5_nodes.txt', 'RID (正典)'), ('a5_nodes_true.txt', 'truncated-dodec 候選')):
        X = load(nm)
        print(f"\n--- {nm} ({label}) ---")
        D = angle_matrix(X)
        # row multiset 檢查 (vertex-transitive 必要條件)
        r0 = np.round(np.sort(D[0]), 3)
        same = all(np.allclose(np.round(np.sort(D[i]), 3), r0, atol=1e-3) for i in range(60))
        print(f"  row 距離 multiset 全同: {'✅' if same else '❌'}")
        vals, cnts = np.unique(np.round(D[0][D[0] > 0], 3), return_counts=True)
        print(f"  row 0 距離分組 (前 8): {list(zip(vals.tolist(), cnts.tolist()))[:8]}")
        syms = find_rot_symmetries(X)
        print(f"  |G_X| (旋轉對稱元素) = {len(syms)}")
        # 分類
        orders = {}
        for R in syms:
            tr = np.trace(R)
            ang = round(degrees(np.arccos(np.clip((tr - 1) / 2, -1, 1))), 1)
            orders[ang] = orders.get(ang, 0) + 1
        print(f"  旋轉角分佈: {orders}")
        out[nm] = {'n_sym': len(syms), 'angles': orders, 'row_multiset_same': bool(same),
                   'row0_groups': [[float(v), int(c)] for v, c in zip(vals[:12], cnts[:12])]}
        # 判定
        if len(syms) >= 60:
            print("  ⟹ ✅ 有 60 階旋轉對稱群 = 某個 A5 orientation 嘅 orbit (orientation 自由)")
        elif len(syms) > 1:
            print(f"  ⟹ 對稱群只有 {len(syms)} 階 — 非 A5 orbit")
        else:
            print("  ⟹ 只有 identity — 無 A5 orbit 對稱")

    print("\n=== 判定 ===")
    print(f"  a5_nodes: {out['a5_nodes.txt']['n_sym']} 階 ; a5_nodes_true: {out['a5_nodes_true.txt']['n_sym']} 階")
    with open(f'{OUT}/H11_orbit_orientation_free.json', 'w') as f:
        json.dump(out, f, indent=2, ensure_ascii=False)
    print("✅ 已存 data/H11_orbit_orientation_free.json")
    return 0

if __name__ == '__main__':
    raise SystemExit(main())