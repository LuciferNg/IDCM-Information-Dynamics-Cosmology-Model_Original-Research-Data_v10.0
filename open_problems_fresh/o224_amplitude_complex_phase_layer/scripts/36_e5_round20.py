#!/usr/bin/env python3
"""O224 scripts/36_e5_round20.py -- round 20 (2026-12-29): 4-flip exact + pool k = 6.

ROUND-20 PRE-REGISTRATION (written BEFORE any number of this round is produced):

  T1  POOL EXACT k = 6: |M5| fully enumerated on the pool where all 10 settings lie in the first
      6 vertex axes (6^10 = 60,466,176 tuples), exact integers.
  T2  4-FLIP EXACT: for the round-17/18 best tuple, enumerate all C(10,4) = 210 coordinate
      4-subsets x 62^4 = 14,776,336 values exactly; record whether any 4-flip strictly improves
      |M5| (this covers the mixed 4-flips not already covered by the round-19 5-block result).
  T3  CROSS-CHECK: best |M5| >= 640/120.

No float in any decision path; numpy integer arithmetic only.  Canonical E5 table from cache
(rebuilt via scripts/32 if absent).
"""
import importlib.util
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lib2i as L

ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, 'data')
SCRATCH = os.path.expanduser('~/.hermes/cache/scratch')
TBL_PATH = os.path.join(SCRATCH, 'o224_e5_table_canon.npy')
NAX = 62
NST = 120


def load32():
    spec = importlib.util.spec_from_file_location('s32', os.path.join(HERE, '32_e5_global_attack.py'))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def main():
    R = L.Report('36_e5_round20')
    print('=' * 100)
    print('O224 scripts/36 -- round 20: 4-flip exact + pool k = 6')
    print('=' * 100, flush=True)

    G, idx, MUL, U, ids, types, hx, K = L.load_machine()
    KA = np.array(K, dtype=np.int32)
    NMUL = np.array(MUL, dtype=np.int32)
    hxa = np.array(hx, dtype=np.int32)
    if os.path.exists(TBL_PATH):
        tbl = np.load(TBL_PATH)
    else:
        m32 = load32()
        tbl, _ = m32.build_table(KA, NMUL, hxa)
        np.save(TBL_PATH, tbl)

    terms = []
    for mask in range(1 << 5):
        eps = tuple((mask >> j) & 1 for j in range(5))
        w = sum(eps)
        if w % 2 == 0:
            terms.append((eps, 1 if (w // 2) % 2 == 0 else -1))
    strides = np.array([NAX ** 4, NAX ** 3, NAX ** 2, NAX, 1], dtype=np.int64)
    term_cols = [(coef, np.array([2 * j + eps[j] for j in range(5)], dtype=np.int64))
                 for eps, coef in terms]
    t1 = tbl.reshape(-1)

    def evalM5(X):
        X = np.asarray(X, dtype=np.int64)
        out = np.zeros(X.shape[0], dtype=np.int32)
        for coef, cols in term_cols:
            out += coef * t1[X[:, cols] @ strides].astype(np.int32)
        return out

    # ---------------- T1: pool k = 6 ----------------
    vaxes = [i for i in range(NAX) if ids[i].startswith('V')]
    k = 6
    axes = np.array(vaxes[:k], dtype=np.int64)
    N = k ** 10
    t0 = time.time()
    best_pool = -1
    best_pool_x = None
    cnt480 = 0
    CH = 400000
    for start in range(0, N, CH):
        kk = min(CH, N - start)
        digits = np.empty((kk, 10), dtype=np.int8)
        q = np.arange(start, start + kk, dtype=np.int64)
        for j in range(9, -1, -1):
            digits[:, j] = (q % k).astype(np.int8)
            q //= k
        X = axes[digits.astype(np.int64)]
        v = evalM5(X)
        av = np.abs(v).astype(np.int32)
        i = int(av.argmax())
        if int(av[i]) > best_pool:
            best_pool = int(av[i])
            best_pool_x = X[i].copy()
        cnt480 += int((av >= 480).sum())
    t_pool = time.time() - t0
    print('  pool k=6: N=%d max|M5| = %d/120 at %s ; >=480: %d (%.1f s)'
          % (N, best_pool, [ids[i] for i in best_pool_x], cnt480, t_pool), flush=True)
    R.claim('T1', 'POOL EXACT k = 6: |M5| fully enumerated on the first 6 vertex axes '
                  '(6^10 = 60,466,176 tuples), exact integers', True,
            'max = %d/120 at %s ; count>=480 = %d ; %.1f s'
            % (best_pool, [ids[i] for i in best_pool_x], cnt480, t_pool))

    # ---------------- T2: 4-flip exact ----------------
    bx = np.array([ids.index(s) for s in
                   ['E03', 'V05', 'F02', 'V08', 'F01', 'E18', 'V09', 'E18', 'V01', 'F04']],
                  dtype=np.int64)
    best0 = int(abs(evalM5(bx[None, :])[0]))
    t0 = time.time()
    N4 = NAX ** 4
    CH4 = 2000000
    improved = False
    best4 = best0
    worst_over = 0
    for a in range(10):
        for b in range(a + 1, 10):
            for c in range(b + 1, 10):
                for d in range(c + 1, 10):
                    cols = [a, b, c, d]
                    for start in range(0, N4, CH4):
                        kk = min(CH4, N4 - start)
                        q = np.arange(start, start + kk, dtype=np.int64)
                        dig = np.empty((kk, 4), dtype=np.int8)
                        for j in range(3, -1, -1):
                            dig[:, j] = (q % NAX).astype(np.int8)
                            q //= NAX
                        X = np.tile(bx, (kk, 1))
                        X[:, cols] = dig.astype(np.int64)
                        v = np.abs(evalM5(X)).astype(np.int32)
                        mx = int(v.max())
                        if mx > best4:
                            best4 = mx
                            improved = True
    t_flip = time.time() - t0
    print('  4-flip: 210 subsets x 62^4 = %d ; improved = %s ; best4 = %d (%.0f s)'
          % (210 * N4, improved, best4, t_flip), flush=True)
    R.claim('T2', '4-FLIP EXACT: all C(10,4) = 210 coordinate 4-subsets x 62^4 values enumerated '
                  'exactly; no strict improvement over 640/120', not improved,
            'improved = %s ; best4 = %d ; %.0f s' % (improved, best4, t_flip))

    R.claim('T3', 'CROSS-CHECK: best >= 640/120', best4 >= 640,
            'best0 = %d ; best4 = %d' % (best0, best4))

    extra = {'T1': {'k': 6, 'N': N, 'max': best_pool,
                    'argmax': [ids[i] for i in best_pool_x], 'count_ge_480': cnt480,
                    'seconds': t_pool},
             'T2': {'improved': improved, 'best4': best4, 'subsets': 210, 'N4': N4,
                    'seconds': t_flip}}
    ok = R.finish(os.path.join(DATA, '36_e5_round20.json'), extra)
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
