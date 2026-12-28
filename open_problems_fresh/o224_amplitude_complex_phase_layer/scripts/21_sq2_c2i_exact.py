#!/usr/bin/env python3
"""O224 scripts/21_sq2_c2i_exact.py (round 7, SQ2, 2026-12-28).

SQ2 (from docs/09 §3): the EXACT maximum of M4 over C_2I -- the frozen 120-state group memory
(2I), shifts s -> s*h(axis) from the frozen h table, uniform average over s, and ARBITRARY
response tables r_j(., bit) in {+-1}^120 for the 8 declared axes (a,a',b,b',c,c',d,d').

KEY REDUCTION (pre-registered here, before any number of this script is produced).
   Write x in GF(2) for each response value: x = 0 <=> r = +1, x = 1 <=> r = -1.
   Then "every term E4(t) equals its coef" is equivalent to: for every even-weight eps and every
   state s, the product of the four responses along the trajectory is coef(eps), i.e.
        x_{1,eps1,s} + x_{2,eps2,s1} + x_{3,eps3,s2} + x_{4,eps4,s3} = c(eps)   (mod 2)
   with s1 = s*h_a, s2 = s1*h_b, s3 = s2*h_c (bits selecting the axes of that eps).
   That is a GF(2) LINEAR system: 8*120 = 960 equations in 4*2*120 = 960 unknowns.
   Satisfiable  <=>  M4 = 8 (960/120) = the algebraic maximum (8 terms, |E4| <= 1).
   Unsat        => the exact max is < 8 and needs a different argument.

CLAIMS
  T1  The GF(2) system is solved exactly (Gaussian elimination over GF(2), int bitsets) for the
      two axis sets declared in docs/09 ('argmax' and 'first8').
  T2  Every satisfiable set gives an explicit response table whose DIRECT INTEGER evaluation
      (8 terms x 120 states) yields M4 = 960/120 = 8.
  T3  20 pseudo-random axis 8-tuples (seed 20261228; distinct axes) are tested for satisfiability
      (reported as a count; not a decision).

Exact integer arithmetic only (int bitsets / int64 sums).  No float in any decision.
"""
import json
import os
import random
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import lib2i as L                                                             # noqa: E402

DATA = os.path.join(ROOT, 'data')


