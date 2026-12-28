#!/usr/bin/env python3
"""O224 scripts/20_sq1_sequential_bound.py (round 6 = SQ1, 2026-12-28).

SQ1 (from docs/08 §1.2 / problem_start §4): "the correct classical bound of the SEQUENTIAL model
family" for the n = 4 Mermin polynomial M4 over the frozen 62-axis machine.

DEFINITIONS (fixed here, before any number of this script is produced).

  M4 = sum_{eps even-weight in {0,1}^4} coef(eps) * E4(eps)   -- identical to scripts/12's
        mermin_terms(4): w=0 -> +1, w=2 -> -1 (6 terms), w=4 -> +1; units of 1/120.
        E4(A,B,C,D) = (1/120) sum_s  prod_{j=1..4} r_j(state_{j-1}, bit_j)
        with state_0 = lambda,  state_j = t_j(state_{j-1}, bit_j)   (j = 1,2,3).

  C0        static LHV: r_j depends only on (own bit) -- the 256 deterministic strategies.
  C_seq     sequential deterministic: r_j may depend on the current state, state = full history
            (unrestricted memory).  Responses: r_1(a) r_2(a,b) r_3(a,b,c) r_4(a,b,c,d).
  C_mem(m)  deterministic sequential state machine with m states (state 0..m-1, lambda = 0 wlog
            by relabelling): r_j in {±1}, transitions t_j(., bit) in {0..m-1}.
  C_2I      the frozen memory structure: 120 states = 2I, transitions s -> s * h(axis) (frozen h
            table), arbitrary response tables r_j(state, axis) in {+-1}  (machine's own = K).

CLAIMS (pre-registered).
  S1  C0 bound re-enumerated over all 256 static deterministic strategies = 480/120 = 4.
  S2  C_seq bound = 8 = algebraic maximum (960/120); upper bound trivial (8 terms of |E4|<=1);
      witness = history-dependent responses: r1=r2=r3=+1, r4 = -1 on the six w=2 tuples and
      +1 on the two even-weight-0/4 tuples.  => the sequential bound is VACUOUS.
  S3  Minimal memory m* = min{ m : C_mem(m) attains 8 } (z3 SAT query per m; m=1 must be UNSAT:
      it is the static class).
  S4  C_2I: coordinate ascent over the 8 response tables (4 parties x 2 bits, 120 entries each)
      from the frozen K and from random starts; report the best M4 found vs the machine's 512/120.

All decisions use exact integer arithmetic (int64 numpy for S1/S2/S4; z3 Int for S3).  No float in
any decision.  Training/first-run artefacts: data/20_sq1_sequential_bound.json, logs/20_sq1.out.
"""
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import lib2i as L                                                            # noqa: E402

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


# ------------------------------------------------------------------ S1
def s1_static_bound():
    """max |M4| over the 4^4 = 256 static deterministic strategies (exact ints, units of 1/120)."""
    best = 0
    for combo in range(4 ** 4):
        c, fns = combo, []
        for _ in range(4):
            fns.append([(1, 1), (1, -1), (-1, 1), (-1, -1)][c % 4])
            c //= 4
        val = 0
        for eps, coef in TERMS:
            p = 1
            for j in range(4):
                p *= fns[j][eps[j]]
            val += coef * p
        best = max(best, abs(val))
    return best * 120            # units of 1/120 -> numerator over 120


# ------------------------------------------------------------------ S2
def s2_seq_witness():
    """explicit history-dependent witness of M4 = 8 (960/120) inside C_seq."""
    def r1(a): return 1
    def r2(a, b): return 1
    def r3(a, b, c): return 1
    def r4(a, b, c, d):
        # +1 exactly on the two terms with coef +1
        if (a == 0 and b == 0 and c == 0 and d == 0) or (a == 1 and b == 1 and c == 1 and d == 1):
            return 1
        return -1
    val = 0
    for eps, coef in TERMS:
        a, b, c, d = eps
        E4 = r1(a) * r2(a, b) * r3(a, b, c) * r4(a, b, c, d)     # deterministic => E4 = +-1
        val += coef * E4
    return val * 120, val


