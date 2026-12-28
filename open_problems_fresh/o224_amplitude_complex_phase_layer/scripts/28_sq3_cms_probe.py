#!/usr/bin/env python3
"""O224 scripts/28_sq3_cms_probe.py (round 12, SQ3, 2026-12-28).

XOR-native SAT probe for the gauge-reduced SQ3 system (scripts/25):
CryptoMiniSat (pycryptosat) gets the 960 parity constraints as NATIVE XOR clauses
(add_xor_clause) instead of CNF parity expansion, plus a seqcounter/totalizer
cardinality constraint  sum(v) <= T  from pysat.card.

Claim (pre-registered, negative allowed): report whether CryptoMiniSat decides the
feasibility question at the given T; a timeout is recorded as "no decision".

Outputs: stdout only (log captured by the caller), data/28_sq3_cms_probe.json on a decision.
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
    ap.add_argument('--bound', type=int, default=80)
    ap.add_argument('--enc', default='seqcounter', choices=['seqcounter', 'totalizer'])
    ap.add_argument('--threads', type=int, default=8)
    a = ap.parse_args()
    import pycryptosat
    from pysat.card import CardEnc, EncType

    red, rank = reduced_system()
    M = len(red)
    vs = [rank + 1 + i for i in range(M)]
    enct = {'seqcounter': EncType.seqcounter, 'totalizer': EncType.totalizer}[a.enc]
    ca = CardEnc.atmost(lits=vs, bound=a.bound, top_id=rank + M, encoding=enct)
    t0 = time.time()
    s = pycryptosat.Solver(threads=a.threads)
    for i, (m, r) in enumerate(red):
        L = [j + 1 for j in range(rank) if (m >> j) & 1]
        s.add_xor_clause(L + [rank + 1 + i], bool(r))
    for cl in ca.clauses:
        s.add_clause(cl)
    print('built %.1fs ; T=%d enc=%s clauses=%d' % (time.time() - t0, a.bound, a.enc, len(ca.clauses)), flush=True)
    t1 = time.time()
    sat, sol = s.solve()
    print('CMS sat=%s wall=%.1f' % (sat, time.time() - t1), flush=True)
    out = {'script': '28_sq3_cms_probe', 'bound': a.bound, 'enc': a.enc, 'sat': bool(sat),
           'wall_s': round(time.time() - t1, 1), 'clauses': len(ca.clauses)}
    if sat and sol:
        K = sum(1 for i in range(M) if sol[rank + 1 + i])
        out['K'] = int(K)
        print('K =', K, flush=True)
    json.dump(out, open(os.path.join(ROOT, 'data', '28_sq3_cms_probe.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1, sort_keys=True)


if __name__ == '__main__':
    main()
