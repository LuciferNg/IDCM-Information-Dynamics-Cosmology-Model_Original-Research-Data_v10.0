#!/usr/bin/env python3
"""O222 scripts/93 -- FINAL audit-verify 2026-12-28 (post R30..R57)."""
import glob, hashlib, io, json, os, re, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
REPO = os.path.dirname(os.path.dirname(ROOT)); DATA = os.path.join(ROOT, 'data')
CLAIMS = []
def claim(tag, name, ok, detail=''):
    CLAIMS.append({'tag': tag, 'name': name, 'ok': bool(ok), 'detail': detail})
    print('[%s] %-4s %s%s' % ('PASS' if ok else 'FAIL', tag, name, ('  --  ' + detail) if detail else ''))
def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()
def J(n):
    return json.load(io.open(os.path.join(DATA, n), encoding='utf-8'))
def T(n):
    g = glob.glob(os.path.join(ROOT, 'docs', '%02d_*.md' % n))
    return io.open(g[0], encoding='utf-8').read() if g else ''
man = json.load(io.open(os.path.join(DATA, 'frozen', 'MANIFEST.json'), encoding='utf-8'))
arts = man['artifacts']
drift = [r for r, rec in arts.items() if os.path.exists(os.path.join(ROOT, r)) and sha(os.path.join(ROOT, r)) != rec['sha256']]
missing = [r for r in arts if not os.path.exists(os.path.join(ROOT, r))]
claim('V0', 'MANIFEST integrity (%d artifacts)' % len(arts), not drift and not missing, 'drift=%d missing=%d' % (len(drift), len(missing)))
docs = sorted(os.listdir(os.path.join(ROOT, 'docs')))
dn = sorted(int(m.group(1)) for m in (re.match(r'^(\d+)_', x) for x in docs) if m)
scripts = sorted(x for x in os.listdir(os.path.join(ROOT, 'scripts')) if x.endswith('.py'))
sn = sorted(int(m.group(1)) for m in (re.match(r'^(\d+)[a-z]?_', x) for x in scripts) if m)
oknum = (dn == list(range(1, max(dn) + 1))) and (set(sn) == set(range(1, max(sn) + 1))) and (len(sn) - len(set(sn)) == 1)
claim('V1', 'numbering docs 01..%d / scripts 01..%d contiguous (one 67b)' % (max(dn), max(sn)), oknum,
      'docs=%d scripts=%d' % (len(dn), len(sn)))
