#!/usr/bin/env python3
"""O224 scripts/40_e5_round24.py -- round 24 (2026-12-30): vertex-outer pool with exact inner,
saturation count search, and the structural profile of the 640 optimum.

ROUND-24 PRE-REGISTRATION (written BEFORE any number of this round is produced):

  Y1  VERTEX-OUTER POOL EXACT: outer (a,a',b,b',c,c',d,d') restricted to the first 8 vertex axes
      (8^8 = 16,777,216 outers) with (e,e') free and optimised EXACTLY (separation identity);
      record the exact max |M5| and its argmax (outer + the extremal e, e').
  Y2  SATURATION COUNT: maximise S(x) = #{t = 1..16 : |E5_t(x)| = 48} by local search over the
      10 settings (coordinate ascent + random restarts, declared budget 300 s).  Report the
      maximum S and (if S = 16) whether the alignment gives |M5| = 768.
  Y3  STRUCTURAL PROFILE of the round-17/18 640 optimum: the 16 term values (units of 16),
      max/min of F5(e) over all 62 e and of G5(e') over all 62 e'.
  Y4  CROSS-CHECK: the 640 tuple still evaluates to 640/120.

Exact integer arithmetic only (integer table); numpy as integer accelerator.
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
    budget = float(os.environ.get('O224_R24_BUDGET', '300'))
    R = L.Report('40_e5_round24')
    print('=' * 100)
    print('O224 scripts/40 -- round 24: vertex-outer pool, saturation count, profile of 640')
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
    strides = np.array([NAX ** 4, NAX ** 3, NAX ** 2, NAX, 1], dtype=np.int64)
    t1 = tbl.reshape(-1)
    er = np.arange(NAX, dtype=np.int64)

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

    # ---------------- Y1: vertex-outer pool ----------------
    vaxes = [i for i in range(NAX) if ids[i].startswith('V')]
    axes = np.array(vaxes[:8], dtype=np.int64)
    Kp = 8
    N = Kp ** 8
    t0 = time.time()
    best = -1
    best_pair = None
    CH = 200000
    for start in range(0, N, CH):
        kk = min(CH, N - start)
        q = np.arange(start, start + kk, dtype=np.int64)
        dig = np.empty((kk, 8), dtype=np.int8)
        for j in range(7, -1, -1):
            dig[:, j] = (q % Kp).astype(np.int8)
            q //= Kp
        O = axes[dig.astype(np.int64)]
        v = h_batch(O)
        i = int(v.argmax())
        if int(v[i]) > best:
            best = int(v[i])
            F = half(O[i:i + 1], terms4)[0]
            Gv = half(O[i:i + 1], terms1)[0]
            best_pair = (O[i].copy(), int(F.argmax()), int(Gv.argmax()))
    t1s = time.time() - t0
    bo, be, bep = best_pair
    print('  Y1 vertex-outer pool: N=%d max=%d/120 at outer=%s e=%s e\'=%s (%.0f s)'
          % (N, best, [ids[i] for i in bo], ids[be], ids[bep], t1s), flush=True)
    R.claim('Y1', 'VERTEX-OUTER POOL EXACT: outer in first 8 vertex axes (8^8 = 16,777,216), '
                  '(e, e\') free with exact inner', True,
            'max = %d/120 ; outer = %s ; e = %s ; e\' = %s ; %.0f s'
            % (best, [ids[i] for i in bo], ids[be], ids[bep], t1s))

    # ---------------- Y2: saturation count S(x) ----------------
    term_cols = [(coef, np.array([2 * j + eps[j] for j in range(5)], dtype=np.int64))
                 for eps, coef in terms4 + terms1]

    def absvals(X):
        X = np.asarray(X, dtype=np.int64)
        out = np.zeros((X.shape[0], 16), dtype=np.int32)
        for k, (coef, cols) in enumerate(term_cols):
            out[:, k] = np.abs(t1[X[:, cols] @ strides].astype(np.int32))
        return out

    rng = np.random.default_rng(20261231)
    bestS = -1
    bestx = None
    t0 = time.time()
    nr = 0
    while time.time() - t0 < budget:
        x = rng.integers(0, NAX, size=10).astype(np.int64)
        cur = int((absvals(x[None, :])[0] == 48).sum())
        for _ in range(10):
            imp = False
            for j in range(10):
                X = np.tile(x, (NAX, 1))
                X[:, j] = np.arange(NAX, dtype=np.int64)
                v = (absvals(X) == 48).sum(1)
                i = int(v.argmax())
                if int(v[i]) > cur:
                    cur = int(v[i])
                    x[j] = i
                    imp = True
            if not imp:
                break
        nr += 1
        if cur > bestS:
            bestS = cur
            bestx = x.copy()
    t2s = time.time() - t0
    av = absvals(bestx[None, :])[0]
    m5 = sum(coef * int(t1[bestx[cols] @ strides]) for coef, cols in term_cols)
    print('  Y2 saturation: %d restarts (%.0f s) ; max S = %d/16 at %s ; |M5| there = %d'
          % (nr, t2s, bestS, [ids[i] for i in bestx], abs(m5)), flush=True)
    R.claim('Y2', 'SATURATION COUNT: local search max of S(x) = #{|E5_t| = 48} over 16 terms',
            True, 'max S = %d/16 ; restarts = %d ; |M5| at max-S tuple = %d'
            % (bestS, nr, abs(m5)))

    # ---------------- Y3: structural profile of the 640 optimum ----------------
    xs = [ids.index(s) for s in
          ['E03', 'V05', 'F02', 'V08', 'F01', 'E18', 'V09', 'E18', 'V01', 'F04']]
    xsa = np.array(xs, dtype=np.int64)
    prof = absvals(xsa[None, :])[0]
    F = half(xsa[None, :8], terms4)[0]
    Gv = half(xsa[None, :8], terms1)[0]
    m5s = sum(coef * int(t1[xsa[cols] @ strides]) for coef, cols in term_cols)
    print('  Y3 profile: 16 |E5| terms (units 16) = %s' % ((prof // 16).tolist()), flush=True)
    print('  Y3 F5 max/min over 62 e = %d/%d ; G5 max/min over 62 e\' = %d/%d ; |M5| = %d'
          % (int(F.max()), int(F.min()), int(Gv.max()), int(Gv.min()), abs(m5s)), flush=True)
    R.claim('Y3', 'STRUCTURAL PROFILE of the 640 optimum: 16 term magnitudes (units 16), '
                  'F5/G5 extrema over 62 settings', True,
            'terms = %s ; Fmax=%d Fmin=%d Gmax=%d Gmin=%d |M5|=%d'
            % ((prof // 16).tolist(), int(F.max()), int(F.min()), int(Gv.max()), int(Gv.min()),
               abs(m5s)))

    R.claim('Y4', 'CROSS-CHECK: the 640 tuple evaluates to 640/120', abs(m5s) == 640,
            '|M5| = %d' % abs(m5s))

    extra = {'Y1': {'N': N, 'max': best, 'outer': [ids[i] for i in bo],
                    'e': ids[be], 'ep': ids[bep], 'seconds': t1s},
             'Y2': {'maxS': bestS, 'restarts': nr, 'seconds': t2s,
                    'tuple': [ids[i] for i in bestx], 'm5': int(abs(m5))},
             'Y3': {'terms_units16': (prof // 16).tolist(),
                    'Fmax': int(F.max()), 'Fmin': int(F.min()),
                    'Gmax': int(Gv.max()), 'Gmin': int(Gv.min())}}
    ok = R.finish(os.path.join(DATA, '40_e5_round24.json'), extra)
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