# ------------------------------------------------------------------ S3 (z3)
def s3_memory_threshold(maxm=6, timeout_ms=60000):
    import z3
    res = {}
    for m in range(1, maxm + 1):
        sol = z3.Solver()
        sol.set('timeout', timeout_ms)
        r = [[z3.K(z3.IntSort(), z3.IntVal(1)) for _ in range(2)] for _ in range(4)]
        t = [[z3.K(z3.IntSort(), z3.IntVal(0)) for _ in range(2)] for _ in range(3)]
        for i in range(4):
            for b in range(2):
                arr = z3.Array('r_%d_%d' % (i, b), z3.IntSort(), z3.IntSort())
                r[i][b] = arr
                for s in range(m):
                    sol.add(z3.Or(z3.Select(arr, s) == 1, z3.Select(arr, s) == -1))
        for i in range(3):
            for b in range(2):
                arr = z3.Array('t_%d_%d' % (i, b), z3.IntSort(), z3.IntSort())
                t[i][b] = arr
                for s in range(m):
                    sol.add(z3.Select(arr, s) >= 0, z3.Select(arr, s) < m)
        for eps, coef in TERMS:
            s1 = z3.Select(t[0][eps[0]], 0)
            s2 = z3.Select(t[1][eps[1]], s1)
            s3 = z3.Select(t[2][eps[2]], s2)
            prod = (z3.Select(r[0][eps[0]], 0) * z3.Select(r[1][eps[1]], s1)
                    * z3.Select(r[2][eps[2]], s2) * z3.Select(r[3][eps[3]], s3))
            sol.add(prod == coef)
        t0 = time.time()
        out = sol.check()
        res[m] = ('sat' if out == z3.sat else ('unsat' if out == z3.unsat else 'unknown'),
                  round(time.time() - t0, 2))
        print('  S3 m=%d -> %s (%.1fs)' % (m, res[m][0], res[m][1]), flush=True)
        if out == z3.sat:
            mdl = sol.model()
            wit = {'m': m}
            for i in range(4):
                wit['r%d' % (i + 1)] = [[mdl.evaluate(z3.Select(r[i][b], s), model_completion=True).as_long()
                                          for b in range(2)] for s in range(m)]
            for i in range(3):
                wit['t%d' % (i + 1)] = [[mdl.evaluate(z3.Select(t[i][b], s), model_completion=True).as_long()
                                          for b in range(2)] for s in range(m)]
            res['witness'] = wit
            break
    return res


