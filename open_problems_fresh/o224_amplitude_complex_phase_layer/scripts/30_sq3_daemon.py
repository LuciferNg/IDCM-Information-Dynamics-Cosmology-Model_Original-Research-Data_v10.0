#!/usr/bin/env python3
"""O224 scripts/30_sq3_daemon.py — long-running SQ3 CP-SAT daemon (round 14, 2026-12-28).

Runs the gauge-reduced SQ3 minimisation (scripts/25: 599 BoolVars z, 960 XOR constraints,
objective sum(v) = K) in a LOOP with checkpointing, intended to be run as a systemd
user service for weeks/months.

Checkpoint: data/30_sq3_daemon_checkpoint.json  (atomic write)
Log:        logs/30_sq3_daemon.log

Loop:
  * chunk = CP-SAT solve with time_limit --chunk (default 14 days), num_workers --workers.
  * hint   = best witness bits from the checkpoint (if any).
  * constraint sum(v) >= lb  where lb = best bound proven in an earlier chunk (a valid
    consequence of the earlier dual bound; it only prunes values already excluded).
  * objective = minimise sum(v).
  * a CpSolverSolutionCallback records every improvement; a monitor thread writes the
    checkpoint (bound / objective / witness bits / wall / timestamp) every --save-every s.
  * if the chunk ends (time limit), the loop restarts from the checkpoint.
  * if bound == objective --> K* is proven; write "done": true and exit 0.

The checkpoint is the only state; a killed process can be resumed from it.
"""
import argparse
import hashlib
import importlib.util
import json
import os
import sys
import threading
import time

from ortools.sat.python import cp_model

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, 'data')
LOGS = os.path.join(ROOT, 'logs')
CKPT = os.path.join(DATA, '30_sq3_daemon_checkpoint.json')
LOG = os.path.join(LOGS, '30_sq3_daemon.log')

spec = importlib.util.spec_from_file_location('s25', os.path.join(HERE, '25_sq3_gauge_reduction.py'))
s25 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s25)


def log(msg):
    line = time.strftime('%Y-%m-%d %H:%M:%S') + ' ' + msg
    print(line, flush=True)
    try:
        with open(LOG, 'a', encoding='utf-8') as f:
            f.write(line + '\n')
    except Exception:                                                    # noqa: BLE001
        pass


def load_ckpt():
    if os.path.isfile(CKPT):
        try:
            return json.load(open(CKPT, encoding='utf-8'))
        except Exception:                                                # noqa: BLE001
            pass
    return {'bound': 0, 'objective': None, 'witness_z': None, 'chunks': 0}


def save_ckpt(ck):
    tmp = CKPT + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(ck, f, ensure_ascii=False, indent=1, sort_keys=True)
    os.replace(tmp, CKPT)


def reduced_system():
    """Return (red, rank, freep, null, zcol).  Same reduction as scripts/25."""
    eqs, N = s25.build_eqs()
    rows = [((1 << a) | (1 << b) | (1 << c) | (1 << d), r) for a, b, c, d, r in eqs]
    basis = {}
    for mm, r2 in rows:
        while mm:
            p = mm.bit_length() - 1
            if p in basis:
                bm, br = basis[p]
                mm ^= bm
                r2 ^= br
            else:
                basis[p] = (mm, r2)
                break
    pivots = sorted(basis.keys())
    freep = [c for c in range(N) if c not in basis]
    null = {}
    for f in freep:
        x = (1 << f)
        for p in pivots:
            if (x & (basis[p][0] ^ (1 << p))).bit_count() & 1:
                x |= (1 << p)
        null[f] = x
    Vp = {}
    for p in pivots:
        v = (1 << p)
        for f in freep:
            if (v >> f) & 1:
                v ^= null[f]
        Vp[p] = v
    zcol = [0] * N
    for i, p in enumerate(pivots):
        v = Vp[p]
        while v:
            lb = v & -v
            j = lb.bit_length() - 1
            zcol[j] |= (1 << i)
            v ^= lb
    red = [(zcol[a] ^ zcol[b] ^ zcol[c] ^ zcol[d], r) for a, b, c, d, r in eqs]
    return red, len(pivots), freep, null, zcol


def witness_z_from_bits(wb, zcol, freep, null, rank):
    x = 0
    for i, ch in enumerate(wb):
        if ch == '1':
            x |= (1 << i)
    for f in freep:
        if (x >> f) & 1:
            x ^= null[f]
    zpos = {}
    for j in range(len(zcol)):
        if zcol[j].bit_count() == 1:
            zpos[zcol[j].bit_length() - 1] = j
    assert len(zpos) == rank
    return ''.join('1' if (x >> zpos[i]) & 1 else '0' for i in range(rank))


