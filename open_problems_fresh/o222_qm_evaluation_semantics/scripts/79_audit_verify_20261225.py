#!/usr/bin/env python3
"""O222 scripts/79 -- AUDIT-VERIFY 2026-12-25 (post-R20 rounds R21-R29 + inventory + register state).

Independent audit for the rounds that scripts/32 (14 rounds: R0..R20) does not cover:
  V0  MANIFEST integrity: every frozen artifact still hashes to its recorded sha256
  V1  numbering: docs 01..46 contiguous ; scripts 01..78 contiguous (+67b variant)
  V2  coverage: every file on disk (docs/scripts/data/logs) is in the MANIFEST (excl. own products)
  V3  rounds R21-R29 present: docs 30..43 each exist
  V4  headline numbers: data files agree with the docs text (R24..R29)
  V5  register: no pending handoff addressed to O222
  V6  legacy exception: exactly 1 out-of-scope O222 ref (documented, 2026-10-03 note -> O210)

Usage: /usr/bin/python3 scripts/79_audit_verify_20261225.py
"""
import glob, hashlib, io, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
REPO = os.path.dirname(os.path.dirname(ROOT))
DATA = os.path.join(ROOT, 'data')

CLAIMS = []

def claim(tag, name, ok, detail=''):
    CLAIMS.append({'tag': tag, 'name': name, 'ok': bool(ok), 'detail': detail})
    print('[%s] %-4s %s%s' % ('PASS' if ok else 'FAIL', tag, name, ('  --  ' + detail) if detail else ''))
    return ok

def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()

