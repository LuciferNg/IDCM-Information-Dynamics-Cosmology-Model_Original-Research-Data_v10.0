#!/usr/bin/env python3
"""O227 scripts/13 -- R7: N-g answered -- the split multiplicities are forced by the Z2 parity and the
5-phase partition; plus the pair-level trichotomy.

Predicates (frozen machine; exact):
  J1  K[-s] == K[s] for all 120 states ; K[(-s).h_a][b] == K[s.h_a][b] for all 120x62x62 cases
      -> the second-read value is constant on Z2 pairs -> split multiplicities are even
      -> on the 5 phases only 0/5, 1/4, 2/3 splits exist -> (4,6) = 2/3 and (2,8) = 1/4 are the
      only non-trivial patterns  (N-g closed)
  J2  pair-level trichotomy (n46, n28, n10): (10,0,2) 1600 ; (6,6,0) 1500 ; (0,0,12) 744
  J3  the 744 never-splitting pairs = 12 special a (2 vertex + 10 edge) x all 62 b
  J4  (2,8)-pairs by ordered axis type: face->edge 200 vs edge->face 400 (order asymmetry)
  J5  totals: 1600 + 1500 + 744 = 3844
Writes data/13_r7_split_parity.json + logs/13_r7_split_parity.out.
"""
import importlib.util
import io
import json
import os
import sys
from collections import Counter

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
    sp = importlib.util.spec_from_file_location('b5r7', os.path.join(O2, 'scripts', '12_b5_budget.py'))
    b5 = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(b5)
    mm, K, MUL, hx, ids, types = b5.load_machine()
    G, idx, MULg = mm.build_group()
    negidx = [idx[mm.qkey(tuple(mm.neg(c) for c in q))] for q in G]

    k1 = all(tuple(K[negidx[s]]) == tuple(K[s]) for s in range(NR))
    k2 = all(K[MUL[negidx[s]][hx[a]]][b] == K[MUL[s][hx[a]]][b]
             for s in range(NR) for a in range(N) for b in range(N))
    ck('J1', k1 and k2, 'K[-s]==K[s]: %s ; K[(-s).h_a][b]==K[s.h_a][b] (all 120x62x62): %s -> '
                        'even multiplicities -> on 5 phases only 0/5, 1/4, 2/3 -> (4,6)=2/3 and (2,8)=1/4 '
                        'are the only non-trivial splits' % (k1, k2))

    rows = [tuple(K[s]) for s in range(NR)]
    rclass = {}
    for s in range(NR):
        rclass.setdefault(rows[s], []).append(s)

    tri = Counter()
    special = []
    by_type = Counter()
    for a in range(N):
        ha = hx[a]
        all_nosplit = True
        for b in range(N):
            pats = Counter()
            for mem in rclass.values():
                c = Counter()
                for s in mem:
                    c[K[MUL[s][ha]][b]] += 1
                pats[tuple(sorted(c.values(), reverse=True))] += 1
            key = (pats.get((6, 4), 0), pats.get((8, 2), 0), pats.get((10,), 0))
            tri[key] += 1
            if key != (0, 0, 12):
                all_nosplit = False
            if pats.get((8, 2), 0) > 0:
                by_type[(types[a], types[b])] += 1
        if all_nosplit:
            special.append(a)
    ck('J2', tri == {(10, 0, 2): 1600, (6, 6, 0): 1500, (0, 0, 12): 744},
       'pair-level trichotomy (n46, n28, n10): %s' % {str(k): v for k, v in sorted(tri.items())})
    ck('J3', len(special) == 12 and Counter(types[a] for a in special) == Counter({'edge': 10, 'vertex': 2}),
       'never-splitting a: %d (2 vertex + 10 edge) = %s ; x all 62 b = %d pairs'
       % (len(special), [ids[a] for a in special], len(special) * 62))
    ck('J4', by_type.get(('face', 'edge')) == 200 and by_type.get(('edge', 'face')) == 400,
       '(2,8)-pairs by ordered type: %s (face->edge 200 vs edge->face 400: order asymmetry)'
       % {str(k): v for k, v in sorted(by_type.items())})
    ck('J5', sum(tri.values()) == 3844, 'total pairs = %d' % sum(tri.values()))

    out = {'rules': 'o227-r7-split-parity-v1', 'claims': CLAIMS,
           'n_pass': sum(1 for c in CLAIMS if c['ok']), 'n_total': len(CLAIMS),
           'values': {'trichotomy': {str(k): v for k, v in sorted(tri.items())},
                      'special_a': [ids[a] for a in special],
                      'by_type_28': {str(k): v for k, v in sorted(by_type.items())}}}
    with io.open(os.path.join(ROOT, 'data', '13_r7_split_parity.json'), 'w', encoding='utf-8') as fh:
        fh.write(json.dumps(out, ensure_ascii=False, indent=1, sort_keys=True) + '\n')
    with io.open(os.path.join(ROOT, 'logs', '13_r7_split_parity.out'), 'w', encoding='utf-8') as fh:
        for c in CLAIMS:
            fh.write('[%s] %s -- %s\n' % ('PASS' if c['ok'] else 'FAIL', c['tag'], c['detail']))
        fh.write('R7-SPLITPARITY: %d/%d PASS\n' % (out['n_pass'], out['n_total']))
    print('R7-SPLITPARITY: %d/%d PASS' % (out['n_pass'], out['n_total']))
    return 0 if out['n_pass'] == out['n_total'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
