#!/usr/bin/env python3
"""O222 scripts/81 -- R32: G2c bound closed form.

G2c: non-uniform schedule c_n = (123/88)(w_n/<w>), w_n = 2 sin(pi n / 88), n = 1..44.
Terminal rule: B_rem < E_min = 123/176.  n_max(c) = floor((123/2 - 123/176)/c) + 1.

Claim (exact):
  S := sum_{n=1}^{44} w_n = sqrt(2) * sin(45 pi/176) / sin(pi/176)
  n_max(c_n) = floor( 87*S / (88*w_n) ) + 1
  endpoints: n_max(c_44) = 29 ; n_max(c_1) = 790 ; uniform: n_max(123/88) = 44
"""
import io, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, 'data')
CLAIMS = []

def claim(tag, name, ok, detail=''):
    CLAIMS.append({'tag': tag, 'name': name, 'ok': bool(ok), 'detail': detail})
    print('[%s] %s %s -- %s' % ('PASS' if ok else 'FAIL', tag, name, detail))

import mpmath as mp
mp.mp.dps = 60
w = lambda n: 2 * mp.sin(mp.pi * n / 88)
S = mp.fsum(w(n) for n in range(1, 45))
S_closed = mp.sqrt(2) * mp.sin(45 * mp.pi / 176) / mp.sin(mp.pi / 176)
claim('W0', 'S = sqrt(2) sin(45pi/176)/sin(pi/176)', abs(S - S_closed) < mp.mpf('1e-50'),
      'S = %s ; diff = %s' % (mp.nstr(S, 25), mp.nstr(abs(S - S_closed), 4)))

def nmax_formula(n):
    return int(mp.floor(87 * S / (88 * w(n))) + 1)

def nmax_direct(c):
    return int(mp.floor((mp.mpf(123) / 2 - mp.mpf(123) / 176) / c) + 1)

W = S / 44
cs = [(mp.mpf(123) / 88) * (w(n) / W) for n in (1, 44)]
ok = (nmax_formula(44) == nmax_direct(cs[1]) == 29) and (nmax_formula(1) == nmax_direct(cs[0]) == 790)
claim('W1', 'endpoints: n_max(c_44)=29 and n_max(c_1)=790 (formula == direct)', ok,
      'c_44->%d  c_1->%d' % (nmax_formula(44), nmax_formula(1)))

uni = nmax_direct(mp.mpf(123) / 88)
claim('W2', 'uniform n_max(123/88) = 44 = N_d (matches B5)', uni == 44, 'uni=%d' % uni)

claim('W3', 'closed sum integers: floor(87S/(88 w_44)) = 28 ; floor(87S/(88 w_1)) = 789',
      int(mp.floor(87 * S / (88 * w(44)))) == 28 and int(mp.floor(87 * S / (88 * w(1)))) == 789,
      '%d / %d' % (int(mp.floor(87 * S / (88 * w(44)))), int(mp.floor(87 * S / (88 * w(1))))))

npass = sum(1 for c in CLAIMS if c['ok'])
print('-' * 90)
print('R32 G2c bound closed form: %d/%d PASS' % (npass, len(CLAIMS)))
json.dump({'claims': CLAIMS, 'n_pass': npass, 'n_total': len(CLAIMS),
           'S': mp.nstr(S, 40), 'n_max_1': nmax_formula(1), 'n_max_44': nmax_formula(44)},
          io.open(os.path.join(DATA, '81_r32_g2c_bound.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
sys.exit(0 if npass == len(CLAIMS) else 1)
