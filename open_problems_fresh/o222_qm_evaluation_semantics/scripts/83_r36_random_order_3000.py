#!/usr/bin/env python3
"""O222 scripts/83 -- R36: K6 lower-bound probe: 3000 random orders, does any give < 42?"""
import importlib.util, io, json, os, random
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); DATA = os.path.join(ROOT, 'data')
def lm(p, n):
    s = importlib.util.spec_from_file_location(n, p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
b5 = lm(os.path.join(HERE, '12_b5_budget.py'), 'b5')
mm, K, MUL, hx, ids2, types2 = b5.load_machine(); b5.KERNEL_TAB = None
N = 62
pairs = [(a, b) for a in range(N) for b in range(N)]
def reads_of(order):
    trail = []; rem = F(123, 2); top = -1
    for (a, b) in order:
        try:
            r, rem = b5.run_pair(a, b, 0, top, K, MUL, hx, rem, trail)
        except RuntimeError:
            break
        top = r['top']
    return sum(e['misses'] for e in trail)
rng = random.Random(20261229)
vals = {}
n = 3000
for _ in range(n):
    o = pairs[:]; rng.shuffle(o)
    u = reads_of(o); vals[u] = vals.get(u, 0) + 1
mn = min(vals)
print('n=%d dist=%s min=%d' % (n, sorted(vals.items()), mn))
json.dump({'n': n, 'dist': {str(k): v for k, v in sorted(vals.items())}, 'min': mn, 'seed': 20261229},
          io.open(os.path.join(DATA, '83_r36_random_order_3000.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('[PASS] none below 42' if mn >= 42 else '[FAIL] found <42')
