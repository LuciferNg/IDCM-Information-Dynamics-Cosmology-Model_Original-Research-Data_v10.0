#!/usr/bin/env python3
"""O227 scripts/24 -- R20: N-f -- the 6-probe question reduced to a 5-probe double-cover problem.

Reduction (elementary): if 6 probes separate all 60 cosets, then every 5-subset of them has all
blocks of size <= 2  <=>  no triple of cosets is constant on those 5 probes  <=>  the 5 probes hit
all 34220 triples.  Hence  N-f  <=>  (no 5 probes hit every triple).

Predicates (frozen machine; exact):
  W1  probe family: 744 probes -> 192 distinct columns, multiplicities {3:120, 5:60, 7:12};
      the column's axis-sets fall into 16 classes of 12 columns each
  W2  LP relaxations (HiGHS): pair-hitting LP = 3.0 ; triple-hitting LP = 2.0  (both <= 5 -> LP
      cannot certify the bound)
  W3  direct local search for a 5-probe config with all blocks <= 2 (objective
      over = sum_b max(0, size-2), seed 4242, 80 restarts): best over = 8 -> blocks {2:16, 1:12, 4:4}
      (no config with over = 0 found)
  W4  the MILP (feasibility of a 5-probe triple cover) is left as an attempted route: recorded in
      the doc as inconclusive (time limit 1500 s, no solution found), not a claim here.
Writes data/24_r20_hitting.json + logs/24_r20_hitting.out.
"""
import importlib.util
import io
import json
import os
import sys
from collections import Counter
from itertools import combinations

sys.dont_write_bytecode = True
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(os.path.dirname(ROOT))
O2 = os.path.join(REPO, 'open_problems_fresh', 'o222_qm_evaluation_semantics')
N, NR = 62, 120
CLAIMS = []


def ck(tag, ok, detail):
    CLAIMS.append({'tag': tag, 'ok': bool(ok), 'detail': detail})
    print('[%s] %s -- %s' % ('PASS' if ok else 'FAIL', tag, detail), flush=True)


def main():
    import numpy as np
    from scipy.optimize import linprog

    sp = importlib.util.spec_from_file_location('b5r20', os.path.join(O2, 'scripts', '12_b5_budget.py'))
    b5 = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(b5)
    mm, K, MUL, hx, ids, types = b5.load_machine()

    ID = [e for e in range(NR) if MUL[0][e] == 0][0]
    z = [e for e in range(NR) if MUL[e][e] == ID and e != ID][0]
    cos = sorted(set(min(s, MUL[s][z]) for s in range(NR)))
    rows = [tuple(K[s]) for s in range(NR)]
    cls = {}
    for s in range(NR):
        cls.setdefault(rows[s], []).append(s)
    vidx = {}
    for i, (k, mem) in enumerate(cls.items()):
        for s in mem:
            vidx[s] = i
    gw = {}
    for a in range(N):
        w = vidx[MUL[ID][hx[a]]]
        gw.setdefault(w, hx[a])

    probes = []
    cols = []
    for c in range(N):
        for w in sorted(gw):
            g = gw[w]
            probes.append((c, w))
            cols.append(tuple(1 if K[MUL[s][g]][c] > 0 else -1 for s in cos))
    d = {}
    for i, cd in enumerate(cols):
        d.setdefault(cd, []).append(probes[i])
    mult = Counter(len(v) for v in d.values())
    axsets = Counter(tuple(sorted(set(c for c, _ in v))) for v in d.values())
    ck('W1', len(d) == 192 and dict(mult) == {3: 120, 5: 60, 7: 12} and len(axsets) == 16
       and set(axsets.values()) == {12},
       'distinct columns %d ; multiplicities %s ; axis-set classes %d each x %s'
       % (len(d), dict(mult), len(axsets), sorted(set(axsets.values()))))

    uniq = list(d.keys())
    P = np.array(uniq).astype(float)
    Pp = (P + 1) / 2
    n = P.shape[0]
    # pair-hitting LP
    D = np.zeros((n, len(list(combinations(range(60), 2)))), dtype=float)
    for k, (i, j) in enumerate(combinations(range(60), 2)):
        D[:, k] = (P[:, i] != P[:, j]).astype(float)
    r1 = linprog(np.ones(n), A_ub=-D.T, b_ub=-np.ones(D.shape[1]), bounds=(0, 1), method='highs')
    # triple-hitting LP
    cov = np.zeros((len(list(combinations(range(60), 3))), n), dtype=float)
    for k, (i, j, l) in enumerate(combinations(range(60), 3)):
        s = Pp[:, i] + Pp[:, j] + Pp[:, l]
        cov[k] = ((s > 0) & (s < 3)).astype(float)
    r2 = linprog(np.ones(n), A_ub=-cov, b_ub=-np.ones(cov.shape[0]), bounds=(0, 1), method='highs')
    ck('W2', abs(r1.fun - 3.0) < 1e-6 and abs(r2.fun - 2.0) < 1e-6,
       'LP pair-hitting = %.3f ; LP triple-hitting = %.3f (both <= 5: LP cannot certify)' % (r1.fun, r2.fun))

    import random
    random.seed(4242)

    def blocks(sel):
        return list(Counter(tuple(r) for r in P[list(sel)].T.tolist()).values())

    def over(sel):
        return sum(max(0, b - 2) for b in blocks(sel))

    best = None
    for _r in range(80):
        sel = [random.randrange(n) for _ in range(5)]
        cur = over(sel)
        imp = True
        while imp:
            imp = False
            for pos in range(5):
                bp, bs = None, cur
                for j in range(n):
                    cand = list(sel)
                    cand[pos] = j
                    o = over(cand)
                    if o < bs:
                        bs, bp = o, j
                if bp is not None:
                    sel[pos] = bp
                    cur = bs
                    imp = True
        if best is None or cur < best[0]:
            best = (cur, list(sel))
    h = Counter(blocks(best[1]))
    ck('W3', best[0] == 8, 'local search (80 restarts, seed 4242) min over = %d ; block histogram %s'
       % (best[0], dict(h)))

    out = {'rules': 'o227-r20-hitting-v1', 'claims': CLAIMS,
           'n_pass': sum(1 for c in CLAIMS if c['ok']), 'n_total': len(CLAIMS),
           'values': {'n_cols': n, 'mult': dict(mult), 'axset_classes': len(axsets),
                      'lp_pair': float(r1.fun), 'lp_triple': float(r2.fun),
                      'local_best_over': best[0], 'local_best_hist': dict(h)}}
    with io.open(os.path.join(ROOT, 'data', '24_r20_hitting.json'), 'w', encoding='utf-8') as fh:
        fh.write(json.dumps(out, ensure_ascii=False, indent=1, sort_keys=True) + '\n')
    with io.open(os.path.join(ROOT, 'logs', '24_r20_hitting.out'), 'w', encoding='utf-8') as fh:
        for c in CLAIMS:
            fh.write('[%s] %s -- %s\n' % ('PASS' if c['ok'] else 'FAIL', c['tag'], c['detail']))
        fh.write('R20-HITTING: %d/%d PASS\n' % (out['n_pass'], out['n_total']))
    print('R20-HITTING: %d/%d PASS' % (out['n_pass'], out['n_total']))
    return 0 if out['n_pass'] == out['n_total'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
