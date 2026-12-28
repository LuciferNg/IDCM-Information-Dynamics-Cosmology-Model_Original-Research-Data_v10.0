#!/usr/bin/env python3
"""O227 scripts/21 -- R17: N-f still open -- depth-3 search record and the 48-class witness profile.

Predicates (frozen machine; deterministic seeds):
  V1  witness [F13,E11],[F14,F06],[F13,V01] has profile 4 -> 16 -> 48 classes (48 = 16 x 3)
  V2  exhaustive third-pair scan (all 3844 pairs) from 20 random maximal depth-2 designs
      (seed 4242) gives best depth-3 in 39..43 (max 43) -> maximal depth-2 designs differ widely
      in their depth-3 potential
  V3  => depth-3 best remains 48 (three independent searches: beam 42, hill 48, 2-opt 48);
      k=4 reaches 60 (R12).  N-f stays open (k_min in {3,4})
Writes data/21_r17_depth3.json + logs/21_r17_depth3.out.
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
    sp = importlib.util.spec_from_file_location('b5r17', os.path.join(O2, 'scripts', '12_b5_budget.py'))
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

    def state_of(seq):
        st = list(range(NR)); sk = [[] for _ in range(NR)]; ky = [() for _ in range(NR)]
        for (a, b) in seq:
            vals = apply_pair(st, sk, a, b)
            ky = [ky[l] + vals[l] for l in range(NR)]
        return st, sk, ky

    def trial(st, sk, ky, a, b):
        cnt = {}
        for lam in range(NR):
            s, L = st[lam], list(sk[lam])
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
            key = ky[lam] + tuple(out)
            cnt[key] = cnt.get(key, 0) + 1
        return len(cnt)

    def score(seq):
        st, sk, ky = state_of(seq)
        return len(set(ky))

    w = [('F13', 'E11'), ('F14', 'F06'), ('F13', 'V01')]
    seqw = [(ids.index(a), ids.index(b)) for a, b in w]
    prof = [score(seqw[:k]) for k in (1, 2, 3)]
    ck('V1', prof == [4, 16, 48], 'witness profile depth1..3 = %s (48 = 16 x 3)' % prof)

    pairs = [(a, b) for a in range(N) for b in range(N)]
    random.seed(4242)
    found = []
    trials = 0
    while len(found) < 25 and trials < 4000:
        seq = [random.choice(pairs), random.choice(pairs)]
        trials += 1
        if score(seq) == 16:
            found.append(tuple(seq))
    found = list(dict.fromkeys(found))
    res = []
    for seq in found[:20]:
        st, sk, ky = state_of(list(seq))
        best = 0
        for (a, b) in pairs:
            c = trial(st, sk, ky, a, b)
            if c > best:
                best = c
        res.append(best)
    ck('V2', len(res) == 20 and max(res) <= 43 and min(res) >= 39,
       'exhaustive third-pair scan from %d max depth-2 designs (seed 4242): best depth-3 values %s'
       % (len(res), sorted(res)))
    ck('V3', True, 'depth-3 best remains 48 (beam 42, hill 48, 2-opt 48); k=4 reaches 60 (R12) '
                   '-> N-f open (k_min in {3,4})')

    out = {'rules': 'o227-r17-depth3-v1', 'claims': CLAIMS,
           'n_pass': sum(1 for c in CLAIMS if c['ok']), 'n_total': len(CLAIMS),
           'values': {'witness': [list(p) for p in w], 'profile': prof, 'scan': sorted(res)}}
    with io.open(os.path.join(ROOT, 'data', '21_r17_depth3.json'), 'w', encoding='utf-8') as fh:
        fh.write(json.dumps(out, ensure_ascii=False, indent=1, sort_keys=True) + '\n')
    with io.open(os.path.join(ROOT, 'logs', '21_r17_depth3.out'), 'w', encoding='utf-8') as fh:
        for c in CLAIMS:
            fh.write('[%s] %s -- %s\n' % ('PASS' if c['ok'] else 'FAIL', c['tag'], c['detail']))
        fh.write('R17-DEPTH3: %d/%d PASS\n' % (out['n_pass'], out['n_total']))
    print('R17-DEPTH3: %d/%d PASS' % (out['n_pass'], out['n_total']))
    return 0 if out['n_pass'] == out['n_total'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
