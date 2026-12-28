#!/usr/bin/env python3
"""O226 scripts/19 -- R6 INDEPENDENT audit (self-contained; zero dynamic load).

Rebuilds 2I from Hurwitz units + BFS, recomputes the classes / the 5-pairs / the H-action, and redoes
the R6 arithmetic (k-identity near-identity, family sweep, scale gauge) from the frozen O222 text.
"""
import io
import json
import os
import re
import sys
import time
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
O222 = os.path.join(os.path.dirname(ROOT), 'o222_qm_evaluation_semantics')
RULES = 'o226-r6-contract-v1'
CLAIMS = []


def claim(tag, name, ok, detail=''):
    CLAIMS.append({'tag': tag, 'name': name, 'ok': bool(ok), 'detail': detail})
    print('[%s] %-3s %s%s' % ('PASS' if ok else 'FAIL', tag, name,
                              ('  --  ' + detail) if detail else ''), flush=True)
    return bool(ok)


# ---------------- Q(sqrt5) helper algebra (independent of scripts/02) ----------------
Z = (F(0), F(0))
O = (F(1), F(0))


def a5(x, y):
    return (x[0] + y[0], x[1] + y[1])


def m5(x, y):
    return (x[0] * y[0] + 5 * x[1] * y[1], x[0] * y[1] + x[1] * y[0])


def n5(x):
    return (-x[0], -x[1])


def s5(x):
    if x[0] == 0 and x[1] == 0:
        return 0
    if x[1] == 0:
        return 1 if x[0] > 0 else -1
    a, b = x[0] * x[0], 5 * x[1] * x[1]
    if a == b:
        return 0
    return (1 if a > b else -1) * (1 if x[0] > 0 else -1)


def hm(p, q):
    a, b, c, d = p
    e, f, g, h = q
    return (a5(a5(m5(a, e), n5(m5(b, f))), a5(n5(m5(c, g)), n5(m5(d, h)))),
            a5(a5(m5(a, f), m5(b, e)), a5(m5(c, h), n5(m5(d, g)))),
            a5(a5(m5(a, g), n5(m5(b, h))), a5(m5(c, e), m5(d, f))),
            a5(a5(m5(a, h), m5(b, g)), a5(n5(m5(c, f)), m5(d, e))))


def key(q):
    return tuple((c[0], c[1]) for c in q)


def build():
    units = set()
    for kk in range(4):
        for sg in (1, -1):
            e = [Z, Z, Z, Z]
            e[kk] = (F(sg), F(0))
            units.add(tuple(e))
    for mm in range(16):
        sg = [(-1 if (mm >> i) & 1 else 1) for i in range(4)]
        if sg.count(-1) % 2 == 0:
            units.add(tuple((F(v, 2), F(0)) for v in sg))
    q0 = ((F(1, 4), F(1, 4)), (F(1, 2), F(0)), (F(-1, 4), F(1, 4)), Z)
    ident = (O, Z, Z, Z)
    seen = {key(ident): ident}
    st = [ident]
    while st:
        p = st.pop()
        for g in list(units) + [q0]:
            r = hm(p, g)
            kq = key(r)
            if kq not in seen:
                seen[kq] = r
                st.append(r)
    return sorted(seen.values(), key=lambda q: tuple((c[0].numerator, c[0].denominator,
                                                     c[1].numerator, c[1].denominator) for c in q))


