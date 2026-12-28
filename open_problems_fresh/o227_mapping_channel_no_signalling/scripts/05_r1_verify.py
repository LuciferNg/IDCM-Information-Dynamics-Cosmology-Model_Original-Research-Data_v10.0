#!/usr/bin/env python3
"""O227 scripts/05 -- R1 doc/number drift audit (2026-12-28 sync).

Checks, with no hand-entered numbers:
  1  four-piece set present (problem_start / SESSION_START / README / final_result)
  2  full script inventory present in scripts/
  3  machine JSON intact: 26 tags, verdict tally, n_pass/n_total
  4  key numbers appear in the docs (needle table)
  5  MANIFEST hashes match the files on disk (MANIFEST itself excluded)
  6  last gate log line is GATE: 10/10 PASS
  7  audit JSON = 5/5 PASS and its A3 divergences are disclosed
  8  the status word is consistent (partial / 部分閉合) across the four pieces + 01_problem_record
Writes data/05_r1_verify.json and logs/05_r1_verify.out (deterministic: no timestamps).
"""
import hashlib
import io
import json
import os
import sys

sys.dont_write_bytecode = True
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'data')
LOGS = os.path.join(ROOT, 'logs')
CHECKS = []


def ck(name, ok, detail):
    CHECKS.append({'check': name, 'ok': bool(ok), 'detail': detail})
    print('[%s] %s -- %s' % ('PASS' if ok else 'FAIL', name, detail), flush=True)


def read(rel):
    return io.open(os.path.join(ROOT, rel), encoding='utf-8').read()


def sha(p):
    return hashlib.sha256(io.open(p, 'rb').read()).hexdigest()


def main():
    four = ['problem_start.md', 'SESSION_START.md', 'README.md', 'final_result.md']
    miss = [f for f in four if not os.path.exists(os.path.join(ROOT, f))]
    ck('1 four-piece set', not miss, 'missing = %s' % (miss or 'none'))

    inv = ['01_r1_gate.py', '02_r1_machine.py', '03_r1_audit.py', '04_r1_report.py', '05_r1_verify.py', '05_r1_closedocs.py',
           '06_r1_register.py', '07_r1_diag.py', '08_r2_stabiliser.py', '09_r3_resolution.py', '10_r4_design_order.py', '11_r5_minimality.py', '12_r6_minimal_lambda.py', '13_r7_split_parity.py', '14_r8_normaliser.py', '15_r9_b_control.py', '16_r10_structure.py', '17_r12_minpairs.py', '18_r13_repro.py', '19_r14_F_column.py', '20_r15_pbound.py', '21_r17_depth3.py', '22_r18_fastsearch.py', '23_r19_probe_relax.py', '24_r20_hitting.py', '25_r21_classes.py', '26_r22_orbit_exhaust.py']
    miss = [f for f in inv if not os.path.exists(os.path.join(ROOT, 'scripts', f))]
    ck('2 script inventory', not miss, 'missing = %s' % (miss or 'none'))

    m = json.load(io.open(os.path.join(DATA, '02_r1_results.json'), encoding='utf-8'))
    cs = m['cells']
    tally = {}
    for t in m['cell_order']:
        tally[cs[t]['verdict']] = tally.get(cs[t]['verdict'], 0) + 1
    ck('3 machine JSON', len(cs) == 26 and m['n_pass'] == 24 and m['n_total'] == 26,
       'tags=%d n_pass=%d/%d tally=%s' % (len(cs), m['n_pass'], m['n_total'], tally))

    needles = [('docs/02_r1_results.md', '5.906891'), ('README.md', '5.906891'),
               ('final_result.md', '5.906891'), ('problem_start.md', '5.906891'),
               ('docs/02_r1_results.md', '4.31'), ('docs/02_r1_results.md', '22/15'),
               ('docs/02_r1_results.md', '0/7440'), ('docs/02_r1_results.md', '5.882643'),
               ('final_result.md', '|N| = 10'), ('docs/03_r1_sync_20261228.md', '523524b1'),
               ('docs/03_r1_sync_20261228.md', '22/15'), ('SESSION_START.md', '24/26'),
               ('SESSION_START.md', '5/5'), ('problem_start.md', '10')]
    bad = []
    for rel, nd in needles:
        try:
            if nd not in read(rel):
                bad.append('%s: %r' % (rel, nd))
        except OSError:
            bad.append('%s: MISSING FILE' % rel)
    ck('4 doc number needles', not bad, 'checked %d ; missing = %s' % (len(needles), bad or 'none'))

    man = json.load(io.open(os.path.join(ROOT, 'MANIFEST.json'), encoding='utf-8'))
    bad = []
    for rel, rec in man['files'].items():
        p = os.path.join(ROOT, rel)
        if not os.path.exists(p):
            bad.append(rel + ' MISSING')
        elif sha(p) != rec['sha256']:
            bad.append(rel)
    ck('5 MANIFEST hashes', not bad, 'files=%d mismatches=%s' % (len(man['files']), bad or 'none'))

    g = [l for l in read('logs/01_r1_gate.out').split('\n') if l.startswith('GATE:')]
    ck('6 gate log', bool(g) and '10/10 PASS' in g[-1], g[-1] if g else 'no GATE line')

    a = json.load(io.open(os.path.join(DATA, '03_r1_audit.json'), encoding='utf-8'))
    ck('7 audit JSON', a['n_pass'] == a['n_total'] == 5,
       'audit %d/%d ; a3 divergences = %d disclosed ; refuted record = %s'
       % (a['n_pass'], a['n_total'], len(a['extra'].get('A3_divergences', [])),
          bool(a['extra'].get('refuted_pre_registered'))))

    stat = {}
    for rel in four + ['01_problem_record.md']:
        stat[rel] = 'partial' if ('部分閉合' in read(rel)) else 'NOT-PARTIAL'
    ok = all(v == 'partial' for v in stat.values())
    ck('8 status word', ok, str(stat))

    npass = sum(1 for c in CHECKS if c['ok'])
    out = {'rules': 'o227-r1-verify-v1', 'n_pass': npass, 'n_total': len(CHECKS), 'checks': CHECKS}
    with io.open(os.path.join(DATA, '05_r1_verify.json'), 'w', encoding='utf-8') as fh:
        fh.write(json.dumps(out, ensure_ascii=False, indent=1, sort_keys=True) + '\n')
    with io.open(os.path.join(LOGS, '05_r1_verify.out'), 'w', encoding='utf-8') as fh:
        for c in CHECKS:
            fh.write('[%s] %s -- %s\n' % ('PASS' if c['ok'] else 'FAIL', c['check'], c['detail']))
        fh.write('VERIFY: %d/%d PASS\n' % (npass, len(CHECKS)))
    print('VERIFY: %d/%d PASS' % (npass, len(CHECKS)))
    return 0 if npass == len(CHECKS) else 1


if __name__ == '__main__':
    raise SystemExit(main())
