#!/usr/bin/env python3
"""O224 scripts/22_sq3_fixed_axis_search.py (round 8, SQ3, 2026-12-28).

SQ3: for a FIXED axis set the exact max of M4 over C_2I is < 8 (the GF(2) system of scripts/21 is
UNSAT there).  This script computes structural facts and pushes the bounds.

FACTS / CLAIMS (pre-registered).
  U1  The 960x960 GF(2) system of scripts/21 has rank 599 for both declared axis sets
      ('argmax' and 'first8') => codimension 361.  (SQ3 = syndrome-decoding / coset-leader
      problem: min number of violated equations K, with M4_num = 960 - 2K.)
  U2  z3 pseudo-Boolean minimisation (PbLe on 960 violation indicators) does not decide even
      the feasible threshold within 120 s per query -> reported as unknown (documented).
  U3  Simulated annealing over the 8 response tables (960 bits) improves the best known K.
      Each variable appears in exactly 4 equations, so a flip toggles 4 violation flags.
  U4  Every reported value is verified by direct integer evaluation (960 = 8 terms x 120 states).

Exact integers only.  No float in any decision (SA acceptance uses integer thresholds).
"""
import json
import os
import random
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import lib2i as L                                                             # noqa: E402

DATA = os.path.join(ROOT, 'data')


def terms4():
    out = []
    for mask in range(16):
        eps = tuple((mask >> j) & 1 for j in range(4))
        w = sum(eps)
        if w % 2 == 0:
            out.append((eps, 1 if (w // 2) % 2 == 0 else -1))
    return out


TERMS = terms4()


def build_eqs(ax, MUL, hx, n):
    """list of (4 variable ids, rhs bit) for the 960 equations."""
    bits = [[ax[0], ax[1]], [ax[2], ax[3]], [ax[4], ax[5]], [ax[6], ax[7]]]

    def vid(j, b, s):
        return (j * 2 + b) * n + s

    eqs = []
    for eps, coef in TERMS:
        for s in range(n):
            s1 = int(MUL[s][hx[bits[0][eps[0]]]])
            s2 = int(MUL[s1][hx[bits[1][eps[1]]]])
            s3 = int(MUL[s2][hx[bits[2][eps[2]]]])
            eqs.append((vid(0, eps[0], s), vid(1, eps[1], s1), vid(2, eps[2], s2), vid(3, eps[3], s3),
                        0 if coef == 1 else 1))
    return eqs


def var_incidence(eqs, N):
    inc = [[] for _ in range(N)]
    for i, (a, b, c, d, r) in enumerate(eqs):
        for v in (a, b, c, d):
            inc[v].append(i)
    return inc


def rank_gf2(rows):
    basis = {}
    for r in rows:
        while r:
            p = r.bit_length() - 1
            if p in basis:
                r ^= basis[p]
            else:
                basis[p] = r
                break
    return len(basis)


def sa(eqs, inc, N, K0, iters, seed, T_start=4, T_end=1):
    """simulated annealing on the 960 bits.  cost = number of violated equations."""
    rng = random.Random(seed)
    x = [0] * N
    viol = [((x[a] ^ x[b] ^ x[c] ^ x[d]) != r) for (a, b, c, d, r) in eqs]
    cost = sum(viol)
    best = cost
    bestx = x[:]
    for it in range(iters):
        # geometric cooling in integer milli-units (no float decisions)
        T = max(T_end, T_start - (T_start - T_end) * it // max(1, iters - 1))
        v = rng.randrange(N)
        d = 0
        for e in inc[v]:
            a, b, c, dd, r = eqs[e]
            new = ((x[a] ^ x[b] ^ x[c] ^ x[dd] ^ 1) != r)
            d += (1 if new else 0) - (1 if viol[e] else 0)
        if d <= 0:
            acc = True
        else:
            # integer acceptance: accept with probability ~ 1/T^d  (u * T^d < 1000)
            u = rng.randrange(0, 1000)
            acc = (u * (T ** d) < 1000)
        if acc:
            x[v] ^= 1
            for e in inc[v]:
                a, b, c, dd, r = eqs[e]
                viol[e] = ((x[a] ^ x[b] ^ x[c] ^ x[dd]) != r)
            cost += d
            if cost < best:
                best = cost
                bestx = x[:]
    return best, bestx, cost


def eval_M4_from_bits(x, eqs, n):
    """direct evaluation: M4_num = 960 - 2K."""
    K = sum(1 for (a, b, c, d, r) in eqs if ((x[a] ^ x[b] ^ x[c] ^ x[d]) != r))
    return 960 - 2 * K, K


def main():
    G, idx, MUL, U, ids, types, hx, Kmat = L.load_machine()
    n = len(G)
    MUL = np.asarray(MUL, dtype=np.int64)
    hx = np.asarray(hx, dtype=np.int64)
    out = {'script': '22_sq3_fixed_axis_search'}
    sets = {'argmax': (0, 60, 0, 53, 43, 22, 13, 28), 'first8': tuple(range(8))}
    for nm, ax in sets.items():
        eqs = build_eqs(ax, MUL, hx, n)
        rows = []
        for (a, b, c, d, r) in eqs:
            rows.append((1 << a) ^ (1 << b) ^ (1 << c) ^ (1 << d))
        rk = rank_gf2(rows)
        # initial K from the machine response K (should give 512 -> K=224) and from scratch
        inc = var_incidence(eqs, 4 * 2 * n)
        best = None
        t0 = time.time()
        for seed in range(6):
            kbest, xbest, kend = sa(eqs, inc, 4 * 2 * n, 0, iters=120000, seed=1000 + seed)
            m4, kk = eval_M4_from_bits(xbest, eqs, n)
            if best is None or kk < best['K']:
                best = {'K': kk, 'M4_num': m4, 'bits': ''.join(str(b) for b in xbest)}
            print('  %s seed %d: K=%d -> M4=%d/120 (%.6f)  [%.1fs]'
                  % (nm, seed, kk, m4, m4 / 120, time.time() - t0), flush=True)
        out[nm] = {'rank': rk, 'codim': len(eqs) - rk, 'best_K': best['K'],
                   'best_M4_num': best['M4_num'], 'best_bits': best['bits']}
        print('%s: rank %d, codim %d, best K=%d -> M4 = %d/120 = %.6f'
              % (nm, rk, len(eqs) - rk, best['K'], best['M4_num'], best['M4_num'] / 120), flush=True)
    fn = os.path.join(DATA, '22_sq3_fixed_axis_search.json')
    with open(fn, 'w', encoding='utf-8') as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1, sort_keys=True)
    print('wrote', fn)


if __name__ == '__main__':
    main()
