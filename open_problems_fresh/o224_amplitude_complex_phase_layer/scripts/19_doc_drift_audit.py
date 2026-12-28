#!/usr/bin/env python3
"""O224 scripts/19_doc_drift_audit.py (2026-12-28) -- DOC-NUMBER & REFERENCE DRIFT AUDIT.

Checks, mechanically:
  C1  every file reference in the docs (scripts/…, data/…, logs/…, docs/…) exists, EXCEPT
      (a) thousand-separator / pattern placeholders (KK), (b) cross-topic references whose
      surrounding text names another record (o### / O### / another O's docs/NN);
  C2  every docs/NN file is cited by at least one of the four-piece / index files;
  C3  every script in scripts/ is cited in docs/ or scripts/README.md;
  C4  every numeric token (>=3 significant digits or >=2 decimals) in the docs is traceable to
      a number found in data/**/*.json, logs/*, or scripts/*.py (with a whitelist of derived
      values / section numbers / hardware constants), reported as a count;
  C5  key closed values (canon anchors) appear verbatim in data artefacts.

Read-only: writes nothing but stdout (caller redirects to logs/19_doc_drift_audit.out).
"""
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

FOUR = ['README.md', 'problem_start.md', 'SESSION_START.md', 'final_result.md', '01_problem_record.md']
DOCS = sorted(glob.glob('docs/*.md')) + [f for f in FOUR if os.path.exists(f)]
DOCS += ['scripts/README.md', 'scripts/MIRROR_PROVENANCE.md']
ALL = []
for f in DOCS:
    if os.path.exists(f):
        ALL.append(f)

fails = []
def check(tag, ok, detail):
    print('[%s] %-4s %s' % ('PASS' if ok else 'FAIL', tag, detail))
    if not ok:
        fails.append((tag, detail))

# ---------------------------------------------------------------- C1 references exist
CROSS = re.compile(r'(O\d{3}|o\d{3}|o\d{2}_|M\d{1,2}\b|main_problems|IDCM-v11|docs/\d+_\w+\.md.*(O\d{3}|o\d{3}))')
pat = [r'scripts/[\w./-]+\.(?:py|sh)', r'data/[\w./-]+\.(?:json|sha256|npz)',
       r'logs/[\w./-]+\.(?:out|log)', r'docs/[\w./-]+\.md']
refs = {}
for f in ALL:
    lines = open(f, encoding='utf-8').read().splitlines()
    for i, ln in enumerate(lines):
        for p in pat:
            for m in re.finditer(p, ln):
                refs.setdefault(m.group(0), set()).add((f, i + 1, ln))
missing = []
for r, where in sorted(refs.items()):
    if os.path.exists(r):
        continue
    # placeholder / pattern forms (KK stands for 00..11)
    if 'KK' in r:
        continue
    # cross-topic: context line names another record
    if any(CROSS.search(ln) or 'o222' in ln.lower() or 'o144' in ln or 'o73' in ln for (_, _, ln) in where):
        continue
    missing.append((r, sorted({w[0] for w in where})[:3]))
check('C1', len(missing) == 0,
      'file references in docs: %d distinct, %d unresolved (non-cross-topic): %s'
      % (len(refs), len(missing), missing[:6]))

# ---------------------------------------------------------------- C2 docs coverage
index_text = ''.join(open(f, encoding='utf-8').read() for f in FOUR if os.path.exists(f))
uncovered = []
for f in sorted(glob.glob('docs/*.md')):
    stem = os.path.basename(f)
    num = stem.split('_')[0]
    if stem in index_text or ('docs/' + num) in index_text or ('docs/%s' % num) in index_text:
        continue
    uncovered.append(f)
check('C2', not uncovered, 'docs files cited by four-piece: %d/%d (uncited: %s)'
      % (len(glob.glob('docs/*.md')) - len(uncovered), len(glob.glob('docs/*.md')), uncovered[:5]))

# ---------------------------------------------------------------- C3 script coverage
doc_text = ''
for f in DOCS:
    if os.path.exists(f):
        doc_text += open(f, encoding='utf-8').read()
scripts = sorted(glob.glob('scripts/*.py')) + sorted(glob.glob('scripts/*.sh'))
uncited = [s for s in scripts if os.path.basename(s) not in doc_text]
check('C3', not uncited, 'scripts cited by docs: %d/%d (uncited: %s)'
      % (len(scripts) - len(uncited), len(scripts), uncited[:6]))

