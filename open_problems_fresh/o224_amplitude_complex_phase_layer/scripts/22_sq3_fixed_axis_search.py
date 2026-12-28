#!/usr/bin/env python3
"""O224 scripts/22_sq3_fixed_axis_search.py (round 8, SQ3, 2026-12-28).

SQ3: the exact max of M4 over C_2I with a FIXED axis set ('argmax' or 'first8').

Structure used: with x in GF(2)^960 (0 <=> +1), the 960 equations A x = c describe "all terms
saturated" (scripts/21: UNSAT for both sets).  For ANY x the number of violated equations is
        K(x) = wt(A x + c)   and      M4_num(x) = 960 - 2 K(x).
So SQ3 = COSET-LEADER (syndrome decoding) weight of the affine space c + col(A).

CLAIMS (pre-registered).
  U1  rank(A) = 599 for both axis sets (codimension 361)  [exact GF(2) elimination].
  U2  mixed search (greedy coordinate descent from the machine K responses, then iterated local
      search with k-flips) reaches K = 80  =>  M4 = 800/120 = 20/3 = 6.666667 for BOTH sets
      (witness stored, re-verified from the bits).
  U3  z3 pseudo-Boolean minimisation (PbLe over the 960 violation indicators) returns unknown
      within 120 s for T = 88, 80, 70 -> not a viable exact method here (recorded in docs/11).
  U4  exhaustive check of coset weights 1..4 by syndrome meet-in-the-middle: none exists
      => K* >= 5  =>  M4 <= 950/120.  (SQ3 remains open: 800/120 <= M4 < 950/120.)

All decisions exact integers / GF(2); no float in any deciding path.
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


def build_system(ax, MUL, hx, n):
    bits = [[ax[0], ax[1]], [ax[2], ax[3]], [ax[4], ax[5]], [ax[6], ax[7]]]

    def vid(j, b, s):
        return (j * 2 + b) * n + s

    eqs = []
    for eps, coef in TERMS:
        for s in range(n):
            s1 = int(MUL[s][hx[bits[0][eps[0]]]])
            s2 = int(MUL[s1][hx[bits[1][eps[1]]]])
            s3 = int(MUL[s2][hx[bits[2][eps[2]]]])
            eqs.append((vid(0, eps[0], s), vid(1, eps[1], s1), vid(2, eps[2], s2),
                        vid(3, eps[3], s3), 0 if coef == 1 else 1))
    return eqs


def rank_and_leftnull(eqs):
    """GF(2) elimination of the 960x960 A; returns (rank, left-null rows as 960-bit ints)."""
    piv = {}
    null = []
    for i, (a, b, c, d, r) in enumerate(eqs):
        v = (1 << a) ^ (1 << b) ^ (1 << c) ^ (1 << d)
        cb = 1 << i
        while v:
            p = v.bit_length() - 1
            if p in piv:
                v ^= piv[p][0]
                cb ^= piv[p][1]
            else:
                piv[p] = (v, cb)
                break
        else:
            null.append(cb)
    return len(piv), null


def syndrome_bits(null, N):
    sig = [0] * N
    for j, h in enumerate(null):
        hh = h
        while hh:
            i = (hh & -hh).bit_length() - 1
            sig[i] |= (1 << j)
            hh &= hh - 1
    return sig


def min_weight_small(sig, target, T):
    """exhaustive: exists e with wt(e) <= T and XOR_{i in supp e} sig[i] == target ?"""
    N = len(sig)
    if target == 0:
        return 0
    one = set(sig)
    if target in one:
        return 1
    if T < 2:
        return None
    pair = set()
    for i in range(N):
        si = sig[i]
        for j in range(i + 1, N):
            pair.add(si ^ sig[j])
    if target in pair:
        return 2
    if T < 3:
        return None
    for i in range(N):
        if (target ^ sig[i]) in pair:
            return 3
    if T < 4:
        return None
    for p in pair:
        if (target ^ p) in pair:
            return 4
    return None


def greedy_descent(x, eqs, inc, N):
    v = [1 if ((x[a] ^ x[b] ^ x[c] ^ x[d]) != r) else 0 for (a, b, c, d, r) in eqs]
    cost = sum(v)
    improved = True
    while improved:
        improved = False
        for var in range(N):
            d = 0
            for e in inc[var]:
                a, b, c, dd, r = eqs[e]
                d += (1 if ((x[a] ^ x[b] ^ x[c] ^ x[dd] ^ 1) != r) else 0) - v[e]
            if d < 0:
                x[var] ^= 1
                for e in inc[var]:
                    a, b, c, dd, r = eqs[e]
                    v[e] = 1 if ((x[a] ^ x[b] ^ x[c] ^ x[dd]) != r) else 0
                cost += d
                improved = True
    return x, v, cost


def mixed_search(eqs, inc, N, x0, seeds=2, tours=20000, seed=5):
    best = None
    for sd in range(seeds):
        rng = random.Random(seed + sd)
        x, v, cost = greedy_descent(x0[:], eqs, inc, N)
        bx, bc = x[:], cost
        for _ in range(tours):
            x2 = x[:]
            k = 1 + rng.randrange(6)
            for _ in range(k):
                x2[rng.randrange(N)] ^= 1
            x2, v2, c2 = greedy_descent(x2, eqs, inc, N)
            if c2 < bc:
                bx, bc = x2[:], c2
            if c2 <= cost or rng.randrange(1000) < 30:
                x, v, cost = x2, v2, c2
        if best is None or bc < best[0]:
            best = (bc, bx)
    return best


def main():
    G, idx, MUL, U, ids, types, hx, Kmat = L.load_machine()
    n = len(G)
    N = 4 * 2 * n
    MUL = np.asarray(MUL, dtype=np.int64)
    hx = np.asarray(hx, dtype=np.int64)
    Kmat = np.asarray(Kmat, dtype=np.int64)
    out = {'script': '22_sq3_fixed_axis_search', 'n': n}
    sets = {'argmax': (0, 60, 0, 53, 43, 22, 13, 28), 'first8': tuple(range(8))}
    for nm, ax in sets.items():
        t0 = time.time()
        eqs = build_system(ax, MUL, hx, n)
        inc = [[] for _ in range(N)]
        for i, (a, b, c, d, r) in enumerate(eqs):
            for vv in (a, b, c, d):
                inc[vv].append(i)
        rk, null = rank_and_leftnull(eqs)
        print('%s: rank %d, codim %d' % (nm, rk, len(null)), flush=True)

        bits = [[ax[0], ax[1]], [ax[2], ax[3]], [ax[4], ax[5]], [ax[6], ax[7]]]
        x0 = [0] * N
        for j in range(4):
            for b in range(2):
                for s in range(n):
                    x0[(j * 2 + b) * n + s] = 1 if Kmat[s][bits[j][b]] < 0 else 0
        x, v, cost = greedy_descent(x0[:], eqs, inc, N)
        print('  greedy from K: K=%d -> M4=%d/120' % (cost, 960 - 2 * cost), flush=True)
        bK, bx = mixed_search(eqs, inc, N, x0, seeds=2, tours=20000, seed=5)
        kk = sum(1 for (a, b, c, d, r) in eqs if ((bx[a] ^ bx[b] ^ bx[c] ^ bx[d]) != r))
        per = [0] * 8
        for i, (a, b, c, d, r) in enumerate(eqs):
            per[i // n] += 1 if ((bx[a] ^ bx[b] ^ bx[c] ^ bx[d]) != r) else 0
        out[nm] = {'rank': rk, 'codim': len(null), 'best_K': int(kk), 'best_M4_num': 960 - 2 * int(kk),
                   'per_term_violations': per, 'greedy_K': int(cost),
                   'witness_bits': ''.join(str(b) for b in bx),
                   'seconds': round(time.time() - t0, 1)}
        print('  mixed search: K=%d -> M4=%d/120 = %.6f ; per-term violations %s (%.0fs)'
              % (kk, 960 - 2 * kk, (960 - 2 * kk) / 120, per, time.time() - t0), flush=True)

        sig = syndrome_bits(null, N)
        target = 0
        for i, (a, b, c, d, r) in enumerate(eqs):
            if r:
                target ^= sig[i]
        got = min_weight_small(sig, target, 4)
        out[nm]['small_weight_le4'] = ('none (K* >= 5)' if got is None else 'found wt %d' % got)
        print('  small-weight check (<=4): %s' % out[nm]['small_weight_le4'], flush=True)

    fn = os.path.join(DATA, '22_sq3_fixed_axis_search.json')
    with open(fn, 'w', encoding='utf-8') as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1, sort_keys=True)
    print('wrote', fn)


if __name__ == '__main__':
    main()
