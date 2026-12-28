#!/usr/bin/env python3
"""O227 scripts/16 -- R10: structural facts about axes / steps, and negative criteria for N-i'
(the 10 edge b in F).

Predicates (frozen machine; exact):
  N1  every one of the 62 axis columns of the 12-row table is balanced: sum over the 12 rows = 0
  N2  hx is injective (62 distinct) and its element orders are type-determined: vertex 5 (12),
      face 3 (20), edge 4 (30)
  N3  hx is conjugation-equivariant under an order-5 rotation g about the reference vertex: 62/62
      (hx[g.a] = g hx[a] g^-1)
  N4  but the pair trichotomy is NOT equivariant under that same g: 3044/3844 pairs agree
      (800 disagree) -> F is not invariant under the reference C5
  N5  all 30 edge hx lie in the single conjugacy class of size 30 (order-4 class)
  N6  F is not radial: its 10 edges take 5 distinct values of <u_b, u_0>
Writes data/16_r10_structure.json + logs/16_r10_structure.out.
"""
import importlib.util
import io
import json
import os
import sys
from collections import Counter
from fractions import Fraction as F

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
    sp = importlib.util.spec_from_file_location('b5r10', os.path.join(O2, 'scripts', '12_b5_budget.py'))
    b5 = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(b5)
    mm, K, MUL, hx, ids, types = b5.load_machine()
    axes, U, _i, _t, _hv = mm.load_inputs()
    G, idx, MULg = mm.build_group()

    rows = [tuple(K[s]) for s in range(NR)]
    rclass = {}
    for s in range(NR):
        rclass.setdefault(rows[s], []).append(s)
    reps = [mem[0] for mem in rclass.values()]

    cs = Counter(sum(K[s][b] for s in reps) for b in range(N))
    ck('N1', cs == {0: 62}, 'column sums of the 12-row table: %s' % dict(cs))

    e = [i for i in range(NR) if MULg[i][i] == i][0]

    def ord_of(g):
        k, x = 1, g
        while x != e and k < 200:
            x = MULg[x][g]
            k += 1
        return k

    orders = {t: Counter(ord_of(hx[i]) for i in range(N) if types[i] == t) for t in ('vertex', 'face', 'edge')}
    ck('N2', len(set(hx)) == 62 and orders == {'vertex': Counter({5: 12}), 'face': Counter({3: 20}),
                                                'edge': Counter({4: 30})},
       'hx distinct=%d ; orders by type: %s' % (len(set(hx)), {k: dict(v) for k, v in orders.items()}))

    def tup(v):
        return tuple((c[0], c[1]) for c in v)

    lookup = {tup(U[i]): i for i in range(N)}
    Nstab = sorted(z for z in range(NR) if all(rows[MUL[s][z]] == rows[s] for s in range(NR)))
    g = next(x for x in Nstab if ord_of(x) == 5)

    def inv(x):
        for h in range(NR):
            if MULg[x][h] == e:
                return h

    perm = [lookup[tup(mm.rot_ref(G[g], U[i]))] for i in range(N)]
    eq = sum(1 for i in range(N) if hx[perm[i]] == MULg[MULg[g][hx[i]]][inv(g)])
    ck('N3', eq == 62, 'hx conjugation-equivariant under the reference C5 rotation: %d/62' % eq)

    def trich(a, b):
        pats = Counter()
        ha = hx[a]
        for mem in rclass.values():
            c = Counter()
            for s in mem:
                c[K[MUL[s][ha]][b]] += 1
            pats[tuple(sorted(c.values(), reverse=True))] += 1
        return (pats.get((6, 4), 0), pats.get((8, 2), 0), pats.get((10,), 0))

    same = sum(1 for a in range(N) for b in range(N) if trich(a, b) == trich(perm[a], perm[b]))
    ck('N4', same == 3044, 'trichotomy equivariant pairs under the reference C5: %d/3844 (800 disagree)' % same)

    # conjugacy class size of hx for edge axes
    def inv_class(x):
        return frozenset(MULg[MULg[y][x]][inv(y)] for y in range(NR))

    cls = Counter(len(inv_class(hx[i])) for i in range(N) if types[i] == 'edge')
    ck('N5', cls == {30: 30}, 'edge hx conjugacy-class sizes: %s (single class of size 30)' % dict(cls))

    def num(q):
        return float(q[0]) + float(q[1]) * (5 ** 0.5)

    def dot(a, b):
        return sum(num(x) * num(y) for x, y in zip(a, b))

    spec = [ids.index(x) for x in ('E05', 'E06', 'E11', 'E12', 'E13', 'E16', 'E17', 'E18', 'E23', 'E24')]
    dv = Counter(round(dot(U[b], U[0]), 6) for b in spec)
    ck('N6', len(dv) == 5, 'the 10 F-edges radial values <u_b,u_0> take %d distinct values: %s'
                           % (len(dv), dict(dv)))

    out = {'rules': 'o227-r10-structure-v1', 'claims': CLAIMS,
           'n_pass': sum(1 for c in CLAIMS if c['ok']), 'n_total': len(CLAIMS),
           'values': {'column_sums': dict(cs), 'orders': {k: dict(v) for k, v in orders.items()},
                      'equiv_hx': eq, 'equiv_trich': same, 'edge_class': dict(cls),
                      'radial': dict(dv), 'F_edges': [ids[b] for b in spec]}}
    with io.open(os.path.join(ROOT, 'data', '16_r10_structure.json'), 'w', encoding='utf-8') as fh:
        fh.write(json.dumps(out, ensure_ascii=False, indent=1, sort_keys=True) + '\n')
    with io.open(os.path.join(ROOT, 'logs', '16_r10_structure.out'), 'w', encoding='utf-8') as fh:
        for c in CLAIMS:
            fh.write('[%s] %s -- %s\n' % ('PASS' if c['ok'] else 'FAIL', c['tag'], c['detail']))
        fh.write('R10-STRUCTURE: %d/%d PASS\n' % (out['n_pass'], out['n_total']))
    print('R10-STRUCTURE: %d/%d PASS' % (out['n_pass'], out['n_total']))
    return 0 if out['n_pass'] == out['n_total'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