class Rec(cp_model.CpSolverSolutionCallback):
    def __init__(self, z, M, state):
        super().__init__()
        self.z = z
        self.M = M
        self.state = state

    def on_solution_callback(self):
        try:
            obj = int(round(self.ObjectiveValue()))
            bnd = int(round(self.BestObjectiveBound()))
            bits = ''.join('1' if self.Value(v) else '0' for v in self.z)
            st = self.state
            st['objective'] = obj
            st['bound'] = max(int(st.get('bound') or 0), bnd)
            if st.get('best_obj') is None or obj < st['best_obj']:
                st['best_obj'] = obj
                st['best_z'] = bits
            st['last_solution_at'] = time.time()
            save_ckpt(st)
            log('solution obj=%d bound=%d wall=%.0f' % (obj, bnd, self.WallTime()))
        except Exception as exc:                                         # noqa: BLE001
            log('callback error: %r' % (exc,))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--chunk', type=int, default=14 * 86400)
    ap.add_argument('--workers', type=int, default=12)
    ap.add_argument('--save-every', type=int, default=300)
    ap.add_argument('--max-chunks', type=int, default=0, help='0 = unlimited')
    a = ap.parse_args()

    os.makedirs(LOGS, exist_ok=True)
    red, rank, freep, null, zcol = reduced_system()
    M = len(red)
    log('daemon start: rank=%d M=%d chunk=%ds workers=%d' % (rank, M, a.chunk, a.workers))

    if not os.path.isfile(CKPT):
        try:
            wb = json.load(open(os.path.join(DATA, '22_sq3_fixed_axis_search.json')))['argmax']['witness_bits']
            z0 = witness_z_from_bits(wb, zcol, freep, null, rank)
            with open(CKPT, 'w', encoding='utf-8') as f:
                json.dump({'bound': 71, 'objective': 80, 'best_obj': 80, 'best_z': z0, 'chunks': 0,
                           'init': 'seeded from docs/14 (bound 71, witness K=80)'}, f)
            log('checkpoint seeded (bound 71, witness 80)')
        except Exception as exc:                                         # noqa: BLE001
            log('seed skipped: %r' % (exc,))
    ck = load_ckpt()
    ck.setdefault('bound', 0)
    ck.setdefault('best_obj', None)
    ck.setdefault('best_z', None)
    ck.setdefault('chunks', 0)
    log('checkpoint loaded: %s' % json.dumps({k: v for k, v in ck.items() if k != 'best_z'}))

    while True:
        if ck.get('done'):
            log('already done'); return 0
        n_chunks = int(ck.get('chunks', 0)) + 1
        if a.max_chunks and n_chunks > a.max_chunks:
            log('max chunks reached'); return 0
        ck['chunks'] = n_chunks

        mdl = cp_model.CpModel()
        z = [mdl.NewBoolVar('z%d' % i) for i in range(rank)]
        one = mdl.NewBoolVar('one')
        mdl.Add(one == 1)
        v = [mdl.NewBoolVar('v%d' % i) for i in range(M)]
        for i, (m, r) in enumerate(red):
            lits = [z[j] for j in range(rank) if (m >> j) & 1] + [v[i]]
            if r == 1:
                mdl.AddBoolXOr(lits)
            else:
                mdl.AddBoolXOr(lits + [one])
        mdl.Minimize(sum(v))
        lb = int(ck.get('bound') or 0)
        if lb > 0:
            mdl.Add(sum(v) >= lb)          # valid: excludes only values already proved impossible
        if ck.get('best_z'):
            for i, ch in enumerate(ck['best_z']):
                mdl.AddHint(z[i], int(ch))

        sol = cp_model.CpSolver()
        sol.parameters.max_time_in_seconds = float(a.chunk)
        sol.parameters.num_workers = a.workers

        state = {'bound': ck.get('bound', 0), 'objective': ck.get('best_obj'),
                 'best_obj': ck.get('best_obj'), 'best_z': ck.get('best_z'),
                 'chunks': n_chunks, 'started_at': time.time(), 'pid': os.getpid()}
        rec = Rec(z, M, state)
        stop = threading.Event()

        def monitor():
            while not stop.wait(a.save_every):
                try:
                    bnd = int(round(sol.BestObjectiveBound()))
                    state['bound'] = max(int(state.get('bound') or 0), bnd)
                    state['last_check'] = time.time()
                    save_ckpt(state)
                except Exception:                                        # noqa: BLE001
                    pass

        th = threading.Thread(target=monitor, daemon=True)
        th.start()
        t0 = time.time()
        st = sol.Solve(mdl, rec)
        stop.set()
        th.join(timeout=5)
        wall = time.time() - t0
        status = sol.StatusName(st)
        try:
            bnd = int(round(sol.BestObjectiveBound()))
        except Exception:                                                # noqa: BLE001
            bnd = state.get('bound', 0)
        state['bound'] = max(int(state.get('bound') or 0), bnd)
        state['last_status'] = status
        state['last_wall'] = round(wall, 1)
        if st in (cp_model.OPTIMAL, cp_model.FEASIBLE):
            obj = int(round(sol.ObjectiveValue()))
            state['objective'] = obj
            if state.get('best_obj') is None or obj < state['best_obj']:
                state['best_obj'] = obj
                state['best_z'] = ''.join('1' if sol.Value(zz) else '0' for zz in z)
        save_ckpt(state)
        ck = state
        log('chunk %d done: status=%s bound=%s obj=%s wall=%.0f' %
            (n_chunks, status, state['bound'], state.get('objective'), wall))
        if state.get('best_obj') is not None and state['bound'] >= state['best_obj']:
            state['done'] = True
            state['done_at'] = time.time()
            save_ckpt(state)
            log('DONE: K* = %d (bound == objective)' % state['best_obj'])
            return 0
        time.sleep(5)


if __name__ == '__main__':
    sys.exit(main())
