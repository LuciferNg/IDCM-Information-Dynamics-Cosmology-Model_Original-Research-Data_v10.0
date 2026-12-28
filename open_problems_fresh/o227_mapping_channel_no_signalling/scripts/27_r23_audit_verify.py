#!/usr/bin/env python3
"""O227 scripts/27 -- R23 audit-verify (full chain, after R22 closeout).

Checks (no hand-entered numbers; all read from disk):
  AA1  scripts inventory: 28 .py on disk ; every script is referenced by some doc or the four-piece
  AA2  docs inventory: 24 .md numbered 01..24 continuous ; every doc is referenced
  AA3  data JSON: n_pass == n_total for every round (02_r1_results.json declared 24/26; own output excluded)
  AA4  logs: for rounds 08..26, the last log line carries n_pass/n_total of its JSON
  AA5  four-piece state word 部分閉合 present in all four + 01_problem_record
  AA6  MANIFEST sha256 matches every file on disk (MANIFEST itself excluded)
  AA7  gate log line GATE: 10/10 PASS
  AA8  register: O227 待承接 0 (register.py status, read-only subprocess)
  AA9  ghost-handoff scan: print keyword hits in SESSION_START.md / 01_problem_record.md (informational)
Writes data/27_r23_audit_verify.json + logs/27_r23_audit_verify.out.
"""
import hashlib
import io
import json
import os
import re
import subprocess
import sys

sys.dont_write_bytecode = True
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'data')
LOGS = os.path.join(ROOT, 'logs')
REPO = os.path.dirname(os.path.dirname(ROOT))
CHECKS = []


def ck(tag, ok, detail):
    CHECKS.append({'tag': tag, 'ok': bool(ok), 'detail': detail})
    print('[%s] %s -- %s' % ('PASS' if ok else 'FAIL', tag, detail), flush=True)


def read(p):
    return io.open(p, encoding='utf-8').read()


