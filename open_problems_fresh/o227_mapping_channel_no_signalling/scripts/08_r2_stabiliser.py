#!/usr/bin/env python3
"""O227 scripts/08 -- R2: structure of the read-table right stabiliser (N-c from docs/03).

What is derived (no new parameter, frozen machine only):
  D1  the map s -> R(s) u0 has exactly 12 distinct values (the vertex orbit of the reference axis)
  D2  K[s] == K[t]  <=>  R(s)u0 == R(t)u0   (the whole read row depends only on the vertex)
  D3  N := {z : K[s.z] = K[s] for all s} == {z : R(z)u0 = u0}  (preimage of the point stabiliser)
      => |N| = 10 = 2 x 5  and  #rows = 120/|N| = 12
  D4  N is a subgroup, contains the centre {+-1}; the 12 row classes have size 10 and each is the
      union of 5 behaviour classes (cosets of {+-1})
  D5  the 12 images are exactly the 12 vertex-type axes of the 62-axis family
Reads the frozen machine (O222) read-only.  Writes data/08_r2_stab.json + logs/08_r2_stab.out.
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
sys.path.insert(0, os.path.join(ROOT, 'scripts'))

CLAIMS = []


def ck(tag, ok, detail):
    CLAIMS.append({'tag': tag, 'ok': bool(ok), 'detail': detail})
    print('[%s] %s -- %s' % ('PASS' if ok else 'FAIL', tag, detail), flush=True)


def main():
    spec = importlib.util.spec_from_file_location('b5r2', os.path.join(O2, 'scripts', '12_b5_budget.py'))
    b5 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(b5)
    mm, K, MUL, hx, ids, types = b5.load_machine()
    axes, U, _i, _t, hvec = mm.load_inputs()
    NR, N = 120, 62
    G, idx, MULg = mm.build_group()
    assert MULg == MUL
    oneidx = idx[mm.qkey((mm.N(1), mm.ZERO, mm.ZERO, mm.ZERO))]
    negidx = [idx[mm.qkey(tuple(mm.neg(c) for c in q))] for q in G]

    def tup(v):
        return tuple((c[0], c[1]) for c in v)

    dirs = [tup(mm.rot_ref(q, U[0])) for q in G]
    rows = [tuple(K[s]) for s in range(NR)]

    nimg = len(set(dirs))
    ck('D1', nimg == 12, 'distinct images of u0 under 2I = %d (expected 12)' % nimg)
    ck('D1b', len(set(rows)) == 12, 'distinct read rows of K = %d (expected 12)' % len(set(rows)))

    mism = 0
    for s in range(NR):
        for t in range(NR):
            if (rows[s] == rows[t]) != (dirs[s] == dirs[t]):
                mism += 1
    ck('D2', mism == 0, 'rows coincide <=> directions coincide over 120^2 pairs: mismatches = %d' % mism)

    Nstab = sorted(z for z in range(NR) if all(rows[s] == rows[MUL[s][z]] for s in range(NR)))
    Dstab = sorted(z for z in range(NR) if dirs[z] == dirs[0])
    ck('D3', Nstab == Dstab and len(Nstab) == 10,
       'N == {z : R(z)u0 = u0} ; |N| = %d ; the preimage of the point stabiliser (2 x 5)' % len(Nstab))

    sub_ok = all(MUL[a][b] in Nstab for a in Nstab for b in Nstab)
    cen_ok = (oneidx in Nstab) and (negidx[0] in Nstab)
    rowcls = {}
    for s in range(NR):
        rowcls.setdefault(rows[s], []).append(s)
    # behaviour classes = cosets of {+-1} (from R1 B5a: 60 classes of size 2)
    behcls = {}
    for s in range(NR):
        behcls.setdefault(min(s, negidx[s]), []).append(s)
    nbeh_per_row = Counter()
    for key, members in rowcls.items():
        seen = set()
        for s in members:
            seen.add(min(s, negidx[s]))
        nbeh_per_row[len(seen)] += 1
    ck('D4', sub_ok and cen_ok and all(len(v) == 10 for v in rowcls.values())
       and dict(nbeh_per_row) == {5: 12},
       'N subgroup=%s centre in N=%s ; row class sizes=%s ; behaviour classes per row class=%s'
       % (sub_ok, cen_ok, sorted(set(len(v) for v in rowcls.values())), dict(nbeh_per_row)))

    vaxes = set(tup(U[a]) for a in range(N) if types[a] == 'vertex')
    ck('D5', vaxes == set(dirs), 'the 12 images equal the 12 vertex-type axes of the 62-axis family '
                                  '(vertex axes = %d)' % len(vaxes))

    colstab = Counter()
    for a in range(N):
        zs = [z for z in range(NR) if all(K[s][a] == K[MUL[s][z]][a] for s in range(NR))]
        colstab[(types[a], len(zs))] += 1
    ck('D6', dict(colstab) == {('vertex', 10): 12, ('face', 10): 20, ('edge', 10): 30},
       'per-axis column right-stabiliser sizes (type, order) -> count: %s' % dict(colstab))

    out = {'rules': 'o227-r2-stab-v1', 'claims': CLAIMS,
           'n_pass': sum(1 for c in CLAIMS if c['ok']), 'n_total': len(CLAIMS),
           'values': {'distinct_images': nimg, 'distinct_rows': len(set(rows)), 'N': Nstab,
                      'N_order': len(Nstab), 'row_class_sizes': sorted(set(len(v) for v in rowcls.values())),
                      'behaviour_classes_per_row_class': dict(nbeh_per_row),
                      'column_stab': {'%s:%d' % k: v for k, v in colstab.items()}},
           'note': 'N = preimage of the point stabiliser of the reference axis (2 x 5); the 12 rows are '
                   'the 12 vertex positions (the classical 12-point quotient of the commuting algebra); '
                   'the behaviour cap (60) is the kernel of the trajectory action ({+-1}), NOT this '
                   'row stabiliser -- that distinction is the B5c correction.'}
    with io.open(os.path.join(ROOT, 'data', '08_r2_stab.json'), 'w', encoding='utf-8') as fh:
        fh.write(json.dumps(out, ensure_ascii=False, indent=1, sort_keys=True) + '\n')
    with io.open(os.path.join(ROOT, 'logs', '08_r2_stab.out'), 'w', encoding='utf-8') as fh:
        for c in CLAIMS:
            fh.write('[%s] %s -- %s\n' % ('PASS' if c['ok'] else 'FAIL', c['tag'], c['detail']))
        fh.write('R2-STAB: %d/%d PASS\n' % (out['n_pass'], out['n_total']))
    print('R2-STAB: %d/%d PASS' % (out['n_pass'], out['n_total']))
    return 0 if out['n_pass'] == out['n_total'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
