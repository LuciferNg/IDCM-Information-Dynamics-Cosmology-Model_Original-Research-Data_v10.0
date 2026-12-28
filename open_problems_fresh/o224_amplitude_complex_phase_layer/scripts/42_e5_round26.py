#!/usr/bin/env python3
"""O224 scripts/42_e5_round26.py -- round 26 (2026-12-30): deficit lemma and the d <= 7 region.

ROUND-26 PRE-REGISTRATION (written BEFORE any number of this round is produced):

  AA1  DEFICIT LEMMA (check on samples): with d(x) = 48 - sum_t |E5_t(x)|/16 (units of 16/120),
       |M5(x)| <= 48 - d(x) = sum_t |E5_t|.  Verified exactly on 200,000 band-random tuples.
  AA2  THE 640 OPTIMUM SATURATES ITS OWN DEFICIT BOUND: d(640 tuple) = 8 and
       |M5| = sum_t |E5_t| = 40 units (all 16 terms aligned with their coefficients).
  AA3  RESTRICTED SEARCH: maximise |M5| over the region d <= 7 (penalised parallel-chain SA:
       score = |M5| - 16 * max(0, d - 7)); budget O224_R26_BUDGET (default 600 s).
       Record the best score and the best |M5| among tuples with d <= 7.
  AA4  CROSS-CHECK: best |M5| among d <= 7 tuples <= 640 (a heuristic check, not a proof).

Consequence of AA1 + AA2: |M5| > 640 requires d <= 7; since d(x) >= 8 implies |M5| <= 640.

Exact integer arithmetic only; numpy integer arrays as accelerators.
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
    budget = float(os.environ.get('O224_R26_BUDGET', '600'))
    R = L.Report('42_e5_round26')
    print('=' * 100)
    print('O224 scripts/42 -- round 26: deficit lemma and the d <= 7 region')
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

    terms_all = []
    for mask in range(1 << 5):
        eps = tuple((mask >> j) & 1 for j in range(5))
        w = sum(eps)
        if w % 2 == 0:
            terms_all.append((eps, 1 if (w // 2) % 2 == 0 else -1))
    strides = np.array([NAX ** 4, NAX ** 3, NAX ** 2, NAX, 1], dtype=np.int64)
    t1 = tbl.reshape(-1)
    term_cols = [(coef, np.array([2 * j + eps[j] for j in range(5)], dtype=np.int64))
                 for eps, coef in terms_all]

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

    def deficit(A):  # A: (n,16) |E5| integers
        return 48 - (A.sum(1) // 16).astype(np.int32)

    # ---------------- AA1: deficit lemma on samples ----------------
    rng = np.random.default_rng(20261231)
    n = 200000
    X = rng.integers(0, NAX, size=(n, 10)).astype(np.int64)
    A = absvals(X)
    M = np.abs(m5_batch(X)).astype(np.int32)
    d = deficit(A)
    lhs = M + 16 * d          # claim M <= 48*16 - 16*d
    okc = bool((lhs <= 48 * 16).all())
    print('  AA1 samples: n=%d ; max(M+16d) = %d (bound 768) ; ok = %s'
          % (n, int(lhs.max()), okc), flush=True)
    R.claim('AA1', 'DEFICIT LEMMA: |M5| <= 768/120 - 16*d(x) on 200,000 band-random tuples',
            okc, 'max |M5|+16d = %d ; ok = %s' % (int(lhs.max()), okc))

    # ---------------- AA2: 640 optimum saturates its deficit bound ----------------
    xs = [ids.index(s) for s in
          ['E03', 'V05', 'F02', 'V08', 'F01', 'E18', 'V09', 'E18', 'V01', 'F04']]
    xsa = np.array(xs, dtype=np.int64)
    Ax = absvals(xsa[None, :])[0]
    dx = int(deficit(Ax[None, :])[0])
    mx = int(abs(m5_batch(xsa[None, :])[0]))
    ssum = int(Ax.sum())
    print('  AA2: d(640 tuple) = %d ; |M5| = %d ; sum|E5| = %d' % (dx, mx, ssum), flush=True)
    R.claim('AA2', 'THE 640 OPTIMUM SATURATES ITS DEFICIT BOUND: d = 8 and |M5| = sum|E5| = 40 units',
            dx == 8 and mx == 640 and ssum == 640,
            'd = %d ; |M5| = %d ; sum|E5| = %d' % (dx, mx, ssum))

    # ---------------- AA3: restricted search on d <= 7 ----------------
    t0 = time.time()
    C2 = 2000
    Xs = rng.integers(0, NAX, size=(C2, 10)).astype(np.int64)
    A2 = absvals(Xs)
    S2 = A2.sum(1).astype(np.int32)
    M2 = np.abs(m5_batch(Xs)).astype(np.int32)
    d2 = 48 - (S2 // 16).astype(np.int32)
    sc = (M2 - 16 * np.maximum(0, d2 - 7)).astype(np.float64)
    best_sc = float(sc.max())
    m7 = M2[d2 <= 7]
    best_M7 = int(m7.max()) if m7.size else -1
    best_x7 = None
    if m7.size:
        i7 = int(np.where(d2 <= 7)[0][int(np.argmax(m7))])
        best_x7 = Xs[i7].copy()
    temps = np.geomspace(64.0, 2.0, C2)
    nsteps = 0
    while time.time() - t0 < budget:
        j = rng.integers(0, 10, size=C2)
        v = rng.integers(0, NAX, size=C2)
        cand = Xs.copy()
        cand[np.arange(C2), j] = v
        Ac = absvals(cand)
        Sc = Ac.sum(1).astype(np.int32)
        Mc = np.abs(m5_batch(cand)).astype(np.int32)
        dc = 48 - (Sc // 16).astype(np.int32)
        scc = (Mc - 16 * np.maximum(0, dc - 7)).astype(np.float64)
        dd = scc - sc
        acc = (dd >= 0) | (rng.random(C2) < np.exp(-np.abs(dd) / temps))
        Xs[acc] = cand[acc]
        S2[acc] = Sc[acc]
        M2[acc] = Mc[acc]
        d2[acc] = dc[acc]
        sc[acc] = scc[acc]
        if float(sc.max()) > best_sc:
            best_sc = float(sc.max())
        m7 = M2[d2 <= 7]
        if m7.size and int(m7.max()) > best_M7:
            best_M7 = int(m7.max())
            i7 = int(np.where(d2 <= 7)[0][int(np.argmax(m7))])
            best_x7 = Xs[i7].copy()
        nsteps += 1
    t1s = time.time() - t0
    print('  AA3: %d steps x %d chains (%.0f s) ; best score = %.0f ; best |M5| (d<=7) = %d'
          % (nsteps, C2, t1s, best_sc, best_M7), flush=True)
    if best_x7 is not None:
        print('     d<=7 witness: %s  (d=%d)' % ([ids[i] for i in best_x7],
                                                int(deficit(absvals(best_x7[None, :]))[0])),
              flush=True)
    R.claim('AA3', 'RESTRICTED SEARCH on d <= 7: best |M5| found (penalised parallel SA)', True,
            'best score = %.0f ; best |M5| at d<=7 = %d ; steps = %d'
            % (best_sc, best_M7, nsteps))

    R.claim('AA4', 'CROSS-CHECK: best |M5| among d <= 7 tuples <= 640', best_M7 <= 640,
            'best_M7 = %d' % best_M7)

    extra = {'AA1': {'n': n, 'max_lhs': int(lhs.max()), 'ok': okc},
             'AA2': {'d': dx, 'absM5': mx, 'sum_abs': ssum},
             'AA3': {'best_score': best_sc, 'best_M7': best_M7, 'steps': nsteps,
                     'chains': C2, 'seconds': t1s,
                     'tuple7': [ids[i] for i in best_x7] if best_x7 is not None else None}}
    ok = R.finish(os.path.join(DATA, '42_e5_round26.json'), extra)
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