SELF = {'scripts/93_final_audit_20261228.py', 'logs/93_final_audit_20261228.out', 'data/93_final_audit_20261228.json',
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
claim('V2', 'coverage: every disk file in MANIFEST', not uncov, 'on_disk=%d uncovered=%s' % (len(on_disk), uncov[:5]))
need = [47, 48, 50, 51, 52, 53, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 71, 72, 73, 74, 75, 76, 77, 78]
missR = [n for n in need if not glob.glob(os.path.join(ROOT, 'docs', '%02d_*.md' % n))]
claim('V3', 'R30..R57 round docs present (docs 47..78)', not missR, 'missing=%s' % (missR or 'none'))
heads = []
j = J('80_r30_q5c_closed_form.json'); heads += [(j['n_pass'] == 5, j['E_bottleneck_closed'][:20])]
j = J('81_r32_g2c_bound.json'); heads += [(j['n_pass'] == 4, j['S'][:18]), (j['n_max_1'] == 790, '790'), (j['n_max_44'] == 29, '29')]
j = J('82_r35_random_order_kinetics.json'); heads += [(j['dist']['42'] == 188, '188'), (j['n_random'] == 300, '300')]
j = J('83_r36_random_order_3000.json'); heads += [(j['dist']['42'] == 1925, '1925'), (j['min'] == 42, '')]
j = J('84_r37_c42_proof.json'); heads += [(j['n_pass'] == 9, '9/9'), (str(j['lim']) == '87/2', '87/2')]
j = J('85_r38_vsign_gram_test.json'); heads += [(abs(j['agree'] - 0.7502601456815817) < 1e-12, '0.7503')]
j = J('86_r39_vside_candidates.json'); heads += [(abs(j['galois_conj']['agree'] - 0.4302809573361082) < 1e-12, '0.4303')]
j = J('87_r40_twist_localisation.json'); heads += [(j['nonedge_block_mismatch'] == 0, '1024')]
j = J('88_r41_edge_block_isomorphism.json'); heads += [(j['edge_block_isomorphic'] is False, 'False')]
j = J('89_r42_dual_edge.json'); heads += [(j['mismatch'] == 582, '582')]
j = J('90_r43_zero_vs_strict.json'); heads += [(j['zeros'] == 600, '600'), (j['strict_flips'] == 190, '190'), (abs(j['rate_nonzero'] - 0.9414303329223181) < 1e-12, '0.9414')]
j = J('91_r44_dual_decomposition.json'); heads += [(j['dual_zeros'] == 184, '184'), (j['dual_strict'] == 398, '398')]
j = J('92_r47_counterfactual_control.json'); heads += [(j['diff'] == 250400, '250400'), (abs(j['frac'] - 0.5428373222337842) < 1e-12, '0.5428')]
txt = ''.join(T(n) for n in (48, 51, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64, 67))
txtn = txt.replace(',', '')
missnum = [tok for ok, tok in heads if ok and tok and (tok not in txt and tok.replace(',', '') not in txtn)]
claim('V4', 'R30..R57 headline numbers data->docs', all(ok for ok, _ in heads) and not missnum,
      'checks=%d/%d missing_tokens=%s' % (sum(1 for ok, _ in heads if ok), len(heads), missnum or 'none'))
regdir = os.path.join(os.path.dirname(REPO), 'problem_register')
if not os.path.isdir(regdir):
    regdir = os.path.join(REPO, 'problem_register')
st = subprocess.run(['/usr/bin/python3', os.path.join(regdir, 'register.py'), 'status', '--pid', 'O222'], capture_output=True, text=True, cwd=REPO).stdout
m = re.search(r'待承接\s+(\d+)', st); pend = int(m.group(1)) if m else -1
claim('V5', 'register pending addressed to O222 == 0', pend == 0, 'pending=%d' % pend)
incom = [l for l in st.split('\n') if l.strip().startswith('<<')]
unans = [l[:60] for l in incom if ('已回應' not in l and '回執類' not in l and '終端' not in l)]
claim('V6', 'every incoming handoff addressed to O222 is answered/receipt-class', not unans, 'incoming=%d unans=%d %s' % (len(incom), len(unans), unans[:2]))
t54 = io.open(os.path.join(ROOT, 'docs', '54_script_doc_index.md'), encoding='utf-8').read()
nocov = [f for f in scripts if ('`' + f + '`') not in t54]
claim('V7', 'script<->doc index covers all %d scripts' % len(scripts), not nocov, 'uncovered=%s' % nocov[:5])
rows = [l.split() for l in st.split('\n') if l.startswith('v10.0/O222')]
bad = [r[0] for r in rows if (r[2] not in ('closed', 'negative')) and not (r[2] == '-' and r[1] == 'closed')]
claim('V8', 'all O222 pids verdict in {closed, negative}', not bad, 'n=%d bad=%s' % (len(rows), bad[:5]))
fp = io.open(os.path.join(ROOT, 'SESSION_START.md'), encoding='utf-8').read()
claim('V9', 'four-piece: SESSION_START records Session 48+', 'Session 48' in fp or 'Session 49' in fp, '')
n = sum(1 for c in CLAIMS if c['ok'])
print('-' * 80); print('FINAL AUDIT 2026-12-28: %d/%d PASS' % (n, len(CLAIMS)))
json.dump({'claims': CLAIMS, 'n_pass': n, 'n_total': len(CLAIMS)}, io.open(os.path.join(DATA, '93_final_audit_20261228.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
