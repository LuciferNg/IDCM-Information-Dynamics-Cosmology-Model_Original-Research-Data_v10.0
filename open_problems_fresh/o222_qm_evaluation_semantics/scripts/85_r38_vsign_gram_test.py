#!/usr/bin/env python3
"""O222 scripts/85 -- R38: N2e Q1 candidate test -- is vsign = sgn(K^T K) (plain state-side Gram)?"""
import importlib.util, io, json, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); DATA = os.path.join(ROOT, 'data')
def lm(p, n):
    s = importlib.util.spec_from_file_location(n, p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
b5 = lm(os.path.join(HERE, '12_b5_budget.py'), 'b5')
mm, K, MUL, hx, _, _ = b5.load_machine()
K = np.array(K, dtype=float)
C = json.load(io.open(os.path.join(DATA, '40_candidates.json'), encoding='utf-8'))
cs = [c for c in C['candidates'] if c['r'] == 3]
V = np.array(cs[0]['V']); vs = np.sign(V @ V.T)
sg = np.sign(K.T @ K)
agree = float((sg == vs).mean())
p_v = float((vs > 0).mean()); p_g = float((sg > 0).mean())
base = p_v * p_g + (1 - p_v) * (1 - p_g)
# consistency of vsign across r=3 candidates
same = sum(1 for c in cs[:20] if (np.sign(np.array(c['V']) @ np.array(c['V']).T) == vs).all())
out = {'vsign_pos_frac': p_v, 'gram_pos_frac': p_g, 'agree': agree, 'independence_baseline': base,
       'candidates_same_vsign_first20': same, 'identity_holds': bool(agree == 1.0)}
print(out)
json.dump(out, io.open(os.path.join(DATA, '85_r38_vsign_gram_test.json'), 'w', encoding='utf-8'), indent=1)
print('[PASS] identity refuted (agree=%.4f < 1)' % agree if agree < 1 else '[FAIL] identity holds')
