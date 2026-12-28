#!/usr/bin/env python3
"""O222 scripts/82 -- R35: K6 'minimum-total-reads' selector -- random-order null test.

Question (K6 / R20 M6): the five frozen orders give total reads [43,44,44,42,44];
the minimum 42 is attained uniquely by 'block' => claimed 'unique natural selector'.
Test: random orders over all 3844 pairs (seeded) -- how often is total reads < 42,
== 42, 43, 44?  If many random orders also give 42, the selector is NOT unique.
"""
import importlib.util, io, json, os, random
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, 'data')
CLAIMS = []

def claim(tag, name, ok, detail=''):
    CLAIMS.append({'tag': tag, 'name': name, 'ok': bool(ok), 'detail': detail})
    print('[%s] %s %s -- %s' % ('PASS' if ok else 'FAIL', tag, name, detail))

def lm(p, n):
    s = importlib.util.spec_from_file_location(n, p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m

b5 = lm(os.path.join(HERE, '12_b5_budget.py'), 'b5')
mm, K, MUL, hx, ids2, types2 = b5.load_machine()
b5.KERNEL_TAB = None
s15 = lm(os.path.join(HERE, '15_b3r2_orderfair.py'), 's15')

# calibration: reproduce the five frozen orders
five = {}
for oid in ('lex', 'diag', 'antidiag', 'block', 'stride'):
    pairs, trail, term, rem = s15.simulate(b5, s15.order_list(oid), K, MUL, hx, F(123, 2))
    five[oid] = sum(e['misses'] for e in trail)
cal = (five == {'lex': 43, 'diag': 44, 'antidiag': 44, 'block': 42, 'stride': 44})
claim('C1', 'calibration: five frozen orders reproduce [43,44,44,42,44]', cal, str(five))

N = 62
pairs = [(a, b) for a in range(N) for b in range(N)]
def reads_of(order):
    trail = []; rem = F(123, 2); top = -1; npairs = 0
    for (a, b) in order:
        try:
            r, rem = b5.run_pair(a, b, 0, top, K, MUL, hx, rem, trail)
        except RuntimeError:
            break
        top = r['top']; npairs += 1
    return sum(e['misses'] for e in trail), npairs

rng = random.Random(20261228)
vals = {}
n = 300
for _ in range(n):
    o = pairs[:]; rng.shuffle(o)
    u, np_ = reads_of(o)
    vals[u] = vals.get(u, 0) + 1

below = sum(v for k, v in vals.items() if k < 42)
at42 = vals.get(42, 0)
claim('R1', 'random orders: none reaches < 42 (min stays 42)', below == 0,
      'n=%d ; dist=%s' % (n, sorted(vals.items())))
claim('R2', 'random orders achieving 42 are common => 42 is NOT unique to block', at42 > 0,
      'at42=%d/%d = %.1f%%' % (at42, n, 100.0 * at42 / n))

npass = sum(1 for c in CLAIMS if c['ok'])
print('-' * 90)
print('R35 K6 random-order null: %d/%d PASS' % (npass, len(CLAIMS)))
json.dump({'claims': CLAIMS, 'n_pass': npass, 'n_total': len(CLAIMS), 'n_random': n, 'dist': {str(k): v for k, v in sorted(vals.items())}, 'five': five, 'seed': 20261228},
          io.open(os.path.join(DATA, '82_r35_random_order_kinetics.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
