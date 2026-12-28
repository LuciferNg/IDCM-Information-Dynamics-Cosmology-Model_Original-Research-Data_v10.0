#!/usr/bin/env python3
"""O224 scripts/26_sq3_lp_bound.py (round 10, SQ3, 2026-12-28).

LP relaxation of the gauge-reduced SQ3 system (scripts/25): is there a useful
relaxation bound at all?

Encoding: the 960 constraints of the reduced 599-variable system are XORs over
support <= 4; each is written as a parity constraint on (support variables + the
violation variable v_i) with right-hand side r.  A parity constraint over n <= 5
binary variables has the "parity polytope" convex hull described by the subset
inequalities  sum_{i in S} y_i - sum_{i not in S} y_i <= max over parity-r
vertices  (enumerated exactly for n = 2..5).  LP: min sum(v).

Claim (pre-registered): the LP is feasible and its optimum is recorded; if the
optimum is far below the CP-SAT dual bound (70, docs/14), the parity-polytope
relaxation is vacuous and the CP-SAT bound comes from Boolean reasoning, not
from the LP.
Outputs: logs/26_sq3_lp_bound.out, data/26_sq3_lp_bound.json.
"""
import importlib.util
import json
import os
import time

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import csr_matrix

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
spec = importlib.util.spec_from_file_location('s25', os.path.join(HERE, '25_sq3_gauge_reduction.py'))
s25 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s25)


def reduced_system():
    eqs, N = s25.build_eqs()
    rows = [((1 << a) | (1 << b) | (1 << c) | (1 << d), r) for a, b, c, d, r in eqs]
    basis = {}
    for mm, r in rows:
        while mm:
            p = mm.bit_length() - 1
            if p in basis:
                bm, br = basis[p]
                mm ^= bm
                r ^= br
            else:
                basis[p] = (mm, r)
                break
    pivots = sorted(basis.keys())
    freep = [c for c in range(N) if c not in basis]
    null = {}
    for f in freep:
        x = (1 << f)
        for p in pivots:
            if (x & (basis[p][0] ^ (1 << p))).bit_count() & 1:
                x |= (1 << p)
        null[f] = x
    Vp = {}
    for p in pivots:
        v = (1 << p)
        for f in freep:
            if (v >> f) & 1:
                v ^= null[f]
        Vp[p] = v
    zcol = [0] * N
    for i, p in enumerate(pivots):
        v = Vp[p]
        while v:
            lb = v & -v
            j = lb.bit_length() - 1
            zcol[j] |= (1 << i)
            v ^= lb
    red = [(zcol[a] ^ zcol[b] ^ zcol[c] ^ zcol[d], r) for a, b, c, d, r in eqs]
    return red, len(pivots)


def main():
    red, rank = reduced_system()
    M = len(red)
    maxv = {}
    for n in range(2, 6):
        for r in (0, 1):
            verts = [[(m >> i) & 1 for i in range(n)] for m in range(1 << n) if bin(m).count('1') % 2 == r]
            arr = {}
            for mask in range(1 << n):
                arr[mask] = max(sum((1 if (mask >> i) & 1 else -1) * v[i] for i in range(n)) for v in verts)
            maxv[(n, r)] = arr
    rws, cols, vals, bub = [], [], [], []
    ri = 0
    for i, (m, r) in enumerate(red):
        L = [j for j in range(rank) if (m >> j) & 1]
        vs = L + [rank + i]
        n = len(vs)
        arr = maxv[(n, r)]
        for mask in range(1 << n):
            for j in range(n):
                rws.append(ri)
                cols.append(vs[j])
                vals.append(float(1 if (mask >> j) & 1 else -1))
            bub.append(float(arr[mask]))
            ri += 1
    A = csr_matrix((vals, (rws, cols)), shape=(ri, rank + M))
    c = np.zeros(rank + M)
    c[rank:] = 1.0
    t0 = time.time()
    res = linprog(c, A_ub=A, b_ub=np.array(bub), bounds=[(0, 1)] * (rank + M), method='highs')
    wall = time.time() - t0
    out = {'script': '26_sq3_lp_bound', 'rank': rank, 'M': M, 'lp_rows': ri,
           'lp_status': int(res.status), 'lp_message': str(res.message)[:200],
           'lp_optimum': (None if res.fun is None else float(res.fun)),
           'wall_s': round(wall, 2)}
    print(json.dumps(out, ensure_ascii=False))
    json.dump(out, open(os.path.join(ROOT, 'data', '26_sq3_lp_bound.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1, sort_keys=True)


if __name__ == '__main__':
    main()
