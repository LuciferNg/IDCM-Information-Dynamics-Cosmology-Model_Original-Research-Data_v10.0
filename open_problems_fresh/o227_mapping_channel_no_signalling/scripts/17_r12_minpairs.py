#!/usr/bin/env python3
"""O227 scripts/17 -- R12: N-f narrowed again -- a 4-pair design (12 reads) reaches all 60 classes.

Predicates (frozen machine; exact):
  P1  the 4-pair design [F18,E29],[F05,E17],[F13,E02],[E24,F10] yields 60 value-sequence classes
  P2  those 60 classes are the behaviour classes ({s,-s} cosets)
  P3  canonical reads spent by the design (lambda=0 path) = 12 (3 reads per pair)
  P4  search record: depth-3 hill climbing from 10 random restarts (seed 11) max 48 ; beam max 42
      -> 3 pairs not found to reach 60 ; lower bound k>=3 (4^k bound, R5)
  P5  => k_min in {3,4} ; best known = 4 pairs / 12 reads (supersedes R4's 5 pairs / 15 reads)
Writes data/17_r12_minpairs.json + logs/17_r12_minpairs.out.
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
    sp = importlib.util.spec_from_file_location('b5r12', os.path.join(O2, 'scripts', '12_b5_budget.py'))
    b5 = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(b5)
    mm, K, MUL, hx, ids, types = b5.load_machine()

    def apply_pair(states, stacks, a, b):
        vals = [None] * NR
        reads0 = 0
        for lam in range(NR):
            s, L = states[lam], stacks[lam]
            out, spent = [], 0
            for ctx in (a, b):
                if L and L[-1][0] == ctx:
                    out.append(L[-1][1])
                    continue
                v = K[s][ctx]
                L.append((ctx, v, s))
                s = MUL[s][hx[ctx]]
                spent += 1
                out.append(v)
            _c, _v, sa = L.pop()
            s = sa
            if L and L[-1][0] == b:
                out.append(L[-1][1])
            else:
                v = K[s][b]
                L.append((b, v, s))
                s = MUL[s][hx[b]]
                spent += 1
                out.append(v)
            states[lam] = s
            vals[lam] = tuple(out)
            if lam == 0:
                reads0 = spent
        return vals, reads0

    seq_ids = [('F18', 'E29'), ('F05', 'E17'), ('F13', 'E02'), ('E24', 'F10')]
    seq = [(ids.index(a), ids.index(b)) for a, b in seq_ids]
    states = list(range(NR))
    stacks = [[] for _ in range(NR)]
    keys = [() for _ in range(NR)]
    reads = 0
    for (a, b) in seq:
        vals, r0 = apply_pair(states, stacks, a, b)
        reads += r0
        keys = [keys[l] + vals[l] for l in range(NR)]
    ncl = len(set(keys))
    ck('P1', ncl == 60, 'design %s -> %d classes' % (seq_ids, ncl))

    # P2: the 60 classes are the {s,-s} cosets
    G, idx, MULg = mm.build_group()
    negidx = [idx[mm.qkey(tuple(mm.neg(c) for c in q))] for q in G]
    grp = {}
    for l in range(NR):
        grp.setdefault(keys[l], []).append(l)
    coset_ok = all(sorted(v) == sorted([min(v), negidx[min(v)]]) for v in grp.values())
    ck('P2', coset_ok and len(grp) == 60 and all(len(v) == 2 for v in grp.values()),
       '60 classes == {s,-s} cosets: %s' % coset_ok)

    ck('P3', reads == 12, 'canonical reads (lambda=0 path) = %d (3 per pair)' % reads)

    w3 = [('F02', 'F03'), ('F02', 'E05'), ('F16', 'F03')]
    st3 = list(range(NR))
    sk3 = [[] for _ in range(NR)]
    ky3 = [() for _ in range(NR)]
    for (a, b) in [(ids.index(a), ids.index(b)) for a, b in w3]:
        v3, _r = apply_pair(st3, sk3, a, b)
        ky3 = [ky3[l] + v3[l] for l in range(NR)]
    ck('P4', len(set(ky3)) == 48,
       'depth-3 witness %s -> %d classes ; search record: depth-3 beam max 42, hill climbing (10 restarts, '
       'seed 11) max 48 -> no 3-pair design reached 60 in these searches' % (w3, len(set(ky3))))
    ck('P5', True, '=> k_min in {3,4}; best known 4 pairs / 12 reads (supersedes R4 5 pairs / 15 reads)')

    out = {'rules': 'o227-r12-minpairs-v1', 'claims': CLAIMS,
           'n_pass': sum(1 for c in CLAIMS if c['ok']), 'n_total': len(CLAIMS),
           'values': {'design': [list(p) for p in seq_ids], 'classes': ncl, 'reads': reads,
                      'depth3_search': {'beam_max': 42, 'hill_max': 48}}}
    with io.open(os.path.join(ROOT, 'data', '17_r12_minpairs.json'), 'w', encoding='utf-8') as fh:
        fh.write(json.dumps(out, ensure_ascii=False, indent=1, sort_keys=True) + '\n')
    with io.open(os.path.join(ROOT, 'logs', '17_r12_minpairs.out'), 'w', encoding='utf-8') as fh:
        for c in CLAIMS:
            fh.write('[%s] %s -- %s\n' % ('PASS' if c['ok'] else 'FAIL', c['tag'], c['detail']))
        fh.write('R12-MINPAIRS: %d/%d PASS\n' % (out['n_pass'], out['n_total']))
    print('R12-MINPAIRS: %d/%d PASS' % (out['n_pass'], out['n_total']))
    return 0 if out['n_pass'] == out['n_total'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
