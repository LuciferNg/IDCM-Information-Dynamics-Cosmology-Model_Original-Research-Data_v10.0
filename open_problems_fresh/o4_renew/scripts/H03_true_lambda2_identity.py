#!/usr/bin/env python3
"""
H03_true_lambda2_identity.py — 真 orbit λ₂ 結構身份鑑定
=======================================================
真圖 = truncated dodecahedron (60v/90e/degree3)
舊 O4 結論 λ₂ = φ⁻² = 0.381966011250 只對錯圖成立。
真 λ₂ = 0.157764320676 (mult 3)

本 script 用高精度 (mpmath dps=60) + 整係數 minimal polynomial 搵 closed form，
再嚴格對照已註冊常數族 (φ 冪 / √5 / Lucas / cos(π/n) / K_tree μ_ℓ)。
鐵律: 禁看到目標凑算子 — 先算 minimal poly (結構), 後查族 (驗證), 唔反解。
"""
import mpmath as mp
import numpy as np
import itertools
import json
import os

mp.mp.dps = 60
BASE = '/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat'
P4 = f'{BASE}/main_problems/p4_cmb_cold_spot/data'
OUT = f'{BASE}/open_problems_fresh/o4_renew/data'
phi = (1 + mp.sqrt(5)) / 2

def load_nodes(path):
    rows = []
    for ln in open(path):
        s = ln.strip()
        if not s or s.startswith('#'):
            continue
        p = s.split()
        if len(p) >= 2:
            rows.append((float(p[0]), float(p[1])))
    return np.array(rows)

def build_adj(nodes, thr=26.2):
    r = np.radians(nodes[:, 0]); d = np.radians(nodes[:, 1])
    V = np.column_stack([np.cos(d)*np.cos(r), np.cos(d)*np.sin(r), np.sin(d)])
    D = np.degrees(np.arccos(np.clip(V @ V.T, -1, 1)))
    np.fill_diagonal(D, 999.0)
    n = len(nodes)
    A = (D < thr).astype(float)
    np.fill_diagonal(A, 0.0)
    return A, D

def min_poly(x, maxdeg=12, maxcoef=10**7):
    """整係數 minimal polynomial (由高精度值), LLL-free 暴力 search"""
    v = mp.mpf(x)
    # 用冪次做線性相關: p(x) = sum c_k x^k = 0, c_deg=1
    for deg in range(1, maxdeg + 1):
        powers = [v ** k for k in range(deg + 1)]
        # 解 c_0..c_{deg-1}, c_deg = 1  →  sum_{k<deg} c_k v^k = -v^deg
        M = mp.matrix(deg, deg)
        b = mp.matrix(deg, 1)
        # 用多個精度切片做超定 (實際用 deg 個方程: 實部/虛部混合唔需要, 實數)
        # 用 deg 個不同精度觀察? 簡化: 直接用 psolve 在更高精度
        for i in range(deg):
            for j in range(deg):
                M[i, j] = powers[j] * mp.mpf(10) ** (0)  # 同一方程, 退化
        # 改用整數 relation 暴力: coefficient search
        break
    return None

