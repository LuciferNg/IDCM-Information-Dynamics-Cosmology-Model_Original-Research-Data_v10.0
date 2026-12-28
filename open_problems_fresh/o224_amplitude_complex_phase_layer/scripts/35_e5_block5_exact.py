#!/usr/bin/env python3
"""O224 scripts/35_e5_block5_exact.py -- round 19 (2026-12-29): exact 5-block maximisation for M5.

ROUND-19 PRE-REGISTRATION (written BEFORE any number of this round is produced):

  S1  EXACT 5-BLOCK (primed fixed): take the round-17/18 best tuple
      (E03,V05,F02,V08,F01,E18,V09,E18,V01,F04) = (a,a',b,b',c,c',d,d',e,e'); fix the five PRIMED
      settings (a',b',c',d',e') and enumerate ALL 62^5 = 916,132,832 assignments of the five
      unprimed settings (a,b,c,d,e) exactly (integer table lookups).  Record the exact max |M5|.
  S2  EXACT 5-BLOCK (unprimed fixed): symmetrically fix the five unprimed settings and enumerate
      all 62^5 assignments of the primed ones.  Record the exact max |M5|.
  S3  ITERATE: if S1 or S2 improves the incumbent, set the new incumbent tuple and repeat S1/S2
      (alternating exact block maximisation) until no improvement (report the number of rounds).
  S4  CROSS-CHECK: final best |M5| >= 640/120 (round 17/18 value).

Declared bookkeeping: each block pass evaluates 62^5 tuples x 16 table lookups (integer only).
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
    R = L.Report('35_e5_block5_exact')
    print('=' * 100)
    print('O224 scripts/35 -- round 19: exact 5-block maximisation for M5')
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

    def block_pass(fixed, enum_side):
        """enum_side=0: enumerate the UNPRIMED five (fixed = primed values);
        enum_side=1: enumerate the PRIMED five (fixed = unprimed values)."""
        best = -1
        best_u = None
        N = NAX ** 5
        CH = 4000000
        t0 = time.time()
        for start in range(0, N, CH):
            kk = min(CH, N - start)
            q = np.arange(start, start + kk, dtype=np.int64)
            digits = np.empty((kk, 5), dtype=np.int8)
            for j in range(4, -1, -1):
                digits[:, j] = (q % NAX).astype(np.int8)
                q //= NAX
            out = np.zeros(kk, dtype=np.int32)
            for eps, coef in terms:
                idxs = np.zeros(kk, dtype=np.int64)
                for j in range(5):
                    if eps[j] == enum_side:
                        idxs += strides[j] * digits[:, j]
                    else:
                        idxs += strides[j] * fixed[j]
                out += coef * t1[idxs].astype(np.int32)
            av = np.abs(out)
            i = int(av.argmax())
            if int(av[i]) > best:
                best = int(av[i])
                best_u = digits[i].copy()
        return best, best_u, time.time() - t0

    # incumbent from round 17/18
    start_tuple = ['E03', 'V05', 'F02', 'V08', 'F01', 'E18', 'V09', 'E18', 'V01', 'F04']
    x = np.array([ids.index(s) for s in start_tuple], dtype=np.int64)
    best_val = abs(int(M5_exact([int(v) for v in x])))
    print('  incumbent: %s -> |M5| = %d/120' % (start_tuple, best_val), flush=True)

    rounds = []
    # S1: fix primed (odd positions), enumerate unprimed
    b1, u1, t1s = block_pass([int(x[1]), int(x[3]), int(x[5]), int(x[7]), int(x[9])], 0)
    print('  S1 fix primed, enumerate unprimed: max = %d/120 in %.0f s' % (b1, t1s), flush=True)
    improved1 = b1 > best_val
    if improved1:
        x = np.array([u1[0], x[1], u1[1], x[3], u1[2], x[5], u1[3], x[7], u1[4], x[9]],
                     dtype=np.int64)
        best_val = b1
    # S2: fix unprimed (even positions), enumerate primed
    b2, u2, t2s = block_pass([int(x[0]), int(x[2]), int(x[4]), int(x[6]), int(x[8])], 1)
    print('  S2 fix unprimed, enumerate primed: max = %d/120 in %.0f s' % (b2, t2s), flush=True)
    improved2 = b2 > best_val
    if improved2:
        x = np.array([x[0], u2[0], x[2], u2[1], x[4], u2[2], x[6], u2[3], x[8], u2[4]],
                     dtype=np.int64)
        best_val = b2

    # S3: alternate until no improvement (bounded)
    it = 0
    while improved1 or improved2:
        it += 1
        if it > 5:
            break
        improved1 = improved2 = False
        bp, up, _ = block_pass([int(x[1]), int(x[3]), int(x[5]), int(x[7]), int(x[9])], 0)
        if bp > best_val:
            x = np.array([up[0], x[1], up[1], x[3], up[2], x[5], up[3], x[7], up[4], x[9]],
                         dtype=np.int64)
            best_val = bp
            improved1 = True
        bu, uu, _ = block_pass([int(x[0]), int(x[2]), int(x[4]), int(x[6]), int(x[8])], 1)
        if bu > best_val:
            x = np.array([x[0], uu[0], x[2], uu[1], x[4], uu[2], x[6], uu[3], x[8], uu[4]],
                         dtype=np.int64)
            best_val = bu
            improved2 = True
        rounds.append({'iter': it, 'bp': bp, 'bu': bu})

    ex = abs(M5_exact([int(v) for v in x]))
    print('  final: |M5| = %d/120 at %s (exact %d)' % (best_val, [ids[i] for i in x], ex),
          flush=True)

    R.claim('S1', 'EXACT 5-BLOCK (primed fixed): all 62^5 = 916,132,832 unprimed assignments '
                  'enumerated exactly', b1 >= 0,
            'max = %d/120 ; improved = %s ; %.0f s' % (b1, improved1, t1s))
    R.claim('S2', 'EXACT 5-BLOCK (unprimed fixed): all 62^5 primed assignments enumerated exactly',
            b2 >= 0, 'max = %d/120 ; improved = %s ; %.0f s' % (b2, improved2, t2s))
    R.claim('S3', 'ALTERNATING EXACT BLOCK MAXIMISATION: number of improvement iterations = %d'
            % it, True, 'iterations = %d ; rounds = %s' % (it, rounds))
    R.claim('S4', 'CROSS-CHECK: final best |M5| >= 640/120', best_val >= 640,
            'final = %d ; exact = %d' % (best_val, ex))

    extra = {'incumbent_start': start_tuple,
             'S1': {'max': b1, 'seconds': t1s, 'improved': bool(improved1)},
             'S2': {'max': b2, 'seconds': t2s, 'improved': bool(improved2)},
             'S3': {'iterations': it, 'rounds': rounds},
             'final': {'best': best_val, 'tuple': [ids[i] for i in x], 'exact': ex}}
    ok = R.finish(os.path.join(DATA, '35_e5_block5_exact.json'), extra)
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
