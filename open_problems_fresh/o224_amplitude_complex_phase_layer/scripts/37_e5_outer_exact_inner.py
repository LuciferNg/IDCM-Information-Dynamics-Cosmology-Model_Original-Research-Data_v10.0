#!/usr/bin/env python3
"""O224 scripts/37_e5_outer_exact_inner.py -- round 21 (2026-12-30): outer-space (8-dim) search
with EXACT inner maximisation over (e, e') via the two-extremum separation identity.

ROUND-21 PRE-REGISTRATION (written BEFORE any number of this round is produced):

  U1  SEPARATION IDENTITY (inner exact): for a grid of outer settings
      (a,a',b,b',c,c',d,d'), verify on 24 pseudo-random outers that
          h(outer) = max_{e,e'} |M5| = max( |max_e F5(e) + max_e' G5(e')|,
                                            |min_e F5(e) + min_e' G5(e')| )
      agrees with brute-force max over all 62x62 pairs (e, e').
  U2  OUTER COORDINATE ASCENT WITH EXACT INNER (stronger than 10-dim coordinate ascent, because the
      inner pair (e, e') is optimised JOINTLY rather than alternately): pseudo-random restarts +
      coordinate ascent on the 8 outer coordinates, each candidate evaluated by h(outer).
      Budget: O224_R21_BUDGET seconds (default 900).
  U3  LOCAL OPTIMALITY IN OUTER SPACE: at the final best outer, for each of the 8 outer coordinates
      enumerate all 62 values with exact inner; report whether any single outer change improves.
  U4  CROSS-CHECK: final best |M5| >= 640/120 (round-17/18 value).

No float in any decision path; numpy integer arithmetic only.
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
    budget = float(os.environ.get('O224_R21_BUDGET', '900'))
    R = L.Report('37_e5_outer_exact_inner')
    print('=' * 100)
    print('O224 scripts/37 -- round 21: outer-space search with exact inner maximisation')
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

    terms4 = []
    terms1 = []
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
        """O: (n,8) outer settings -> (n,62) half-sum values over the free fifth setting."""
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

    def M5_brute(outer, e, ep):
        x = np.array([outer[0], outer[1], outer[2], outer[3], outer[4], outer[5],
                      outer[6], outer[7], e, ep], dtype=np.int64)
        tot = 0
        for eps, coef in terms4 + terms1:
            pos = [x[2 * j + eps[j]] for j in range(5)]
            tot += coef * e5_exact(*pos)
        return tot

    def e5_exact(a, b, c, d, e):
        s2 = [MUL[s][hx[a]] for s in range(NST)]
        s3 = [MUL[s2[s]][hx[b]] for s in range(NST)]
        s4 = [MUL[s3[s]][hx[c]] for s in range(NST)]
        s5 = [MUL[s4[s]][hx[d]] for s in range(NST)]
        return sum(K[s][a] * K[s2[s]][b] * K[s3[s]][c] * K[s4[s]][d] * K[s5[s]][e]
                   for s in range(NST))

    # ---------- U1: verify separation identity by brute force ----------
    rng = np.random.default_rng(20261231)
    ok_ident = True
    nchk = 24
    for t in range(nchk):
        outer = rng.integers(0, NAX, size=8).astype(np.int64)
        hv = int(h_batch(outer[None, :])[0])
        F = half(outer[None, :], terms4)[0].astype(np.int64)
        Gv = half(outer[None, :], terms1)[0].astype(np.int64)
        grid = np.abs(F[:, None] + Gv[None, :])
        bf = int(grid.max())
        if t < 4:
            # tie to the first-principles definition on the brute-force argmax pair
            i0, j0 = np.unravel_index(int(grid.argmax()), grid.shape)
            if abs(M5_brute(outer, int(i0), int(j0))) != bf:
                ok_ident = False
                break
        if hv != bf:
            ok_ident = False
            break
    print('  U1 separation identity: checked %d random outers, agree = %s' % (nchk, ok_ident),
          flush=True)
    R.claim('U1', 'SEPARATION IDENTITY: h(outer) = max(|max F + max G|, |min F + min G|) agrees '
                  'with brute-force over the extremal (e, e\') pairs on %d random outers' % nchk,
            ok_ident, 'checked = %d ; agree = %s' % (nchk, ok_ident))

    # round-17/18 incumbent
    inc_tuple = ['E03', 'V05', 'F02', 'V08', 'F01', 'E18', 'V09', 'E18', 'V01', 'F04']
    xinc = np.array([ids.index(s) for s in inc_tuple], dtype=np.int64)
    inc_outer = xinc[:8].copy()
    inc_h = int(h_batch(inc_outer[None, :])[0])
    print('  incumbent outer: %s -> h = %d/120' % ([ids[i] for i in inc_outer], inc_h), flush=True)

    # ---------- U2: outer coordinate ascent with exact inner ----------
    def climb_outer(o, sweeps=8):
        o = o.copy()
        cur = int(h_batch(o[None, :])[0])
        for _ in range(sweeps):
            imp = False
            for j in range(8):
                O = np.tile(o, (NAX, 1))
                O[:, j] = np.arange(NAX, dtype=np.int64)
                v = h_batch(O)
                i = int(v.argmax())
                if int(v[i]) > cur:
                    cur = int(v[i])
                    o[j] = i
                    imp = True
            if not imp:
                break
        return cur, o

    best = inc_h
    bo = inc_outer.copy()
    t0 = time.time()
    nr = 0
    while time.time() - t0 < budget:
        o = rng.integers(0, NAX, size=8).astype(np.int64)
        c, o = climb_outer(o)
        nr += 1
        if c > best:
            best, bo = c, o.copy()
    nr_s = time.time() - t0
    print('  outer restarts: %d in %.0f s ; best h = %d/120 at %s'
          % (nr, nr_s, best, [ids[i] for i in bo]), flush=True)
    R.claim('U2', 'OUTER COORDINATE ASCENT WITH EXACT INNER: %d random outer restarts (%.0f s) -> '
                  'best h = %d/120' % (nr, nr_s, best), True,
            'restarts = %d ; best = %d ; outer = %s' % (nr, best, [ids[i] for i in bo]))

    # ---------- U3: outer local optimality ----------
    imp3 = False
    best3 = best
    for j in range(8):
        O = np.tile(bo, (NAX, 1))
        O[:, j] = np.arange(NAX, dtype=np.int64)
        v = h_batch(O)
        if int(v.max()) > best3:
            best3 = int(v.max())
            imp3 = True
    print('  outer local optimality: improvement = %s ; best3 = %d' % (imp3, best3), flush=True)
    R.claim('U3', 'OUTER LOCAL OPTIMALITY: at the best outer, all 8 coordinates x 62 values with '
                  'exact inner; no single change improves', not imp3,
            'improved = %s ; best3 = %d' % (imp3, best3))

    R.claim('U4', 'CROSS-CHECK: final best |M5| >= 640/120', best >= 640,
            'best = %d ; incumbent h = %d' % (best, inc_h))

    extra = {'U1': {'checked': nchk, 'agree': ok_ident},
             'incumbent': {'outer': [ids[i] for i in inc_outer], 'h': inc_h},
             'U2': {'restarts': nr, 'seconds': nr_s, 'best': best,
                    'outer': [ids[i] for i in bo]},
             'U3': {'improved': imp3, 'best3': best3}}
    ok = R.finish(os.path.join(DATA, '37_e5_outer_exact_inner.json'), extra)
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
