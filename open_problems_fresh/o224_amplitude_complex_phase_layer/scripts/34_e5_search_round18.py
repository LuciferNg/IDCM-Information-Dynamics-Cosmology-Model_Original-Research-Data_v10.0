#!/usr/bin/env python3
"""O224 scripts/34_e5_search_round18.py -- round 18 (2026-12-29): continued push of n = 5 (M5).

ROUND-18 PRE-REGISTRATION (written BEFORE any number of this round is produced):

  R1  POOL EXACT k = 5: |M5| fully enumerated on the pool where all 10 settings lie in the first
      5 vertex axes (5^10 = 9,765,625 tuples), exact integers.
  R2  EXTENDED SEARCH: coordinate ascent with many random restarts + random 1-3 coordinate kicks,
      for a declared wall-clock budget (default 1200 s + 900 s; overridable by env
      O224_R18_RESTART / O224_R18_KICK).  Record best |M5|, its tuple, and the exact integer
      re-evaluation of the tuple.
  R3  3-FLIP LOCAL OPTIMALITY of the best tuple: sample all C(10,3)=120 coordinate triples, for
      each triple enumerate all 62^3 = 238,328 values of those three settings (exact).
  R4  CROSS-CHECK: best |M5| >= round-17 value 640/120 (data/33_e5_deep_search.json).

No float in any decision path; numpy integer arithmetic only.  Uses the canonical E5 table cached
by round 16 (rebuilt via scripts/32 if absent).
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
    budget_restart = float(os.environ.get('O224_R18_RESTART', '1200'))
    budget_kick = float(os.environ.get('O224_R18_KICK', '900'))
    R = L.Report('34_e5_search_round18')
    print('=' * 100)
    print('O224 scripts/34 -- round 18: continued n = 5 (M5) push')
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

    # ---------------- R1: k = 5 pool exact ----------------
    vaxes = [i for i in range(NAX) if ids[i].startswith('V')]
    k = 5
    axes = np.array(vaxes[:k], dtype=np.int64)
    N = k ** 10
    t0 = time.time()
    best_pool = -1
    best_pool_x = None
    cnt480 = 0
    CH = 200000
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
    print('  pool k=5: N=%d max|M5| = %d/120 at %s ; >=480: %d (%.1f s)'
          % (N, best_pool, [ids[i] for i in best_pool_x], cnt480, t_pool), flush=True)
    R.claim('R1', 'POOL EXACT k = 5: |M5| fully enumerated on the first 5 vertex axes (5^10 = '
                  '9,765,625 tuples), exact integers', True,
            'max = %d/120 at %s ; count>=480 = %d ; %.1f s'
            % (best_pool, [ids[i] for i in best_pool_x], cnt480, t_pool))

    # ---------------- R2: extended search ----------------
    rng = np.random.default_rng(20261230)

    def climb(x, sweeps=8):
        x = x.copy()
        cur = int(abs(evalM5(x[None, :])[0]))
        for _ in range(sweeps):
            imp = False
            for j in range(10):
                X = np.tile(x, (NAX, 1))
                X[:, j] = np.arange(NAX, dtype=np.int64)
                v = np.abs(evalM5(X)).astype(np.int32)
                i = int(v.argmax())
                if int(v[i]) > cur:
                    cur = int(v[i])
                    x[j] = i
                    imp = True
            if not imp:
                break
        return cur, x

    prev = 640
    try:
        d33 = json.load(open(os.path.join(DATA, '33_e5_deep_search.json'), encoding='utf-8'))
        prev = max(prev, int(d33['Q1']['best']))
        bx = np.array([ids.index(i) for i in d33['Q1']['tuple']], dtype=np.int64)
        best = int(d33['Q1']['best'])
    except Exception:
        bx, best = None, 0

    t0 = time.time()
    nr = 0
    while time.time() - t0 < budget_restart:
        x = rng.integers(0, NAX, size=10).astype(np.int64)
        c, x = climb(x)
        nr += 1
        if c > best:
            best, bx = c, x.copy()
    nr_s = time.time() - t0
    print('  restarts: %d in %.1f s ; best = %d/120' % (nr, nr_s, best), flush=True)

    t0 = time.time()
    nk = 0
    while time.time() - t0 < budget_kick:
        x = bx.copy()
        kk = int(rng.integers(1, 4))
        js = rng.choice(10, size=kk, replace=False)
        x[js] = rng.integers(0, NAX, size=kk)
        c, x = climb(x)
        nk += 1
        if c > best:
            best, bx = c, x.copy()
    nk_s = time.time() - t0
    print('  kicks: %d in %.1f s ; best = %d/120 at %s'
          % (nk, nk_s, best, [ids[i] for i in bx]), flush=True)

    def e5_exact(a, b, c, d, e):
        s2 = [MUL[s][hx[a]] for s in range(NST)]
        s3 = [MUL[s2[s]][hx[b]] for s in range(NST)]
        s4 = [MUL[s3[s]][hx[c]] for s in range(NST)]
        s5 = [MUL[s4[s]][hx[d]] for s in range(NST)]
        return sum(K[s][a] * K[s2[s]][b] * K[s3[s]][c] * K[s4[s]][d] * K[s5[s]][e]
                   for s in range(NST))

    tot = 0
    for eps, coef in terms:
        pos = [bx[2 * j + eps[j]] for j in range(5)]
        tot += coef * e5_exact(*pos)
    tab = int(evalM5(bx[None, :])[0])
    R.claim('R2', 'EXTENDED SEARCH: %d restarts (%.0f s) + %d kicks (%.0f s) -> best |M5| = %d/120 ; '
                  'exact re-evaluation matches the table' % (nr, nr_s, nk, nk_s, best),
            int(tot) == tab and abs(int(tot)) == best,
            'tuple = %s ; exact = %d ; table = %d'
            % ([ids[i] for i in bx], int(tot), tab))

    # ---------------- R3: 3-flip local optimality ----------------
    t0 = time.time()
    improved3 = False
    best3 = best
    n_trip = 0
    for p in range(10):
        for q in range(p + 1, 10):
            for r_ in range(q + 1, 10):
                n_trip += 1
                X = np.tile(bx, (NAX ** 3, 1))
                a = np.repeat(np.arange(NAX), NAX * NAX)
                b = np.tile(np.repeat(np.arange(NAX), NAX), NAX)
                c = np.tile(np.arange(NAX), NAX * NAX)
                X[:, p] = a
                X[:, q] = b
                X[:, r_] = c
                v = np.abs(evalM5(X)).astype(np.int32)
                mx = int(v.max())
                if mx > best3:
                    best3 = mx
                    improved3 = True
    t_flip = time.time() - t0
    print('  3-flip: triples = %d ; improvement = %s (best3 = %d) in %.1f s'
          % (n_trip, improved3, best3, t_flip), flush=True)
    R.claim('R3', '3-FLIP LOCAL OPTIMALITY of the best tuple: all 120 coordinate triples x 62^3 '
                  'values enumerated exactly, no strict improvement found',
            not improved3, 'triples = %d ; improved = %s ; best3 = %d' % (n_trip, improved3, best3))

    R.claim('R4', 'CROSS-CHECK: best |M5| >= round-17 value (%d/120)' % prev,
            best >= prev, 'round18 = %d ; round17 = %d' % (best, prev))

    extra = {'R1': {'k': 5, 'N': N, 'max': best_pool,
                    'argmax': [ids[i] for i in best_pool_x], 'count_ge_480': cnt480,
                    'seconds': t_pool},
             'R2': {'best': best, 'tuple': [ids[i] for i in bx], 'n_restarts': nr,
                    'restart_s': nr_s, 'n_kicks': nk, 'kick_s': nk_s,
                    'exact': int(tot), 'table': tab},
             'R3': {'improved': improved3, 'best3': best3, 'triples': n_trip,
                    'seconds': t_flip}}
    ok = R.finish(os.path.join(DATA, '34_e5_search_round18.json'), extra)
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
