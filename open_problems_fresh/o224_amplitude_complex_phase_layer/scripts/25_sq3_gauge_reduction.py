#!/usr/bin/env python3
"""O224 scripts/25_sq3_gauge_reduction.py (round 9, SQ3 continuation, 2026-12-28).

SQ3 (docs/11, docs/12, docs/13): fixed-axis (argmax) exact max of the n=4 correlator.
  x in GF(2)^960, 960 equations A x = c (8 even-weight terms x 120 states),
  K(x) = wt(A x + c), M4_num = 960 - 2 K.

New in this round (all exact GF(2) linear algebra, no floats in any decision):
  G1  rank(A) = 599, nullity 361; the nullspace basis (one vector per free column, pivot order of this
      script) has weight profile recorded in the output.
  G2  gauge reduction: since the restriction ker(A) -> GF(2)^free is a bijection, every x has a unique
      representative x* = x + k (k in ker A) with x*_free = 0, and K(x*) = K(x) because A k = 0.
      => min_x K(x) = min over the 599-dim canonical subspace: a 599-variable system z in GF(2)^599
      with 960 equations of support <= 4 (report the exact support histogram).
  G3  the 599-variable system is equivalent: K_reduced(z) = K(x) on the seeded samples and on the witness.
  G4  parity lemma: u = all-ones satisfies A^T u = 0 (every variable occurs in an even number of
      equations) and sum(c) is even (720 = 0 mod 2)  ==>  K(x) = u.(Ax + c) = u.c = 0 (mod 2) for all x.
  G5  CP-SAT on the reduced 599-variable system (hint = canonical K=80 witness):
      objective <= 80 and dual bound B (reported with the time limit); compare with 26 (docs/12).

Outputs: logs/25_sq3_gauge_reduction.out, data/25_sq3_gauge_reduction.json.
"""
import argparse
import json
import os
import sys
import time

import numpy as np
from ortools.sat.python import cp_model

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


