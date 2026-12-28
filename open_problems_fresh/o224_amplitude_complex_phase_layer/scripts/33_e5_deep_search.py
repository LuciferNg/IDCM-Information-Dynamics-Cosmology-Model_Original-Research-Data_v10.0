#!/usr/bin/env python3
"""O224 scripts/33_e5_deep_search.py -- round 17 (2026-12-28): deep heuristic search for the n = 5
Mermin functional M5 over the full 62^10 setting space.

ROUND-17 PRE-REGISTRATION (written BEFORE any number of this round is produced):

  Q1  DEEP SEARCH.  Coordinate ascent (all 62 values per coordinate, up to 8 sweeps) from many
      random restarts plus random 1-3 coordinate kicks from the incumbent best, for a declared
      wall-clock budget.  Record the best |M5| found and its tuple; the tuple is re-evaluated by
      the direct integer 120-state sum of the 16 terms (independent of the cached table).
      (Heuristic search: no maximality is claimed.)
  Q2  2-FLIP LOCAL OPTIMALITY of the best tuple: enumerate all C(10,2)=45 coordinate pairs x
      62^2 values exactly; record whether any 2-flip strictly improves |M5|.
  Q3  CROSS-CHECK: the best |M5| must be >= the round-16 value 560/120 (data/32_e5_global_attack).

Uses the canonical E5 table cached by round 16 (rebuilt if absent).  No float in any decision
path; numpy integer arithmetic only.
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
    budget_restart = float(os.environ.get('O224_RESTART_BUDGET', '600'))
    budget_kick = float(os.environ.get('O224_KICK_BUDGET', '400'))
    R = L.Report('33_e5_deep_search')
    print('=' * 100)
    print('O224 scripts/33 -- round 17: deep heuristic search for |M5| (n = 5)')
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

    rng = np.random.default_rng(20261229)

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

    t0 = time.time()
    best = 0
    bx = None
    nr = 0
    while time.time() - t0 < budget_restart:
        x = rng.integers(0, NAX, size=10).astype(np.int64)
        c, x = climb(x)
        nr += 1
        if c > best:
            best, bx = c, x.copy()
    nr_time = time.time() - t0
    print('  restarts: %d in %.1f s ; best = %d/120' % (nr, nr_time, best), flush=True)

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
    nk_time = time.time() - t0
    print('  kicks: %d in %.1f s ; best = %d/120 at %s'
          % (nk, nk_time, best, [ids[i] for i in bx]), flush=True)

    # Q2: exact 2-flip local optimality
    improved = False
    best2 = best
    for p in range(10):
        for q in range(p + 1, 10):
            X = np.tile(bx, (NAX * NAX, 1))
            a = np.repeat(np.arange(NAX), NAX)
            b = np.tile(np.arange(NAX), NAX)
            X[:, p] = a
            X[:, q] = b
            v = np.abs(evalM5(X)).astype(np.int32)
            mx = int(v.max())
            if mx > best2:
                best2 = mx
                improved = True
    print('  2-flip: any improvement over %d = %s (best2 = %d)' % (best, improved, best2), flush=True)

    # Q1 exact re-evaluation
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
    R.claim('Q1', 'DEEP SEARCH: coordinate ascent with %d restarts (%.0f s) + %d kicks (%.0f s) '
                  'gives best |M5| = %d/120 ; exact integer re-evaluation matches the table'
            % (nr, nr_time, nk, nk_time, best),
            int(tot) == tab and int(abs(tot)) == best,
            'tuple = %s ; exact = %d ; table = %d'
            % ([ids[i] for i in bx], int(tot), tab))
    R.claim('Q2', '2-FLIP LOCAL OPTIMALITY of the best tuple: all 45 coordinate pairs x 62^2 values '
                  'enumerated exactly, no strict improvement found',
            not improved, 'improved = %s ; best2 = %d' % (improved, best2))
    r32 = 560
    try:
        d32 = json.load(open(os.path.join(DATA, '32_e5_global_attack.json'), encoding='utf-8'))
        r32 = int(d32['P3']['best'])
    except Exception:
        pass
    R.claim('Q3', 'CROSS-CHECK: best |M5| >= round-16 value (%d/120)' % r32,
            best >= r32, 'round17 = %d ; round16 = %d' % (best, r32))

    extra = {'Q1': {'best': best, 'tuple': [ids[i] for i in bx], 'n_restarts': nr,
                    'restart_s': nr_time, 'n_kicks': nk, 'kick_s': nk_time,
                    'exact': int(tot), 'table': tab},
             'Q2': {'improved': improved, 'best2': best2}}
    ok = R.finish(os.path.join(DATA, '33_e5_deep_search.json'), extra)
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
