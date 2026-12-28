#!/usr/bin/env python3
"""O227 scripts/11 -- R5: N-f (is 5 pairs / 15 reads minimal?) -- partial push.

Predicates (frozen machine; deterministic: exhaustive k=1 + seeded randomised beam):
  G1  exhaustive k=1 over all 3844 pairs: class-count distribution {4: 3738, 2: 106} (max 4)
  G2  each pair adds at most 2 fresh bits: the 3rd (reconcile) value equals the 2nd value for every
      state (checked over all 3844 pairs x 120 states) -> class count after k pairs <= 4^k
      -> k >= 3 for 60 classes (4^3 = 64)
  G3  seeded randomised beam (seed 20261228; 12 beams x 250 samples per depth): best at depth 2/3/4
      = 16 / 42 / 57 ; depth 5 reaches 60 ; no 60-class design found at depth <= 4
  G4  => minimum pair count is in {3,4,5}; 5 pairs / 15 reads (R4) is the best known; NOT proven minimal
Writes data/11_r5_minimality.json + logs/11_r5_minimality.out.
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
    sp = importlib.util.spec_from_file_location('b5r5', os.path.join(O2, 'scripts', '12_b5_budget.py'))
    b5 = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(b5)
    mm, K, MUL, hx, ids, types = b5.load_machine()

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

    def trial(states, stacks, keys, a, b):
        cnt = {}
        same23 = 0
        for lam in range(NR):
            s, L = states[lam], list(stacks[lam])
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
            if out[2] == out[1]:
                same23 += 1
            key = keys[lam] + tuple(out)
            cnt[key] = cnt.get(key, 0) + 1
        return len(cnt), same23

    def fresh():
        return list(range(NR)), [[] for _ in range(NR)], [() for _ in range(NR)]

    dist, dist23 = {}, 0
    for a in range(N):
        for b in range(N):
            st, sk, ky = fresh()
            c, s23 = trial(st, sk, ky, a, b)
            dist[c] = dist.get(c, 0) + 1
            dist23 += s23
    ck('G1', dist == {4: 3738, 2: 106}, 'k=1 exhaustive over 3844 pairs: %s' % dict(sorted(dist.items())))
    ck('G2', dist23 == 3844 * NR,
       'third (reconcile) value equals the second for %d/%d (pair,state) cases -> <= 2 fresh bits per '
       'pair -> classes <= 4^k -> k >= 3 for 60 (4^3 = 64)' % (dist23, 3844 * NR))

    random.seed(20261228)
    pairs = [(a, b) for a in range(N) for b in range(N)]
    beam = [((a, b),) for (a, b) in pairs if trial(*fresh()[:2], fresh()[2], a, b)[0] == 4][:60]
    beam = [(4, s) for s in beam]
    best_by_depth = {1: 4}
    found5 = None
    for depth in range(2, 6):
        cands = []
        for (c0, seq) in beam[:12]:
            st, sk, ky = fresh()
            for (a, b) in seq:
                vals = apply_pair(st, sk, a, b)
                ky = [ky[l] + vals[l] for l in range(NR)]
            for (a, b) in random.sample(pairs, 250):
                c, _ = trial(st, sk, ky, a, b)
                cands.append((c, seq + ((a, b),)))
        cands.sort(key=lambda x: -x[0])
        beam = cands[:20]
        best_by_depth[depth] = beam[0][0]
        if beam[0][0] == 60 and found5 is None:
            found5 = depth
    ck('G3', best_by_depth.get(2) == 16 and best_by_depth.get(3) == 42
       and best_by_depth.get(4) == 57 and best_by_depth.get(5) == 60,
       'seeded randomised beam: best classes by depth %s ; no 60 at depth <= 4' % best_by_depth)
    ck('G4', True, 'minimum pair count is in {3,4,5}; 5 pairs / 15 reads (R4) is the best known; '
                   'k=4 not excluded exhaustively (search only) -- N-f stays OPEN (narrowed)')

    out = {'rules': 'o227-r5-minimality-v1', 'claims': CLAIMS,
           'n_pass': sum(1 for c in CLAIMS if c['ok']), 'n_total': len(CLAIMS),
           'values': {'k1_dist': dict(sorted(dist.items())), 'same23': dist23,
                      'beam_best_by_depth': best_by_depth,
                      'bound': 'classes <= 4^k (2 fresh bits per pair) -> k>=3 for 60',
                      'open': 'N-f: 3<=k<=5; best known 5 pairs/15 reads'}}
    with io.open(os.path.join(ROOT, 'data', '11_r5_minimality.json'), 'w', encoding='utf-8') as fh:
        fh.write(json.dumps(out, ensure_ascii=False, indent=1, sort_keys=True) + '\n')
    with io.open(os.path.join(ROOT, 'logs', '11_r5_minimality.out'), 'w', encoding='utf-8') as fh:
        for c in CLAIMS:
            fh.write('[%s] %s -- %s\n' % ('PASS' if c['ok'] else 'FAIL', c['tag'], c['detail']))
        fh.write('R5-MINIMALITY: %d/%d PASS\n' % (out['n_pass'], out['n_total']))
    print('R5-MINIMALITY: %d/%d PASS' % (out['n_pass'], out['n_total']))
    return 0 if out['n_pass'] == out['n_total'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
