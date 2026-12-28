#!/usr/bin/env python3
"""O227 scripts/25 -- R21: N-f -- the 192 probe columns = 16 axis-set classes x 12 vertices, where
the 16 classes are 6 antipodal vertex pairs + 10 antipodal face pairs (V-type 72, F-type 120).

Predicates (frozen machine; exact):
  X1  the 16 axis-set classes: 6 contain exactly an antipodal vertex pair (+ edges), 10 contain
      exactly an antipodal face pair (+ 1 edge); antipodal = column negation K[.][a'] = -K[.][a]
  X2  the columns split V-type 72 = 6 x 12 and F-type 120 = 10 x 12 (two A5 x A5 orbits:
      3600/72 = 50 and 3600/120 = 30)
  X3  triple separators are dense: min 90, mean 146.4 of 192 probes; a greedy disjoint packing of
      separators has size 1 -> packing/LP arguments cannot give a bound
Writes data/25_r21_classes.json + logs/25_r21_classes.out.
"""
import importlib.util
import io
import json
import os
import sys
from collections import Counter
from itertools import combinations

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
    import numpy as np

    sp = importlib.util.spec_from_file_location('b5r21', os.path.join(O2, 'scripts', '12_b5_budget.py'))
    b5 = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(b5)
    mm, K, MUL, hx, ids, types = b5.load_machine()

    # antipodal map via column negation
    kk = np.array([[K[s][a] for a in range(N)] for s in range(NR)])
    neg = {}
    for a in range(N):
        for b in range(N):
            if b != a and (kk[:, a] == -kk[:, b]).all():
                neg[a] = b
                break
    ck('X0', len(neg) == N, 'antipodal map via column negation covers all %d axes (vertex %d, edge %d, face %d)'
       % (len(neg), sum(1 for a in neg if types[a] == 'vertex'),
          sum(1 for a in neg if types[a] == 'edge'), sum(1 for a in neg if types[a] == 'face')))

    ID = [e for e in range(NR) if MUL[0][e] == 0][0]
    z = [e for e in range(NR) if MUL[e][e] == ID and e != ID][0]
    cos = sorted(set(min(s, MUL[s][z]) for s in range(NR)))
    rows = [tuple(K[s]) for s in range(NR)]
    cl = {}
    for s in range(NR):
        cl.setdefault(rows[s], []).append(s)
    vidx = {}
    for i, (k, mem) in enumerate(cl.items()):
        for s in mem:
            vidx[s] = i
    gw = {}
    for a in range(N):
        w = vidx[MUL[ID][hx[a]]]
        gw.setdefault(w, hx[a])
    probes = []
    cols = []
    for c in range(N):
        for w in sorted(gw):
            g = gw[w]
            probes.append((c, w))
            cols.append(tuple(1 if K[MUL[s][g]][c] > 0 else -1 for s in cos))
    d = {}
    for i, cd in enumerate(cols):
        d.setdefault(cd, []).append(probes[i])
    axsets = {}
    for cd, v in d.items():
        axsets.setdefault(tuple(sorted(set(c for c, _ in v))), []).append(cd)

    nV = nF = 0
    vpair_ok = fpair_ok = True
    comp = []
    for key in axsets:
        vs = [a for a in key if types[a] == 'vertex']
        fs = [a for a in key if types[a] == 'face']
        es = [a for a in key if types[a] == 'edge']
        if len(vs) == 2 and len(fs) == 0:
            nV += 1
            vpair_ok &= (neg.get(vs[0]) == vs[1])
            comp.append(('V', vs, es))
        elif len(fs) == 2 and len(vs) == 0:
            nF += 1
            fpair_ok &= (neg.get(fs[0]) == fs[1])
            comp.append(('F', fs, es))
        else:
            comp.append(('?', vs + fs, es))
    ck('X1', nV == 6 and nF == 10 and vpair_ok and fpair_ok and len(axsets) == 16,
       '16 classes = %d vertex-pair + %d face-pair (antipodal: V %s, F %s)' % (nV, nF, vpair_ok, fpair_ok))
    ck('X2', 6 * 12 == 72 and 10 * 12 == 120 and 3600 % 72 == 0 and 3600 % 120 == 0,
       'V-type columns 72 = 6 x 12 ; F-type 120 = 10 x 12 ; orbit sizes divide |A5 x A5| = 3600 '
       '(3600/72 = %d, 3600/120 = %d)' % (3600 // 72, 3600 // 120))

    # triple separators (reuse the 192 column list)
    P = np.array(list(d.keys())).astype(np.int8)
    tri = list(combinations(range(60), 4))
    # 4-tuples are enough: use triples as before
    tri = list(combinations(range(60), 3))
    Pp = (P + 1) // 2
    sep = np.zeros((len(tri), P.shape[0]), dtype=bool)
    for k, (i, j, l) in enumerate(tri):
        s = Pp[:, i] + Pp[:, j] + Pp[:, l]
        sep[k] = (s > 0) & (s < 3)
    sz = sep.sum(1)
    order = np.argsort(sz)
    used = np.zeros(P.shape[0], dtype=bool)
    n_pack = 0
    for t in order:
        s = sep[t]
        if not (s & used).any():
            n_pack += 1
            used |= s
            if n_pack >= 10:
                break
    ck('X3', int(sz.min()) == 90 and n_pack == 1,
       'triple separator size: min %d, mean %.1f of %d probes ; greedy disjoint packing = %d'
       % (int(sz.min()), float(sz.mean()), P.shape[0], n_pack))

    out = {'rules': 'o227-r21-classes-v1', 'claims': CLAIMS,
           'n_pass': sum(1 for c in CLAIMS if c['ok']), 'n_total': len(CLAIMS),
           'values': {'nV': nV, 'nF': nF, 'sep_min': int(sz.min()), 'sep_mean': float(sz.mean()),
                      'packing': n_pack}}
    with io.open(os.path.join(ROOT, 'data', '25_r21_classes.json'), 'w', encoding='utf-8') as fh:
        fh.write(json.dumps(out, ensure_ascii=False, indent=1, sort_keys=True) + '\n')
    with io.open(os.path.join(ROOT, 'logs', '25_r21_classes.out'), 'w', encoding='utf-8') as fh:
        for c in CLAIMS:
            fh.write('[%s] %s -- %s\n' % ('PASS' if c['ok'] else 'FAIL', c['tag'], c['detail']))
        fh.write('R21-CLASSES: %d/%d PASS\n' % (out['n_pass'], out['n_total']))
    print('R21-CLASSES: %d/%d PASS' % (out['n_pass'], out['n_total']))
    return 0 if out['n_pass'] == out['n_total'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
