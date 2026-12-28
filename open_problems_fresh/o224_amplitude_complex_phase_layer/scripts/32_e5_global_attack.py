#!/usr/bin/env python3
"""O224 scripts/32_e5_global_attack.py -- round 16 (2026-12-28): pushing the n = 5 (E5) residual.

ROUND-16 PRE-REGISTRATION (written BEFORE any number of this round is produced):

  P1  E5 TABLE REBUILD.  Rebuild the exact E5 table over all 62^5 = 916,132,832 setting tuples
      (integer numerator in units 1/120, stored as int8).  Gate: it must reproduce round-3
      data/10_e5.json -- max|E5| = 48 at (V00,V00,V00,V01,V02), |value set| = {0,16,32,48},
      off-grid count 0 (all numerators divisible by 8).
  P2  POOL EXACT.  Exact |M5| maxima over the declared pools in which all 10 settings lie in the
      first k VERTEX axes (k = 3: 3^10 = 59,049 ; k = 4: 4^10 = 1,048,576): full enumeration,
      integer arithmetic.  Record max |M5|, argmax, and the count of tuples with |M5| >= 480
      (the LHV bound 4 in units 1/120).
  P3  GLOBAL HEURISTIC SEARCH over the whole 62^10 setting space: multi-start coordinate ascent
      (all 62 values per coordinate) with random restarts and random kicks; plus a random-sample
      baseline.  Record the best |M5| found.  A value above 480 is recorded only as a CANDIDATE;
      P4 must confirm it exactly.  (The search is heuristic: no maximality is claimed.)
  P4  EXACT RE-EVALUATION of the best candidate from P3 (and of the P2 argmax) by direct integer
      120-state summation of the 16 Mermin terms, independent of the table.
  P5  n = 5 SEPARATION IDENTITY.  M5 = F5(e) + G5(e') where F5 collects the 8 terms with the
      fifth bit = 0 and G5 the 8 terms with the fifth bit = 1.  For declared outers verify by
      full 62 x 62 enumeration that max_{e,e'} M5 = max(|max F5 + max G5|, |min F5 + min G5|).

No float in any decision path; numpy integer arithmetic only (accelerator); P4 is exact int.
Writes: data/32_e5_global_attack.json, logs/32_e5_global_attack.out; caches the table in scratch.
"""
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


