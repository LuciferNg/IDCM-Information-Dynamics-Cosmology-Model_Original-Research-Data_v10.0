#!/usr/bin/env python3
"""O224 scripts/39_symmetry_tiebreak.py -- round 23 (2026-12-30): does the icosahedral group give an
exact symmetry of the frozen machine (and hence of M5)?

ROUND-23 PRE-REGISTRATION (written BEFORE any number of this round is produced):

  W1  AXIS ACTION: for all 120 rotations g of 2I, the map u_a -> R_g u_a permutes the 62 frozen
      axes bijectively; record the number of DISTINCT permutations (= 60 expected since +-q give
      the same rotation).
  W2  TIE COUNT: in the frozen readout K[s][a] the tie branch (u_a . R_s nref == 0) is taken T
      times out of 120 x 62 = 7,440 entries; record T.
  W3  EQUIVARIANCE: with the natural state relabelling tau (induced by v_s -> R_g v_s on the 12
      vertices) check K[s][a] == K[tau(s)][sigma_g(a)] for all s,a; record the mismatch count M.
      Also test whether ANY row permutation tau can make the equivariance exact (row matching by
      pattern hash for all 120 g): record whether an exact tau exists.
  W4  ORBIT VALUES: apply sigma_g (axis permutation) to all ten settings of the round-17/18 best
      tuple x* = (E03,V05,F02,V08,F01,E18,V09,E18,V01,F04); compute |M5| for all 120 g; report
      the distribution (count at 640, min, max).
  W5  SANITY: g = identity gives 640/120.

Exact arithmetic only (lib2i Q(sqrt5) for the geometry, integer table for M5).
"""
import json
import os
import sys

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


def main():
    R = L.Report('39_symmetry_tiebreak')
    print('=' * 100)
    print('O224 scripts/39 -- round 23: icosahedral symmetry vs frozen tie rule')
    print('=' * 100, flush=True)

    G, idx, MUL, U, ids, types, hx, K = L.load_machine()

    def vkey(v):
        return tuple((c[0].numerator, c[0].denominator, c[1].numerator, c[1].denominator)
                     for c in v)

    ukey = {vkey(U[a]): a for a in range(NAX)}

    # ---------------- W1: axis action ----------------
    perm = []
    ok_perm = True
    for g in range(NST):
        q = G[g]
        pr = []
        for a in range(NAX):
            w = L.rot_ref(q, U[a])
            pr.append(ukey.get(vkey(w), -1))
        if -1 in pr or len(set(pr)) != NAX:
            ok_perm = False
        perm.append(tuple(pr))
    ndist = len(set(perm))
    print('  W1: all axis maps bijective = %s ; distinct perms = %d' % (ok_perm, ndist), flush=True)
    R.claim('W1', 'AXIS ACTION: all 120 rotations of 2I permute the 62 frozen axes bijectively',
            ok_perm and ndist == 60, 'bijective = %s ; distinct = %d' % (ok_perm, ndist))

    # ---------------- W2: tie count ----------------
    nref = U[0]
    vvec = [L.rot_ref(G[s], nref) for s in range(NST)]
    ties = 0
    for s in range(NST):
        v = vvec[s]
        for a in range(NAX):
            u = U[a]
            dot = L.add(L.add(L.mul(u[0], v[0]), L.mul(u[1], v[1])), L.mul(u[2], v[2]))
            if L.sgn(dot) == 0:
                ties += 1
    print('  W2: tie entries = %d / %d' % (ties, NST * NAX), flush=True)
    R.claim('W2', 'TIE COUNT in frozen readout K', True,
            'ties = %d of %d entries' % (ties, NST * NAX))

    # ---------------- W3: equivariance ----------------
    vmap = {}
    for s in range(NST):
        k = vkey(vvec[s])
        vmap.setdefault(k, s)
    mism = 0
    tot = 0
    for g in range(NST):
        pr = perm[g]
        for s in range(NST):
            vs = L.rot_ref(G[g], vvec[s])
            t = vmap[vkey(vs)]
            for a in range(NAX):
                tot += 1
                if K[s][a] != K[t][pr[a]]:
                    mism += 1
    # any exact tau by row matching?
    rows = {}
    for s in range(NST):
        rows.setdefault(tuple(K[s]), s)
    exact_tau = 0
    for g in range(NST):
        pr = perm[g]
        # proper: permuted row = [K[s][pr[a]] for a in range(NAX)] must be some row of K
        hits = 0
        for s in range(NST):
            row = tuple(K[s][pr[a]] for a in range(NAX))
            if row in rows:
                hits += 1
        if hits == NST:
            exact_tau += 1
    print('  W3: mismatch = %d / %d ; g with exact row-permutation tau = %d'
          % (mism, tot, exact_tau), flush=True)
    R.claim('W3', 'EQUIVARIANCE of the frozen K under the icosahedral axis action (natural tau)',
            True, 'mismatch = %d/%d ; exact tau exists for %d of 120 g' % (mism, tot, exact_tau))

    # ---------------- W4: orbit values ----------------
    tbl = np.load(TBL_PATH)
    t1 = tbl.reshape(-1)
    strides = np.array([NAX ** 4, NAX ** 3, NAX ** 2, NAX, 1], dtype=np.int64)
    terms = []
    for mask in range(1 << 5):
        eps = tuple((mask >> j) & 1 for j in range(5))
        w = sum(eps)
        if w % 2 == 0:
            terms.append((eps, 1 if (w // 2) % 2 == 0 else -1))

    def M5_of(x):
        tot = 0
        for eps, coef in terms:
            pos = [int(x[2 * j + eps[j]]) for j in range(5)]
            flat = sum(int(strides[j]) * pos[j] for j in range(5))
            tot += coef * int(t1[flat])
        return tot

    xstar = [ids.index(s) for s in
             ['E03', 'V05', 'F02', 'V08', 'F01', 'E18', 'V09', 'E18', 'V01', 'F04']]
    vals = []
    for g in range(NST):
        xt = [perm[g][v] for v in xstar]
        vals.append(abs(M5_of(xt)))
    n640 = sum(1 for v in vals if v == 640)
    print('  W4: orbit |M5| values: count640 = %d ; min = %d ; max = %d'
          % (n640, min(vals), max(vals)), flush=True)
    R.claim('W4', 'ORBIT VALUES: |M5| of the 120 axis-permuted copies of the best tuple',
            True, 'count640 = %d ; min = %d ; max = %d' % (n640, min(vals), max(vals)))

    R.claim('W5', 'SANITY: identity permutation gives 640/120', vals[0] == 640,
            'g=0 value = %d' % vals[0])

    extra = {'W1': {'bijective': bool(ok_perm), 'distinct_perms': ndist},
             'W2': {'ties': ties, 'entries': NST * NAX},
             'W3': {'mismatch': mism, 'total': tot, 'exact_tau_g': exact_tau},
             'W4': {'count640': n640, 'min': min(vals), 'max': max(vals),
                    'hist': {str(v): vals.count(v) for v in sorted(set(vals))}}}
    ok = R.finish(os.path.join(DATA, '39_symmetry_tiebreak.json'), extra)
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
