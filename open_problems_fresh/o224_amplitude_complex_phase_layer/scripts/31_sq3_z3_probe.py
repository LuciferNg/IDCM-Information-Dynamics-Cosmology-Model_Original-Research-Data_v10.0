#!/usr/bin/env python3
"""O224 scripts/31_sq3_z3_probe.py (round 15, SQ3, 2026-12-28).

Formalised version of the earlier scratch probe (probe26_z3.py) that docs/14 §3 cites:
z3 Optimize on the gauge-reduced SQ3 system (scripts/25) — minimise sum(v).

Encoding: z in GF(2)^599, v in GF(2)^960; v_i == XOR(support_lits) XOR (r == 1).
Time limit 300 s (z3 Optimize timeout parameter).

Claim (pre-registered, negative allowed): report the z3 result (sat/unsat/unknown) and
wall time; no conclusion from an unknown.

Outputs: logs/31_sq3_z3_probe.out, data/31_sq3_z3_probe.json.
"""
import importlib.util
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)


def main():
    spec = importlib.util.spec_from_file_location('s25', os.path.join(HERE, '25_sq3_gauge_reduction.py'))
    s25 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(s25)
    eqs, N = s25.build_eqs()
    rows = [((1 << a) | (1 << b) | (1 << c) | (1 << d), r) for a, b, c, d, r in eqs]
    basis = {}
    for mm, r in rows:
        while mm:
            p = mm.bit_length() - 1
            if p in basis:
                bm, br = basis[p]
                mm ^= bm
                r ^= br
            else:
                basis[p] = (mm, r)
                break
    pivots = sorted(basis.keys())
    freep = [c for c in range(N) if c not in basis]
    null = {}
    for f in freep:
        x = (1 << f)
        for p in pivots:
            if (x & (basis[p][0] ^ (1 << p))).bit_count() & 1:
                x |= (1 << p)
        null[f] = x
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
    red = [(zcol[a] ^ zcol[b] ^ zcol[c] ^ zcol[d], r) for a, b, c, d, r in eqs]
    rank = len(pivots)

    import z3
    z = [z3.Bool('z%d' % i) for i in range(rank)]
    v = [z3.Bool('v%d' % i) for i in range(len(red))]
    o = z3.Optimize()
    for i, (m, r) in enumerate(red):
        lits = [z[j] for j in range(rank) if (m >> j) & 1]
        if len(lits) == 0:
            xr = z3.BoolVal(False)
        elif len(lits) == 1:
            xr = lits[0]
        else:
            xr = lits[0]
            for L in lits[1:]:
                xr = z3.Xor(xr, L)
        o.add(v[i] == z3.Xor(xr, z3.BoolVal(r == 1)))
    o.minimize(z3.Sum([z3.If(v[i], 1, 0) for i in range(len(red))]))
    o.set(timeout=300000)
    t0 = time.time()
    res = o.check()
    wall = time.time() - t0
    out = {'script': '31_sq3_z3_probe', 'status': str(res), 'wall_s': round(wall, 1),
           'rank': rank, 'M': len(red)}
    if res == z3.sat:
        mm = o.model()
        out['objective_K'] = int(sum(1 for i in range(len(red)) if z3.is_true(mm.evaluate(v[i]))))
    print(json.dumps(out, ensure_ascii=False))
    json.dump(out, open(os.path.join(ROOT, 'data', '31_sq3_z3_probe.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1, sort_keys=True)


if __name__ == '__main__':
    main()
