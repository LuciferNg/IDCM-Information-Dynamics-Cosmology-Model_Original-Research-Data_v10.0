#!/usr/bin/env python3
"""O227 scripts/12 -- R6: the 12-row (vertex) label is NOT enough for the sequential statistics;
the hidden variable must be the full 60-element quotient (2I/Z2 = A5 = 12 x 5).

Predicates (frozen machine; exact counts):
  I1  row structure recap: 12 rows, row classes of size 10 (= 5 phases x Z2)
  I2  two-read fresh pair (v1,v2) = (K[s][a], K[s.h_a][b]) over the 120 states: #distinct = 4 for
      3788 pairs, 2 for 56 pairs (of 3844)
  I3  inside a row class the pair splits for 3100/3844 pairs (max 2 distinct pairs per row class);
      744 pairs do not split
  I4  split multiplicity (over the 46128 (pair,row-class) cases): 34000 split -- (4,6) 25000 and
      (2,8) 9000 ; the remaining 12128 are (10) (no split)
  I5  v1 is constant on a row class by definition, so every split is in the SECOND read:
      the phase (N/Z2 = C5) is visible only through the state advance h_a
  I6  60 = |2I/Z2| = |A5| = 12 x 5 -> behaviour class <-> group element of A5
Writes data/12_r6_minimal_lambda.json + logs/12_r6_minimal_lambda.out.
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
    sp = importlib.util.spec_from_file_location('b5r6', os.path.join(O2, 'scripts', '12_b5_budget.py'))
    b5 = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(b5)
    mm, K, MUL, hx, ids, types = b5.load_machine()

    rows = [tuple(K[s]) for s in range(NR)]
    rclass = {}
    for s in range(NR):
        rclass.setdefault(rows[s], []).append(s)
    sizes = sorted(set(len(v) for v in rclass.values()))
    ck('I1', len(rclass) == 12 and sizes == [10],
       'rows = %d ; row class sizes = %s (= 5 phases x Z2)' % (len(rclass), sizes))

    dist_overall = Counter()
    split_pairs = 0
    pat = Counter()
    tot = 0
    for a in range(N):
        ha = hx[a]
        for b in range(N):
            seen = set()
            for s in range(NR):
                seen.add((K[s][a], K[MUL[s][ha]][b]))
            dist_overall[len(seen)] += 1
            mx = 1
            for mem in rclass.values():
                c = Counter()
                for s in mem:
                    c[(K[s][a], K[MUL[s][ha]][b])] += 1
                mx = max(mx, len(c))
                if len(c) > 1:
                    pat[tuple(sorted(c.values()))] += 1
                tot += 1
            if mx > 1:
                split_pairs += 1
    ck('I2', dist_overall == {4: 3788, 2: 56},
       'distinct two-read pairs over 120 states: %s (pairs)' % dict(dist_overall))
    ck('I3', split_pairs == 3100, 'pairs splitting inside a row class: %d / 3844' % split_pairs)
    ck('I4', pat.get((4, 6)) == 25000 and pat.get((2, 8)) == 9000 and sum(pat.values()) == 34000
       and tot == 46128,
       'split multiplicities over %d (pair,row-class) cases: %s ; non-split = %d'
       % (tot, {str(k): v for k, v in pat.items()}, tot - sum(pat.values())))
    # I5: v1 constant on row class
    v1_const = all(len(set(K[s][a] for s in mem)) == 1 for a in range(N) for mem in rclass.values())
    ck('I5', v1_const, 'first read is constant on each row class (%s) -> every split is in the second '
                       'read: the phase C5 = N/Z2 is visible only through the state advance h_a' % v1_const)

    G, idx, MULg = mm.build_group()
    negidx = [idx[mm.qkey(tuple(mm.neg(c) for c in q))] for q in G]
    # order of the quotient 2I/{+-1}: count cosets
    seen = set()
    nc = 0
    for s in range(NR):
        if s not in seen:
            seen.add(s)
            seen.add(negidx[s])
            nc += 1
    ck('I6', nc == 60, '2I/{+-1} cosets = %d = |A5| = 12 x 5 -> behaviour class <-> A5 element' % nc)

    out = {'rules': 'o227-r6-min-lambda-v1', 'claims': CLAIMS,
           'n_pass': sum(1 for c in CLAIMS if c['ok']), 'n_total': len(CLAIMS),
           'values': {'distinct_two_read_overall': dict(dist_overall), 'split_pairs': split_pairs,
                      'split_pat': {str(k): v for k, v in pat.items()},
                      'cases_total': tot, 'quotient_order': nc}}
    with io.open(os.path.join(ROOT, 'data', '12_r6_minimal_lambda.json'), 'w', encoding='utf-8') as fh:
        fh.write(json.dumps(out, ensure_ascii=False, indent=1, sort_keys=True) + '\n')
    with io.open(os.path.join(ROOT, 'logs', '12_r6_minimal_lambda.out'), 'w', encoding='utf-8') as fh:
        for c in CLAIMS:
            fh.write('[%s] %s -- %s\n' % ('PASS' if c['ok'] else 'FAIL', c['tag'], c['detail']))
        fh.write('R6-MINLAMBDA: %d/%d PASS\n' % (out['n_pass'], out['n_total']))
    print('R6-MINLAMBDA: %d/%d PASS' % (out['n_pass'], out['n_total']))
    return 0 if out['n_pass'] == out['n_total'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