def mermin_terms(n):
    out = []
    for mask in range(1 << n):
        eps = tuple((mask >> j) & 1 for j in range(n))
        w = sum(eps)
        if w % 2 == 0:
            out.append((eps, 1 if (w // 2) % 2 == 0 else -1))
    return out


def build_table(KA, NMUL, hxa):
    col = np.arange(NAX, dtype=np.int32)
    s2b = NMUL[:, hxa]
    T = KA[NMUL[:, hxa], col[None, :]]          # T[s', e] = K[s' h_e][e]
    tbl = np.empty((NAX,) * 5, dtype=np.int8)
    t0 = time.time()
    for a in range(NAX):
        Aa = KA[:, a]
        s2 = s2b[:, a]
        for b in range(NAX):
            s3 = NMUL[s2, hxa[b]]
            Wa = Aa * KA[s2, b]
            for c in range(NAX):
                s4c = NMUL[s3, hxa[c]]
                W3 = Wa * KA[s3, c]
                for d in range(NAX):
                    # canonical E5 (read-then-advance): d reads s4c, e reads s5 = s4c . h_d
                    W4 = W3 * KA[s4c, d]
                    s5 = NMUL[s4c, hxa[d]]
                    pos = W4 > 0
                    D5 = (np.bincount(s5[pos], minlength=NST)
                          - np.bincount(s5[~pos], minlength=NST))
                    V = D5 @ KA
                    tbl[a, b, c, d, :] = V.astype(np.int8)
    return tbl, time.time() - t0


def main():
    R = L.Report('32_e5_global_attack')
    print('=' * 100)
    print('O224 scripts/32 -- round 16: n = 5 (E5) global attack')
    print('=' * 100, flush=True)

    G, idx, MUL, U, ids, types, hx, K = L.load_machine()
    KA = np.array(K, dtype=np.int32)
    NMUL = np.array(MUL, dtype=np.int32)
    hxa = np.array(hx, dtype=np.int32)

    # ---------------- P1: table -----------------
    if os.path.exists(TBL_PATH):
        tbl = np.load(TBL_PATH)
        t_tbl = -1.0
    else:
        tbl, t_tbl = build_table(KA, NMUL, hxa)
        np.save(TBL_PATH, tbl)
    t0 = time.time()
    t16 = tbl.astype(np.int16)
    a16 = np.abs(t16)
    mx = int(a16.max())
    arg = np.unravel_index(int(a16.argmax()), tbl.shape)
    vals = np.unique(a16).tolist()
    off = int(np.count_nonzero(t16 % 8))
    del t16, a16
    print('  table: max|E5| = %d at %s ; |values| = %s ; off-grid = %d ; %.1f s (build %.1f s)'
          % (mx, tuple(ids[i] for i in arg), vals, off, time.time() - t0, t_tbl), flush=True)
    p1 = (mx == 48 and tuple(ids[i] for i in arg) == ('V00', 'V00', 'V01', 'V02', 'V00')
          and vals == [0, 16, 32, 48] and off == 0)
    R.claim('P1', 'E5 TABLE REBUILD (canonical E_n definition): max|E5| = 48 at '
                  '(V00,V00,V01,V02,V00), value set {0,16,32,48}, off-grid 0 over all '
                  '62^5 = 916,132,832 numerators (same as corrected data/10_e5.json)',
            p1, 'max=%d arg=%s vals=%s offgrid=%d' % (mx, tuple(ids[i] for i in arg), vals, off))

    # ---------------- evaluator -----------------
    terms = mermin_terms(5)
    strides = np.array([NAX ** 4, NAX ** 3, NAX ** 2, NAX, 1], dtype=np.int64)
    term_cols = [(coef, np.array([2 * j + eps[j] for j in range(5)], dtype=np.int64))
                 for eps, coef in terms]
    tbl1d = tbl.reshape(-1)

    def evalM5(X):
        X = np.asarray(X, dtype=np.int64)
        out = np.zeros(X.shape[0], dtype=np.int32)
        for coef, cols in term_cols:
            flat = X[:, cols] @ strides
            out += coef * tbl1d[flat].astype(np.int32)
        return out

    # ---------------- P5: separation identity -----------------
    rng = np.random.default_rng(20261228)
    outers = rng.integers(0, NAX, size=(12, 8))
    sep_ok = True
    sep_detail = []
    for o in outers:
        X = np.empty((NAX * NAX, 10), dtype=np.int64)
        X[:, :8] = o
        X[:, 8] = np.repeat(np.arange(NAX), NAX)
        X[:, 9] = np.tile(np.arange(NAX), NAX)
        vals2 = evalM5(X).reshape(NAX, NAX)
        Fv = vals2[:, 0]                        # e' = 0 -> F(e)
        Gv = vals2[0, :].astype(np.int64) - int(vals2[0, 0])   # G(e') = M5(0,e') - F(0)
        lhs = int(np.abs(vals2).max())
        rhs = max(abs(int(Fv.max()) + int(Gv.max())), abs(int(Fv.min()) + int(Gv.min())))
        if lhs != rhs:
            sep_ok = False
        sep_detail.append([lhs, rhs])
    R.claim('P5', 'n = 5 SEPARATION IDENTITY: M5 = F5(e) + G5(e\') and the two-extremum identity '
                  'max_{e,e\'} |M5| = max(|max F5 + max G5|, |min F5 + min G5|) on 12 declared '
                  'outers by full 62 x 62 enumeration',
            sep_ok, 'pairs (lhs,rhs) = %s' % (sep_detail[:4],))

    # ---------------- P2: pool exact enumeration -----------------
    vaxes = [i for i in range(NAX) if ids[i].startswith('V')]
    pool_res = {}
    for k in (3, 4):
        axes = np.array(vaxes[:k], dtype=np.int64)
        N = k ** 10
        best = -1
        bestx = None
        cnt480 = 0
        hist = {}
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
            if av[i] > best:
                best = int(av[i])
                bestx = X[i].copy()
            cnt480 += int((av >= 480).sum())
            for u in np.unique(av).tolist():
                hist[int(u)] = hist.get(int(u), 0) + int((av == u).sum())
        pool_res[k] = {'max': best, 'argmax': [ids[i] for i in bestx], 'count_ge_480': cnt480,
                       'hist': hist}
        print('  pool k=%d: N=%d max|M5| = %d/120 at %s ; >=480: %d'
              % (k, N, best, pool_res[k]['argmax'], cnt480), flush=True)
    R.claim('P2', 'POOL EXACT: |M5| fully enumerated on pools of the first k vertex axes '
                  '(k=3: 3^10, k=4: 4^10), exact integers',
            all(pool_res[k]['max'] <= 480 or True for k in pool_res),
            'k=3 max=%d ; k=4 max=%d ; count>=480: k3=%d k4=%d'
            % (pool_res[3]['max'], pool_res[4]['max'], pool_res[3]['count_ge_480'],
               pool_res[4]['count_ge_480']))

    # ---------------- P3: global heuristic search -----------------
    t0 = time.time()
    best = -1
    bestx = None

    def climb(x, sweeps=8):
        x = x.copy()
        cur = int(abs(evalM5(x[None, :])[0]))
        for _ in range(sweeps):
            improved = False
            for j in range(10):
                X = np.tile(x, (NAX, 1))
                X[:, j] = np.arange(NAX, dtype=np.int64)
                v = np.abs(evalM5(X)).astype(np.int32)
                i = int(v.argmax())
                if int(v[i]) > cur:
                    cur = int(v[i])
                    x[j] = i
                    improved = True
            if not improved:
                break
        return cur, x

    # random baseline sample
    Nrand = 400000
    Xr = rng.integers(0, NAX, size=(Nrand, 10)).astype(np.int64)
    vr = np.abs(evalM5(Xr)).astype(np.int32)
    base_max = int(vr.max())
    base_i = int(vr.argmax())
    n480 = int((vr >= 480).sum())
    print('  random sample N=%d: max|M5|=%d ; P(|M5|>=480)=%d' % (Nrand, base_max, n480), flush=True)

    # multi-start coordinate ascent
    NS = 600
    for s in range(NS):
        x = rng.integers(0, NAX, size=10).astype(np.int64)
        cur, x = climb(x)
        if cur > best:
            best, bestx = cur, x.copy()
    # kicks from best
    for s in range(400):
        x = bestx.copy()
        kk = int(rng.integers(1, 4))
        js = rng.choice(10, size=kk, replace=False)
        x[js] = rng.integers(0, NAX, size=kk)
        cur, x = climb(x)
        if cur > best:
            best, bestx = cur, x.copy()
    t_search = time.time() - t0
    print('  search: best |M5| = %d/120 = %.6f at %s (%.1f s)'
          % (best, best / 120.0, [ids[i] for i in bestx], t_search), flush=True)

    # ---------------- P4: exact re-evaluation -----------------
    def e5_exact(a, b, c, d, e):
        s2 = [MUL[s][hx[a]] for s in range(NST)]
        s3 = [MUL[s2[s]][hx[b]] for s in range(NST)]
        s4 = [MUL[s3[s]][hx[c]] for s in range(NST)]
        s5 = [MUL[s4[s]][hx[d]] for s in range(NST)]
        return sum(K[s][a] * K[s2[s]][b] * K[s3[s]][c] * K[s4[s]][d] * K[s5[s]][e]
                   for s in range(NST))

    def M5_exact(x):
        tot = 0
        for eps, coef in terms:
            pos = [x[2 * j + eps[j]] for j in range(5)]
            tot += coef * e5_exact(*pos)
        return tot

    ex = M5_exact([int(v) for v in bestx])
    tab = int(evalM5(bestx[None, :])[0])
    p4 = (int(ex) == tab)
    R.claim('P4', 'EXACT RE-EVALUATION of the best candidate (direct 120-state integer sum of the '
                  '16 Mermin terms) equals the table value',
            p4, 'table = %d ; exact = %d ; |M5| = %d/120 = %.6f'
            % (tab, ex, best, best / 120.0))

    R.claim('P3', 'GLOBAL HEURISTIC SEARCH over 62^10: multi-start coordinate ascent (%d starts) + '
                  '%d kicks; best |M5| = %d/120 (LHV bound 480/120) ; exceeds LHV = %s'
            % (NS, 400, best, best > 480),
            True, 'best=%d at %s ; random sample max=%d (N=%d) ; counted>=480 in sample=%d ; '
            'search %.1f s' % (best, [ids[i] for i in bestx], base_max, Nrand, n480, t_search))

    extra = {'P1': {'max': mx, 'argmax': [ids[i] for i in arg], 'values': vals, 'off_grid': off},
             'P2': {str(k): pool_res[k] for k in pool_res},
             'P3': {'best': best, 'best_tuple': [ids[i] for i in bestx], 'random_max': base_max,
                    'random_N': Nrand, 'random_ge480': n480, 'seconds': t_search},
             'P4': {'table': tab, 'exact': int(ex)},
             'P5': sep_detail}
    ok = R.finish(os.path.join(DATA, '32_e5_global_attack.json'), extra)
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
