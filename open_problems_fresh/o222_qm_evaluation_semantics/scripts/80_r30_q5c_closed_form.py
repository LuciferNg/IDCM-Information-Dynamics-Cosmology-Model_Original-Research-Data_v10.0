#!/usr/bin/env python3
"""O222 scripts/80 -- R30: Q5c residual exact closed form.

E_bottleneck := 123/2 - sum_{n=28}^{44} gamma_n,  gamma_n = 4 sin^2(pi n / 88) = 2 - 2 cos(2 pi n/88).
Claim:  E_bottleneck = 53/2 - sin(3 pi/8)/sin(pi/88)      (exact)
        8/13 deviation = 673/26 - sin(3 pi/8)/sin(pi/88)   (>0, so not 8/13)

Two independent verifications:
  (V1) mpmath, 60 digits.
  (V2) exact cyclotomic arithmetic in Q(zeta_176), Phi_176 quotient (sympy Poly, ZZ domain).
"""
import io, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, 'data')
LOGS = os.path.join(ROOT, 'logs')

CLAIMS = []

def claim(tag, name, ok, detail=''):
    CLAIMS.append({'tag': tag, 'name': name, 'ok': bool(ok), 'detail': detail})
    print('[%s] %s %s -- %s' % ('PASS' if ok else 'FAIL', tag, name, detail))

# ---------- V1: mpmath numeric (60 digits) ----------
import mpmath as mp
mp.mp.dps = 70
g = lambda n: 4 * mp.sin(mp.pi * n / 88) ** 2
S = mp.fsum(g(n) for n in range(28, 45))
E_from_sum = mp.mpf(123) / 2 - S
E_closed = mp.mpf(53) / 2 - mp.sin(3 * mp.pi / 8) / mp.sin(mp.pi / 88)
d1 = abs(E_closed - E_from_sum)
claim('V1', 'mpmath 70d: 53/2 - sin(3pi/8)/sin(pi/88) == 123/2 - sum gamma(28..44)',
      d1 < mp.mpf('1e-55'), 'diff = %s' % mp.nstr(d1, 5))

# cross-check with stored Q5c values (data/34_g2q5_results.json), if present
stored = None
for cand in ('34_g2q5_results.json',):
    p = os.path.join(DATA, cand)
    if os.path.exists(p):
        try:
            js = json.load(io.open(p, encoding='utf-8'))
            s = json.dumps(js)
            if '0.615463' in s:
                stored = js
        except Exception:
            pass
if stored is not None:
    d2 = abs(E_closed - mp.mpf('0.615463094142201752'))
    claim('V2a', 'agrees with stored E_bottleneck (data/34) to 1e-18', d2 < mp.mpf('1e-18'), 'diff = %s' % mp.nstr(d2, 5))
else:
    claim('V2a', 'stored Q5c json found', False, 'data/34_g2q5_results.json missing or has no E_bottleneck')

# ---------- V2: exact cyclotomic ----------
import sympy as sp
z = sp.symbols('z')            # z = eta = e^{i pi/88} = zeta_176
Phi = sp.cyclotomic_poly(176, z)
P = sp.Poly(Phi, z)
G = sum(z ** (2 * n) + z ** (176 - 2 * n) for n in range(28, 45))   # sum (zeta^n + zeta^-n)
# r = sin(3pi/8)/sin(pi/88) = (z^33 + z^55)/(z + z^87)   (z^{-k} = -z^{88-k})
L = sp.Poly((G + 1) * (z + z ** 87) + (z ** 33 + z ** 55), z)
q, rem = sp.div(L, P, domain='ZZ')
claim('V2', 'exact Z[zeta_176]: (G+1)(eta+eta^87) + (eta^33+eta^55) == 0 mod Phi_176 (rem is zero)',
      rem.is_zero, 'deg Phi=%d ; deg lhs=%d' % (P.degree(), L.degree()))

# ---------- V3: 8/13 deviation closed form ----------
dev_num = abs(mp.mpf(8) / 13 - E_closed)
dev_closed = abs(mp.mpf(673) / 26 - mp.sin(3 * mp.pi / 8) / mp.sin(mp.pi / 88))
claim('V3', '8/13 deviation == |673/26 - sin(3pi/8)/sin(pi/88)| == 7.848e-5',
      abs(dev_num - dev_closed) < mp.mpf('1e-55') and dev_num > mp.mpf('1e-6'),
      'dev = %s' % mp.nstr(dev_num, 8))

# ---------- V4: alternative algebraic form sin(3pi/8) = sqrt(2+sqrt2)/2 ----------
alt = mp.mpf(53) / 2 - mp.sqrt(2 + mp.sqrt(2)) / (2 * mp.sin(mp.pi / 88))
claim('V4', 'equivalent form 53/2 - sqrt(2+sqrt2)/(2 sin(pi/88))', abs(alt - E_closed) < mp.mpf('1e-60'), 'diff=%s' % mp.nstr(abs(alt - E_closed), 5))

npass = sum(1 for c in CLAIMS if c['ok'])
print('-' * 90)
print('R30 Q5c closed form: %d/%d PASS' % (npass, len(CLAIMS)))
out = {'claims': CLAIMS, 'n_pass': npass, 'n_total': len(CLAIMS),
       'E_bottleneck_closed': str(mp.nstr(E_closed, 50)),
       'sum_gamma_28_44': str(mp.nstr(S, 50)),
       'dev_8_13': str(mp.nstr(dev_num, 20))}
json.dump(out, io.open(os.path.join(DATA, '80_r30_q5c_closed_form.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
sys.exit(0 if npass == len(CLAIMS) else 1)
