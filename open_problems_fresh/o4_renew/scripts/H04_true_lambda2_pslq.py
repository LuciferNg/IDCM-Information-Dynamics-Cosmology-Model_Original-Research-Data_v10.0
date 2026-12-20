#!/usr/bin/env python3
"""
H04_true_lambda2_pslq.py — 真 orbit λ₂ 代數身份 (PSLQ 精確)
===========================================================
Laplacian 係整係數矩陣 ⟹ 全部特徵值係代數整數 ⟹ 必有 minimal polynomial。
sympy nsimplify/minpoly 對 float 失敗 ≠ 唔係代數數。
本 script 用 mpmath.pslq (dps=120) 搵精確整係數關係, 再 sympy 驗證根。

同時對 λ_max=5.0 (疑似精確整數) 及 λ=0.438447187 做同樣鑑定。
"""
import mpmath as mp
import numpy as np
import json
import os

mp.mp.dps = 120
BASE = '/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat'
P4 = f'{BASE}/main_problems/p4_cmb_cold_spot/data'
OUT = f'{BASE}/open_problems_fresh/o4_renew/data'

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

def build_L(nodes, thr=26.2):
    r = np.radians(nodes[:, 0]); d = np.radians(nodes[:, 1])
    V = np.column_stack([np.cos(d)*np.cos(r), np.cos(d)*np.sin(r), np.sin(d)])
    D = np.degrees(np.arccos(np.clip(V @ V.T, -1, 1)))
    np.fill_diagonal(D, 999.0)
    A = (D < thr).astype(float)
    np.fill_diagonal(A, 0.0)
    return np.diag(A.sum(axis=1)) - A

def pslq_minpoly(x, maxdeg=12, maxcoef=10**30):
    """搵 c_0 + c_1 x + ... + c_d x^d = 0 (整係數, c_d != 0)"""
    x = mp.mpf(x)
    for deg in range(1, maxdeg + 1):
        vec = [x ** k for k in range(deg + 1)]
        try:
            rel = mp.pslq(vec, maxcoeff=maxcoef, maxsteps=10**6)
        except Exception:
            rel = None
        if rel and any(c != 0 for c in rel):
            # 驗證精度
            resid = abs(sum(mp.mpf(c) * x ** k for k, c in enumerate(rel)))
            scale = max(abs(mp.mpf(c) * abs(x) ** k) for k, c in enumerate(rel))
            rel_err = float(resid / scale) if scale > 0 else 1.0
            if rel_err < mp.mpf(10) ** (-(mp.mp.dps - 25)):
                return deg, [int(c) for c in rel], rel_err
    return None, None, None

def poly_str(coeffs):
    terms = []
    for k in range(len(coeffs) - 1, -1, -1):
        c = coeffs[k]
        if c == 0:
            continue
        if k == 0:
            terms.append(f"{c:+d}")
        elif k == 1:
            terms.append(f"{c:+d}x")
        else:
            terms.append(f"{c:+d}x^{k}")
    return " ".join(terms)

def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 74)
    print("H04: 真 orbit 譜 代數身份 (PSLQ dps=120)")
    print("=" * 74)
    L = build_L(load_nodes(f'{P4}/a5_nodes_true.txt'))
    ev = np.sort(np.linalg.eigvalsh(L))
    head10 = [round(float(x), 12) for x in ev[:10]]
    tail3 = [round(float(x), 12) for x in ev[-3:]]
    print("\n譜頭 10:", head10)
    print("譜尾 3 :", tail3)

    # 高精度特徵值 (mpmath eigsy on 60x60)
    print("\n計 mpmath 高精度譜 (dps=120, 60x60)…")
    Lmp = mp.matrix([[mp.mpf(int(round(L[i, j]))) for j in range(60)] for i in range(60)])
    E, _ = mp.eigsy(Lmp)
    Es = sorted([E[i] for i in range(60)])

    targets = [('λ₂', 1), ('λ₃(同值)', 2), ('λ₅', 4), ('λ_max', 59)]
    results = {}
    for name, idx in targets:
        x = Es[idx]
        print(f"\n--- {name} ---")
        print(f"  值 (40 dps) = {mp.nstr(x, 40)}")
        deg, coeffs, err = pslq_minpoly(x, maxdeg=10)
        if coeffs:
            print(f"  ✅ PSLQ 找到 deg={deg} 整係數關係 (rel_err={err:.2e})")
            print(f"     {poly_str(coeffs)} = 0")
            results[name] = {'value': mp.nstr(x, 40), 'minpoly_deg': deg,
                             'minpoly': poly_str(coeffs), 'coeffs': coeffs,
                             'rel_err': float(f'{err:.3e}')}
            # sympy 驗證係唔係真根
            try:
                import sympy as sp
                xs = sp.symbols('x')
                expr = sum(c * xs ** k for k, c in enumerate(coeffs))
                f = sp.factor(expr)
                print(f"     factor: {f}")
                roots = sp.nroots(expr, n=30, maxsteps=200)
                dmin = min(abs(complex(r) - complex(mp.nstr(x, 30))) for r in roots)
                print(f"     最小根距 = {dmin:.3e} {'✅ 精確根' if dmin < 1e-20 else '⚠️'}")
                results[name]['factor'] = str(f)
                results[name]['root_dist'] = float(f'{dmin:.3e}')
            except Exception as e:
                print(f"     ⚠️ sympy 驗證: {e}")
        else:
            print(f"  🔴 PSLQ deg≤10 無整係數關係 ⟹ 高階代數數 (deg>10), 無低階封閉式")
            results[name] = {'value': mp.nstr(x, 40), 'minpoly_deg': None}

    # φ 對照
    phi = (1 + mp.sqrt(5)) / 2
    print("\n=== φ 族對照 (事後) ===")
    lam2 = Es[1]
    for nm, val in [('φ⁻²', phi**-2), ('φ⁻⁴', phi**-4), ('1/(2+φ)', 1/(2+phi)),
                    ('(2−φ)/2', (2 - phi)/2), ('1/φ³+1/φ⁶', phi**-3 + phi**-6),
                    ('φ⁻²/2', phi**-2/2), ('φ⁻⁵·5', 5*phi**-5)]:
        rel = abs(lam2 - val) / lam2
        print(f"  {nm:12s} = {mp.nstr(val, 18):22s} rel={float(rel):.3e} {'✅' if float(rel) < 1e-20 else ''}")

    with open(f'{OUT}/H04_lambda2_pslq.json', 'w') as f:
        json.dump({'targets': results,
                   'spectrum_head': [mp.nstr(x, 30) for x in Es[:12]],
                   'spectrum_tail': [mp.nstr(x, 30) for x in Es[-4:]],
                   'dps': mp.mp.dps}, f, indent=2, ensure_ascii=False)
    print(f"\n✅ 已存: data/H04_lambda2_pslq.json")
    return 0

if __name__ == '__main__':
    raise SystemExit(main())