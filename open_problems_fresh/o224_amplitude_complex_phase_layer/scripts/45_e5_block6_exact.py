#!/usr/bin/env python3
"""O224 scripts/45_e5_block6_exact.py -- round 29 (2026-12-31): exact 6-block maximisation for M5
(fix the last two parties to the round-17/18 winner and enumerate ALL 62^6 assignments of the
first three parties), run as K parallel shards.

ROUND-29 PRE-REGISTRATION (written BEFORE any number of this round is produced):

  AF1  6-BLOCK EXACT: fix (d, d', e, e') = the round-17/18 winner's settings
       (V09, E18, V01, F04) and enumerate all 62^6 = 56,800,235,584 assignments of
       (a, a', b, b', c, c') exactly (integer table lookups).  Record the exact max |M5|,
       its argmax tuple, and whether it exceeds 640/120.
  AF2  CROSS-CHECK: the incumbent tuple (E03,V05,F02,V08,F01,E18,V09,E18,V01,F04)
       is inside the enumerated block and evaluates to 640/120.
  AF3  SHARDING: the enumeration is split into K contiguous ranges (argv: shard i K) writing
       data/45_block6_shard<i>.json; the combine step reads all K shards and writes
       data/45_e5_block6_exact.json.

Usage:
  python3 45_e5_block6_exact.py shard <i> <K>
  python3 45_e5_block6_exact.py combine <K>

Exact integer arithmetic only; numpy integer arrays as accelerators.
"""
import importlib.util
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lib2i as L

ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, 'data')
SCRATCH = os.path.expanduser('~/.hermes/cache/scratch')
TBL_PATH = os.path.join(SCRATCH, 'o224_e5_table_canon.npy')
NAX = 62
WIN = ['E03', 'V05', 'F02', 'V08', 'F01', 'E18', 'V09', 'E18', 'V01', 'F04']


def load32():
    spec = importlib.util.spec_from_file_location('s32', os.path.join(HERE, '32_e5_global_attack.py'))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def load_tbl():
    G, idx, MUL, U, ids, types, hx, K = L.load_machine()
    if os.path.exists(TBL_PATH):
        tbl = np.load(TBL_PATH)
    else:
        m32 = load32()
        KA = np.array(K, dtype=np.int32)
        NMUL = np.array(MUL, dtype=np.int32)
        hxa = np.array(hx, dtype=np.int32)
        tbl, _ = m32.build_table(KA, NMUL, hxa)
        np.save(TBL_PATH, tbl)
    return ids, tbl


def build():
    terms = []
    for mask in range(1 << 5):
        eps = tuple((mask >> j) & 1 for j in range(5))
        w = sum(eps)
        if w % 2 == 0:
            terms.append((eps, 1 if (w // 2) % 2 == 0 else -1))
    strides = np.array([NAX ** 4, NAX ** 3, NAX ** 2, NAX, 1], dtype=np.int64)
    return terms, strides


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else 'combine'
    ids, tbl = load_tbl()
    t1 = tbl.reshape(-1)
    terms, strides = build()
    xw = [ids.index(s) for s in WIN]
    fixed = xw[6:10]
    recs = [(coef, [2 * j + eps[j] for j in range(5)]) for eps, coef in terms]
    base = []
    for coef, cols in recs:
        b = 0
        for j in range(5):
            if cols[j] >= 6:
                b += int(strides[j]) * fixed[cols[j] - 6]
        base.append((coef, cols, b))

    if mode == 'shard':
        i = int(sys.argv[2])
        K = int(sys.argv[3])
        N = NAX ** 6
        lo = (N * i) // K
        hi = (N * (i + 1)) // K
        CH = 8_000_000
        best = -1
        best_full = None
        t0 = time.time()
        nc = 0
        for start in range(lo, hi, CH):
            kk = min(CH, hi - start)
            q = np.arange(start, start + kk, dtype=np.int64)
            dig = np.empty((kk, 6), dtype=np.int8)
            for j in range(5, -1, -1):
                dig[:, j] = (q % NAX).astype(np.int8)
                q //= NAX
            out = np.zeros(kk, dtype=np.int32)
            for coef, cols, b in base:
                idxs = np.full(kk, b, dtype=np.int64)
                for j in range(5):
                    c = cols[j]
                    if c < 6:
                        idxs += strides[j] * dig[:, c]
                out += coef * t1[idxs].astype(np.int32)
            av = np.abs(out)
            k = int(av.argmax())
            if int(av[k]) > best:
                best = int(av[k])
                best_full = [int(v) for v in dig[k]] + list(fixed)
            nc += 1
            if nc % 100 == 0:
                el = time.time() - t0
                frac = (start + kk - lo) / (hi - lo)
                print('  shard %d: %.1f%% processed (%.0f s) best=%d' % (i, 100 * frac, el, best),
                      flush=True)
        el = time.time() - t0
        out = {'shard': i, 'K': K, 'lo': lo, 'hi': hi, 'best': best,
               'argmax': [ids[v] for v in best_full] if best_full else None,
               'seconds': el}
        with open(os.path.join(DATA, '45_block6_shard%d.json' % i), 'w', encoding='utf-8') as fh:
            json.dump(out, fh, ensure_ascii=False)
        print('  shard %d done: best=%d max=%s (%.0f s)' % (i, best, out['argmax'], el), flush=True)
        return 0

    # combine
    K = int(sys.argv[2]) if len(sys.argv) > 2 else 6
    R = L.Report('45_e5_block6_exact')
    parts = []
    for i in range(K):
        with open(os.path.join(DATA, '45_block6_shard%d.json' % i), encoding='utf-8') as fh:
            parts.append(json.load(fh))
    best = max(p['best'] for p in parts)
    arg = [p for p in parts if p['best'] == best][0]['argmax']
    tot = sum(p['seconds'] for p in parts)
    N = sum(p['hi'] - p['lo'] for p in parts)
    print('  combine: K=%d ; total tuples = %d ; max |M5| = %d/120 at %s ; wall-sum %.0f s'
          % (K, N, best, arg, tot), flush=True)

    def M5_tup(x):
        s = 0
        for coef, cols in recs:
            s += coef * int(t1[sum(int(strides[j]) * x[cols[j]] for j in range(5))])
        return s

    m_inc = M5_tup(xw)
    R.claim('AF1', '6-BLOCK EXACT: fix (d,d\',e,e\') to the winner and enumerate all 62^6 = '
                  '56,800,235,584 assignments of (a,a\',b,b\',c,c\') exactly',
            N == NAX ** 6, 'N = %d ; max = %d/120 ; argmax = %s ; wall-sum %.0f s'
            % (N, best, arg, tot))
    R.claim('AF2', 'CROSS-CHECK: incumbent (640) is inside the block and evaluates to 640/120',
            abs(m_inc) == 640, '|M5| = %d' % abs(m_inc))
    extra = {'fixed': {'pos': [6, 7, 8, 9], 'values': [WIN[6], WIN[7], WIN[8], WIN[9]]},
             'N': N, 'max': best, 'argmax': arg, 'seconds_sum': tot,
             'improved_over_640': bool(best > 640),
             'shards': [{'i': p['shard'], 'best': p['best'], 'seconds': p['seconds']}
                        for p in parts]}
    ok = R.finish(os.path.join(DATA, '45_e5_block6_exact.json'), extra)
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
