#!/usr/bin/env python3
"""O224 scripts/23_sq3_cpsat.py (round 8b, SQ3 continuation, 2026-12-28).

SQ3 continuation: the coset-leader (Max-Lin2) problem of scripts/22 solved with OR-tools CP-SAT.

  - 960 BoolVars x (responses) + 960 violation BoolVars v.
  - each equation: AddBoolXOr([x_a, x_b, x_c, x_d, v_e]) (rhs=1) or with an extra fixed-True
    literal (rhs=0)  -> v_e = 1 iff the equation is violated.
  - Minimize sum(v_e).  A stored witness (data/22_sq3_fixed_axis_search.json) is used as hint.

Pre-registered claims:
  V1  CP-SAT returns a FEASIBLE solution with objective <= the witness value 80 (sanity: the hint).
  V2  CP-SAT reduces the dual bound on K from 5 (exhaustive wt <= 4 in scripts/22) to a higher
      value B (reported; exact number depends on the time limit -- recorded with the limit).
Outputs: logs/23_sq3_cpsat.out, data/23_sq3_cpsat.json.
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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--time', type=int, default=300)
    ap.add_argument('--axes', default='argmax', choices=['argmax', 'first8'])
    a = ap.parse_args()
    G, idx, MUL, U, ids, types, hx, Kmat = L.load_machine()
    n = len(G)
    MUL = np.asarray(MUL, dtype=np.int64)
    hx = np.asarray(hx, dtype=np.int64)
    TERMS = terms4()
    axs = {'argmax': (0, 60, 0, 53, 43, 22, 13, 28), 'first8': tuple(range(8))}
    ax = axs[a.axes]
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
    mdl = cp_model.CpModel()
    x = [mdl.NewBoolVar('x%d' % i) for i in range(N)]
    one = mdl.NewBoolVar('one')
    mdl.Add(one == 1)
    v = [mdl.NewBoolVar('v%d' % i) for i in range(len(eqs))]
    for i, (aa, bb, cc, dd, r) in enumerate(eqs):
        lits = [x[aa], x[bb], x[cc], x[dd], v[i]]
        if r == 1:
            mdl.AddBoolXOr(lits)
        else:
            mdl.AddBoolXOr(lits + [one])
    mdl.Minimize(sum(v))
    wb = None
    try:
        wb = json.load(open(os.path.join(DATA, '22_sq3_fixed_axis_search.json')))['argmax']['witness_bits']
        for i, ch in enumerate(wb):
            mdl.AddHint(x[i], int(ch))
        print('hint loaded (K=80 witness)')
    except Exception as exc:                                         # noqa: BLE001
        print('no hint:', exc)
    sol = cp_model.CpSolver()
    sol.parameters.max_time_in_seconds = float(a.time)
    sol.parameters.num_workers = 8
    t = time.time()
    st = sol.Solve(mdl)
    wall = time.time() - t
    res = {'script': '23_sq3_cpsat', 'axes': a.axes, 'time_limit_s': a.time,
           'status': sol.StatusName(st), 'wall_s': round(wall, 1)}
    if st in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        res['objective_K'] = int(round(sol.ObjectiveValue()))
        res['bound_K'] = int(round(sol.BestObjectiveBound()))
        res['M4_num_at_objective'] = 960 - 2 * res['objective_K']
        res['M4_num_at_bound'] = 960 - 2 * res['bound_K']
    print(json.dumps(res, ensure_ascii=False))
    fn = os.path.join(DATA, '23_sq3_cpsat.json')
    json.dump(res, open(fn, 'w', encoding='utf-8'), ensure_ascii=False, indent=1, sort_keys=True)
    print('wrote', fn)


if __name__ == '__main__':
    main()
