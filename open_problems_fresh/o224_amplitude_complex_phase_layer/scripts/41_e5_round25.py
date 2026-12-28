#!/usr/bin/env python3
"""O224 scripts/41_e5_round25.py -- round 25 (2026-12-30): simulated annealing on the outer space
(exact inner) and a restricted search on the saturated set S = 16.

ROUND-25 PRE-REGISTRATION (written BEFORE any number of this round is produced):

  Z1  OUTER-SPACE SIMULATED ANNEALING (exact inner h(outer) via the separation identity):
      parallel chains (C = 2,000) with geometric temperatures, single-coordinate proposals,
      Metropolis acceptance; wall-clock budget O224_R25_SA (default 600 s).  Record best h and
      the best outer.
  Z2  SATURATED-SET SEARCH: parallel-chain SA on the 10 settings maximising
      score = |M5| - 48 * (16 - S), where S = #{t : |E5_t| = 48}; the penalty 48 per missing
      saturation is admissible (|M5| <= sum |E5_t|), so any tuple with score > 640-48*(16-S)
      etc.  Record max score, and the max |M5| among tuples with S = 16.
  Z3  CROSS-CHECK: best |M5| overall >= 640/120.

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
    budget = float(os.environ.get('O224_R25_BUDGET', '600'))
    R = L.Report('41_e5_round25')
    print('=' * 100)
    print('O224 scripts/41 -- round 25: outer SA (exact inner) + saturated-set search')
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

    terms4, terms1 = [], []
    for mask in range(1 << 5):
        eps = tuple((mask >> j) & 1 for j in range(5))
        w = sum(eps)
        if w % 2 == 0:
            coef = 1 if (w // 2) % 2 == 0 else -1
            (terms4 if eps[4] == 0 else terms1).append((eps, coef))
    terms_all = terms4 + terms1
    strides = np.array([NAX ** 4, NAX ** 3, NAX ** 2, NAX, 1], dtype=np.int64)
    t1 = tbl.reshape(-1)
    er = np.arange(NAX, dtype=np.int64)
    term_cols = [(coef, np.array([2 * j + eps[j] for j in range(5)], dtype=np.int64))
                 for eps, coef in terms_all]

    def half(O, terms):
        n = O.shape[0]
        outv = np.zeros((n, NAX), dtype=np.int32)
        for eps, coef in terms:
            base = np.zeros(n, dtype=np.int64)
            for j in range(4):
                base += strides[j] * O[:, 2 * j + eps[j]]
            outv += coef * t1[base[:, None] + er].astype(np.int32)
        return outv

    def h_batch(O):
        F = half(O, terms4)
        Gv = half(O, terms1)
        return np.maximum(np.abs(F.max(1) + Gv.max(1)), np.abs(F.min(1) + Gv.min(1)))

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

    # ---------------- Z1: outer SA ----------------
    rng = np.random.default_rng(20261230)
    t0 = time.time()
    C = 2000
    O = rng.integers(0, NAX, size=(C, 8)).astype(np.int64)
    H = h_batch(O).astype(np.float64)
    best_h = int(H.max())
    best_o = O[int(H.argmax())].copy()
    temps = np.geomspace(64.0, 2.0, C)
    nsteps = 0
    while time.time() - t0 < budget:
        j = rng.integers(0, 8, size=C)
        v = rng.integers(0, NAX, size=C)
        cand = O.copy()
        cand[np.arange(C), j] = v
        Hc = h_batch(cand).astype(np.float64)
        d = Hc - H
        acc = (d >= 0) | (rng.random(C) < np.exp(-np.abs(d) / temps))
        O[acc] = cand[acc]
        H[acc] = Hc[acc]
        i = int(H.argmax())
        if int(H[i]) > best_h:
            best_h = int(H[i])
            best_o = O[i].copy()
        nsteps += 1
    sa_t = time.time() - t0
    print('  Z1 outer SA: %d steps x %d chains (%.0f s) ; best h = %d/120 at %s'
          % (nsteps, C, sa_t, best_h, [ids[i] for i in best_o]), flush=True)
    R.claim('Z1', 'OUTER-SPACE SIMULATED ANNEALING (exact inner), %d proposals' % (nsteps * C),
            True, 'best h = %d/120 ; steps = %d ; chains = %d ; %.0f s'
            % (best_h, nsteps, C, sa_t))

    # ---------------- Z2: saturated-set search ----------------
    t0 = time.time()
    C2 = 2000
    X = rng.integers(0, NAX, size=(C2, 10)).astype(np.int64)
    A = absvals(X)
    S = (A == 48).sum(1).astype(np.int32)
    M = np.abs(m5_batch(X)).astype(np.int32)
    sc = (M - 48 * (16 - S)).astype(np.float64)
    best_sc = float(sc.max())
    best_M16 = int(M[S == 16].max()) if (S == 16).any() else -1
    best_x16 = None
    if (S == 16).any():
        i16 = int(np.where(S == 16)[0][int(np.argmax(M[S == 16]))])
        best_x16 = X[i16].copy()
    temps2 = np.geomspace(64.0, 2.0, C2)
    nsteps2 = 0
    while time.time() - t0 < budget:
        j = rng.integers(0, 10, size=C2)
        v = rng.integers(0, NAX, size=C2)
        cand = X.copy()
        cand[np.arange(C2), j] = v
        Ac = absvals(cand)
        Sc = (Ac == 48).sum(1).astype(np.int32)
        Mc = np.abs(m5_batch(cand)).astype(np.int32)
        scc = (Mc - 48 * (16 - Sc)).astype(np.float64)
        d = scc - sc
        acc = (d >= 0) | (rng.random(C2) < np.exp(-np.abs(d) / temps2))
        X[acc] = cand[acc]
        S[acc] = Sc[acc]
        M[acc] = Mc[acc]
        sc[acc] = scc[acc]
        if float(sc.max()) > best_sc:
            best_sc = float(sc.max())
            i = int(sc.argmax())
        m16 = M[S == 16]
        if m16.size and int(m16.max()) > best_M16:
            best_M16 = int(m16.max())
            j16 = int(np.where(S == 16)[0][int(np.argmax(m16))])
            best_x16 = X[j16].copy()
        nsteps2 += 1
    sa2_t = time.time() - t0
    print('  Z2 saturated search: %d steps x %d chains (%.0f s) ; best score = %.0f ; '
          'max |M5| with S=16 = %d' % (nsteps2, C2, sa2_t, best_sc, best_M16), flush=True)
    if best_x16 is not None:
        print('     S=16 witness: %s' % [ids[i] for i in best_x16], flush=True)
    R.claim('Z2', 'SATURATED-SET SEARCH: max |M5| among S = 16 tuples (penalised SA)', True,
            'best score = %.0f ; max |M5| at S=16 = %d ; tuple = %s'
            % (best_sc, best_M16, [ids[i] for i in best_x16] if best_x16 is not None else None))

    best = max(best_h, best_M16)
    R.claim('Z3', 'CROSS-CHECK: best |M5| >= 640/120', best >= 640,
            'outer SA best = %d ; saturated best = %d' % (best_h, best_M16))

    extra = {'Z1': {'best': best_h, 'outer': [ids[i] for i in best_o],
                    'steps': nsteps, 'chains': C, 'seconds': sa_t},
             'Z2': {'best_score': best_sc, 'best_M16': best_M16,
                    'tuple16': [ids[i] for i in best_x16] if best_x16 is not None else None,
                    'steps': nsteps2, 'chains': C2, 'seconds': sa2_t}}
    ok = R.finish(os.path.join(DATA, '41_e5_round25.json'), extra)
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