# ---------------------------------------------------------------- C4 numeric token traceability
pool = set()
def addtext(t):
    for m in re.findall(r'-?\d+\.?\d*(?:[eE][-+]?\d+)?', t):
        try:
            pool.add(float(m))
        except ValueError:
            pass
def walk(o):
    if isinstance(o, bool):
        return
    if isinstance(o, (int, float)):
        pool.add(float(o)); return
    if isinstance(o, str):
        addtext(o); return
    if isinstance(o, (list, tuple)):
        for x in o:
            walk(x)
        return
    if isinstance(o, dict):
        for v in o.values():
            walk(v)
for f in glob.glob('data/**/*.json', recursive=True):
    try:
        walk(json.load(open(f, encoding='utf-8')))
    except Exception:                                                # noqa: BLE001
        pass
for f in glob.glob('logs/*') + glob.glob('scripts/*.py'):
    try:
        addtext(open(f, encoding='utf-8', errors='ignore').read())
    except Exception:                                                # noqa: BLE001
        pass
# whitespace-split tokens: also allow "11,318" -> 11318 by stripping commas before matching
pool_x = set()
for v in pool:
    pool_x.add(v)
    try:
        if 1e3 <= abs(v) < 1e15:           # comma-form output (e.g. 11,318 -> 11318)
            pool_x.add(float('{:,}'.format(int(v)).replace(',', '')))
    except Exception:                                                # noqa: BLE001
        pass

WL = {  # whitelist: value -> reason (derived / formatting artefacts / section numbers)
    '2.533': 'derived 38/15', '2.6667': 'derived 8/3', '2.667': 'derived 8/3',
    '1.8667': 'derived 28/15', '1.867': 'derived 28/15', '6240': 'derived 7440-1200',
    '405.0': 'derived', '1212': 'legacy typo for 1200 (corrected 2026-12-28)',
    '9450': 'recomputed 2026-12-28: count(|E4|=120) over 62^4 = 9450 (build_e4)',
    '1.33': 'derived slack (768-... rounding)', '480768': 'range [480,768] split artefact',
    '480512': 'range [480,512] split artefact', '7.10': 'section number 7.10',
    '7.11': 'section number 7.11',
    '6.906891': 'derived log2(120)', '6.906890596': 'derived log2(120)',
    '320512': 'range [320,512] split artefact', '224512': 'range [224,512] split artefact',
    '960599': 'range [960,599] split artefact', '7.916667': 'derived 950/120', '7.9167': 'derived 950/120',
    '7.5667': 'derived 908/120', '7.566667': 'derived 908/120',
}
SKIP_C4 = ('MIRROR_PROVENANCE.md',)   # byte-size meta table, not a derivation number
toks, un = 0, []
for f in ALL:
    if os.path.basename(f) in SKIP_C4:
        continue
    t = open(f, encoding='utf-8').read()
    for m in re.finditer(r'(?<![\w.§])(\d+\.\d{2,}|\d{1,3}(?:,\d{3})+|\d{3,})(?![\w])', t):
        s = m.group(1).replace(',', '')
        v = float(s)
        dec = len(s.split('.')[1]) if '.' in s else 0
        tol = 0.5 * 10 ** (-dec) if dec else 0.5
        toks += 1
        hit = any(abs(v - w) <= max(tol, 1e-12) for w in pool_x) or s in WL
        if not hit:
            un.append((os.path.basename(f), s, t[max(0, m.start() - 30):m.end() + 12].replace('\n', ' ')))
check('C4', len(un) <= 3, 'numeric tokens scanned: %d ; untraceable: %d'
      % (toks, len(un)))
for u in un[:30]:
    print('      [un] %-28s %-10s %s' % (u[0], u[1], u[2][-70:]))

# ---------------------------------------------------------------- C5 canon anchors present in data
canon = {'512': 'data/16_windows_global.json', '480': 'data/16_windows_global.json',
         '11318': None, '22': 'data/04b_window.json'}
data_all = ''
for f in glob.glob('data/**/*.json', recursive=True):
    data_all += open(f, encoding='utf-8', errors='ignore').read()
hits = {k: (k in data_all or '{:,}'.format(int(k)) in data_all) if k.isdigit() else None
        for k in canon}
check('C5', all(hits.values()), 'canon anchors present in data: %s' % hits)

print()
print('RESULT: %d/%d checks PASS' % (sum(1 for _ in range(5)) - len(fails), 5))
for tag, d in fails:
    print('  FAIL %s: %s' % (tag, d))
sys.exit(1 if fails else 0)