def main():
    t0 = time.time()
    print('=' * 104)
    print('O226 scripts/19 -- R6 INDEPENDENT audit (self-contained)')
    print('=' * 104, flush=True)

    # ---- S1: the frozen F6 constants, read straight out of the O222 B5 contract text -------------
    txt = io.open(os.path.join(O222, 'docs', '07_b5_contract.md'), encoding='utf-8').read()
    has_B = '61.5 = 123/2' in txt or '123/2' in txt
    has_T = '123/176' in txt
    has_C = '123/88' in txt
    B = F(123, 2)
    T = F(123, 176)
    C = F(123, 88)
    claim('S1', 'the frozen inputs B = 123/2, E_min = 123/176, dE_read = 123/88 appear in the O222 B5 '
                'contract text; dE_read/E_min = 2, B/E_min = 88, B/dE_read = 44',
          has_B and has_T and has_C and C / T == 2 and B / T == 88 and B / C == 44,
          'literals present = %s ; ratios = %s, %s, %s' % (has_B and has_T and has_C, C / T, B / T, B / C))

    # ---- S2: independent family sweep ------------------------------------------------------------
    ex = [k for k in range(1, 89) if ((B - T) // (k * T) + 1) * (k * T) == B]
    claim('S2', 'independent sweep: exhaustion (Sigma = B) iff k | 88 (8 values: %s)' % ex,
          ex == [1, 2, 4, 8, 11, 22, 44, 88] and 1 in ex, 'exhaust = %s' % ex)

    # ---- S3: independent scale-gauge test --------------------------------------------------------
    ok3 = True
    for lam in (F(2), F(3, 2), F(7, 5)):
        lam = F(lam)
        if ((lam * B - lam * T) // (lam * C) + 1) != ((B - T) // C + 1):
            ok3 = False
        if ((lam * B - lam * T) // (lam * T) + 1) != 88:
            ok3 = False
    claim('S3', 'independent gauge test: lambda in {2, 3/2, 7/5} leaves m* and the exhaustion set identical',
          ok3, 'gauge invariance = %s' % ok3)

    # ---- S4: rebuild 2I and the classes, the 5-pairs and the H-action ----------------------------
    G = build()
    idx = {key(q): i for i, q in enumerate(G)}
    S = json.load(io.open(os.path.join(O222, 'data', '04_b2_settings.json'), encoding='utf-8'))
    U = [tuple((F(c[0]), F(c[1])) for c in ax['vec']) for ax in S['axes']]
    types = [ax['type'] for ax in S['axes']]
    N = 62

    def rot(v, q):
        a, b, c, d = q
        r = hm(hm(q, (Z, v[0], v[1], v[2])), (a, n5(b), n5(c), n5(d)))
        return (r[1], r[2], r[3])

    def dot(a, b):
        return a5(a5(m5(a[0], b[0]), m5(a[1], b[1])), m5(a[2], b[2]))

    def par(a, b):
        for kk in range(3):
            jj = (kk + 1) % 3
            if a5(m5(a[kk], b[jj]), n5(m5(a[jj], b[kk]))) != Z:
                return 0
        return s5(dot(a, b))

    def krow(v):
        out = []
        for u in U:
            dd = s5(dot(u, v))
            if dd == 0:
                for comp in v:
                    t = s5(comp)
                    if t:
                        dd = t
                        break
            out.append(dd)
        return tuple(out)

    K = [krow(rot(U[0], G[s])) for s in range(120)]
    grp = {}
    for s in range(120):
        grp.setdefault(K[s], []).append(s)
    cl = [grp[k] for k in sorted(grp.keys())]
    H = [t for t in range(120) if par(rot(U[0], G[t]), U[0]) > 0]
    claim('S4', 'rebuild: |2I| = 120, #classes = 12, |Stab^+(v0)| = 10',
          len(G) == 120 and len(cl) == 12 and len(H) == 10,
          '|G| = %d ; classes = %d ; |H| = %d' % (len(G), len(cl), len(H)))

    negq = idx[key((n5(O), Z, Z, Z))]

    def mmul(i, j):
        return idx[key(hm(G[i], G[j]))]

    trans, prop5, hvar = True, True, 0
    for c in cl:
        seen = set()
        pairs = []
        for s in c:
            if s in seen:
                continue
            p = mmul(s, negq)
            pairs.append((s, p))
            seen.add(s)
            seen.add(p)
        if len(pairs) != 5:
            prop5 = False
        rep = pairs[0][0]
        orb = set()
        for h in H:
            x = mmul(rep, h)
            y = mmul(x, negq)
            orb.add(min(x, y))
        if len(orb) != 5:
            trans = False
        sig = set()
        for a, b in pairs:
            oa, ob = 1, 1
            qa, qb = G[a], G[b]
            pa, pb = qa, qb
            while key(pa) != key((O, Z, Z, Z)):
                pa = hm(pa, qa)
                oa += 1
            while key(pb) != key((O, Z, Z, Z)):
                pb = hm(pb, qb)
                ob += 1
            sig.add(tuple(sorted([oa, ob])))
        if len(sig) > 1:
            hvar += 1
    claim('S5', 'independent: in all 12 classes the 5 +-pairs form ONE H-orbit (transitive); and the '
                'element-order observable varies inside the 5 (not H-invariant)',
          trans and prop5 and hvar > 0,
          'transitive = %s ; exactly-5-pairs = %s ; classes with varying order-signature = %d' % (trans, prop5, hvar))

    # ---- S6: axis orbits and perpendicular counts ------------------------------------------------
    used = [False] * N
    ax31 = []
    for c in range(N):
        if used[c]:
            continue
        for d in range(N):
            if d != c and not used[d] and par(U[c], U[d]) < 0:
                used[c] = used[d] = True
                ax31.append(c)
                break
    axof = {}
    for ai, c in enumerate(ax31):
        axof[c] = ai
        for d in range(N):
            if par(U[c], U[d]) < 0:
                axof[d] = ai
    orbs, seen = [], set()
    for ai in range(31):
        if ai in seen:
            continue
        ob, fr = {ai}, [ai]
        while fr:
            nx = []
            for a in fr:
                for h in H:
                    w = rot(U[ax31[a]], G[h])
                    for d in range(N):
                        if par(U[d], w) != 0:
                            b = axof[d]
                            break
                    if b not in ob:
                        ob.add(b)
                        nx.append(b)
            fr = nx
        seen |= ob
        orbs.append(sorted(ob))
    sz = {}
    for ob in orbs:
        sz.setdefault(types[ax31[ob[0]]], []).append(len(ob))
    perp = []
    for ai in range(31):
        perp.append(sum(1 for bi in range(31) if bi != ai and s5(dot(U[ax31[ai]], U[ax31[bi]])) == 0))
    pconst = all(len({perp[i] for i in ob}) == 1 for ob in orbs)
    claim('S6', 'independent axis orbits: vertex 1+5 / face 5+5 / edge 5+5+5, per-axis perpendicular count '
                'constant on each orbit',
          sorted(sz.get('vertex', [])) == [1, 5] and sorted(sz.get('face', [])) == [5, 5]
          and sorted(sz.get('edge', [])) == [5, 5, 5] and pconst,
          'orbits = %s ; perp-const = %s' % ({k: sorted(v) for k, v in sz.items()}, pconst))

    npass = sum(1 for c in CLAIMS if c['ok'])
    print('=' * 104)
    print('RESULT: %d/%d PASS   elapsed %.1f s' % (npass, len(CLAIMS), time.time() - t0))
    print('=' * 104)
    out = {'rules_version': RULES, 'claims': CLAIMS}
    io.open(os.path.join(ROOT, 'data', '14_r6_residual_audit.json'), 'w', encoding='utf-8').write(
        json.dumps(out, indent=1, ensure_ascii=False))
    return 0 if npass == len(CLAIMS) else 1


if __name__ == '__main__':
    sys.exit(main())