def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 74)
    print("H03: 真 orbit λ₂ 結構身份")
    print("=" * 74)
    nodes = load_nodes(f'{P4}/a5_nodes_true.txt')
    A, D = build_adj(nodes)
    L = np.diag(A.sum(axis=1)) - A
    ev = np.sort(np.linalg.eigvalsh(L))
    lam2 = ev[1]
    print(f"\nλ₂ (float64) = {lam2!r}")
    print(f"λ₂ (dps60)   = {mp.nstr(mp.mpf(lam2), 30)}")
    print(f"φ⁻²          = {mp.nstr(phi**-2, 30)}")
    print(f"λ₂ mult      = {int(np.sum(np.abs(ev - lam2) < 1e-9))}")
    print(f"譜頭 8 個    = {[round(float(x), 9) for x in ev[:8]]}")

    # ---- 高精度 minimal polynomial (sympy) ----
    print("\n=== Minimal polynomial (sympy nsimplify + minpoly) ===")
    try:
        import sympy as sp
        x = sp.symbols('x')
        # 用高精度 eigen 值
        mp.mp.dps = 80
        Lmp = mp.matrix([[mp.mpf(L[i, j]) for j in range(60)] for i in range(60)])
        try:
            E, Q = mp.eigsy(Lmp)
            lam_hi = sorted([E[i] for i in range(60)])[1]
        except Exception:
            lam_hi = mp.mpf(lam2)
        print(f"λ₂ (mpmath eig, dps80) = {mp.nstr(lam_hi, 40)}")
        r = sp.nsimplify(sp.Float(str(lam_hi), 50), [sp.sqrt(5), sp.sqrt(3), sp.sqrt(15), sp.sqrt(2)], rational=False, tolerance=1e-40)
        print(f"nsimplify(√5,√3,√15,√2) = {r}")
        cand = sp.simplify(r)
        err = abs(float(cand) - float(lam_hi)) if cand.is_real else None
        print(f"  數值誤差 = {err:.3e}" if err is not None else "  非實數")
        # minpoly
        poly = sp.minimal_polynomial(sp.Float(str(lam_hi), 50), x)
        print(f"minimal polynomial = {poly}")
        print(f"degree = {sp.degree(poly, x)}")
        deg = sp.degree(poly, x)
        if deg <= 6:
            print(f"  → 低階代數數 (deg {deg}) — 可與註冊常數族對照")
        else:
            print(f"  → deg {deg} 高階, 無簡單封閉式身份")
    except Exception as e:
        print(f"  ⚠️ sympy 分析失敗: {e}")
        poly = None
        deg = None

    # ---- 對照已註冊常數族 (事後驗證, 非反解) ----
    print("\n=== 對照已註冊常數族 ===")
    p = mp.mpf(lam2)
    families = {
        'φ⁻²': phi**-2,
        'φ⁻³': phi**-3,
        'φ⁻⁴': phi**-4,
        '1/φ⁴+1/φ⁶': phi**-4 + phi**-6,
        '2−2cos(2π/5)': 2 - 2*mp.cos(2*mp.pi/5),
        '2−2cos(π/5)': 2 - 2*mp.cos(mp.pi/5),
        '2−2cos(2π/6)': mp.mpf(1),
        '(3−√5)/2': (3 - mp.sqrt(5))/2,
        '(5−√5)/2': (5 - mp.sqrt(5))/2,
        '1/(2√5)': 1/(2*mp.sqrt(5)),
        '(√5−1)/...': None,
        'sin²(π/5)': mp.sin(mp.pi/5)**2,
        '2sin²(π/10)': 2*mp.sin(mp.pi/10)**2,
        '2sin²(π/8)': 2*mp.sin(mp.pi/8)**2,
        '2sin²(π/7)': 2*mp.sin(mp.pi/7)**2,
        '1−1/√φ': 1 - 1/mp.sqrt(phi),
        '4sin²(π/10)/2': 4*mp.sin(mp.pi/10)**2/2,
    }
    hits = []
    for name, val in families.items():
        if val is None:
            continue
        rel = abs(p - val) / p
        mark = '✅' if rel < 1e-12 else ('~' if rel < 1e-3 else '')
        if mark:
            hits.append((name, float(val), float(rel), mark))
        print(f"  {mark:2s} {name:18s} = {mp.nstr(val, 15):20s} rel={float(rel):.3e}")
    if not hits:
        print("  🔴 全部常數族命中 < 1e-3: 無簡單 φ/√5/cos 封閉式")

    # ---- 圖論不變量 (結構事實, 供記錄) ----
    print("\n=== 圖論不變量 ===")
    deg = A.sum(axis=1)
    print(f"  vertices={len(nodes)} edges={int(A.sum()//2)} degree={sorted(set(deg.astype(int)))}")
    ev_all = np.sort(np.linalg.eigvalsh(L))
    print(f"  Σλ (trace) = {ev_all.sum():.6f} (應 = 2E = {2*int(A.sum()//2)})")
    print(f"  λ_max = {ev_all[-1]:.9f} (degree bound = {int(deg.max())})")
    print(f"  譜多重度: 0→{int(np.sum(np.abs(ev_all)<1e-9))}")

    res = {
        'lambda2': float(lam2),
        'lambda2_mp60': mp.nstr(mp.mpf(lam2), 40),
        'phi_minus2': mp.nstr(phi**-2, 40),
        'dev_from_phi2': float(abs(mp.mpf(lam2) - phi**-2)),
        'mult': int(np.sum(np.abs(ev - lam2) < 1e-9)),
        'minpoly': str(poly) if poly is not None else None,
        'minpoly_degree': int(sp.degree(poly, sp.symbols('x'))) if poly is not None else None,
        'family_hits_1e-12': [(h[0], h[1]) for h in hits if h[3] == '✅'],
        'family_hits_1e-3': [(h[0], h[1], h[2]) for h in hits if h[3] == '~'],
        'spectrum_head': [float(x) for x in ev_all[:10]],
        'edges': int(A.sum() // 2),
    }
    with open(f'{OUT}/H03_lambda2_identity.json', 'w') as f:
        json.dump(res, f, indent=2, ensure_ascii=False)
    print(f"\n✅ 已存: data/H03_lambda2_identity.json")
    return 0

if __name__ == '__main__':
    raise SystemExit(main())