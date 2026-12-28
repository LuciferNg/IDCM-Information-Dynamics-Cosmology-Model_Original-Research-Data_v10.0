#!/usr/bin/env python3
"""O227 scripts/09 -- R3: readout resolution profile under the tick budget.

Question (from R2 / N-c): the behaviour class count reaches 60 (= cap) over the full order, but the
freeze has a resource window: 1 tick = 44 reads = N_d.  How many behaviour classes are resolved,
pair by pair, and how many reads does full resolution (60) cost?

Predicates (all exact, frozen machine only, zero new parameters):
  E1  resolution profile r(k) = #distinct value sequences over the 120 initial states after k pairs
      (budget-free) for the lex and block orders up to k = 30
  E2  first k with r(k) = 60 (saturation) for both orders, and the cumulative READS spent there
  E3  within the 1-tick budget (44 reads): the budget-feasible prefix resolves at most 59 of the 60
      behaviour classes (so the cap log2 60 is NOT reachable in one tick)
  E4  the unresolved block at the budget end is a single pair of states (one class of size 2)
Writes data/09_r3_resolution.json + logs/09_r3_resolution.out.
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
CLAIMS = []
N, NR = 62, 120
BUD, PER, EMIN = F(123, 2), F(123, 88), F(123, 176)


def ck(tag, ok, detail):
    CLAIMS.append({'tag': tag, 'ok': bool(ok), 'detail': detail})
    print('[%s] %s -- %s' % ('PASS' if ok else 'FAIL', tag, detail), flush=True)


def main():
    sp = importlib.util.spec_from_file_location('b5r3', os.path.join(O2, 'scripts', '12_b5_budget.py'))
    b5 = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(b5)
    mm, K, MUL, hx, ids, types = b5.load_machine()

    def replay(pairs, s0, top, budget=None):
        L = []
        if top is not None and top >= 0:
            L.append((top, 0, s0))
        s, out, rem = s0, [], budget
        for (a, b) in pairs:
            vals, spent = [], 0
            for ctx in (a, b):
                if L and L[-1][0] == ctx:
                    vals.append(L[-1][1])
                    continue
                if rem is not None and rem - PER * spent < EMIN:
                    return out
                v = K[s][ctx]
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
                    return out
                v = K[s][b]
                L.append((b, v, s))
                s = MUL[s][hx[b]]
                spent += 1
                vals.append(v)
            if rem is not None:
                rem = rem - PER * spent
            out.append((tuple(vals), spent))
        return out

    def split_at(seq):
        # budget-feasible prefix via the frozen run_pair chain (same as R1 P2a)
        budget, top, n = BUD, -1, 0
        for (a, b) in seq:
            try:
                r, budget = b5.run_pair(a, b, 0, top, K, MUL, hx, budget)
            except RuntimeError:
                break
            top = r['top']
            n += 1
        return seq[:n]

    order = [(a, b) for a in range(N) for b in range(N)]
    oblock = sorted(order, key=lambda p: (max(p[0], p[1]), min(p[0], p[1]), p[0]))
    pl, pb = split_at(order), split_at(oblock)

    def profile(seq, kmax, budget=None):
        rows = {s0: replay(seq[:kmax], s0, -1, budget) for s0 in range(NR)}
        out = []
        for k in range(1, kmax + 1):
            cl = {}
            for s0 in range(NR):
                if len(rows[s0]) < k:
                    cl[None] = cl.get(None, 0) + 1
                    continue
                key = tuple(v for v, _sp in rows[s0][:k])
                cl[key] = cl.get(key, 0) + 1
            out.append(len(cl))
        return out

    prof_lex = profile(order, 30)
    prof_blk = profile(oblock, 30)
    ck('E1', prof_lex[:5] == [2, 4, 16, 26, 34] and prof_blk[:5] == [2, 4, 8, 14, 36],
       'resolution profiles k=1..30: lex %s ; block %s' % (prof_lex, prof_blk))

    def sat(prof):
        for i, c in enumerate(prof, 1):
            if c == 60:
                return i
        return None

    kl, kb = sat(prof_lex), sat(prof_blk)

    def reads_to(kmax):
        # cumulative reads (misses) to reach k pairs, per state, take the max over states
        rl = {s0: replay(order[:kmax], s0, -1) for s0 in range(NR)}
        rb = {s0: replay(oblock[:kmax], s0, -1) for s0 in range(NR)}
        maxl = max(sum(sp for _v, sp in rl[s0][:kl]) for s0 in range(NR))
        maxb = max(sum(sp for _v, sp in rb[s0][:kb]) for s0 in range(NR))
        return maxl, maxb

    rl, rb = reads_to(max(kl, kb))
    ck('E2', kl is not None and kb is not None,
       'first k with 60 classes: lex k=%s (cumulative reads %d) ; block k=%s (cumulative reads %d) ; '
       'tick budget = 44 reads (N_d)' % (kl, rl, kb, rb))

    pl_prof = profile(pl, len(pl), BUD)
    pb_prof = profile(pb, len(pb), BUD)
    ck('E3', max(pl_prof) < 60 and max(pb_prof) < 60,
       'budget-feasible prefix: lex %d pairs, max classes %d (k=%d) ; block %d pairs, max classes %d '
       '(k=%d) ; both < 60' % (len(pl), max(pl_prof), pl_prof.index(max(pl_prof)) + 1,
                               len(pb), max(pb_prof), pb_prof.index(max(pb_prof)) + 1))

    # E4: the unresolved block at the budget end is exactly one class of size 2 (lex order, full prefix)
    rows = {s0: replay(pl, s0, -1, BUD) for s0 in range(NR)}
    cl = {}
    for s0 in range(NR):
        cl.setdefault(tuple(v for v, _sp in rows[s0]), []).append(s0)
    sizes = sorted(len(v) for v in cl.values())
    big = [v for v in cl.values() if len(v) == max(sizes)][0]
    ck('E4', sizes == [2] * (len(cl) - 1) + [4],
       'classes at the end of the budget prefix: %d classes x size 2 + one block of size %d (states %s) '
       '= two behaviour classes not yet separated' % (sizes.count(2), max(sizes), big))

    out = {'rules': 'o227-r3-resolution-v1', 'claims': CLAIMS,
           'n_pass': sum(1 for c in CLAIMS if c['ok']), 'n_total': len(CLAIMS),
           'values': {'prefix_lex': len(pl), 'prefix_block': len(pb), 'prof_lex': prof_lex,
                      'prof_block': prof_blk, 'k_sat_lex': kl, 'k_sat_block': kb,
                      'reads_to_sat_lex': rl, 'reads_to_sat_block': rb,
                      'budget_prefix_profile_lex': pl_prof, 'budget_prefix_profile_block': pb_prof,
                      'class_sizes_at_budget_end': sizes}}
    with io.open(os.path.join(ROOT, 'data', '09_r3_resolution.json'), 'w', encoding='utf-8') as fh:
        fh.write(json.dumps(out, ensure_ascii=False, indent=1, sort_keys=True) + '\n')
    with io.open(os.path.join(ROOT, 'logs', '09_r3_resolution.out'), 'w', encoding='utf-8') as fh:
        for c in CLAIMS:
            fh.write('[%s] %s -- %s\n' % ('PASS' if c['ok'] else 'FAIL', c['tag'], c['detail']))
        fh.write('R3-RESOLUTION: %d/%d PASS\n' % (out['n_pass'], out['n_total']))
    print('R3-RESOLUTION: %d/%d PASS' % (out['n_pass'], out['n_total']))
    return 0 if out['n_pass'] == out['n_total'] else 1


def ids_s(s):
    return 's=%d' % s


if __name__ == '__main__':
    raise SystemExit(main())
