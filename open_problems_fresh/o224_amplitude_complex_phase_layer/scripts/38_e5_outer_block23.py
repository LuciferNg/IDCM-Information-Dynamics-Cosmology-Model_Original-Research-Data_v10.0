#!/usr/bin/env python3
"""O224 scripts/38_e5_outer_block23.py -- round 22 (2026-12-30): exact outer 2-block and 3-block
maximisation for M5 (inner (e, e') always exact via the separation identity).

ROUND-22 PRE-REGISTRATION (written BEFORE any number of this round is produced):

  V1  OUTER 2-BLOCK EXACT: at the round-17/18 best outer, for every C(8,2) = 28 pair of outer
      coordinates enumerate all 62^2 = 3,844 values with exact inner; record whether any improves
      |M5| and the number of ties at 640.
  V2  OUTER 3-BLOCK EXACT: for every C(8,3) = 56 triple of outer coordinates enumerate all
      62^3 = 238,328 values with exact inner (56 x 238,328 = 13,346,368 h-evals); record whether
      any improves |M5| and the number of ties at 640.
  V3  CROSS-CHECK: best |M5| >= 640/120.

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
    R = L.Report('38_e5_outer_block23')
    print('=' * 100)
    print('O224 scripts/38 -- round 22: exact outer 2-block and 3-block maximisation')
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

    def halfbatch(O, terms):
        n = O.shape[0]
        outv = np.zeros((n, NAX), dtype=np.int32)
        for eps, coef in terms:
            base = np.zeros(n, dtype=np.int64)
            for j in range(4):
                base += strides[j] * O[:, 2 * j + eps[j]]
            outv += coef * t1[base[:, None] + er].astype(np.int32)
        return outv

    def h_batch(O):
        F = halfbatch(O, terms4)
        Gv = halfbatch(O, terms1)
        return np.maximum(np.abs(F.max(1) + Gv.max(1)), np.abs(F.min(1) + Gv.min(1)))

    inc_tuple = ['E03', 'V05', 'F02', 'V08', 'F01', 'E18', 'V09', 'E18', 'V01', 'F04']
    xinc = np.array([ids.index(s) for s in inc_tuple], dtype=np.int64)
    bo = xinc[:8].copy()
    base_h = int(h_batch(bo[None, :])[0])
    print('  incumbent outer: %s -> h = %d/120' % ([ids[i] for i in bo], base_h), flush=True)

    def blocks(cols):
        k = len(cols)
        N = NAX ** k
        O = np.tile(bo, (N, 1)).astype(np.int64)
        q = np.arange(N, dtype=np.int64)
        dig = np.empty((N, k), dtype=np.int8)
        for j in range(k - 1, -1, -1):
            dig[:, j] = (q % NAX).astype(np.int8)
            q //= NAX
        for j, c in enumerate(cols):
            O[:, c] = dig[:, j].astype(np.int64)
        return O

    # ---------------- V1: outer 2-block ----------------
    t0 = time.time()
    pairs = [(a, b) for a in range(8) for b in range(a + 1, 8)]
    best2 = base_h
    ties2 = 0
    imp2 = False
    for cols in pairs:
        O = blocks(cols)
        v = h_batch(O)
        mx = int(v.max())
        if mx > best2:
            best2 = mx
            imp2 = True
        ties2 += int((v == best2).sum())
    t2 = time.time() - t0
    print('  outer 2-block: pairs=%d N=%d best=%d ties=%d improved=%s (%.1f s)'
          % (len(pairs), len(pairs) * NAX ** 2, best2, ties2, imp2, t2), flush=True)
    R.claim('V1', 'OUTER 2-BLOCK EXACT: all 28 outer coordinate pairs x 62^2 values, exact inner',
            not imp2, 'best2 = %d ; ties640 = %d ; improved = %s ; %.1f s'
            % (best2, ties2, imp2, t2))

    # ---------------- V2: outer 3-block ----------------
    t0 = time.time()
    triples = [(a, b, c) for a in range(8) for b in range(a + 1, 8) for c in range(b + 1, 8)]
    best3 = base_h
    ties3 = 0
    imp3 = False
    CH = 400000
    for cols in triples:
        # process a triple in chunks to bound memory
        k = 3
        N = NAX ** k
        for start in range(0, N, CH):
            kk = min(CH, N - start)
            O = np.tile(bo, (kk, 1)).astype(np.int64)
            q = np.arange(start, start + kk, dtype=np.int64)
            dig = np.empty((kk, k), dtype=np.int8)
            for j in range(k - 1, -1, -1):
                dig[:, j] = (q % NAX).astype(np.int8)
                q //= NAX
            for j, c in enumerate(cols):
                O[:, c] = dig[:, j].astype(np.int64)
            hb = h_batch(O)
            m = int(hb.max())
            if m > best3:
                best3 = m
                imp3 = True
            ties3 += int((hb == 640).sum())
    t3 = time.time() - t0
    print('  outer 3-block: triples=%d N=%d best=%d ties640=%d improved=%s (%.0f s)'
          % (len(triples), len(triples) * NAX ** 3, best3, ties3, imp3, t3), flush=True)
    R.claim('V2', 'OUTER 3-BLOCK EXACT: all 56 outer coordinate triples x 62^3 values, exact inner',
            not imp3, 'best3 = %d ; ties640 = %d ; improved = %s ; %.0f s'
            % (best3, ties3, imp3, t3))

    best = max(best2, best3)
    R.claim('V3', 'CROSS-CHECK: best |M5| >= 640/120', best >= 640,
            'best = %d ; base = %d' % (best, base_h))

    extra = {'incumbent': {'outer': [ids[i] for i in bo], 'h': base_h},
             'V1': {'pairs': len(pairs), 'best': best2, 'ties': ties2,
                    'improved': bool(imp2), 'seconds': t2},
             'V2': {'triples': len(triples), 'best': best3, 'ties': ties3,
                    'improved': bool(imp3), 'seconds': t3}}
    ok = R.finish(os.path.join(DATA, '38_e5_outer_block23.json'), extra)
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
