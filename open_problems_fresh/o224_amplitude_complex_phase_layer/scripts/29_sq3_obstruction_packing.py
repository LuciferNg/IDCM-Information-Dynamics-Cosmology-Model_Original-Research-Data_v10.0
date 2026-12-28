#!/usr/bin/env python3
"""O224 scripts/29_sq3_obstruction_packing.py (round 13, SQ3, 2026-12-28).

"Backward from the conclusion" check: can a dual certificate (obstruction packing) give
the lower bound K >= 80 cheaply?

An obstruction is a subset u of the 960 equations with  XOR(u rows) = 0  and  XOR(u rhs) = 1:
every assignment violates at least one of its rows.  Pairwise disjoint obstructions give
K(x) >= #{obstructions}.  We compute the elimination obstructions exactly (u in ker(A^T),
u.c = 1) and the greedy disjoint packing size.

Claim (pre-registered): report the obstruction weight profile, the minimum obstruction
weight, and the greedy packing size; compare with the CP-SAT dual bound 71 (docs/14).

Outputs: logs/29_sq3_obstruction_packing.out, data/29_sq3_obstruction_packing.json.
"""
import importlib.util
import json
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
spec = importlib.util.spec_from_file_location('s25', os.path.join(HERE, '25_sq3_gauge_reduction.py'))
s25 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s25)


def main():
    eqs, N = s25.build_eqs()
    rows = [((1 << a) | (1 << b) | (1 << c) | (1 << d), r) for a, b, c, d, r in eqs]
    basis = {}
    deps = []
    for i, (m, r) in enumerate(rows):
        u = 1 << i
        mm = m
        while mm:
            p = mm.bit_length() - 1
            if p in basis:
                bm, bu, br = basis[p]
                mm ^= bm
                u ^= bu
                r ^= br
            else:
                basis[p] = (mm, u, r)
                break
        else:
            deps.append((u, r))
    obs = [u for u, r in deps if r == 1]
    wprof = {}
    for u in obs:
        w = u.bit_count()
        wprof[w] = wprof.get(w, 0) + 1
    wprof = {str(k): wprof[k] for k in sorted(wprof)}

    def greedy(lst, seed):
        rnd = random.Random(seed)
        a = list(lst)
        rnd.shuffle(a)
        used = 0
        c = 0
        for u in a:
            if u & used == 0:
                used |= u
                c += 1
        return c

    best = max(greedy(obs, s) for s in range(30))
    out = {'script': '29_sq3_obstruction_packing', 'rank': len(basis), 'deps': len(deps),
           'obstructions': len(obs), 'obstruction_weight_profile': wprof,
           'min_obstruction_weight': min(int(k) for k in wprof),
           'greedy_disjoint_packing': best}
    print(json.dumps(out, ensure_ascii=False))
    json.dump(out, open(os.path.join(ROOT, 'data', '29_sq3_obstruction_packing.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1, sort_keys=True)


if __name__ == '__main__':
    main()
