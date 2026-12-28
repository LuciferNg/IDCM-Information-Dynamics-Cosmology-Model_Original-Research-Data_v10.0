#!/usr/bin/env python3
"""O224 scripts/24_sq3_cpsat_decision.py (round 8c, SQ3, 2026-12-28).

Decision version of SQ3: is there a response table with  K(x) = wt(A x + c) <= T ?
  - identical CP-SAT encoding to scripts/23 (960 BoolVar x + 960 violation v, AddBoolXOr).
  - adds  sum(v) <= T   and asks feasibility (no objective).
  - INFEASIBLE  ==>  K* > T  ==>  with the witness K* <= 80 this closes SQ3 at K* = 80 when T = 79.
  - FEASIBLE    ==>  print the witness and its K (improves the upper bound).

Claim (pre-registered): the decision query at T = 79 is answered within the time limit if the
status is not UNKNOWN; every FEASIBLE witness is re-verified by direct integer evaluation.

Outputs: logs/24_sq3_decision.out, data/24_sq3_decision.json.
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
    ap.add_argument('--bound', type=int, default=79)
    ap.add_argument('--time', type=int, default=300)
    ap.add_argument('--axes', default='argmax', choices=['argmax', 'first8'])
    ap.add_argument('--workers', type=int, default=8)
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
        mdl.AddBoolXOr(lits if r == 1 else lits + [one])
    mdl.Add(sum(v) <= a.bound)
    sol = cp_model.CpSolver()
    sol.parameters.max_time_in_seconds = float(a.time)
    sol.parameters.num_workers = a.workers
    t = time.time()
    st = sol.Solve(mdl)
    wall = time.time() - t
    res = {'script': '24_sq3_decision', 'axes': a.axes, 'bound': a.bound,
           'time_limit_s': a.time, 'status': sol.StatusName(st), 'wall_s': round(wall, 1)}
    if st in (cp_model.FEASIBLE, cp_model.OPTIMAL):
        K = sum(1 for i, (aa, bb, cc, dd, r) in enumerate(eqs)
                if int(sol.Value(x[aa])) ^ int(sol.Value(x[bb])) ^ int(sol.Value(x[cc])) ^ int(sol.Value(x[dd])) != r)
        res['witness_K'] = int(K)
        res['witness_M4_num'] = 960 - 2 * K
        res['witness_bits'] = ''.join(str(int(sol.Value(x[i]))) for i in range(N))
    print(json.dumps({k: v for k, v in res.items() if k != 'witness_bits'}, ensure_ascii=False))
    fn = os.path.join(DATA, '24_sq3_decision.json')
    json.dump(res, open(fn, 'w', encoding='utf-8'), ensure_ascii=False, indent=1, sort_keys=True)
    print('wrote', fn)


if __name__ == '__main__':
    main()
