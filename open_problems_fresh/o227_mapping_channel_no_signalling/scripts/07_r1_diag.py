#!/usr/bin/env python3
"""O227 post-run diagnosis probe (archived 2026-12-28, READ-ONLY).

Purpose: (i) localise the single S4a remote-independence violation seen in the first machine
version (it turned out to be a test-design artefact: the carried ledger top's placeholder value
was used as data and the per-lambda post-prefix state was replaced by the initial state);
(ii) find which sub-check failed for the 6 S4b triple joints (only the literal 8-atom count;
the substantive conditions cbal=60 / reuse=0 / weight 120 / pair marginal all passed).

NOTE: the (b2) test printed here used the INITIAL state as the round-k state; the shipped machine
(`02_r1_machine.py`) fixes this to the true per-lambda post-prefix trajectory, cross-checked
against the frozen machine per lambda (0 violations on the true trajectory as well).
"""
import collections
import importlib.util
import os
import sys
from fractions import Fraction as F

sys.dont_write_bytecode = True
O2 = ('/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh/'
      'o222_qm_evaluation_semantics')
N, NR = 62, 120
BUD, PER, EMIN = F(123, 2), F(123, 88), F(123, 176)

sp = importlib.util.spec_from_file_location('b5d', os.path.join(O2, 'scripts', '12_b5_budget.py'))
m = importlib.util.module_from_spec(sp)
sp.loader.exec_module(m)
mm, K, MUL, hx, ids, types = m.load_machine()
axes, U, _i, _t, hvec = mm.load_inputs()


def replay(pairs, s0, top, Kt, budget=None, top_val=0):
    L = []
    if top is not None and top >= 0:
        L.append((top, top_val, s0))
    s = s0
    rows = []
    rem = budget
    for (a, b) in pairs:
        vals = []
        spent = 0
        for ctx in (a, b):
            if L and L[-1][0] == ctx:
                vals.append(L[-1][1])
                continue
            if rem is not None and rem - PER * spent < EMIN:
                return rows
            v = Kt[s][ctx]
            L.append((ctx, v, s))
            s = MUL[s][hx[ctx]]
            spent += 1
            vals.append(v)
        _c, _v, sa = L.pop()
        s = sa
        if L and L[-1][0] == b:
            vals.append(L[-1][1])
        else:
            if rem is not None and rem - PER * spent < EMIN:
                return rows
            v = Kt[s][b]
            L.append((b, v, s))
            s = MUL[s][hx[b]]
            spent += 1
            vals.append(v)
        if rem is not None:
            rem = rem - PER * spent
        rows.append({'pair': (a, b), 'vals': vals, 'misses': spent, 's': s,
                     'top': (L[-1][0] if L else -1)})
    return rows


def prefix(seq):
    budget, top, n = BUD, -1, 0
    for (a, b) in seq:
        try:
            r, budget = m.run_pair(a, b, 0, top, K, MUL, hx, budget)
        except RuntimeError:
            break
        top = r['top']
        n += 1
    return seq[:n]


def splitmix64(state):
    state = (state + 0x9E3779B97F4A7C15) & 0xFFFFFFFFFFFFFFFF
    z = state
    z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & 0xFFFFFFFFFFFFFFFF
    z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & 0xFFFFFFFFFFFFFFFF
    return state, z ^ (z >> 31)


def main():
    order = [(a, b) for a in range(N) for b in range(N)]
    order_block = sorted(order, key=lambda p: (max(p[0], p[1]), min(p[0], p[1]), p[0]))
    pref, pmiss = prefix(order), prefix(order_block)
    print('lex prefix %d, block prefix %d' % (len(pref), len(pmiss)))
    print('\n(ii) S4a sub-test (b2): reconcile marginal = 1/2 for every local setting')
    for oid, P in (('lex', pref), ('block', pmiss)):
        bad = []
        for k in range(len(P)):
            inc = replay(P[:k], 0, -1, K, BUD)
            top_in = inc[-1]['top'] if k else -1
            b = P[k][1]
            for a in range(N):
                cnt = sum(1 for s0 in range(NR) if replay([(a, b)], s0, top_in, K)[0]['vals'][2] > 0)
                if cnt != 60:
                    bad.append((k, ids[a], ids[b], cnt))
        print('  %-5s violations = %d %s' % (oid, len(bad), bad[:6]))
    print('\n(i) S4b triple joints: which sub-check fails')
    stx = 227 + 7919
    sample3 = []
    while len(sample3) < 60:
        stx, z = splitmix64(stx)
        a, b, c = z % N, (z >> 8) % N, (z >> 16) % N
        if len({a, b, c}) == 3:
            sample3.append((a, b, c))
    tally = collections.Counter()
    for (a, b, c) in sample3:
        atoms = collections.defaultdict(int)
        reuse_bad = 0
        for s0 in range(NR):
            rows = replay([(a, b), (b, c)], s0, -1, K)
            xa, xb = rows[0]['vals'][0], rows[0]['vals'][1]
            xb2, xc = rows[1]['vals'][0], rows[1]['vals'][1]
            if xb2 != xb:
                reuse_bad += 1
            atoms[(xa, xb, xc)] += 1
        marg2 = collections.defaultdict(int)
        for (xa, xb, _xc), cnt in atoms.items():
            marg2[(xa, xb)] += cnt
        frozen = collections.defaultdict(int)
        for s0 in range(NR):
            r, _ = m.run_pair(a, b, s0, -1, K, MUL, hx, BUD)
            frozen[(r['x_a'], r['x_b'])] += 1
        cbal = sum(cnt for (_xa, _xb, xc), cnt in atoms.items() if xc > 0)
        cond = {'reuse': reuse_bad == 0, 'total': sum(atoms.values()) == NR, 'atoms8': len(atoms) == 8,
                'marg': dict(marg2) == dict(frozen), 'cbal60': cbal == 60}
        for kk, vv in cond.items():
            if not vv:
                tally[kk] += 1
    print('  failure tally over 60 samples:', dict(tally))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
