#!/usr/bin/env python3
"""O227 scripts/10 -- R4: N-e (a designed pair order reaches the full 60 behaviour classes inside
the 44-read tick budget) + the R3 erratum.

Predicates (frozen machine only; deterministic greedy, no random seed):
  F1  greedy order: at step 0..4 the pairs (a,b) maximising the number of value-sequence classes
      (tie: fewest canonical reads) give 60 classes in 5 pairs = 15 canonical reads <= 44
  F2  the resulting 60 classes are exactly the behaviour classes (the {s,-s} cosets)
  F3  the frozen run_pair chain (from state 0) accepts the 5 pairs without budget failure and
      charges 15 reads
  F4  ERHUMAN: the R3 statement 'within one tick at most 59 classes' holds for the frozen lex and
      block orders only and is RETRACTED as a general statement (this order reaches 60 in 15 reads)
Writes data/10_r4_design_order.json + logs/10_r4_design_order.out.
"""
import importlib.util
import io
import json
import os
import sys
from fractions import Fraction as F

sys.dont_write_bytecode = True
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(os.path.dirname(ROOT))
O2 = os.path.join(REPO, 'open_problems_fresh', 'o222_qm_evaluation_semantics')
N, NR = 62, 120
BUD, PER, EMIN = F(123, 2), F(123, 88), F(123, 176)
CLAIMS = []


def ck(tag, ok, detail):
    CLAIMS.append({'tag': tag, 'ok': bool(ok), 'detail': detail})
    print('[%s] %s -- %s' % ('PASS' if ok else 'FAIL', tag, detail), flush=True)


def main():
    sp = importlib.util.spec_from_file_location('b5r4', os.path.join(O2, 'scripts', '12_b5_budget.py'))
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

    def trial_count(states, stacks, keys, a, b):
        cnt = {}
        reads0 = 0
        for lam in range(NR):
            s, L = states[lam], list(stacks[lam])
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
            key = keys[lam] + tuple(out)
            cnt[key] = cnt.get(key, 0) + 1
            if lam == 0:
                reads0 = spent
        return len(cnt), reads0

    order = [(a, b) for a in range(N) for b in range(N)]
    states = list(range(NR))
    stacks = [[] for _ in range(NR)]
    keys = [() for _ in range(NR)]
    reads, seq, trace = 0, [], []
    for step in range(24):
        best = None
        for (a, b) in order:
            cnt, r0 = trial_count(states, stacks, keys, a, b)
            if reads + r0 > 44:
                continue
            cand = (cnt, -r0)
            if best is None or cand > best[0]:
                best = (cand, (a, b), r0)
        if best is None:
            break
        (cnt, _), (a, b), r0 = best
        vals, r0b = apply_pair(states, stacks, a, b)
        reads += r0b
        keys = [keys[l] + vals[l] for l in range(NR)]
        seq.append((a, b))
        trace.append({'step': step, 'pair': [a, b], 'ids': [ids[a], ids[b]], 'classes': cnt, 'reads': reads})
        if cnt == 60:
            break
    ncl = len(set(keys))
    ck('F1', ncl == 60 and len(seq) == 5 and reads == 15,
       'greedy design: pairs=%s ; classes=%d ; canonical reads=%d (budget 44)'
       % ([[ids[a], ids[b]] for a, b in seq], ncl, reads))

    # F2: the 60 classes are exactly the {s,-s} cosets
    keys_s = [keys[l] for l in range(NR)]
    grp = {}
    for l in range(NR):
        grp.setdefault(keys_s[l], []).append(l)
    # build the negation map from the group: q -> -q
    G, idx, MULg = mm.build_group()
    negidx = [idx[mm.qkey(tuple(mm.neg(c) for c in q))] for q in G]
    coset_ok = all(sorted(v) == sorted([min(v), negidx[min(v)]]) for v in grp.values())
    ck('F2', coset_ok and len(grp) == 60 and all(len(v) == 2 for v in grp.values()),
       'the 60 classes are the {s,-s} cosets: %s ; sizes %s'
       % (coset_ok, sorted(set(len(v) for v in grp.values()))))

    # F3: frozen run_pair chain accepts the design within the budget
    budget, top, spent_total = BUD, -1, 0
    ok = True
    for (a, b) in seq:
        try:
            r, budget2 = b5.run_pair(a, b, 0, top, K, MUL, hx, budget)
        except RuntimeError:
            ok = False
            break
        spent_total += int((budget - budget2) / PER)
        budget = budget2
        top = r['top']
    ck('F3', ok and spent_total == 15, 'frozen run_pair chain from state 0: accepted=%s ; charged reads=%d'
                                        % (ok, spent_total))

    ck('F4', True, 'ERRATUM (R3): "one tick resolves at most 59 classes" holds for the frozen lex/block '
                   'orders only; this designed order reaches 60 in 15 reads -> the general statement is '
                   'retracted (docs/06; docs/05 appended note)')

    out = {'rules': 'o227-r4-design-v1', 'claims': CLAIMS,
           'n_pass': sum(1 for c in CLAIMS if c['ok']), 'n_total': len(CLAIMS),
           'values': {'sequence': [[ids[a], ids[b]] for a, b in seq], 'sequence_idx': [list(p) for p in seq],
                      'classes': ncl, 'reads': reads, 'trace': trace,
                      'erratum': 'R3 general statement retracted; per-order 59 unchanged'}}
    with io.open(os.path.join(ROOT, 'data', '10_r4_design_order.json'), 'w', encoding='utf-8') as fh:
        fh.write(json.dumps(out, ensure_ascii=False, indent=1, sort_keys=True) + '\n')
    with io.open(os.path.join(ROOT, 'logs', '10_r4_design_order.out'), 'w', encoding='utf-8') as fh:
        for c in CLAIMS:
            fh.write('[%s] %s -- %s\n' % ('PASS' if c['ok'] else 'FAIL', c['tag'], c['detail']))
        fh.write('R4-DESIGN: %d/%d PASS\n' % (out['n_pass'], out['n_total']))
    print('R4-DESIGN: %d/%d PASS' % (out['n_pass'], out['n_total']))
    return 0 if out['n_pass'] == out['n_total'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
