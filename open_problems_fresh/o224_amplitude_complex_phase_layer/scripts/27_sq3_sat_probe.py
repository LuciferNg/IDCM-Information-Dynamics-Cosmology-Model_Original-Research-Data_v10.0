#!/usr/bin/env python3
"""O224 scripts/27_sq3_sat_probe.py (round 11, SQ3, 2026-12-28).

Alternative-solver probe for the gauge-reduced SQ3 system (scripts/25):
CNF = parity clauses of the 960 reduced XOR constraints (support <= 4) +
totalizer cardinality  sum(v) <= T  (pysat.card, EncType.totalizer),
solved with Cadical195 (python-sat, installed to the scratch dir pylibs).

Claim (pre-registered, negative allowed): report whether Cadical decides the
feasibility question at the given T within the externally imposed wall limit;
no conclusion is drawn from a timeout.

Outputs: stdout only (log captured by the caller), data/27_sq3_sat_probe.json on a decision.
"""
import argparse
import importlib.util
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
PYLIBS = os.path.expanduser('~/.hermes/cache/scratch/pylibs')
if os.path.isdir(PYLIBS):
    sys.path.insert(0, PYLIBS)

spec = importlib.util.spec_from_file_location('s25', os.path.join(HERE, '25_sq3_gauge_reduction.py'))
s25 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s25)


def reduced_system():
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
    return red, len(pivots)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--bound', type=int, default=79)
    ap.add_argument('--enc', default='totalizer', choices=['totalizer', 'seqcounter', 'cardnetwrk', 'kmtotalizer'])
    a = ap.parse_args()
    from pysat.solvers import Cadical195
    from pysat.card import CardEnc, EncType

    red, rank = reduced_system()
    M = len(red)
    cls = []
    for i, (m, r) in enumerate(red):
        L = [j + 1 for j in range(rank) if (m >> j) & 1]
        v = rank + 1 + i
        lits = L + [v]
        n = len(lits)
        for ass in range(1 << n):
            if bin(ass).count('1') % 2 != r:
                c = []
                for j, lv in enumerate(lits):
                    c.append(-lv if (ass >> j) & 1 else lv)
                cls.append(c)
    vs = [rank + 1 + i for i in range(M)]
    enct = {'totalizer': EncType.totalizer, 'seqcounter': EncType.seqcounter,
            'cardnetwrk': EncType.cardnetwrk, 'kmtotalizer': EncType.kmtotalizer}[a.enc]
    ca = CardEnc.atmost(lits=vs, bound=a.bound, top_id=rank + M, encoding=enct)
    allc = cls + ca.clauses
    print('parity clauses %d ; total clauses %d ; bound %d ; enc %s' % (len(cls), len(allc), a.bound, a.enc), flush=True)
    t0 = time.time()
    with Cadical195(bootstrap_with=allc) as s:
        st = s.solve()
    wall = time.time() - t0
    print('Cadical195 -> %s  wall %.1f s' % (st, wall), flush=True)
    out = {'script': '27_sq3_sat_probe', 'bound': a.bound, 'enc': a.enc, 'status': bool(st),
           'wall_s': round(wall, 1), 'clauses': len(allc)}
    json.dump(out, open(os.path.join(ROOT, 'data', '27_sq3_sat_probe.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1, sort_keys=True)


if __name__ == '__main__':
    main()