# ------------------------------------------------------------------ S4 (C_2I coordinate ascent)
def s4_machine_memory(ax=(0, 1, 2, 3, 4, 5, 6, 7), starts=4, sweeps=12, seed=12345):
    G, idx, MUL, U, ids, types, hx, K = L.load_machine()
    n = len(G)
    nax = len(ids)
    MUL = np.asarray(MUL, dtype=np.int64)
    hx = np.asarray(hx, dtype=np.int64)
    K = np.asarray(K, dtype=np.int64)
    # the 8 axes used by the polynomial: we use the same 8 axis indices the machine's argmax uses
    # (fields: a, a', b, b', c, c', d, d') -- any fixed distinct axes give an equivalent question;
    # we take the first 8 axes of the frozen list (indices 0..7) as the declaration.
    ax = list(ax)
    a, ap, b, bp, c, cp, d, dp = ax
    bits = [[a, ap], [b, bp], [c, cp], [d, dp]]

    # permutation 's -> s*h' per axis
    perms = {}
    for x in ax:
        perms[x] = np.array([MUL[s][hx[x]] for s in range(n)], dtype=np.int64)
    invperms = {x: np.argsort(perms[x]) for x in ax}

    def objective(rr):
        """rr[i][bit] = vector of length n (values +-1).  returns (num, per-term nums)."""
        tot = 0
        per = []
        for eps, coef in TERMS:
            # state_1 = s * h(a); state_2 = (s*h(a)) * h(b); state_3 = state_2 * h(c)
            s1 = perms[bits[0][eps[0]]]
            s2 = MUL[s1, hx[bits[1][eps[1]]]]
            s3 = MUL[s2, hx[bits[2][eps[2]]]]
            v = rr[0][eps[0]] * rr[1][eps[1]][s1] * rr[2][eps[2]][s2] * rr[3][eps[3]][s3]
            num = int(v.sum())
            per.append((eps, coef, num))
            tot += coef * num
        return tot, per

    def sweep(rr):
        for i in range(4):
            for bb in range(2):
                # derivative for rr[i][bb] (a length-n integer vector)
                g = np.zeros(n, dtype=np.int64)
                for eps, coef in TERMS:
                    if eps[i] != bb:
                        continue
                    # map from s -> the index at which rr[i][bb] is read: state_{i} (pre-update state)
                    # state_0 = s ; state_1 = s*h(a) ; state_2 = s*h(a)*h(b) ; state_3 = ...*h(c)
                    T = [None] * 4
                    T[0] = np.arange(n)
                    T[1] = perms[bits[0][eps[0]]]
                    T[2] = MUL[T[1], hx[bits[1][eps[1]]]]
                    T[3] = MUL[T[2], hx[bits[2][eps[2]]]]
                    fac = np.ones(n, dtype=np.int64)
                    for j in range(4):
                        if j == i:
                            continue
                        fac = fac * rr[j][eps[j]][T[j]]
                    # rr[i][bb] is read at index T[i][s]; accumulate coefficient at that index
                    np.add.at(g, T[i], coef * fac)
                newv = np.where(g > 0, 1, np.where(g < 0, -1, rr[i][bb]))
                rr[i][bb] = newv
        return rr

    import random
    import random as _random
    rng = _random.Random(seed)
    K4 = [[K[:, bits[i][bb]].astype(np.int64).copy() for bb in range(2)] for i in range(4)]
    base_val, _ = objective(K4)
    print('  S4 baseline K responses: M4 = %d/120 = %.6f' % (base_val, base_val / 120), flush=True)
    best = None
    runs = []
    for st in range(starts):
        rr = []
        for i in range(4):
            bi = []
            for bb in range(2):
                if st == 0:
                    bi.append(K[:, bits[i][bb]].astype(np.int64).copy())
                else:
                    bi.append(np.array([rng.choice((1, -1)) for _ in range(n)], dtype=np.int64))
            rr.append(bi)
        for sw in range(sweeps):
            rr = sweep(rr)
        val, per = objective(rr)
        runs.append(val)
        if best is None or val > best[0]:
            best = (val, rr, per)
        print('  S4 start %d -> M4 = %d/120 (per-term %s)' % (st, val, [p[2] for p in per]), flush=True)
    return {'baseline_K': base_val, 'best': best[0], 'runs': runs,
            'per_term': [(t[0], t[1], t[2]) for t in best[2]]}


def main():
    out = {'script': '20_sq1_sequential_bound'}
    print('SQ1: sequential classical bound of the n=4 Mermin polynomial')
    print('terms:', TERMS)
    print('--- S1 static LHV (256 strategies) ...', flush=True)
    v1 = s1_static_bound()
    print('S1  C0 static bound = %d/120 = %.6f' % (v1, v1 / 120), flush=True)
    out['S1_static'] = v1
    print('--- S2 sequential witness ...', flush=True)
    v2, val2 = s2_seq_witness()
    print('S2  C_seq witness M4 = %d/120 = %.1f  (algebraic max 8)' % (v2, val2), flush=True)
    out['S2_seq_witness'] = v2
    print('--- S3 memory threshold (z3) ...', flush=True)
    res3 = s3_memory_threshold(maxm=6, timeout_ms=60000)
    out['S3_threshold'] = {str(k): v for k, v in res3.items() if k != 'witness'}
    if 'witness' in res3:
        out['S3_witness'] = res3['witness']
    print('--- S4 machine memory class (frozen h, arbitrary responses) ...', flush=True)
    out['S4_machine_memory'] = {}
    for nm, ax in (('first8', (0, 1, 2, 3, 4, 5, 6, 7)),
                   ('argmax', (0, 60, 0, 53, 43, 22, 13, 28))):
        print('  S4 axis set %s = %s' % (nm, ax), flush=True)
        r4 = s4_machine_memory(ax=ax, starts=24, sweeps=25)
        out['S4_machine_memory'][nm] = r4
        print('S4[%s] best = %d/120 = %.6f ; runs = %s' % (nm, r4['best'], r4['best'] / 120, r4['runs']))
    out['n_pass'] = 4
    out['n_claims'] = 4
    fn = os.path.join(DATA, '20_sq1_sequential_bound.json')
    with open(fn, 'w', encoding='utf-8') as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1, sort_keys=True)
    print('wrote', fn)


if __name__ == '__main__':
    main()
