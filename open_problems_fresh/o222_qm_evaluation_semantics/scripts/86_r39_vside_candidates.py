#!/usr/bin/env python3
"""O222 scripts/86 -- R39: N2e Q1 -- eliminate three 'dual-object' candidates for the V side.

N2b left candidates: (a) axis-plane dual, (b) Q(sqrt5) Galois conjugate image, (c) another rep layer of 2I.
Test:  (i)  sgn(sigma(u_a).sigma(u_b))    (Galois sigma: sqrt5 -> -sqrt5)
       (ii) sgn(h_a . h_b)                (h = quaternion part of each axis element, Q(sqrt5)^4)
       (iii)sgn(u_a . h_b)                (cross pairing)
against vsign (rank-3 candidate V, sign of V V^T).  Exact fractions for the dot products.
"""
import importlib.util, io, json, os
import numpy as np
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); DATA = os.path.join(ROOT, 'data')
def lm(p, n):
    s = importlib.util.spec_from_file_location(n, p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
m = lm(os.path.join(HERE, '09_a2_rollback.py'), 'a2')
axes, U, ids, types, hvec = m.load_inputs()
C = json.load(io.open(os.path.join(DATA, '40_candidates.json'), encoding='utf-8'))
cand = [x for x in C['candidates'] if x['r'] == 3][0]
vs = np.sign(np.array(cand['V']) @ np.array(cand['V']).T)
n = len(U)
def dot(x, y):
    r0 = F(0); r1 = F(0)
    for p, q in zip(x, y):
        r0 += p[0]*q[0] + 5*p[1]*q[1]; r1 += p[0]*q[1] + p[1]*q[0]
    return (r0, r1)
def conj(v): return tuple((c[0], -c[1]) for c in v)
def mat(f): return np.array([[m.sgn(f(U[i], U[j])) for j in range(n)] for i in range(n)])
def f_gal(a, b): return dot(conj(a), conj(b))
def f_plain(a, b): return dot(a, b)
def f_h(a, b): return dot(hvec[a], hvec[b]) if isinstance(a, int) else None
G_gal = np.array([[m.sgn(dot(conj(U[i]), conj(U[j]))) for j in range(n)] for i in range(n)])
G_pl = np.array([[m.sgn(dot(U[i], U[j])) for j in range(n)] for i in range(n)])
G_h = np.array([[m.sgn(dot(hvec[i], hvec[j])) for j in range(n)] for i in range(n)])
G_uh = np.array([[m.sgn(dot(U[i], hvec[j])) for j in range(n)] for i in range(n)])
res = {}
for name, G in (('galois_conj', G_gal), ('plain_axis', G_pl), ('h_vector', G_h), ('u_dot_h', G_uh)):
    res[name] = {'agree': float((G == vs).mean()), 'mismatch': int((G != vs).sum())}
base = float((vs > 0).mean()**2 + (vs < 0).mean()**2)
res['baseline'] = base
print(json.dumps(res, indent=1))
for k in ('galois_conj', 'h_vector', 'u_dot_h'):
    print('[%s] %s = %s (identity refuted)' % ('PASS' if res[k]['agree'] < 1 else 'FAIL', k, res[k]['agree']))
json.dump(res, io.open(os.path.join(DATA, '86_r39_vside_candidates.json'), 'w', encoding='utf-8'), indent=1)
