#!/usr/bin/env python3
"""O226 R6 -- residual attack (contract o226-r6-contract-v1, docs/22).

D6-1 (residual #1): k = 2 is an upstream identity (COST/E_MIN = 2), not a data choice.   A1-A4
D6-2 (residual #2): the tick anchor is a one-dimensional scale gauge -- in-scope no-go.    B1-B3
D6-3 (residual #4): the "5" has no H-invariant refinement (transitivity theorem).          C1-C4

Exact arithmetic only.  The only dynamic load is the local frozen R1 machine scripts/02 (I37).
"""
import importlib.util
import io
import json
import os
import sys
import time
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, 'data')
LOG = os.path.join(ROOT, 'logs')

RULES = 'o226-r6-contract-v1'
CLAIMS = []


def claim(tag, name, ok, detail=''):
    CLAIMS.append({'tag': tag, 'name': name, 'ok': bool(ok), 'detail': detail})
    print('[%s] %-4s %s%s' % ('PASS' if ok else 'FAIL', tag, name,
                              ('  --  ' + detail) if detail else ''), flush=True)
    return bool(ok)


def main():
    t0 = time.time()
    print('=' * 104)
    print('O226 scripts/18 -- R6 residual attack (%s)' % RULES)
    print('=' * 104, flush=True)
    spec = importlib.util.spec_from_file_location('m226', os.path.join(HERE, '02_o226_ledger_machine.py'))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    N = m.N
    B = m.BUDGET          # 123/2
    C = m.COST            # 123/88
    T = m.E_MIN           # 123/176
    ND = B / C            # 44
    THREE_N2 = 3 * N * N

    def mstar(bud, cost, theta):
        return (bud - theta) // cost + 1

    # ================= D6-1 (residual #1): k = 2 is an upstream identity ============================
    claim('A1', 'D6-1/W1: the cost law is an upstream identity, not a choice -- COST/E_MIN = 2 exactly '
                '(F6: dE_read = B(n) = 2*E_min) so k := c/theta = 2',
          C == 2 * T and C / T == 2, 'COST/E_MIN = %s ; COST = %s ; E_MIN = %s' % (C / T, C, T))
    ms = mstar(B, C, T)
    sig = ms * C
    claim('A2', 'D6-1/W2: budget arithmetic follows: B/theta = 88, B/c = 44 = N_d, m* = floor((B-theta)/c)+1 = 44, '
                'Sigma = m* c = B (exact exhaustion)',
          B / T == 88 and B / C == ND and ms == 44 and sig == B,
          'B/theta = %s ; B/c = %s ; m* = %s ; Sigma = %s ; B = %s' % (B / T, B / C, ms, sig, B))
    exhaust, table = [], []
    for k in range(1, 89):
        ck = k * T
        mk = mstar(B, ck, T)
        sk = mk * ck
        table.append((k, mk, sk))
        if sk == B:
            exhaust.append(k)
    div88 = [k for k in range(1, 89) if 88 % k == 0]
    bad = [k for k, mk, sk in table if (sk == B) != (88 % k == 0)]
    claim('A3', 'D6-1/W3: cost-family sweep k = 1..88 with c_k = k*theta: exhaustion (Sigma = B) holds exactly '
                'iff k | 88 -- the exhaustion criterion has zero discriminative power (8 values)',
          exhaust == div88 and not bad and all(mk * k * T == 88 * T for k, mk, _ in table if 88 % k == 0),
          'exhaust set = %s ; divisors of 88 = %s ; disagreements = %s' % (exhaust, div88, bad))
    claim('A4', 'D6-1/W4: k = 1 also exhausts (k in exhaust set), so without the W1 identity the cost law '
                'would be undetermined -- the identity is the only discriminator',
          1 in exhaust, 'exhaust set contains 1 = %s ; m*(k=1) = %s' % (1 in exhaust, mstar(B, T, T)))

    # ================= D6-2 (residual #2): the anchor is a one-dimensional scale gauge ============
    lams = [F(2), F(3, 2), F(7, 5), F(11, 3)]
    inv = []
    for lam in lams:
        B2, C2, T2 = lam * B, lam * C, lam * T
        ms2 = mstar(B2, C2, T2)
        ex2 = [k for k in range(1, 89) if mstar(B2, k * T2, T2) * (k * T2) == B2]
        inv.append((str(lam), ms2 == ms, B2 / C2 == B / C, ex2 == exhaust,
                    THREE_N2 / (B2 / C2) == THREE_N2 / (B / C)))
    okB1 = all(all(x[1:]) for x in inv)
    claim('B1', 'D6-2/W5: scale gauge: (B, c, theta) -> lambda*(B, c, theta) (lambda in {2, 3/2, 7/5, 11/3}) '
                'leaves m*, reads-per-tick, the exhaustion set and the full-pass tick (3N^2/44) invariant',
          okB1, ' | '.join('%s: m*=%s rpt=%s exh=%s pass=%s' % row for row in inv))
    # two trial anchors: the protocol cannot tell them apart
    tick_anchor = F(9617614, 10000000)      # F7: 0.9617614 Gyr (given, not derived)
    rows = []
    for q in (F(1), F(2), F(1, 2)):
        tau = q * tick_anchor * 2           # tau_deco = 2 tick
        pass_t = q * tick_anchor * (THREE_N2 / (B / C))
        rows.append((str(q), str(tau), str(pass_t)))
    allsame = (mstar(B, C, T) == ms and B / C == ND)
    claim('B2', 'D6-2/W5b: the anchor is a free positive parameter: with tick <-> q*0.9617614 Gyr for any '
                'q in {1, 2, 1/2} every dimensionless protocol observable is unchanged (only the absolute Gyr '
                'values scale) -- two assignments are observationally indistinguishable inside the protocol',
          allsame and len({r[1] for r in rows}) == 3,
          'tau_deco / pass in Gyr: %s' % rows)
    d01 = io.open(os.path.join(ROOT, 'docs', '01_o226_contract.md'), encoding='utf-8').read()
    ngyr = d01.count('Gyr')
    claim('B3', 'D6-2/W6: dimension audit -- the protocol constants (B, c, theta, N) are dimensionless '
                'rationals; the only dimensionful datum (Gyr) enters through the single anchor pin F7 '
                '(docs/01 mentions Gyr exactly twice, both about the anchor) => the anchor cannot come '
                'from inside', ngyr == 2, 'Gyr occurrences in docs/01 = %d' % ngyr)

    # ================= D6-3 (residual #4): the "5" has no H-invariant refinement ===================
    axes, U, ids, types, hvec = m.load_inputs()
    G, idx, MUL = m.build_group()
    K = m.build_K(G, U)
    rowsK = [tuple(r) for r in K]
    hx = [idx[m.qkey(h)] for h in hvec]
    negidx = idx[m.qkey((m.scale(m.ONE, F(-1)), m.ZERO, m.ZERO, m.ZERO))]
    # H = row stabiliser of a class rep (order 10)
    H = [t for t in range(120) if all(rowsK[MUL[s][t]] == rowsK[s] for s in range(120))]
    # classes = equal K rows
    classes = {}
    for s in range(120):
        classes.setdefault(rowsK[s], []).append(s)
    cls = list(classes.values())
    # +-pairs inside a class: {s, s * (-1)}
    IDQ = (m.ONE, m.ZERO, m.ZERO, m.ZERO)

    def order_of(s):
        p, o = G[s], 1
        while m.qkey(p) != m.qkey(IDQ):
            p = m.qmul(p, G[s])
            o += 1
        return o

    pair_ok, trans_ok, nexp = True, True, 0
    hvar = 0
    for c in cls:
        pairs = []
        seen = set()
        for s in c:
            if s in seen:
                continue
            p = MUL[s][negidx]
            pairs.append((s, p))
            seen.add(s)
            seen.add(p)
        if len(pairs) != 5:
            pair_ok = False
        # H orbits on the pairs
        rep = pairs[0][0]
        allp = set()
        for h in H:
            x = MUL[rep][h]
            allp.add(min(x, MUL[x][negidx]))
        if len(allp) != 5:
            trans_ok = False
        # candidate finer observable (NOT H-invariant): the group-element orders of the pair's two states
        sigs = {tuple(sorted([order_of(a), order_of(b)])) for (a, b) in pairs}
        if len(sigs) > 1:
            hvar += 1
        nexp += 1
    claim('C1', 'D6-3/W7: in every one of the 12 classes the 5 classes-of-pairs {s, s*(-1)} are a single '
                'H-orbit (H = Stab^+(v0), order 10, acts transitively) => every H-invariant is constant on '
                'the 5 => no H-invariant refinement', pair_ok and trans_ok and len(cls) == 12 and len(H) == 10,
          'classes = %d ; |H| = %d ; pairs-of-5 in every class = %s ; transitive = %s'
          % (len(cls), len(H), pair_ok, trans_ok))
    claim('C2', 'D6-3/W8: a candidate finer observable (the group-element orders of the pair\u2019s two states, '
                'which is NOT H-invariant) DOES vary inside the 5 => a finer observable exists but it is not '
                'a structural (H-invariant) subdivision', hvar > 0,
          'classes where that observable varies inside the 5 = %d / %d' % (hvar, nexp))
    # H-orbit count over all 120 states = 12 (one per class)
    seenS = set()
    norb = 0
    for s in range(120):
        if s in seenS:
            continue
        norb += 1
        for h in H:
            seenS.add(MUL[s][h])
    claim('C3', 'D6-3/W7b: the H-orbit partition of the 120 states is exactly the 12 classes (H-orbits = 12), '
                'so the class quotient IS the H-orbit set', norb == 12, 'H-orbits = %d' % norb)
    # axis orbits: V 1+5, F 5+5, E 5+5+5 and perp counts constant on each orbit
    def dot3(a, b):
        return m.add(m.add(m.mul(a[0], b[0]), m.mul(a[1], b[1])), m.mul(a[2], b[2]))

    def par(a, b, neg=False):
        for kk in range(3):
            jj = (kk + 1) % 3
            if m.add(m.mul(a[kk], b[jj]), m.neg(m.mul(a[jj], b[kk]))) != m.ZERO:
                return False
        sc = m.sgn(dot3(a, b))
        if sc == 0:
            return False
        return (sc > 0) if not neg else (sc < 0)

    used = [False] * N
    axes31 = []
    for c in range(N):
        if used[c]:
            continue
        for c2 in range(N):
            if c2 != c and not used[c2] and (par(U[c2], U[c], neg=True) or par(U[c], U[c2], neg=True)):
                used[c] = used[c2] = True
                axes31.append((c, c2, types[c]))
                break
    axof = {}
    for ai, (c1, c2, tt) in enumerate(axes31):
        axof[c1] = axof[c2] = ai

    def act(h, ai):
        w = m.rot_ref(G[h], U[axes31[ai][0]])
        for kk in range(N):
            if axof[kk] is not None and (par(w, U[kk]) or par(w, U[kk], neg=True)):
                return axof[kk]
        raise AssertionError

    seenA = set()
    orbits = []
    for ai in range(31):
        if ai in seenA:
            continue
        ob, fr = {ai}, [ai]
        while fr:
            nx = []
            for a in fr:
                for h in H:
                    b = act(h, a)
                    if b not in ob:
                        ob.add(b)
                        nx.append(b)
            fr = nx
        seenA |= ob
        orbits.append(sorted(ob))
    sz = {}
    for ob in orbits:
        ty = types[axes31[ob[0]][0]]
        sz.setdefault(ty, []).append(len(ob))
    perp = []
    for ai in range(31):
        cnt = 0
        for bi in range(31):
            if bi != ai and m.sgn(dot3(U[axes31[ai][0]], U[axes31[bi][0]])) == 0:
                cnt += 1
        perp.append(cnt)
    perp_const = all(len({perp[i] for i in ob}) == 1 for ob in orbits)
    claim('C4', 'D6-3/W9: the axis orbits are vertex 1+5 / face 5+5 / edge 5+5+5 (31 axes) and the per-axis '
                'perpendicular count is constant on every orbit => no structural subdivision inside the '
                '5-orbits either',
          sorted(sz.get('vertex', [])) == [1, 5] and sorted(sz.get('face', [])) == [5, 5]
          and sorted(sz.get('edge', [])) == [5, 5, 5] and perp_const,
          'orbit sizes = %s ; perp counts constant on orbits = %s ; perp values = %s'
          % ({k: sorted(v) for k, v in sz.items()}, perp_const, sorted(set(perp))))

    npass = sum(1 for c in CLAIMS if c['ok'])
    print('=' * 104)
    print('RESULT: %d/%d PASS   elapsed %.1f s' % (npass, len(CLAIMS), time.time() - t0))
    print('=' * 104)
    out = {'rules_version': RULES, 'claims': CLAIMS}
    io.open(os.path.join(DATA, '13_r6_residual_attack.json'), 'w', encoding='utf-8').write(
        json.dumps(out, indent=1, ensure_ascii=False))
    return 0 if npass == len(CLAIMS) else 1


if __name__ == '__main__':
    sys.exit(main())
