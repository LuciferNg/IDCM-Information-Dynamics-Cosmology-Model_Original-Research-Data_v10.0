#!/usr/bin/env python3
"""
H05_true_spectrum_identity.py — 真 orbit 全譜代數身份
===================================================
H04 已確立: λ₅=(5−√17)/2 (x²−5x+2), λ_max=5 (整數), 0.6972244≈(5−√13)/2
           λ₂ PSLQ deg3 係數 10²⁹ = 假關係 (需精確化)

本 script:
  T1 sympy 精確 charpoly (60×60 整係數) → factor → 每個因式根
  T2 fallback: cluster + PSLQ (deg≤8, maxcoeff 掃描 1e8→1e14)
  T3 對照 φ 族 + Lucas + (5±√k)/2 形式 (事後, 非反解)
"""
import mpmath as mp
import numpy as np
import json
import os
import sys

mp.mp.dps = 100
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
    A = (D < thr).astype(np.int64)
    np.fill_diagonal(A, 0)
    return np.diag(A.sum(axis=1)) - A

def pslq_poly(x, deg, maxcoef):
    xs = [x ** k for k in range(deg + 1)]
    try:
        rel = mp.pslq(xs, maxcoeff=maxcoef, maxsteps=10**6)
    except Exception:
        return None
    if not rel or all(c == 0 for c in rel):
        return None
    resid = abs(sum(mp.mpf(c) * x ** k for k, c in enumerate(rel)))
    scale = max(abs(mp.mpf(c) * abs(x) ** k) for k, c in enumerate(rel) if c != 0)
    return [int(c) for c in rel], float(resid / scale) if scale > 0 else 1.0

def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 74)
    print("H05: 真 orbit (truncated dodecahedron) 全譜代數身份")
    print("=" * 74)
    L = build_L(load_nodes(f'{P4}/a5_nodes_true.txt')).astype(np.int64)
    print(f"L: {L.shape}, 整係數={np.issubdtype(L.dtype, np.integer)}, trace={int(L.trace())}")

    out = {}

    # ---------- T1: sympy 精確 charpoly ----------
    print("\n=== T1: sympy 精確 charpoly + factor ===")
    try:
        import sympy as sp
        M = sp.Matrix(L.tolist())
        x = sp.symbols('x')
        import time
        t0 = time.time()
        cp = M.charpoly(x).as_expr()
        print(f"  charpoly 計算耗時 {time.time()-t0:.1f}s, degree={sp.degree(cp, x)}")
        fac = sp.factor(cp)
        print(f"  factor = {fac}")
        out['charpoly_factor'] = str(fac)
        out['charpoly'] = str(cp)
        # 取因式
        if fac.is_Mul:
            factors = [f for f in fac.args]
        else:
            factors = [fac]
        flist = []
        for f in factors:
            base = f.as_base_exp()[0] if f.is_Pow else f
            ex = f.as_base_exp()[1] if f.is_Pow else 1
            if base.has(x):
                try:
                    d = sp.degree(base, x)
                    rts = sp.nroots(base, n=40, maxsteps=500)
                    flist.append({'factor': str(base), 'deg': int(d), 'mult': int(ex),
                                  'roots': [str(sp.re(r)) for r in rts if abs(sp.im(r)) < sp.Rational(1, 10**30)]})
                except Exception as e:
                    flist.append({'factor': str(base), 'err': str(e)})
                print(f"    因式 deg={base.as_poly(x).degree() if base.is_polynomial(x) else '?'}: {base} ^ {ex}")
        out['factors'] = flist
    except Exception as e:
        print(f"  ⚠️ charpoly 失敗: {e}")
        out['charpoly_error'] = str(e)

    # ---------- T2: cluster + PSLQ ----------
    print("\n=== T2: 譜 cluster + PSLQ (deg≤8, maxcoeff 掃描) ===")
    Lmp = mp.matrix([[mp.mpf(int(L[i, j])) for j in range(60)] for i in range(60)])
    E, _ = mp.eigsy(Lmp)
    Es = sorted([E[i] for i in range(60)])
    clusters = []
    for v in Es:
        if clusters and abs(v - clusters[-1][0]) < mp.mpf(10) ** -40:
            clusters[-1][1] += 1
        else:
            clusters.append([v, 1])
    print(f"  distinct 特徵值: {len(clusters)} 個")
    tbl = []
    for v, m in clusters:
        found = None
        for deg in range(1, 9):
            for mc in (10**6, 10**8, 10**10, 10**12, 10**14):
                r = pslq_poly(v, deg, mc)
                if r and r[1] < 1e-40 and all(abs(c) <= 10**6 for c in r[0]):
                    found = (deg, r[0], r[1])
                    break
                if r and r[1] < 1e-60:
                    found = (deg, r[0], r[1])
                    break
            if found:
                break
        desc = ''
        if found:
            coeffs = found[1]
            terms = []
            for k in range(len(coeffs) - 1, -1, -1):
                c = coeffs[k]
                if c == 0:
                    continue
                terms.append(f"{c:+d}" + ('' if k == 0 else ('x' if k == 1 else f'x^{k}')))
            desc = ' '.join(terms) + ' = 0'
        # 對照 (5−√k)/2 形式
        form = ''
        for k in range(1, 400):
            for sgn in (+1, -1):
                cand = (5 + sgn * mp.sqrt(k)) / 2
                if abs(v - cand) < mp.mpf(10) ** -35:
                    form = f"(5{sgn:+d}√{k})/2"
        tbl.append({'value': mp.nstr(v, 30), 'mult': m, 'minpoly': desc,
                    'deg': found[0] if found else None, 'form': form})
        print(f"  λ={mp.nstr(v, 22):26s} ×{m:2d}  {desc if desc else '(無 ≤8 階細係數關係)'} {form}")
    out['spectrum_clusters'] = tbl

    # ---------- T3: φ 族對照 ----------
    print("\n=== T3: φ 族對照 (λ₂ 及全譜) ===")
    phi = (1 + mp.sqrt(5)) / 2
    lam2 = clusters[1][0]
    cands = {
        'φ⁻²': phi**-2, 'φ⁻³': phi**-3, 'φ⁻⁴': phi**-4,
        '(5−√17)/2': (5 - mp.sqrt(17)) / 2, '(5−√13)/2': (5 - mp.sqrt(13)) / 2,
        '(3−√5)/2': (3 - mp.sqrt(5)) / 2, '2−φ': 2 - phi, '1/φ²·2': 2*phi**-2,
        '5−2√5': 5 - 2*mp.sqrt(5), '3−√5': 3 - mp.sqrt(5),
        '(5−√21)/2': (5 - mp.sqrt(21)) / 2, '(5−√22)/2': (5 - mp.sqrt(22)) / 2,
    }
    for nm, val in cands.items():
        rel = abs(lam2 - val) / lam2
        print(f"  λ₂ vs {nm:12s} = {mp.nstr(val, 18):22s} rel={float(rel):.3e} {'✅' if float(rel) < 1e-30 else ''}")

    with open(f'{OUT}/H05_spectrum_identity.json', 'w') as f:
        json.dump(out, f, indent=2, ensure_ascii=False)
    print(f"\n✅ 已存: data/H05_spectrum_identity.json")
    return 0

if __name__ == '__main__':
    sys.exit(main())