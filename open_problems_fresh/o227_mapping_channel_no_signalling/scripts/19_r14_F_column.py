#!/usr/bin/env python3
"""O227 scripts/19 -- R14: N-i' ANSWERED -- F is the union of the read-column classes that contain a
face axis.

Predicates (frozen machine; exact):
  T1  the 62 read columns (12 rows each) fall into 32 distinct patterns with class sizes
      {1: 11, 2: 15, 3: 5, 6: 1}
  T2  no column class mixes F and non-F (0 mixed)  -> F is a function of the read column
  T3  F == {b : exists a face axis f with col(f) == col(b)}   (exact set equality, |F| = 30:
      20 faces + 10 edge axes whose column duplicates a face column)
  T4  the F classes are: 10 classes of size 2 (face+edge) + 10 face singletons -> 20 classes, 30 axes
Writes data/19_r14_F_column.json + logs/19_r14_F_column.out.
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
    sp = importlib.util.spec_from_file_location('b5r14', os.path.join(O2, 'scripts', '12_b5_budget.py'))
    b5 = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(b5)
    mm, K, MUL, hx, ids, types = b5.load_machine()

    rows = [tuple(K[s]) for s in range(NR)]
    rclass = {}
    for s in range(NR):
        rclass.setdefault(rows[s], []).append(s)
    reps = [mem[0] for mem in rclass.values()]
    cols = {b: tuple(K[s][b] for s in reps) for b in range(N)}
    g = {}
    for b in range(N):
        g.setdefault(cols[b], []).append(b)

    ck('T1', len(g) == 32 and Counter(len(v) for v in g.values()) == {1: 11, 2: 15, 3: 5, 6: 1},
       'distinct read columns = %d ; class sizes %s'
       % (len(g), dict(Counter(len(v) for v in g.values()))))

    spec = set(ids.index(x) for x in ('E05', 'E06', 'E11', 'E12', 'E13', 'E16', 'E17', 'E18', 'E23', 'E24'))
    F = set(b for b in range(N) if types[b] == 'face') | spec

    mixed = [v for v in g.values() if (set(v) & F) and (set(v) - F)]
    ck('T2', not mixed, 'column classes mixing F and non-F: %d -> F is a function of the read column'
       % len(mixed))

    facecols = set(cols[b] for b in range(N) if types[b] == 'face')
    fromcols = set(b for b in range(N) if cols[b] in facecols)
    ck('T3', fromcols == F and len(F) == 30,
       'F == {b : col(b) = col(f) for some face f} : %s (|F| = %d)' % (fromcols == F, len(F)))

    fclasses = [v for v in g.values() if set(v) & F]
    sz = Counter(len(v) for v in fclasses)
    typ = Counter(tuple(sorted(types[b] for b in v)) for v in fclasses)
    ck('T4', len(fclasses) == 20 and sz == {2: 10, 1: 10},
       'F classes = %d : sizes %s ; type-composition %s' % (len(fclasses), dict(sz), {str(k): v for k, v in typ.items()}))

    out = {'rules': 'o227-r14-fcolumn-v1', 'claims': CLAIMS,
           'n_pass': sum(1 for c in CLAIMS if c['ok']), 'n_total': len(CLAIMS),
           'values': {'n_classes': len(g), 'sizes': dict(Counter(len(v) for v in g.values())),
                      'F_classes': [[ids[b] for b in v] for v in fclasses],
                      'F_size': len(F), 'mixed': len(mixed)}}
    with io.open(os.path.join(ROOT, 'data', '19_r14_F_column.json'), 'w', encoding='utf-8') as fh:
        fh.write(json.dumps(out, ensure_ascii=False, indent=1, sort_keys=True) + '\n')
    with io.open(os.path.join(ROOT, 'logs', '19_r14_F_column.out'), 'w', encoding='utf-8') as fh:
        for c in CLAIMS:
            fh.write('[%s] %s -- %s\n' % ('PASS' if c['ok'] else 'FAIL', c['tag'], c['detail']))
        fh.write('R14-FCOLUMN: %d/%d PASS\n' % (out['n_pass'], out['n_total']))
    print('R14-FCOLUMN: %d/%d PASS' % (out['n_pass'], out['n_total']))
    return 0 if out['n_pass'] == out['n_total'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