def build_eqs():
    G, idx, MUL, U, ids, types, hx, Kmat = L.load_machine()
    n = len(G)
    MUL = np.asarray(MUL, dtype=np.int64)
    hx = np.asarray(hx, dtype=np.int64)
    TERMS = terms4()
    ax = (0, 60, 0, 53, 43, 22, 13, 28)
    bits = [[ax[0], ax[1]], [ax[2], ax[3]], [ax[4], ax[5]], [ax[6], ax[7]]]
    N = 4 * 2 * n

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
    return eqs, N


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--time', type=int, default=300)
    ap.add_argument('--workers', type=int, default=8)
    a = ap.parse_args()

    eqs, N = build_eqs()
    assert len(eqs) == N == 960
    rows = [((1 << aa) | (1 << bb) | (1 << cc) | (1 << dd), r) for aa, bb, cc, dd, r in eqs]

    # ---------- G1: Gaussian elimination over GF(2) ----------
    basis = {}
    inconsistent = 0
    for m, r in rows:
        while m:
            p = m.bit_length() - 1
            if p in basis:
                bm, br = basis[p]
                m ^= bm
                r ^= br
            else:
                basis[p] = (m, r)
                break
        else:
            if r:
                inconsistent += 1          # 0 = 1 : row is a dependent contradiction (system is UNSAT, expected)
    pivots = sorted(basis.keys())   # ascending: back-substitution order for the nullspace basis
    freep = [c for c in range(N) if c not in basis]
    rank = len(pivots)
    nullity = N - rank
    print('G1 rank', rank, 'nullity', nullity)

    null = {}
    for f in freep:
        x = (1 << f)
        for p in pivots:
            if (x & (basis[p][0] ^ (1 << p))).bit_count() & 1:
                x |= (1 << p)
        null[f] = x
    # verify nullspace membership exactly
    ok_null = all(all(((v & m).bit_count() & 1) == 0 for m, _ in rows) for v in null.values())
    wprof = {}
    for v in null.values():
        w = v.bit_count()
        wprof[w] = wprof.get(w, 0) + 1
    wprof = {str(k): wprof[k] for k in sorted(wprof)}
    print('G1 null-ok', ok_null, 'weight-profile', wprof)
    assert ok_null

    # ---------- G4: parity lemma ----------
    # A^T u = 0 with u = all ones  <=>  every variable occurs in an even number of equations
    occ = [0] * N
    for aa, bb, cc, dd, r in eqs:
        for u in (aa, bb, cc, dd):
            occ[u] ^= 1
    at1_zero = all(o == 0 for o in occ)
    sumc_mod2 = sum(r for *_, r in eqs) % 2
    print('G4 A^T u = 0:', at1_zero, ' sum(c) mod 2:', sumc_mod2)
    assert at1_zero

    def K_of(x):
        return sum((((x >> aa) & 1) ^ ((x >> bb) & 1) ^ ((x >> cc) & 1) ^ ((x >> dd) & 1) ^ r)
                   for aa, bb, cc, dd, r in eqs)

    # ---------- G2: canonical representative ----------
    def canon(x):
        for f in freep:
            if (x >> f) & 1:
                x ^= null[f]
        return x

    # ---------- G3: 599-variable parametrisation ----------
    Vp = {}
    for p in pivots:
        v = (1 << p)
        for f in freep:
            if (v >> f) & 1:
                v ^= null[f]
        Vp[p] = v
    zcol = [0] * N
    for i, p in enumerate(pivots):
        v = Vp[p]
        while v:
            lb = v & -v
            j = lb.bit_length() - 1
            zcol[j] |= (1 << i)
            v ^= lb
    # z is recovered from the canonical representative on the coordinates whose zcol is a unit vector
    zpos = {}
    for j in range(N):
        if zcol[j].bit_count() == 1:
            p = zcol[j].bit_length() - 1
            zpos[p] = j
    assert len(zpos) == rank, (len(zpos), rank)

    red_eqs = []
    for aa, bb, cc, dd, r in eqs:
        m = zcol[aa] ^ zcol[bb] ^ zcol[cc] ^ zcol[dd]
        red_eqs.append((m, r))
    sup = [m.bit_count() for m, _ in red_eqs]
    shist = {}
    for s in sup:
        shist[s] = shist.get(s, 0) + 1
    shist = {str(k): shist[k] for k in sorted(shist)}
    print('G3 reduced support histogram', shist)

    import random
    random.seed(20261228)
    g2_ok = True
    g3_ok = True
    g4_ok = True
    for _ in range(200):
        x = random.getrandbits(N)
        xc = canon(x)
        if any((xc >> f) & 1 for f in freep):
            g2_ok = False
        if K_of(xc) != K_of(x):
            g2_ok = False
        if K_of(x) % 2 != 0:
            g4_ok = False
        z = sum(((xc >> zpos[i]) & 1) << i for i in range(rank))
        kr = sum((((z & m).bit_count() & 1) ^ r) for m, r in red_eqs)
        if kr != K_of(x):
            g3_ok = False
    print('G2', g2_ok, 'G3', g3_ok, 'G4', g4_ok)
    assert g2_ok and g3_ok and g4_ok

    # witness (K=80) from data/22
    wb = json.load(open(os.path.join(DATA, '22_sq3_fixed_axis_search.json')))['argmax']['witness_bits']
    xw = 0
    for i, ch in enumerate(wb):
        if ch == '1':
            xw |= (1 << i)
    K_w = K_of(xw)
    xwc = canon(xw)
    zw = sum(((xwc >> zpos[i]) & 1) << i for i in range(rank))
    Kr_w = sum((((zw & m).bit_count() & 1) ^ r) for m, r in red_eqs)
    print('witness K', K_w, 'canonical', K_of(xwc), 'reduced', Kr_w)
    assert K_w == K_of(xwc) == Kr_w == 80

    # ---------- G5: CP-SAT on the reduced system ----------
    mdl = cp_model.CpModel()
    z = [mdl.NewBoolVar('z%d' % i) for i in range(rank)]
    one = mdl.NewBoolVar('one')
    mdl.Add(one == 1)
    v = [mdl.NewBoolVar('v%d' % i) for i in range(len(red_eqs))]
    for i, (m, r) in enumerate(red_eqs):
        lits = [z[j] for j in range(rank) if (m >> j) & 1]
        lits.append(v[i])
        if r == 1:
            mdl.AddBoolXOr(lits)
        else:
            mdl.AddBoolXOr(lits + [one])
    mdl.Minimize(sum(v))
    for i, p in enumerate(pivots):
        mdl.AddHint(z[i], (zw >> i) & 1)
    sol = cp_model.CpSolver()
    sol.parameters.max_time_in_seconds = float(a.time)
    sol.parameters.num_workers = a.workers
    t0 = time.time()
    st = sol.Solve(mdl)
    wall = time.time() - t0
    res = {
        'script': '25_sq3_gauge_reduction',
        'rank': rank, 'nullity': nullity, 'null_basis_weight_profile': wprof,
        'inconsistent_rows': inconsistent,
        'A_T_ones_zero': at1_zero, 'sum_c_mod2': sumc_mod2,
        'reduced_support_hist': shist,
        'checks': {'G2': g2_ok, 'G3': g3_ok, 'G4': g4_ok, 'witness_K': K_w},
        'time_limit_s': a.time, 'status': sol.StatusName(st), 'wall_s': round(wall, 1),
    }
    if st in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        res['objective_K'] = int(round(sol.ObjectiveValue()))
        res['bound_K'] = int(round(sol.BestObjectiveBound()))
        res['M4_num_at_bound'] = 960 - 2 * res['bound_K']
    print(json.dumps(res, ensure_ascii=False))
    fn = os.path.join(DATA, '25_sq3_gauge_reduction.json')
    json.dump(res, open(fn, 'w', encoding='utf-8'), ensure_ascii=False, indent=1, sort_keys=True)
    print('wrote', fn)


if __name__ == '__main__':
    main()
