#!/usr/bin/env python3
"""O227 scripts/18 -- R13: reproducibility audit of the R2-R12 scripts.

For every round script (08..17) re-run it in a subprocess and compare the sha256 of its data/ and
logs/ artefacts before vs after.  Predicates:
  Q1  every script exits 0
  Q2  every data/*.json and logs/*.out artefact is byte-identical after the re-run (deterministic)
  Q3  the printed terminal line matches the n_pass/n_total recorded in its JSON
Writes data/18_r13_repro.json + logs/18_r13_repro.out (its own artefacts excluded from the check).
"""
import hashlib
import io
import json
import os
import subprocess
import sys

sys.dont_write_bytecode = True
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, 'scripts')
PY = '/usr/bin/python3'
CLAIMS = []

SCRIPTS = ['08_r2_stabiliser.py', '09_r3_resolution.py', '10_r4_design_order.py', '11_r5_minimality.py',
           '12_r6_minimal_lambda.py', '13_r7_split_parity.py', '14_r8_normaliser.py', '15_r9_b_control.py',
           '16_r10_structure.py', '17_r12_minpairs.py']


def ck(tag, ok, detail):
    CLAIMS.append({'tag': tag, 'ok': bool(ok), 'detail': detail})
    print('[%s] %s -- %s' % ('PASS' if ok else 'FAIL', tag, detail), flush=True)


def sha(p):
    return hashlib.sha256(io.open(p, 'rb').read()).hexdigest()


def main():
    before = {}
    for f in sorted(os.listdir(os.path.join(ROOT, 'data'))):
        before['data/' + f] = sha(os.path.join(ROOT, 'data', f))
    for f in sorted(os.listdir(os.path.join(ROOT, 'logs'))):
        before['logs/' + f] = sha(os.path.join(ROOT, 'logs', f))

    rc = {}
    for s in SCRIPTS:
        r = subprocess.run([PY, '-u', os.path.join(SCRIPT, s)], capture_output=True, text=True, cwd=ROOT)
        rc[s] = r.returncode
    ck('Q1', all(v == 0 for v in rc.values()), 'exit codes: %s' % rc)

    after = {}
    for f in sorted(os.listdir(os.path.join(ROOT, 'data'))):
        after['data/' + f] = sha(os.path.join(ROOT, 'data', f))
    for f in sorted(os.listdir(os.path.join(ROOT, 'logs'))):
        after['logs/' + f] = sha(os.path.join(ROOT, 'logs', f))
    own = {'data/18_r13_repro.json', 'logs/18_r13_repro.out'}
    diffs = sorted(k for k in before if k in after and before[k] != after[k] and k not in own)
    newf = sorted(set(after) - set(before) - own)
    ck('Q2', not diffs and not newf,
       'artefacts compared = %d ; changed = %s ; new = %s' % (len(before), diffs, newf))

    # Q3: terminal PASS line of each log matches its json n_pass/n_total
    LOG = {'08_r2_stabiliser.py': '08_r2_stab.out', '09_r3_resolution.py': '09_r3_resolution.out',
           '10_r4_design_order.py': '10_r4_design_order.out', '11_r5_minimality.py': '11_r5_minimality.out',
           '12_r6_minimal_lambda.py': '12_r6_minimal_lambda.out',
           '13_r7_split_parity.py': '13_r7_split_parity.out', '14_r8_normaliser.py': '14_r8_normaliser.out',
           '15_r9_b_control.py': '15_r9_b_control.out', '16_r10_structure.py': '16_r10_structure.out',
           '17_r12_minpairs.py': '17_r12_minpairs.out'}
    DATA = {'08_r2_stabiliser.py': '08_r2_stab.json', '09_r3_resolution.py': '09_r3_resolution.json',
            '10_r4_design_order.py': '10_r4_design_order.json', '11_r5_minimality.py': '11_r5_minimality.json',
            '12_r6_minimal_lambda.py': '12_r6_minimal_lambda.json',
            '13_r7_split_parity.py': '13_r7_split_parity.json',
            '14_r8_normaliser.py': '14_r8_normaliser.json', '15_r9_b_control.py': '15_r9_b_control.json',
            '16_r10_structure.py': '16_r10_structure.json', '17_r12_minpairs.py': '17_r12_minpairs.json'}
    bad = []
    for s in SCRIPTS:
        logs = os.path.join(ROOT, 'logs', LOG[s])
        last = io.open(logs, encoding='utf-8').read().strip().split('\n')[-1]
        d = json.load(io.open(os.path.join(ROOT, 'data', DATA[s]), encoding='utf-8'))
        want = '%d/%d PASS' % (d['n_pass'], d['n_total'])
        if want not in last:
            bad.append((s, last, want))
    ck('Q3', not bad, 'terminal PASS line vs json n_pass/n_total: %s' % (bad if bad else 'all match'))

    out = {'rules': 'o227-r13-repro-v1', 'claims': CLAIMS,
           'n_pass': sum(1 for c in CLAIMS if c['ok']), 'n_total': len(CLAIMS),
           'values': {'scripts': SCRIPTS, 'exit_codes': rc, 'diffs': diffs, 'new': newf}}
    with io.open(os.path.join(ROOT, 'data', '18_r13_repro.json'), 'w', encoding='utf-8') as fh:
        fh.write(json.dumps(out, ensure_ascii=False, indent=1, sort_keys=True) + '\n')
    with io.open(os.path.join(ROOT, 'logs', '18_r13_repro.out'), 'w', encoding='utf-8') as fh:
        for c in CLAIMS:
            fh.write('[%s] %s -- %s\n' % ('PASS' if c['ok'] else 'FAIL', c['tag'], c['detail']))
        fh.write('R13-REPRO: %d/%d PASS\n' % (out['n_pass'], out['n_total']))
    print('R13-REPRO: %d/%d PASS' % (out['n_pass'], out['n_total']))
    return 0 if out['n_pass'] == out['n_total'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
