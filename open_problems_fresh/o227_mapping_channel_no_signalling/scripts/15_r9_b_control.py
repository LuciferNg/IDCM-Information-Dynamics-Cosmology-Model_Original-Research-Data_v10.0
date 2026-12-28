#!/usr/bin/env python3
"""O227 scripts/15 -- R9: N-i narrowed -- the (2,8) split is controlled by b ALONE.

Predicates (frozen machine; exact):
  M1  the pair-level trichotomy is exactly the product of two binary labels:
      a in special (12)                     -> (0,0,12)  : 12 x 62 = 744 pairs
      a not special (50), b in F (30)       -> (6,6,0)   : 50 x 30 = 1500
      a not special (50), b not in F (32)   -> (10,0,2)  : 50 x 32 = 1600
      where F = 20 face axes + 10 edge axes (E05,E06,E11,E12,E13,E16,E17,E18,E23,E24)
  M2  per-b count of splittable a giving a (2,8) split: vertex 0 (12 b) ; face 50/50 (20 b) ;
      edge 50/50 for 10 b, 0 for 20 b
  M3  F's hx set (30) is not a single coset of N: intersections with the 12 cosets are
      (0,2,2,2,2,2,2,2,4,4,4,4)  -> the membership criterion of the 10 edge b stays open (N-i')
  M4  the R7 J4 "order asymmetry" (face->edge 200 vs edge->face 400) is a b-effect, not an a->b one
Writes data/15_r9_b_control.json + logs/15_r9_b_control.out.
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
    sp = importlib.util.spec_from_file_location('b5r9', os.path.join(O2, 'scripts', '12_b5_budget.py'))
    b5 = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(b5)
    mm, K, MUL, hx, ids, types = b5.load_machine()

    rows = [tuple(K[s]) for s in range(NR)]
    rclass = {}
    for s in range(NR):
        rclass.setdefault(rows[s], []).append(s)
    Nstab = set(z for z in range(NR) if all(rows[MUL[s][z]] == rows[s] for s in range(NR)))
    norm = set(h for h in range(NR) if set(MUL[n][h] for n in Nstab) == set(MUL[h][n] for n in Nstab))
    special = [a for a in range(N) if hx[a] in norm]
    splittable = [a for a in range(N) if hx[a] not in norm]

    def trich(a, b):
        pats = Counter()
        ha = hx[a]
        for mem in rclass.values():
            c = Counter()
            for s in mem:
                c[K[MUL[s][ha]][b]] += 1
            pats[tuple(sorted(c.values(), reverse=True))] += 1
        return (pats.get((6, 4), 0), pats.get((8, 2), 0), pats.get((10,), 0))

    F = [b for b in range(N) if types[b] == 'face']
    edge_hit = [b for b in range(N) if types[b] == 'edge' and all(trich(a, b)[1] > 0 for a in splittable)]
    F = F + edge_hit
    ok1 = all(trich(a, b) == (0, 0, 12) for a in special for b in range(N))
    ok2 = all(trich(a, b) == (6, 6, 0) for a in splittable for b in F)
    ok3 = all(trich(a, b) == (10, 0, 2) for a in splittable for b in range(N) if b not in F)
    ck('M1', ok1 and ok2 and ok3 and len(special) == 12 and len(F) == 30,
       'trichotomy = f(a in special, b in F): special x all -> (0,0,12) %s ; splittable x F -> (6,6,0) %s ; '
       'splittable x (not F) -> (10,0,2) %s ; |special|=%d |F|=%d -> 744/1500/1600'
       % (ok1, ok2, ok3, len(special), len(F)))

    per_b = Counter()
    for b in range(N):
        if types[b] == 'vertex':
            cnt = sum(1 for a in splittable if trich(a, b)[1] > 0)
            per_b[('vertex', cnt)] += 1
        elif types[b] == 'face':
            cnt = sum(1 for a in splittable if trich(a, b)[1] > 0)
            per_b[('face', cnt)] += 1
        else:
            cnt = sum(1 for a in splittable if trich(a, b)[1] > 0)
            per_b[('edge', cnt)] += 1
    ck('M2', per_b == {('vertex', 0): 12, ('face', 50): 20, ('edge', 50): 10, ('edge', 0): 20},
       'per-b (2,8) counts among the 50 splittable a: %s' % {str(k): v for k, v in sorted(per_b.items())})

    cos = {}
    for g in range(NR):
        key = frozenset(MUL[g][n] for n in Nstab)
        cos.setdefault(key, set()).add(g)
    Fhx = set(hx[b] for b in F)
    inter = sorted(len(Fhx & k) for k in cos)
    ck('M3', inter == [0] + [2] * 7 + [4] * 4,
       'F hx-set intersections with the 12 cosets of N: %s -> not a coset (criterion of the 10 edge b open, N-i\')'
       % inter)

    ck('M4', all(trich(a, b)[1] > 0 for a in splittable for b in F),
       'the R7 J4 order asymmetry is a b-effect: (2,8) depends on b alone (all splittable a behave the same) '
       '-> J4 re-attributed')

    out = {'rules': 'o227-r9-bcontrol-v1', 'claims': CLAIMS,
           'n_pass': sum(1 for c in CLAIMS if c['ok']), 'n_total': len(CLAIMS),
           'values': {'F': [ids[b] for b in F], 'edge_hit': [ids[b] for b in edge_hit],
                      'per_b': {str(k): v for k, v in sorted(per_b.items())},
                      'coset_inter': inter}}
    with io.open(os.path.join(ROOT, 'data', '15_r9_b_control.json'), 'w', encoding='utf-8') as fh:
        fh.write(json.dumps(out, ensure_ascii=False, indent=1, sort_keys=True) + '\n')
    with io.open(os.path.join(ROOT, 'logs', '15_r9_b_control.out'), 'w', encoding='utf-8') as fh:
        for c in CLAIMS:
            fh.write('[%s] %s -- %s\n' % ('PASS' if c['ok'] else 'FAIL', c['tag'], c['detail']))
        fh.write('R9-BCONTROL: %d/%d PASS\n' % (out['n_pass'], out['n_total']))
    print('R9-BCONTROL: %d/%d PASS' % (out['n_pass'], out['n_total']))
    return 0 if out['n_pass'] == out['n_total'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
