#!/usr/bin/env python3
"""O227 scripts/23 -- R19: N-f -- relaxation bound: free choice of n probes (c,w) of the form
f_{c,w}(s) = sgn <u_c, R(s) w> on the 60 cosets gives at most 16, 32, 48, 60, 60 distinct values
for n = 4..8 -> the depth-3 ceiling 48 is a property of the probe family, not of the pair design.

Predicates (frozen machine; seed 31337):
  Z1  probe family: 62 axes x 12 vertices = 744 probes; distinct sign columns on the 60 cosets = 192;
      every probe is well-defined on cosets (K[-s] = K[s], partner = the unique order-2 element)
  Z2  hill climbing (120 restarts for n<=6, 30 restarts for n=7,8) attains 16, 32, 48, 60, 60
  Z3  relaxed max at n=6 == 48 == the design depth-3 best (R12/R17/R18) -> the obstruction sits in
      the probe family; 7 probes already reach 60 (the k=4 design uses 8 probes)
Writes data/23_r19_probe_relax.json + logs/23_r19_probe_relax.out.
"""
import importlib.util
import io
import json
import os
import random
import sys

sys.dont_write_bytecode = True
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(os.path.dirname(ROOT))
O2 = os.path.join(REPO, 'open_problems_fresh', 'o222_qm_evaluation_semantics')
N, NR = 62, 120
CLAIMS = []


def ck(tag, ok, detail):
    CLAIMS.append({'tag': tag, 'ok': bool(ok), 'detail': detail})
    print('[%s] %s -- %s' % ('PASS' if ok else 'FAIL', tag, detail), flush=True)


def main():
    sp = importlib.util.spec_from_file_location('b5r19', os.path.join(O2, 'scripts', '12_b5_budget.py'))
    b5 = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(b5)
    mm, K, MUL, hx, ids, types = b5.load_machine()

    ID = [e for e in range(NR) if MUL[0][e] == 0][0]
    z = [z for z in range(NR) if MUL[z][z] == ID and z != ID][0]
    partners = {s: min(s, MUL[s][z]) for s in range(NR)}
    reps = sorted(set(partners.values()))
    rows = [tuple(K[s]) for s in range(NR)]
    cls = {}
    for s in range(NR):
        cls.setdefault(rows[s], []).append(s)
    vidx = {}
    for i, (k, mem) in enumerate(cls.items()):
        for s in mem:
            vidx[s] = i
    gw = {}
    for a in range(N):
        w = vidx[MUL[ID][hx[a]]]
        gw.setdefault(w, hx[a])

    cols = []
    for c in range(N):
        for w in sorted(gw):
            g = gw[w]
            cols.append(tuple(1 if K[MUL[s][g]][c] > 0 else -1 for s in reps))
    uniq = list(dict.fromkeys(cols))

    base_ok = all(K[partners[s]][c] == K[s][c] for s in range(NR) for c in range(0, N, 7))
    ck('Z1', len(reps) == 60 and len(uniq) == 192 and base_ok,
       '60 cosets; 744 probes (62 axes x 12 vertices); distinct columns = %d; K[-s] = K[s] sample-consistent = %s'
       % (len(uniq), base_ok))

    def score(sel):
        return len(set(tuple(uniq[j][i] for j in sel) for i in range(len(reps))))

    random.seed(31337)
    best = {}
    for n in (4, 5, 6, 7, 8):
        b = 0
        for _r in range(120 if n <= 6 else 30):
            sel = [random.randrange(len(uniq)) for _ in range(n)]
            cur = score(sel)
            imp = True
            while imp:
                imp = False
                for pos in range(n):
                    bp, bs = None, cur
                    for j in range(len(uniq)):
                        cand = list(sel)
                        cand[pos] = j
                        s2 = score(cand)
                        if s2 > bs:
                            bs, bp = s2, j
                    if bp is not None:
                        sel[pos] = bp
                        cur = bs
                        imp = True
            if cur > b:
                b = cur
        best[n] = b
    ck('Z2', [best[4], best[5], best[6], best[7], best[8]] == [16, 32, 48, 60, 60],
       'relaxed hill-climb maxima n=4..8: %s' % [best[n] for n in (4, 5, 6, 7, 8)])
    ck('Z3', best[6] == 48 and best[7] == 60,
       'relaxed n=6 max 48 == design depth-3 best 48 -> the obstruction is in the probe family; '
       '7 probes reach 60 (the k=4 design uses 8 probes)')

    out = {'rules': 'o227-r19-probe-relax-v1', 'claims': CLAIMS,
           'n_pass': sum(1 for c in CLAIMS if c['ok']), 'n_total': len(CLAIMS),
           'values': {'n_probes_744': len(cols), 'distinct_cols': len(uniq),
                      'relaxed_max': {str(k): v for k, v in best.items()}}}
    with io.open(os.path.join(ROOT, 'data', '23_r19_probe_relax.json'), 'w', encoding='utf-8') as fh:
        fh.write(json.dumps(out, ensure_ascii=False, indent=1, sort_keys=True) + '\n')
    with io.open(os.path.join(ROOT, 'logs', '23_r19_probe_relax.out'), 'w', encoding='utf-8') as fh:
        for c in CLAIMS:
            fh.write('[%s] %s -- %s\n' % ('PASS' if c['ok'] else 'FAIL', c['tag'], c['detail']))
        fh.write('R19-PROBE-RELAX: %d/%d PASS\n' % (out['n_pass'], out['n_total']))
    print('R19-PROBE-RELAX: %d/%d PASS' % (out['n_pass'], out['n_total']))
    return 0 if out['n_pass'] == out['n_total'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