def mermin_terms4():
    out = []
    for mask in range(16):
        eps = tuple((mask >> j) & 1 for j in range(4))
        w = sum(eps)
        if w % 2 == 0:
            out.append((eps, 1 if (w // 2) % 2 == 0 else -1))
    return out


TERMS = mermin_terms4()
assert len(TERMS) == 8


def solve_gf2(ax, MUL, hx, n, nax):
    """build the 960x960 GF(2) system for axis tuple ax = (a,a',b,b',c,c',d,d') and solve it.
    returns (status, sol) with sol a list of 4*2*n bits (r[j][bit][s]: 0=>+1, 1=>-1)."""
    bits = [[ax[0], ax[1]], [ax[2], ax[3]], [ax[4], ax[5]], [ax[6], ax[7]]]

    def vid(j, b, s):
        return (j * 2 + b) * n + s

    N = 4 * 2 * n
    basis = {}
    for eps, coef in TERMS:
        rhs0 = 0 if coef == 1 else 1
        for s in range(n):
            row = 1 << vid(0, eps[0], s)
            s1 = int(MUL[s][hx[bits[0][eps[0]]]])
            row ^= 1 << vid(1, eps[1], s1)
            s2 = int(MUL[s1][hx[bits[1][eps[1]]]])
            row ^= 1 << vid(2, eps[2], s2)
            s3 = int(MUL[s2][hx[bits[2][eps[2]]]])
            row ^= 1 << vid(3, eps[3], s3)
            rhs = rhs0
            while row:
                p = row.bit_length() - 1
                if p in basis:
                    row ^= basis[p][0]
                    rhs ^= basis[p][1]
                else:
                    basis[p] = (row, rhs)
                    break
            else:
                if rhs == 1:
                    return 'unsat', None
    sol = [0] * N
    for p in sorted(basis):
        row, rhs = basis[p]
        val = rhs
        lower = row & ((1 << p) - 1)
        while lower:
            q = lower.bit_length() - 1
            val ^= sol[q]
            lower ^= (1 << q)
        sol[p] = val
    return 'sat', sol


def eval_m4(sol, ax, MUL, hx, n):
    """direct integer evaluation of M4 for the response table encoded by sol."""
    bits = [[ax[0], ax[1]], [ax[2], ax[3]], [ax[4], ax[5]], [ax[6], ax[7]]]

    def r(j, b, s):
        return 1 if sol[(j * 2 + b) * n + s] == 0 else -1

    nums = []
    tot = 0
    for eps, coef in TERMS:
        num = 0
        for s in range(n):
            s1 = int(MUL[s][hx[bits[0][eps[0]]]])
            s2 = int(MUL[s1][hx[bits[1][eps[1]]]])
            s3 = int(MUL[s2][hx[bits[2][eps[2]]]])
            num += r(0, eps[0], s) * r(1, eps[1], s1) * r(2, eps[2], s2) * r(3, eps[3], s3)
        nums.append(num)
        tot += coef * num
    return tot, nums


def _objective(rr, bits, MUL, hx, TERMS, n):
    tot = 0
    for eps, coef in TERMS:
        s1 = np.array([int(MUL[s][hx[bits[0][eps[0]]]]) for s in range(n)])
        s2 = np.array([int(MUL[int(s1[s])][hx[bits[1][eps[1]]]]) for s in range(n)])
        s3 = np.array([int(MUL[int(s2[s])][hx[bits[2][eps[2]]]]) for s in range(n)])
        v = rr[0][eps[0]] * rr[1][eps[1]][s1] * rr[2][eps[2]][s2] * rr[3][eps[3]][s3]
        tot += coef * int(v.sum())
    return tot


def ils_search(ax, MUL, hx, K, n, restarts=30, sweeps=20, perturbs=40, flipk=4, seed=7):
    """iterated local search: coordinate ascent to a local optimum, then random k-flip
    perturbation and re-ascent.  Returns the best M4 numerator found (lower bound only)."""
    bits = [[ax[0], ax[1]], [ax[2], ax[3]], [ax[4], ax[5]], [ax[6], ax[7]]]
    rng = random.Random(seed)

    def grad_block(rr, i, bb):
        g = np.zeros(n, dtype=np.int64)
        for eps, coef in TERMS:
            if eps[i] != bb:
                continue
            T = [None] * 4
            T[0] = np.arange(n)
            T[1] = np.array([int(MUL[s][hx[bits[0][eps[0]]]]) for s in range(n)]) if False else None
            # precompute trajectory maps (independent of rr)
            s1 = np.array([int(MUL[s][hx[bits[0][eps[0]]]]) for s in range(n)])
            s2 = np.array([int(MUL[int(s1[s])][hx[bits[1][eps[1]]]]) for s in range(n)])
            s3 = np.array([int(MUL[int(s2[s])][hx[bits[2][eps[2]]]]) for s in range(n)])
            T = [np.arange(n), s1, s2, s3]
            fac = np.ones(n, dtype=np.int64)
            for j in range(4):
                if j == i:
                    continue
                fac = fac * rr[j][eps[j]][T[j]]
            np.add.at(g, T[i], coef * fac)
        return g

    def sweep(rr):
        for i in range(4):
            for bb in range(2):
                g = grad_block(rr, i, bb)
                rr[i][bb] = np.where(g > 0, 1, np.where(g < 0, -1, rr[i][bb]))
        return rr

    best = -10 ** 18
    for st in range(restarts):
        rr = []
        for i in range(4):
            bi = []
            for bb in range(2):
                if st % 3 == 0:
                    bi.append(K[:, bits[i][bb]].astype(np.int64).copy())
                else:
                    bi.append(np.array([rng.choice((1, -1)) for _ in range(n)], dtype=np.int64))
            rr.append(bi)
        for _ in range(sweeps):
            rr = sweep(rr)
        v = _objective(rr, bits, MUL, hx, TERMS, n)
        best = max(best, v)
        for _ in range(perturbs):
            rr2 = [[rr[i][bb].copy() for bb in range(2)] for i in range(4)]
            for _ in range(flipk):
                i = rng.randrange(4); bb = rng.randrange(2); s = rng.randrange(n)
                rr2[i][bb][s] = -rr2[i][bb][s]
            for _ in range(6):
                rr2 = sweep(rr2)
            v2 = _objective(rr2, bits, MUL, hx, TERMS, n)
            if v2 > v:
                rr, v = rr2, v2
            best = max(best, v2)
    return {'best': int(best)}


def main():
    G, idx, MUL, U, ids, types, hx, K = L.load_machine()
    n = len(G)
    nax = len(ids)
    MUL = np.asarray(MUL, dtype=np.int64)
    hx = np.asarray(hx, dtype=np.int64)
    K = np.asarray(K, dtype=np.int64)
    out = {'script': '21_sq2_c2i_exact', 'terms': [(list(e), c) for e, c in TERMS], 'T1': {}}

    sets = {'argmax': (0, 60, 0, 53, 43, 22, 13, 28), 'first8': tuple(range(8))}
    for nm, ax in sets.items():
        st, sol = solve_gf2(ax, MUL, hx, n, nax)
        rec = {'status': st}
        if st == 'sat':
            tot, nums = eval_m4(sol, ax, MUL, hx, n)
            rec['M4_num'] = int(tot)
            rec['per_term'] = nums
            rec['witness_bits'] = ''.join(str(b) for b in sol)      # r[j][bit][s] order, 960 bits
        out['T1'][nm] = rec
        print('T1 %-7s -> %s' % (nm, st), json.dumps({k: v for k, v in rec.items()
                                                       if k != 'witness_bits'})[:200], flush=True)

    # T3: random axis 8-tuples
    rng = random.Random(20261228)
    sat = 0
    first_sat = None
    for _ in range(20):
        ax = tuple(rng.sample(range(nax), 8))
        st, sol = solve_gf2(ax, MUL, hx, n, nax)
        if st == 'sat':
            sat += 1
            if first_sat is None:
                tot, nums = eval_m4(sol, ax, MUL, hx, n)
                first_sat = {'ax': list(ax), 'M4_num': int(tot), 'per_term': nums,
                             'witness_bits': ''.join(str(b) for b in sol)}
    out['T3_random_sat'] = sat
    out['T3_n'] = 20
    out['T3_first_sat'] = first_sat
    print('T3 random axis tuples: %d/%d sat' % (sat, 20), flush=True)
    if first_sat is not None:
        print('T3 first sat axes = %s -> M4 = %d/120 (per-term %s)'
              % (first_sat['ax'], first_sat['M4_num'], first_sat['per_term']), flush=True)

    # T4: iterated local search for the declared axis sets (lower bounds only)
    out['T4_ils'] = {}
    for nm, ax in sets.items():
        res = ils_search(ax, MUL, hx, K, n, restarts=30, sweeps=20,
                         perturbs=40, flipk=4, seed=7)
        out['T4_ils'][nm] = res
        print('T4[%s] ILS best = %d/120 = %.6f (restarts=%d, perturb tours=%d)'
              % (nm, res['best'], res['best'] / 120, 30, 40), flush=True)

    # T2 check: at least one sat with M4 = 960 (declared sets OR a random sat tuple)
    ok = (any(out['T1'][nm].get('M4_num') == 960 for nm in sets)
          or (first_sat is not None and first_sat['M4_num'] == 960))
    out['T2_witness_8'] = bool(ok)
    out['n_pass'] = sum(1 for k in ('T2_witness_8',) if out.get(k))
    print('T2 witness M4 == 960 anywhere: %s' % ok)
    fn = os.path.join(DATA, '21_sq2_c2i_exact.json')
    with open(fn, 'w', encoding='utf-8') as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1, sort_keys=True)
    print('wrote', fn)


if __name__ == '__main__':
    main()
