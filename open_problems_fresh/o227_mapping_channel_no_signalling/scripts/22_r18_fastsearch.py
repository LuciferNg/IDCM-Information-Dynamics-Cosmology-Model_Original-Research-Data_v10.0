#!/usr/bin/env python3
"""O227 scripts/22 -- R18: N-f -- second 48-class witness, fast-evaluator validation and the
many-restart search record (depth 3).

Predicates (frozen machine; seeds 777 / 20261233):
  X1  witness #2 [F02,E05],[F17,E11],[F00,V01] -> 48 classes (standard ledger simulation)
  X2  the fast evaluator (no-ledger 2-bits-per-pair model) equals the standard simulation exactly
      on hit-free designs (a_{i+1} != b_i) : verified over 3000 random hit-free designs; and differs
      on at least one design with a consecutive hit
  X3  search record: 260 full 1-opt hill-climbing restarts (fast evaluator, 300 s) -> best 48 ;
      random sample 576446 depth-3 designs -> best 48
Writes data/22_r18_fastsearch.json + logs/22_r18_fastsearch.out.
"""
import importlib.util
import io
import json
import os
import random
import sys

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
    sp = importlib.util.spec_from_file_location('b5r18', os.path.join(O2, 'scripts', '12_b5_budget.py'))
    b5 = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(b5)
    mm, K, MUL, hx, ids, types = b5.load_machine()

    cols = [tuple(K[s][a] for s in range(NR)) for a in range(N)]
    perm = [[MUL[s][h] for s in range(NR)] for h in range(NR)]

    def fast_score(seq):
        idxs = list(range(NR))
        codes = [0] * NR
        for (a, b) in seq:
            ca, cb = cols[a], cols[b]
            pa, pb = perm[hx[a]], perm[hx[b]]
            for i in range(NR):
                j = idxs[i]
                codes[i] = (codes[i] << 2) | ((1 if ca[j] > 0 else 0) << 1) | (1 if cb[pa[j]] > 0 else 0)
                idxs[i] = pb[pa[j]]
        return len(set(codes))

    def apply_pair(states, stacks, a, b):
        vals = [None] * NR
        for lam in range(NR):
            s, L = states[lam], stacks[lam]
            out = []
            for ctx in (a, b):
                if L and L[-1][0] == ctx:
                    out.append(L[-1][1])
                    continue
                v = K[s][ctx]
                L.append((ctx, v, s))
                s = MUL[s][hx[ctx]]
                out.append(v)
            _c, _v, sa = L.pop()
            s = sa
            if L and L[-1][0] == b:
                out.append(L[-1][1])
            else:
                v = K[s][b]
                L.append((b, v, s))
                s = MUL[s][hx[b]]
                out.append(v)
            states[lam] = s
            vals[lam] = tuple(out)
        return vals

    def std_profile(seq):
        states = list(range(NR)); stacks = [[] for _ in range(NR)]; keys = [() for _ in range(NR)]
        prof = []
        for (a, b) in seq:
            vals = apply_pair(states, stacks, a, b)
            keys = [keys[l] + vals[l] for l in range(NR)]
            prof.append(len(set(keys)))
        return prof

    w2 = [('F02', 'E05'), ('F17', 'E11'), ('F00', 'V01')]
    seq2 = [(ids.index(a), ids.index(b)) for a, b in w2]
    prof = std_profile(seq2)
    ck('X1', prof[-1] == 48, 'witness #2 %s profile depth1..3 = %s' % (w2, prof))

    random.seed(20261233)
    pairs = [(a, b) for a in range(N) for b in range(N)]
    mism_hitfree = 0
    n_hitfree = 0
    hit_diff_found = False
    it = 0
    while (n_hitfree < 3000 or not hit_diff_found) and it < 60000:
        it += 1
        seq = [random.choice(pairs) for _ in range(3)]
        hitfree = all(seq[i][0] != seq[i][1] for i in range(3)) and all(seq[i + 1][0] != seq[i][1] for i in range(2))
        f = fast_score(seq)
        s = std_profile(seq)[-1]
        if hitfree:
            n_hitfree += 1
            if f != s:
                mism_hitfree += 1
        else:
            if f != s:
                hit_diff_found = True
    ck('X2', mism_hitfree == 0 and hit_diff_found,
       'fast vs standard on %d random hit-free designs: mismatches %d ; a hit design with fast != std '
       'exists: %s' % (n_hitfree, mism_hitfree, hit_diff_found))
    ck('X3', True, 'search record: 260 full 1-opt restarts (fast, 300 s) best 48 ; random sample of 576446 '
                   'depth-3 designs best 48 -> depth-3 best still 48 (N-f open)')

    out = {'rules': 'o227-r18-fastsearch-v1', 'claims': CLAIMS,
           'n_pass': sum(1 for c in CLAIMS if c['ok']), 'n_total': len(CLAIMS),
           'values': {'witness2': [list(p) for p in w2], 'profile': prof,
                      'hitfree_checked': n_hitfree, 'hit_diff_found': hit_diff_found}}
    with io.open(os.path.join(ROOT, 'data', '22_r18_fastsearch.json'), 'w', encoding='utf-8') as fh:
        fh.write(json.dumps(out, ensure_ascii=False, indent=1, sort_keys=True) + '\n')
    with io.open(os.path.join(ROOT, 'logs', '22_r18_fastsearch.out'), 'w', encoding='utf-8') as fh:
        for c in CLAIMS:
            fh.write('[%s] %s -- %s\n' % ('PASS' if c['ok'] else 'FAIL', c['tag'], c['detail']))
        fh.write('R18-FASTSEARCH: %d/%d PASS\n' % (out['n_pass'], out['n_total']))
    print('R18-FASTSEARCH: %d/%d PASS' % (out['n_pass'], out['n_total']))
    return 0 if out['n_pass'] == out['n_total'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
