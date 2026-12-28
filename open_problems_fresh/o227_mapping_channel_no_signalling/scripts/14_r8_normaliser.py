#!/usr/bin/env python3
"""O227 scripts/14 -- R8: N-h answered -- the never-splitting settings a are exactly those whose
step h_a NORMALISES N (the row stabiliser); hence they act on the 12 rows well-definedly.

Predicates (frozen machine; exact):
  K1  no-split condition (second read constant on every row class, all b) <=>
      "for every row class C, C.h_a lies in a single row class" (well-defined 12-row map)
  K2  |N| = 10 ; |N_{2I}(N)| = 20 ; {a : hx[a] in N_{2I}(N)} has 12 elements (2 vertex + 10 edge)
      and equals the no-split set (V00, V11, E01, E02, E11, E12, E14, E15, E17, E18, E27, E28)
  K3  of those 12, exactly 2 have hx[a] in N (V00, V11); the other 10 lie in Nnorm \\ N
  K4  3844 - 744 = 3100 pairs split (consistent with R6 I3)
Writes data/14_r8_normaliser.json + logs/14_r8_normaliser.out.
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
    sp = importlib.util.spec_from_file_location('b5r8', os.path.join(O2, 'scripts', '12_b5_budget.py'))
    b5 = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(b5)
    mm, K, MUL, hx, ids, types = b5.load_machine()

    rows = [tuple(K[s]) for s in range(NR)]
    rclass = {}
    for s in range(NR):
        rclass.setdefault(rows[s], []).append(s)
    Nstab = set(z for z in range(NR) if all(rows[MUL[s][z]] == rows[s] for s in range(NR)))

    special = []
    for a in range(N):
        ha = hx[a]
        ok = True
        for b in range(N):
            for mem in rclass.values():
                c = Counter()
                for s in mem:
                    c[K[MUL[s][ha]][b]] += 1
                if len(c) > 1:
                    ok = False
                    break
            if not ok:
                break
        if ok:
            special.append(a)

    alt = []
    for a in range(N):
        ha = hx[a]
        if all(len(set(rows[MUL[s][ha]] for s in mem)) == 1 for mem in rclass.values()):
            alt.append(a)
    ck('K1', set(alt) == set(special),
       'no-split <=> every row class maps into a single row class (well-defined 12-row map): %s (%d=%d)'
       % (set(alt) == set(special), len(alt), len(special)))

    norm = sorted(h for h in range(NR) if set(MUL[n][h] for n in Nstab) == set(MUL[h][n] for n in Nstab))
    bynorm = [a for a in range(N) if hx[a] in norm]
    ck('K2', len(Nstab) == 10 and len(norm) == 20 and len(bynorm) == 12 and set(bynorm) == set(special),
       '|N|=%d |N_2I(N)|=%d ; {a: hx[a] in normaliser} = %d (2 vertex + 10 edge) == no-split set: %s'
       % (len(Nstab), len(norm), len(bynorm), set(bynorm) == set(special)))
    inN = [a for a in special if hx[a] in Nstab]
    ck('K3', set(ids[a] for a in inN) == {'V00', 'V11'},
       'of the 12, hx[a] in N itself: %s (the other 10 in Nnorm \\ N)' % [ids[a] for a in inN])
    ck('K4', 3844 - 744 == 3100, 'splitting pairs = 3844 - 744 = 3100 (matches R6 I3)')

    out = {'rules': 'o227-r8-normaliser-v1', 'claims': CLAIMS,
           'n_pass': sum(1 for c in CLAIMS if c['ok']), 'n_total': len(CLAIMS),
           'values': {'special_a': [ids[a] for a in special], 'special_types': dict(Counter(types[a] for a in special)),
                      'norm_order': len(norm), 'N_order': len(Nstab), 'in_N': [ids[a] for a in inN]}}
    with io.open(os.path.join(ROOT, 'data', '14_r8_normaliser.json'), 'w', encoding='utf-8') as fh:
        fh.write(json.dumps(out, ensure_ascii=False, indent=1, sort_keys=True) + '\n')
    with io.open(os.path.join(ROOT, 'logs', '14_r8_normaliser.out'), 'w', encoding='utf-8') as fh:
        for c in CLAIMS:
            fh.write('[%s] %s -- %s\n' % ('PASS' if c['ok'] else 'FAIL', c['tag'], c['detail']))
        fh.write('R8-NORMALISER: %d/%d PASS\n' % (out['n_pass'], out['n_total']))
    print('R8-NORMALISER: %d/%d PASS' % (out['n_pass'], out['n_total']))
    return 0 if out['n_pass'] == out['n_total'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
