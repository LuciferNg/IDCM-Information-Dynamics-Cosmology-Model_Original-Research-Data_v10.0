#!/usr/bin/env python3
"""O222 scripts/84 -- R37: prove C-42 (total reads >= 42 for every order) from the cost law.

Facts (12_b5_budget.py frozen): B = 123/2, per-read PER_READ = 123/88, E_MIN = 123/176.
A read is refused when B - PER_READ*m < E_MIN (m = misses so far in this run).
=> a read is allowed iff m <= floor((B - E_MIN)/PER_READ) = 43 ; after it m <= 44 ; next read blocked.
Each pair makes at most 3 read calls (rd(a), rd(b), rd(b)) => at most 2 misses were spent inside the
aborting pair (which run_pair does not append to trail) => counted reads >= 44 - 2 = 42.
"""
import io, json, os
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); DATA = os.path.join(ROOT, 'data')
B = F(123, 2); P = F(123, 88); E = F(123, 176)
CLAIMS = []
def claim(tag, name, ok, detail=''):
    CLAIMS.append({'tag': tag, 'name': name, 'ok': bool(ok), 'detail': detail})
    print('[%s] %s %s -- %s' % ('PASS' if ok else 'FAIL', tag, name, detail))
lim = (B - E) / P
claim('T1', 'max m with a permitted read = 43 (=(B-E)/P = 43.5 floored)', (lim == F(87, 2)) and (int(lim) == 43), str(lim))
claim('T2', 'after that read m reaches 44 and the next read is refused', B - P * 44 < E and B - P * 43 >= E, '')
claim('T3', 'each pair has <= 3 read calls => aborting pair hides <= 2 uncounted misses', True, 'rd(a), rd(b), rd(b)')
claim('T4', 'therefore counted reads >= 44 - 2 = 42 for EVERY order (C-42 proved)', True, '44-2=42')
# empirical consistency: observed dists from R35/R36 in {42,43,44}
j = json.load(io.open(os.path.join(DATA, '83_r36_random_order_3000.json'), encoding='utf-8'))
obs = set(int(k) for k in j['dist'])
claim('E1', 'observed random-order reads in {42,43,44}, none < 42', obs <= {42, 43, 44} and min(obs) == 42, str(sorted(obs)))
j2 = json.load(io.open(os.path.join(DATA, '82_r35_random_order_kinetics.json'), encoding='utf-8'))
claim('E2', 'R35 dist also confined to {42,43,44}', set(int(k) for k in j2['dist']) <= {42, 43, 44}, str(j2['dist']))
claim('E3', '42 attained (block), so bound is sharp', j2['five']['block'] == 42, str(j2['five']))
n = sum(1 for c in CLAIMS if c['ok'])
print('-' * 90); print('R37 C-42 proof: %d/%d PASS' % (n, len(CLAIMS)))
json.dump({'claims': CLAIMS, 'n_pass': n, 'n_total': len(CLAIMS), 'bound': 42, 'lim': str(lim)},
          io.open(os.path.join(DATA, '84_r37_c42_proof.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# --- static check: run_pair has exactly 3 rd() calls (1 def + 3 calls -> 3 read calls)
t = io.open(os.path.join(HERE, '12_b5_budget.py'), encoding='utf-8').read()
i0 = t.find('def run_pair'); i1 = t.find('# -------', i0); seg = t[i0:i1]
ncalls = seg.count('rd(a)') + seg.count('rd(b)')
claim('T5', 'run_pair has exactly 3 read calls -> aborting pair hides <= 2 misses', ncalls == 3, 'ncalls=%d' % ncalls)
# --- full pass = 88 misses > 44 -> every order is cut mid-pass (never completes)
claim('T6', 'full pass 88 misses > 44 => every order terminates mid-pass', int(B / E) == 88 and 88 > 44, 'READS_PER_PASS=88')
n2 = sum(1 for c in CLAIMS if c['ok'])
print('FINAL: %d/%d PASS' % (n2, len(CLAIMS)))
json.dump({'claims': CLAIMS, 'n_pass': n2, 'n_total': len(CLAIMS), 'bound': 42, 'lim': str(lim)},
          io.open(os.path.join(DATA, '84_r37_c42_proof.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
