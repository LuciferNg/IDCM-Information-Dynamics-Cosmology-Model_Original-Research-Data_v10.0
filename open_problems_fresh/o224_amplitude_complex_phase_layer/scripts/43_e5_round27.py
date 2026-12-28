#!/usr/bin/env python3
"""O224 scripts/43_e5_round27.py -- round 27 (2026-12-30): signed saturation (alignment) count,
the signed deficit D(x), and exact collision statistics of the saturated relation S48.

ROUND-27 PRE-REGISTRATION (written BEFORE any number of this round is produced):

  AD1  S48 COLLISION STATISTICS (exact, full 62^5 table): count of 5-tuples with |E5| = 48 in
       total, and how many of them have five DISTINCT coordinates (vs at least one repeat).
  AD2  SIGNED SATURATION COUNT: A(x) = #{t = 1..16 : E5_t(x) = 48 * coef_t} (aligned saturated
       terms); equivalently the signed deficit D(x) = 48 - M5(x)/16 = (1/16) * sum_t
       (48 - coef_t*E5_t(x)) >= 0, and A(x) = 16 - #{t : term not aligned-saturated}.
       Local search (parallel-chain SA, budget O224_R27_BUDGET default 300 s) maximising A(x);
       record max A, the best |M5| seen, and whether A = 16 is attained (which would give
       |M5| = 768 exactly).
  AD3  SIGNED DEFICIT IDENTITY check on 200,000 band-random tuples: D(x) = 48 - M5(x)/16 is a
       non-negative integer and M5(x) = 16*(48 - D(x)).
  AD4  CROSS-CHECK: the 640 tuple still evaluates to 640/120 (D = 8).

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
    budget = float(os.environ.get('O224_R27_BUDGET', '300'))
    R = L.Report('43_e5_round27')
    print('=' * 100)
    print('O224 scripts/43 -- round 27: signed saturation count A(x) and S48 collision stats')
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

    # ---------------- AD1: S48 collision statistics ----------------
    idxs = np.arange(NAX)
    tot = 0
    alld = 0
    for i in range(NAX):
        B = (np.abs(tbl[i]) == 48)
        tot += int(B.sum())
        D = B.copy()
        D[i, :, :, :] = False
        D[:, i, :, :] = False
        D[:, :, i, :] = False
        D[:, :, :, i] = False
        D[idxs, idxs, :, :] = False
        D[idxs, :, idxs, :] = False
        D[idxs, :, :, idxs] = False
        D[:, idxs, idxs, :] = False
        D[:, idxs, :, idxs] = False
        D[:, :, idxs, idxs] = False
        alld += int(D.sum())
    print('  AD1: S48 total = %d ; all-distinct = %d (%.2f%%) ; with repeat = %d (%.2f%%)'
          % (tot, alld, 100.0 * alld / tot, tot - alld, 100.0 * (tot - alld) / tot), flush=True)
    R.claim('AD1', 'S48 COLLISION STATISTICS (exact, full table): total |E5|=48 tuples and how many '
                  'have five distinct coordinates', True,
            'total = %d ; all-distinct = %d ; with repeat = %d' % (tot, alld, tot - alld))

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
    coefs = np.array([c for c, _ in term_cols], dtype=np.int32)

    def vals_batch(X):
        out = np.zeros((X.shape[0], 16), dtype=np.int32)
        for k, (coef, cols) in enumerate(term_cols):
            out[:, k] = t1[X[:, cols] @ strides].astype(np.int32)
        return out

    # ---------------- AD3: signed deficit identity ----------------
    rng = np.random.default_rng(20261231)
    n = 200000
    X = rng.integers(0, NAX, size=(n, 10)).astype(np.int64)
    V = vals_batch(X)
    M = (V * coefs[None, :]).sum(1).astype(np.int32)
    rem = 48 - M // 16
    okD = bool((M == 16 * (48 - rem)).all() and (rem >= 0).all() and (M % 16 == 0).all())
    print('  AD3: signed deficit identity holds on %d samples = %s ; min D = %d ; max D = %d'
          % (n, okD, int(rem.min()), int(rem.max())), flush=True)
    R.claim('AD3', 'SIGNED DEFICIT IDENTITY: D(x) = 48 - M5(x)/16 is a non-negative integer with '
                  'M5 = 16(48 - D) on 200,000 band-random tuples', okD,
            'ok = %s ; min D = %d ; max D = %d' % (okD, int(rem.min()), int(rem.max())))

    # ---------------- AD2: SA maximising the aligned-saturation count A(x) ----------------
    t0 = time.time()
    C2 = 2000
    Xs = rng.integers(0, NAX, size=(C2, 10)).astype(np.int64)
    V2 = vals_batch(Xs)
    A2 = (V2 == 48 * coefs[None, :]).sum(1).astype(np.int32)
    M2 = (V2 * coefs[None, :]).sum(1).astype(np.int32)
    sc = A2.astype(np.float64)
    bestA = int(A2.max())
    bestM = int(np.abs(M2).max())
    best_xA = Xs[int(A2.argmax())].copy()
    best_xM = Xs[int(np.abs(M2).argmax())].copy()
    temps = np.geomspace(4.0, 0.2, C2)
    nsteps = 0
    while time.time() - t0 < budget:
        j = rng.integers(0, 10, size=C2)
        v = rng.integers(0, NAX, size=C2)
        cand = Xs.copy()
        cand[np.arange(C2), j] = v
        Vc = vals_batch(cand)
        Ac = (Vc == 48 * coefs[None, :]).sum(1).astype(np.int32)
        Mc = (Vc * coefs[None, :]).sum(1).astype(np.int32)
        scc = Ac.astype(np.float64)
        dd = scc - sc
        acc = (dd >= 0) | (rng.random(C2) < np.exp(-np.abs(dd) / temps))
        Xs[acc] = cand[acc]
        A2[acc] = Ac[acc]
        M2[acc] = Mc[acc]
        sc[acc] = scc[acc]
        if int(A2.max()) > bestA:
            bestA = int(A2.max())
            best_xA = Xs[int(A2.argmax())].copy()
        if int(np.abs(M2).max()) > bestM:
            bestM = int(np.abs(M2).max())
            best_xM = Xs[int(np.abs(M2).argmax())].copy()
        nsteps += 1
    t1s = time.time() - t0
    print('  AD2: %d steps x %d chains (%.0f s) ; max A = %d/16 at %s ; best |M5| = %d at %s'
          % (nsteps, C2, t1s, bestA, [ids[i] for i in best_xA], bestM,
             [ids[i] for i in best_xM]), flush=True)
    R.claim('AD2', 'SIGNED SATURATION COUNT A(x) = #{t : E5_t = 48*coef_t}: SA maximisation; '
                  'A = 16 would give |M5| = 768', bestA < 16 or bestM == 768,
            'max A = %d/16 ; best |M5| = %d ; steps = %d' % (bestA, bestM, nsteps))

    # ---------------- AD4 ----------------
    xs = [ids.index(s) for s in
          ['E03', 'V05', 'F02', 'V08', 'F01', 'E18', 'V09', 'E18', 'V01', 'F04']]
    Ms = int((vals_batch(np.array([xs], dtype=np.int64))[0] * coefs).sum())
    Ds = 48 - abs(Ms) // 16
    print('  AD4: 640 tuple: |M5| = %d ; D = %d' % (abs(Ms), Ds), flush=True)
    R.claim('AD4', 'CROSS-CHECK: the 640 tuple evaluates to 640/120 with D = 8',
            abs(Ms) == 640 and Ds == 8, '|M5| = %d ; D = %d' % (abs(Ms), Ds))

    extra = {'AD1': {'total': tot, 'all_distinct': alld, 'with_repeat': tot - alld},
             'AD2': {'maxA': bestA, 'bestM': bestM, 'steps': nsteps, 'chains': C2,
                     'seconds': t1s,
                     'tupleA': [ids[i] for i in best_xA],
                     'tupleM': [ids[i] for i in best_xM]},
             'AD3': {'ok': okD, 'minD': int(rem.min()), 'maxD': int(rem.max())}}
    ok = R.finish(os.path.join(DATA, '43_e5_round27.json'), extra)
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