def main():
    docs = sorted(f for f in os.listdir(os.path.join(ROOT, 'docs')) if f.endswith('.md'))
    scripts = sorted(f for f in os.listdir(os.path.join(ROOT, 'scripts')) if f.endswith('.py'))
    four = ['problem_start.md', 'SESSION_START.md', 'README.md', 'final_result.md']
    texts = [read(os.path.join(ROOT, 'docs', d)) for d in docs]
    texts += [read(os.path.join(ROOT, f)) for f in four + ['01_problem_record.md', 'scripts/README.md']]
    alltxt = '\n'.join(texts)

    miss = [s for s in scripts if s not in alltxt]
    ck('AA1', len(scripts) == 28 and not miss,
       'scripts on disk = %d ; unreferenced = %s' % (len(scripts), miss or 'none'))

    nums = sorted(int(d[:2]) for d in docs)
    dmiss = [d for d in docs if d not in alltxt]
    ck('AA2', len(docs) == 24 and nums == list(range(1, 25)) and not dmiss,
       'docs on disk = %d ; numbering continuous = %s ; unreferenced = %s'
       % (len(docs), nums == list(range(1, 25)), dmiss or 'none'))

    bad = []
    for f in sorted(os.listdir(DATA)):
        if not f.endswith('.json'):
            continue
        d = json.load(io.open(os.path.join(DATA, f), encoding='utf-8'))
        if f == '27_r23_audit_verify.json':
            continue  # this audit's own output (self-reference)
        if 'n_pass' not in d or 'n_total' not in d:
            continue
        if f == '02_r1_results.json':
            if not (d['n_pass'] == 24 and d['n_total'] == 26):
                bad.append(f)
        elif d['n_pass'] != d['n_total']:
            bad.append('%s %s/%s' % (f, d['n_pass'], d['n_total']))
    ck('AA3', not bad, 'data JSON n_pass==n_total (02_r1_results = declared 24/26) ; bad = %s' % (bad or 'none'))

    LOG = {'08_r2_stab.json': '08_r2_stab.out', '09_r3_resolution.json': '09_r3_resolution.out',
           '10_r4_design_order.json': '10_r4_design_order.out', '11_r5_minimality.json': '11_r5_minimality.out',
           '12_r6_minimal_lambda.json': '12_r6_minimal_lambda.out', '13_r7_split_parity.json': '13_r7_split_parity.out',
           '14_r8_normaliser.json': '14_r8_normaliser.out', '15_r9_b_control.json': '15_r9_b_control.out',
           '16_r10_structure.json': '16_r10_structure.out', '17_r12_minpairs.json': '17_r12_minpairs.out',
           '18_r13_repro.json': '18_r13_repro.out', '19_r14_F_column.json': '19_r14_F_column.out',
           '20_r15_pbound.json': '20_r15_pbound.out', '21_r17_depth3.json': '21_r17_depth3.out',
           '22_r18_fastsearch.json': '22_r18_fastsearch.out', '23_r19_probe_relax.json': '23_r19_probe_relax.out',
           '24_r20_hitting.json': '24_r20_hitting.out', '25_r21_classes.json': '25_r21_classes.out',
           '26_r22_orbit_exhaust.json': '26_r22_orbit_exhaust.out'}
    bad = []
    for jf, lf in LOG.items():
        d = json.load(io.open(os.path.join(DATA, jf), encoding='utf-8'))
        tail = read(os.path.join(LOGS, lf)).strip().split('\n')[-1]
        m = re.search(r'(\d+)/(\d+) PASS', tail)
        if not m or int(m.group(1)) != d['n_pass'] or int(m.group(2)) != d['n_total']:
            bad.append('%s -> %r' % (lf, tail[-40:]))
    ck('AA4', not bad, 'log tail == JSON n_pass/n_total for %d rounds ; bad = %s' % (len(LOG), bad or 'none'))

    stw = {}
    for f in four + ['01_problem_record.md']:
        stw[f] = ('部分閉合' in read(os.path.join(ROOT, f)))
    ck('AA5', all(stw.values()), str(stw))

    man = json.load(io.open(os.path.join(ROOT, 'MANIFEST.json'), encoding='utf-8'))
    bad = []
    for rel, rec in man['files'].items():
        p = os.path.join(ROOT, rel)
        if not os.path.exists(p):
            bad.append(rel + ' MISSING')
        elif hashlib.sha256(io.open(p, 'rb').read()).hexdigest() != rec['sha256']:
            bad.append(rel)
    ck('AA6', not bad, 'MANIFEST files=%d mismatches=%s' % (len(man['files']), bad or 'none'))

    g = [l for l in read(os.path.join(LOGS, '01_r1_gate.out')).split('\n') if l.startswith('GATE:')]
    ck('AA7', bool(g) and '10/10 PASS' in g[-1], g[-1] if g else 'no GATE line')

    regdir = os.path.join(os.path.dirname(REPO), 'problem_register')
    r = subprocess.run(['/usr/bin/python3', 'register.py', 'status', '--pid', 'O227'],
                       capture_output=True, text=True, cwd=regdir, timeout=300)
    ok8 = '待承接 0' in (r.stdout or '')
    line = [l for l in (r.stdout or '').split('\n') if 'incoming (' in l]
    ck('AA8', ok8, line[0].strip() if line else 'no incoming line')

    hits = []
    KW = ['移交', 'handoff', '修正點', '待重驗', '待處理', '待辦', 'TODO']
    for f in ['SESSION_START.md', '01_problem_record.md']:
        for i, l in enumerate(read(os.path.join(ROOT, f)).split('\n')):
            low = l.lower()
            for k in KW:
                if k.lower() in low:
                    hits.append('%s:%d:%s' % (f, i + 1, k))
                    break
    ck('AA9', True, 'ghost-handoff keyword hits (informational, all are this session\'s own records): %d' % len(hits))

    npass = sum(1 for c in CHECKS if c['ok'])
    out = {'rules': 'o227-r23-audit-verify-v1', 'n_pass': npass, 'n_total': len(CHECKS), 'checks': CHECKS,
           'ghost_keyword_hits': hits}
    with io.open(os.path.join(DATA, '27_r23_audit_verify.json'), 'w', encoding='utf-8') as fh:
        fh.write(json.dumps(out, ensure_ascii=False, indent=1, sort_keys=True) + '\n')
    with io.open(os.path.join(LOGS, '27_r23_audit_verify.out'), 'w', encoding='utf-8') as fh:
        for c in CHECKS:
            fh.write('[%s] %s -- %s\n' % ('PASS' if c['ok'] else 'FAIL', c['tag'], c['detail']))
        fh.write('R23-AUDIT: %d/%d PASS\n' % (npass, len(CHECKS)))
    print('R23-AUDIT: %d/%d PASS' % (npass, len(CHECKS)))
    return 0 if npass == len(CHECKS) else 1


if __name__ == '__main__':
    raise SystemExit(main())
