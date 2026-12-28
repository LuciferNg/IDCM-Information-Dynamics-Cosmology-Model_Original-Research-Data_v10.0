#!/usr/bin/env python3
"""O224 scripts/44_e5_round28.py -- round 28 (2026-12-30): collision structure of the high-|M5|
region; collision-free ceilings; deterministic coordinate ascent inside d <= 7.

ROUND-28 PRE-REGISTRATION (written BEFORE any number of this round is produced):

  AE1  COLLISION STRUCTURE: the round-17/18 optimum (640) is checked for repeated settings; then
       a search maximising  |M5| - 96*(10 - #distinct settings)  estimates the collision-free
       ceiling of |M5| (budget O224_R28_BUDGET / 2, default 150 s).
  AE2  COLLISION-FREE DEFICIT CEILING: search maximising  sum_t|E5_t| - 96*(10 - #distinct)  to
       see whether a collision-free tuple can reach d <= 7 (sum |E5| >= 656); budget 150 s.
  AE3  DETERMINISTIC COORDINATE ASCENT inside d <= 7: score = |M5| - 16*max(0, d-7); full
       coordinate sweeps from 2,000 random starts; report the best |M5| with d <= 7 found.
  AE4  CROSS-CHECK: 640 tuple has |M5| = 640 and at least one repeated setting.

Exact integer arithmetic only.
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


def load32():
    spec = importlib.util.spec_from_file_location('s32', os.path.join(HERE, '32_e5_global_attack.py'))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def main():
    budget = float(os.environ.get('O224_R28_BUDGET', '150'))
    R = L.Report('44_e5_round28')
    print('=' * 100)
    print('O224 scripts/44 -- round 28: collisions, collision-free ceilings, ascent in d <= 7')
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
    t1 = tbl.reshape(-1)
    term_cols = [(coef, np.array([2 * j + eps[j] for j in range(5)], dtype=np.int64))
                 for eps, coef in terms]

    def absvals(X):
        out = np.zeros((X.shape[0], 16), dtype=np.int32)
        for k, (coef, cols) in enumerate(term_cols):
            out[:, k] = np.abs(t1[X[:, cols] @ strides].astype(np.int32))
        return out

    def m5_batch(X):
        out = np.zeros(X.shape[0], dtype=np.int32)
        for coef, cols in term_cols:
            out += coef * t1[X[:, cols] @ strides].astype(np.int32)
        return out

    def ndistinct(X):
        s = np.sort(X, axis=1)
        d = np.ones(X.shape[0], dtype=np.int32)
        d += (s[:, 1:] != s[:, :-1]).sum(1)
        return d

    xs = [ids.index(s) for s in
          ['E03', 'V05', 'F02', 'V08', 'F01', 'E18', 'V09', 'E18', 'V01', 'F04']]
    xsa = np.array([xs], dtype=np.int64)
    nd640 = int(ndistinct(xsa)[0])
    m640 = int(abs(m5_batch(xsa)[0]))
    print('  AE4: 640 tuple |M5|=%d ; distinct settings = %d/10' % (m640, nd640), flush=True)
    R.claim('AE4', 'CROSS-CHECK: 640 tuple has |M5| = 640 and at least one repeated setting',
            m640 == 640 and nd640 < 10, '|M5| = %d ; distinct = %d' % (m640, nd640))

    rng = np.random.default_rng(20261231)

    def sa(objective, seconds):
        C = 2000
        X = rng.integers(0, NAX, size=(C, 10)).astype(np.int64)
        sc = objective(X).astype(np.float64)
        best = float(sc.max())
        bx = X[int(sc.argmax())].copy()
        temps = np.geomspace(64.0, 2.0, C)
        steps = 0
        t0 = time.time()
        while time.time() - t0 < seconds:
            j = rng.integers(0, 10, size=C)
            v = rng.integers(0, NAX, size=C)
            cand = X.copy()
            cand[np.arange(C), j] = v
            scc = objective(cand).astype(np.float64)
            dd = scc - sc
            acc = (dd >= 0) | (rng.random(C) < np.exp(-np.abs(dd) / temps))
            X[acc] = cand[acc]
            sc[acc] = scc[acc]
            if float(sc.max()) > best:
                best = float(sc.max())
                bx = X[int(sc.argmax())].copy()
            steps += 1
        return best, bx, steps

    # AE1: collision-free |M5| ceiling
    def obj1(X):
        return np.abs(m5_batch(X)) - 96 * (10 - ndistinct(X))

    b1, x1, s1 = sa(obj1, budget)
    print('  AE1: max (|M5| - 96*collisions) = %.0f ; tuple %s ; distinct=%d ; |M5|=%d'
          % (b1, [ids[i] for i in x1], int(ndistinct(x1[None, :])[0]),
             int(abs(m5_batch(x1[None, :])[0]))), flush=True)
    R.claim('AE1', 'COLLISION-FREE |M5| CEILING estimate (penalised SA)', True,
            'best penalised score = %.0f ; |M5| there = %d ; distinct = %d'
            % (b1, int(abs(m5_batch(x1[None, :])[0])), int(ndistinct(x1[None, :])[0])))

    # AE2: collision-free sum|E5| ceiling
    def obj2(X):
        return absvals(X).sum(1) - 96 * (10 - ndistinct(X))

    b2, x2, s2 = sa(obj2, budget)
    a2 = absvals(x2[None, :])[0]
    print('  AE2: max (sum|E5| - 96*collisions) = %.0f ; sum|E5| = %d (units %d) ; d = %d'
          % (b2, int(a2.sum()), int(a2.sum()) // 16, 48 - int(a2.sum()) // 16), flush=True)
    R.claim('AE2', 'COLLISION-FREE DEFICIT CEILING: can a collision-free tuple reach d <= 7 '
                  '(sum|E5| >= 656)?', True,
            'best penalised score = %.0f ; sum|E5| = %d ; d = %d'
            % (b2, int(a2.sum()), 48 - int(a2.sum()) // 16))

    # AE3: deterministic coordinate ascent in d <= 7
    def score(X):
        A = absvals(X)
        d = 48 - (A.sum(1) // 16).astype(np.int32)
        return np.abs(m5_batch(X)) - 16 * np.maximum(0, d - 7)

    t0 = time.time()
    bestv = -1
    bx3 = None
    ncl = 0
    while time.time() - t0 < budget:
        x = rng.integers(0, NAX, size=10).astype(np.int64)
        cur = int(score(x[None, :])[0])
        for _ in range(10):
            imp = False
            for j in range(10):
                X = np.tile(x, (NAX, 1))
                X[:, j] = np.arange(NAX, dtype=np.int64)
                v = score(X)
                i = int(v.argmax())
                if int(v[i]) > cur:
                    cur = int(v[i])
                    x[j] = i
                    imp = True
            if not imp:
                break
        ncl += 1
        if cur > bestv:
            bestv = cur
            bx3 = x.copy()
    A3 = absvals(bx3[None, :])[0]
    d3 = 48 - int(A3.sum()) // 16
    m3 = int(abs(m5_batch(bx3[None, :])[0]))
    print('  AE3: coordinate ascent: %d climbs (%.0f s) ; best score = %d ; |M5| = %d ; d = %d'
          % (ncl, time.time() - t0, bestv, m3, d3), flush=True)
    R.claim('AE3', 'DETERMINISTIC COORDINATE ASCENT inside d <= 7', True,
            'climbs = %d ; best score = %d ; |M5| = %d ; d = %d ; tuple = %s'
            % (ncl, bestv, m3, d3, [ids[i] for i in bx3]))

    extra = {'AE4': {'absM5': m640, 'distinct': nd640},
             'AE1': {'best_score': b1, 'absM5': int(abs(m5_batch(x1[None, :])[0])),
                     'distinct': int(ndistinct(x1[None, :])[0]),
                     'tuple': [ids[i] for i in x1], 'steps': s1},
             'AE2': {'best_score': b2, 'sum_abs': int(a2.sum()), 'd': 48 - int(a2.sum()) // 16,
                     'tuple': [ids[i] for i in x2], 'steps': s2},
             'AE3': {'best_score': bestv, 'absM5': m3, 'd': d3, 'climbs': ncl,
                     'tuple': [ids[i] for i in bx3]}}
    ok = R.finish(os.path.join(DATA, '44_e5_round28.json'), extra)
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