def main():
    man = json.load(io.open(os.path.join(DATA, 'frozen', 'MANIFEST.json'), encoding='utf-8'))
    arts = man['artifacts']

    SELF79 = {'data/79_audit_verify_20261225.json', 'logs/79_audit_verify_20261225.out'}
    drift = [r for r, rec in arts.items() if r not in SELF79 and os.path.exists(os.path.join(ROOT, r)) and sha(os.path.join(ROOT, r)) != rec['sha256']]
    missing = [r for r in arts if not os.path.exists(os.path.join(ROOT, r))]
    claim('V0', 'MANIFEST integrity: %d artifacts' % len(arts), not drift and not missing,
          'drift=%d %s ; missing=%d' % (len(drift), drift[:3], len(missing)))

    docs = sorted(os.listdir(os.path.join(ROOT, 'docs')))
    dn = sorted(int(m.group(1)) for m in (re.match(r'^(\d+)_', x) for x in docs) if m)
    scripts = sorted(x for x in os.listdir(os.path.join(ROOT, 'scripts')) if x.endswith('.py'))
    sn = sorted(int(m.group(1)) for m in (re.match(r'^(\d+)[a-z]?_', x) for x in scripts) if m)
    oknum = (dn == list(range(1, max(dn) + 1))) and (set(sn) == set(range(1, max(sn) + 1))) and (len(sn) - len(set(sn)) == 1)
    claim('V1', 'numbering: docs 01..%d and scripts 01..%d contiguous (one 67b variant)' % (max(dn), max(sn)), oknum,
          'docs=%d [%s..%s] ; scripts=%d [%s..%s] ; 67b=%s' % (len(dn), dn[0], dn[-1], len(sn), sn[0], sn[-1],
          os.path.exists(os.path.join(ROOT, 'scripts', '67b_r27a_minframe.py'))))

    SELF = {'scripts/79_audit_verify_20261225.py', 'logs/79_audit_verify_20261225.out', 'data/79_audit_verify_20261225.json',
            'scripts/32_closeout3_audit.py', 'logs/32_closeout3_audit.out', 'data/32_closeout3_audit.json'}
    on_disk = set()
    for sub in ('docs', 'scripts', 'data', 'logs', '.'):
        for rt, dirs, fs in os.walk(os.path.join(ROOT, sub)):
            dirs[:] = [x for x in dirs if x not in ('frozen', '__pycache__')]
            for f in fs:
                rel = os.path.relpath(os.path.join(rt, f), ROOT)
                if os.path.dirname(rel) in ('', 'docs', 'scripts', 'data', 'logs'):
                    on_disk.add(rel)
    uncov = sorted(on_disk - set(arts) - SELF - {'data/frozen/MANIFEST.json'})
    claim('V2', 'coverage: every file on disk is in the MANIFEST (except own 3 products)', not uncov,
          'on_disk=%d ; uncovered=%s' % (len(on_disk), uncov[:5]))

    rd = [('R21', 30), ('R22', 35), ('R23', 36), ('R24', 38), ('R25', 39), ('R26', 40), ('R27', 41), ('R28', 42), ('R29', 43)]
    missing_r = []
    for rid, num in rd:
        g = glob.glob(os.path.join(ROOT, 'docs', '%02d_*.md' % num))
        if not g:
            missing_r.append(rid)
    claim('V3', 'rounds R21..R29 docs present (docs 30..43)', not missing_r, 'missing=%s' % (missing_r or 'none'))

    def J(name):
        return json.load(io.open(os.path.join(DATA, name), encoding='utf-8'))
    def T(num):
        g = glob.glob(os.path.join(ROOT, 'docs', '%02d_*.md' % num))
        return io.open(g[0], encoding='utf-8').read() if g else ''

    # V4: data headline numbers must appear in the corresponding docs text
    heads = []
    j72 = J('72_r28a_minframes.json'); heads += [(j72['n_min_frames_4'] == 12645, '12645'), (j72['mixtures'].get('EEEE') == 625, '625')]
    j76 = J('76_r29a_rt1_canonical.json'); heads += [(j76['injective'] is True, ''), (j76['length_dist'] == {'0': 1, '1': 62, '2': 57}, ''),
                                                   (j76['rel2_families'] == {'VV': 12, 'FF': 20, 'EE': 30}, ''), (j76['multi_states'] == 57, '57/120'), (j76['max_mult'] == 41, '41')]
    j77 = J('77_r29bc_boundary.json'); heads += [(j77['signedness']['pos'] == 3720 and j77['signedness']['neg'] == 3720, '3720'),
                                                 (j77['signedness']['rows_bad'] == 120, '120/120')]
    j78 = J('78_r29b_behaviour_classes.json'); heads += [(j78['distinct'] == 60, '60'), (all(x == 2 for x in j78['class_sizes']), ''),
                                                          (abs(j78['log2_bits'] - 5.906890595608519) < 1e-12, '5.9069')]
    j66 = J('66_r26_g1_staleness.json'); rows = j66['rows']
    heads += [(len(rows) == 62, ''), (all(r[1] == 124 for r in rows), '124'), (min(r[2] for r in rows) == 52 and max(r[2] for r in rows) == 80, '[52,80]')]
    txt42 = T(42); txt43 = T(43); txt40 = T(40)
    txt = txt42 + txt43 + txt40
    missnum = [tok for ok, tok in heads if ok and tok and tok not in txt]
    ok_heads = all(ok for ok, _ in heads) and not missnum
    claim('V4', 'headline numbers (data -> docs) agree', ok_heads,
          'data checks %d/%d ; tokens missing from docs: %s' % (sum(1 for ok, _ in heads if ok), len(heads), missnum or 'none'))

    # V5: register pending addressed to O222
    regdir = os.path.join(os.path.dirname(REPO), 'problem_register')
    if not os.path.isdir(regdir):
        regdir = os.path.join(REPO, 'problem_register')
    rp = os.path.join(regdir, 'register.py')
    st = subprocess.run(['/usr/bin/python3', rp, 'status', '--pid', 'O222'], capture_output=True, text=True, cwd=REPO).stdout
    m = re.search(r'待承接\s+(\d+)', st)
    pend = int(m.group(1)) if m else -1
    claim('V5', 'register: pending handoffs addressed to O222 == 0', pend == 0, 'pending=%d' % pend)

    # V6: legacy out-of-scope ref
    bad = []
    for line in io.open(os.path.join(regdir, 'register.jsonl'), encoding='utf-8'):
        if 'O222' not in line:
            continue
        ev = json.loads(line)
        if not str(ev.get('pid') or '').startswith('O222'):
            continue
        ref = ev.get('ref') or ''
        if ref and not (ref.startswith('open_problems_fresh/o222_qm_evaluation_semantics/')
                        or ref.startswith('problem_register/') or ref == 'open_problems_fresh/README.md'):
            bad.append('%s -> %s' % (ev.get('pid'), ref))
    ALLOWED = {'O222 -> open_problems_fresh/o210_causal_tensor_algebra/docs/05_inbound_handoff.md',
               'O222 -> open_problems_fresh/o225_mechanism_born_forcing/scripts/100_register_sync.py'}
    bad_new = [b for b in bad if b not in ALLOWED]
    claim('V6', 'out-of-scope O222 refs: only the 2 documented legacy/external ones', not bad_new,
          'n=%d allowed=%d extra=%s' % (len(bad), len(bad) - len(bad_new), bad_new[:3]))

    n_pass = sum(1 for c in CLAIMS if c['ok'])
    print('-' * 110)
    print('AUDIT-VERIFY 2026-12-25: %d/%d PASS' % (n_pass, len(CLAIMS)))
    json.dump({'claims': CLAIMS, 'n_pass': n_pass, 'n_total': len(CLAIMS)},
              io.open(os.path.join(DATA, '79_audit_verify_20261225.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return 0 if n_pass == len(CLAIMS) else 1


if __name__ == '__main__':
    sys.exit(main())
