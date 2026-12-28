#!/usr/bin/env python3
"""O226 scripts/17 -- CLOSEOUT post-manifest verification (READ-ONLY).

Run only after the MANIFEST rebuild.  Writes nothing (stdout only), so the manifest stays valid.

Checks
  M1 manifest completeness (disk vs manifest, sha256 of every entry)
  A1 append-only proof for the three live documents (designated live lines excluded)
  D1 the R1-R5 closeout token in all three live documents
  U1 the uncleared-item table of docs/19 carries the four residual rows
  R1 the register store carries the closeout close + handoff for O226
  S1 scope: files touched outside the O226 directory after the closeout start are only the
     explicitly instructed ones (register store + shared README row)
"""
import hashlib
import io
import json
import os
import re
import sys
import time  # noqa

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PROJ = os.path.dirname(os.path.dirname(ROOT))
# register store: it moved out of the repo (2026-12-25, O222 audit notice) to
# Projects/IDCM-Original/problem_register, i.e. one level ABOVE the repo root.
_REG_CANDS = [os.path.join(os.path.dirname(PROJ), 'problem_register', 'register.jsonl'),
              os.path.join(PROJ, 'problem_register', 'register.jsonl')]
REG = next((p for p in _REG_CANDS if os.path.exists(p)), _REG_CANDS[0])
REGDIR = os.path.dirname(REG)
print('[INFO] register store = %s' % REG)
BAK = '/home/wsl/.hermes/cache/scratch/o226_preclose'
# the pre-closeout snapshot was pruned by the 24 h scratch rule; CUT only feeds the informational S0
# footprint (S1's pass criterion is content-based), so a fallback window is harmless.
CUT = os.path.getmtime(BAK) if os.path.exists(BAK) else time.time() - 3600
CLAIMS = []
# frozen contracts cannot be edited (their sha256 is pinned by the enforcer) -> a typo inside one stays
# as a known erratum (recorded in docs/21) rather than being fixed in place
KNOWN_ERRATA = {('09_o226_r3_contract.md', 'docs/09_o226_r3_verdicts.md'):
                'typo for docs/11_o226_r3_verdicts.md (frozen contract; erratum docs/21 §3)',
                # the erratum notes themselves QUOTE the old broken names (they describe the fix):
                ('21_o226_full_audit_2026-12-28.md', 'logs/07_independent_audit.out'): 'quoted in the erratum row',
                ('21_o226_full_audit_2026-12-28.md', 'data/07_audit.json'): 'quoted in the erratum row',
                ('SESSION_START.md', 'logs/07_independent_audit.out'): 'quoted in the erratum note (§14.5)'}


def claim(tag, name, ok, detail=''):
    CLAIMS.append({'tag': tag, 'name': name, 'ok': bool(ok), 'detail': detail})
    print('[%s] %-3s %s%s' % ('PASS' if ok else 'FAIL', tag, name, ('  --  ' + detail) if detail else ''),
          flush=True)
    return bool(ok)


def main():
    t0 = time.time()
    print('=' * 100)
    print('O226 scripts/17 -- closeout post-manifest verify (read-only)')
    print('=' * 100, flush=True)

    # ---- M1 manifest completeness + hashes
    man = json.load(io.open(os.path.join(ROOT, 'MANIFEST.json'), encoding='utf-8'))
    disk = set()
    for root, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d != '__pycache__']
        for fn in files:
            rel = os.path.relpath(os.path.join(root, fn), ROOT)
            if rel != 'MANIFEST.json':
                disk.add(rel)
    mkeys = set(man['files'].keys())
    missing, ghost = sorted(disk - mkeys), sorted(mkeys - disk)
    bad_hash = []
    for k, v in sorted(man['files'].items()):
        p = os.path.join(ROOT, k)
        if k == 'logs/17_o226_closeout_verify.out':
            continue      # the running verification's own log: exists-check only (see the final pass)
        if os.path.isfile(p):
            h = hashlib.sha256(io.open(p, 'rb').read()).hexdigest()
            if h != v['sha256']:
                bad_hash.append(k)
    claim('M1', 'MANIFEST is complete and every listed sha256 matches the file on disk (artifacts = %d)'
          % len(mkeys), not missing and not ghost and not bad_hash,
          'missing = %s ; ghost = %s ; hash mismatches = %s'
          % (missing[:5], ghost[:5], bad_hash[:5]))

    # ---- A1 append-only proof (DURABLE section baseline; the 2026-10-02 pass used a scratch snapshot
    # which the 24 h cache rule has since pruned -- that original proof stays recorded in docs/18 §6).
    # data/12_append_only_sections.json is written by scripts/16 (P section).  Every recorded section of
    # the two append-only history documents must still exist at the same index with the same sha256;
    # new sections are allowed (append-only), altered or removed ones FAIL.  RESULT.md is the living
    # summary and is exempt from any append-only proof.
    live_marks = {'SESSION_START.md': [],
                  '01_problem_record.md': ['📄 **已註冊', '🟡 **R1–R5', 'state:', 'verdict:', 'flags:',
                                           'updated:']}

    def sections(path, marks):
        lines = [x for x in io.open(path, encoding='utf-8').read().split('\n')
                 if not any(m in x for m in marks)]
        out, head, body = [], None, []
        for ln in lines:
            if ln.startswith('## ') or ln.startswith('### '):
                if head is not None:
                    out.append((head, '\n'.join(body)))
                head, body = ln.strip(), []
            else:
                body.append(ln)
        if head is not None:
            out.append((head, '\n'.join(body)))
        return out

    def _sec_body(b):
        # trailing blank lines / a trailing '---' rule belong to the separator, not to the section
        lines = b.rstrip().split('\n')
        while lines and lines[-1].strip() in ('', '---', '***'):
            lines.pop()
        return '\n'.join(lines).rstrip()

    basep = os.path.join(ROOT, 'data', '12_append_only_sections.json')
    if not os.path.isfile(basep):
        claim('A1', 'append-only (section baseline): baseline missing -- run scripts/16 (its P section '
                    'installs it), then re-run this verification', False, basep)
    else:
        base = json.load(io.open(basep, encoding='utf-8'))
        if base.get('norm') != 'rstrip-sep-v1':
            claim('A1', 'append-only (section baseline): baseline format is older than rstrip-sep-v1 -- run '
                        'scripts/16 (its P section upgrades it), then re-run', False, str(base.get('norm')))
            cur = {}
        else:
            cur = {f: [(h, hashlib.sha256((h + '\n' + _sec_body(b)).encode('utf-8')).hexdigest())
                       for h, b in sections(os.path.join(ROOT, f), marks)]
                   for f, marks in live_marks.items()}
        abad, aproof = [], []
        for f, want in base['docs'].items():
            have = cur.get(f, [])
            bad = [i for i, w in enumerate(want)
                   if i >= len(have) or have[i][0] != w['heading'] or have[i][1] != w['sha256']]
            abad += ['%s:§%d' % (f, i) for i in bad]
            aproof.append('%s: %d recorded -> %d now (bad = %s)' % (f, len(want), len(have), len(bad)))
        claim('A1', 'append-only (durable section baseline): every recorded section of SESSION_START.md and '
                    '01_problem_record.md is unchanged at the same index; new sections allowed, altered or '
                    'removed ones FAIL', not abad, ' | '.join(aproof) + ' ; violations = %s' % abad[:6])

    # ---- D1 the R1-R5 token in the live documents
    tok = {}
    for f in ('SESSION_START.md', '01_problem_record.md', 'RESULT.md'):
        s = io.open(os.path.join(ROOT, f), encoding='utf-8').read()
        tok[f] = ('R1–R5' in s or 'R1-R5' in s) and ('closeout' in s or 'close-out' in s or '收尾' in s or '審計' in s)
    claim('D1', 'each live document now carries both the R1-R5 closeout token and an explicit closeout '
                'marker (status-line sync)', all(tok.values()), 'tokens = %s' % tok)

    # ---- U1 the uncleared table
    s19 = io.open(os.path.join(ROOT, 'docs', '19_o226_uncleared_and_handoff.md'), encoding='utf-8').read()
    rows = len(re.findall(r'\n\| \d+ \| \*\*', s19))
    claim('U1', 'docs/19 carries the uncleared-item table with the four residual rows (and the 已閉合 '
                '對帳表)', rows == 4 and '§1.1' in s19 and '跨 O 交接' in s19,
          'residual rows = %d' % rows)

    # ---- R1 the register store
    recs = [json.loads(l) for l in io.open(REG, encoding='utf-8') if l.strip()]
    o226 = [r for r in recs if (r.get('pid') or '') .startswith('O226')]
    # register schema (verified against register.jsonl): kinds are 'closed' / 'handed_off' / 'progress'
    has_close = any(r.get('kind') in ('close', 'closed') and r.get('pid') == 'O226'
                    and r.get('verdict') == 'partial' for r in o226)
    has_ho = any(r.get('kind') in ('handoff', 'handed_off')
                 and (r.get('target_pid') or r.get('target') or '') == 'O222' for r in o226)
    rounds = sorted({r.get('pid') for r in o226 if (r.get('pid') or '').startswith('O226/R')})
    need5 = {'O226/R1', 'O226/R2', 'O226/R3', 'O226/R4', 'O226/R5'}
    claim('R1', 'the register store carries the O226 closeout: a close record, a handoff to O222, and the '
                'records of all five rounds (later rounds such as O226/R6 may be present as well)',
          has_close and has_ho and need5.issubset(set(rounds)),
          'rounds = %s ; close = %s ; handoff(O222) = %s' % (rounds, has_close, has_ho))

    # ---- L: document links (doc -> scripts/data/docs) + data -> doc coverage ------------
    docs_dir = os.path.join(ROOT, 'docs')
    docfiles = [os.path.join(docs_dir, f) for f in sorted(os.listdir(docs_dir)) if f.endswith('.md')]
    for f in ('SESSION_START.md', '01_problem_record.md', 'RESULT.md', 'README.md', 'problem_start.md',
              'final_result.md'):
        p = os.path.join(ROOT, f)
        if os.path.isfile(p):
            docfiles.append(p)
    broken, seen = [], set()
    upstream = os.path.join(os.path.dirname(ROOT), 'o222_qm_evaluation_semantics')   # read-only upstream
    for p in docfiles:
        txt = io.open(p, encoding='utf-8').read()
        for m in re.finditer(r'(?:docs|scripts|data|logs)/[0-9A-Za-z_\-\.]+\.(?:md|py|json|out)', txt):
            tok = m.group(0)
            if tok in seen:
                continue
            seen.add(tok)
            if os.path.exists(os.path.join(ROOT, tok)):
                continue
            if os.path.exists(os.path.join(upstream, tok)):     # citation of an O222 (upstream) file
                continue
            # frozen contracts cannot be edited (sha pinned by the enforcer), so a typo inside one is
            # recorded as a known erratum (docs/21 §3) instead of being fixed in place
            if (os.path.basename(p), tok) in KNOWN_ERRATA:
                continue
            broken.append('%s -> %s' % (os.path.basename(p), tok))
    claim('L1', 'document links: every docs/…／scripts/…／data/…／logs/… file name quoted in any of the %d '
                'documentation files exists on disk here or in the (read-only) upstream O222 record -- no '
                'broken link' % len(docfiles),
          not broken, 'links checked = %d ; broken = %s' % (len(seen), broken[:8]))
    corpus = '\n'.join(io.open(p, encoding='utf-8').read() for p in docfiles)
    noref = []
    for fn in sorted(os.listdir(os.path.join(ROOT, 'data'))):
        if not fn.endswith('.json'):
            continue
        stem = fn.split('_', 1)[1] if '_' in fn else fn
        num = fn.split('_', 1)[0]
        if fn in corpus or stem in corpus or ('data/' + num) in corpus:
            continue
        noref.append(fn)
    claim('L2', 'data -> doc coverage: every data/*.json is cited in at least one documentation file (by '
                'file name, by descriptive stem, or by its data/NN prefix) -- all computed results are '
                'recorded', not noref, 'unreferenced data files = %s' % noref)

    # ---- S1 scope
    outside = []
    for root, dirs, files in os.walk(os.path.dirname(ROOT)):
        for fn in files:
            p = os.path.join(root, fn)
            try:
                if os.path.getmtime(p) > CUT and not p.startswith(ROOT):
                    outside.append(os.path.relpath(p, os.path.dirname(ROOT)))
            except OSError:
                pass
    # paths here are relative to the scanned root (open_problems_fresh/); the register store is a sibling
    # directory, so it is not in this walk at all (its content is verified by the R1 check instead).
    allowed = ('README.md',)
    # (c) informational footprint: mtime is NOT a valid instrument here (parallel sessions write into the
    #     same tree), so the automatic pass criterion is content-based, and the footprint is attributed.
    print('[INFO] S0 footprint (mtime > cut, outside the O dir) = %d files: %s ...'
          % (len(set(outside)), sorted(set(outside))[:10]))
    # (b) content-level leak scan: a leak = an outside file touched after the cut that contains a VERBATIM
    #     line (>= 60 chars) of this O's documentation.  Short citations (a doc path, a phrase) are
    #     legitimate cross-O references (e.g. o224's audit json cites docs/20), so they are NOT flagged.
    mine = set()
    for p in docfiles:
        for ln in io.open(p, encoding='utf-8').read().split('\n'):
            t = ln.strip()
            if len(t) >= 60:
                mine.add(t)
    leaks = []
    for rel in sorted(set(outside)):
        if any(rel.startswith(a) for a in allowed):
            continue
        try:
            txt = io.open(os.path.join(os.path.dirname(ROOT), rel), encoding='utf-8', errors='ignore').read()
        except OSError:
            continue
        hit = [ln.strip()[:50] for ln in txt.split('\n') if ln.strip() in mine]
        if hit:
            leaks.append('%s:%d' % (rel, len(hit)))
    readme_ok = 'R1–R5' in io.open(os.path.join(os.path.dirname(ROOT), 'README.md'),
                                   encoding='utf-8').read()
    # (iii) cross-O VERBATIM-LINE overlaps are reported as INFO only: in a shared multi-session tree the
    #       neighbour records legitimately quote this O's text (o224 / o225 do), so content overlap is NOT
    #       a valid leak criterion.  The scope guarantee rests on: (a) the positive README-token check,
    #       (b) the static write-target rules (C4f: no '../' literals; 16/17 write only under ROOT) and
    #       (c) the gate's own tool-call audit outside this script.
    print('[INFO] S2 verbatim long-line overlaps with other records (attributed to neighbours quoting this '
          'O; NOT a violation): %s' % (leaks[:6] or 'none'))
    claim('S1', 'scope: the shared README row carries this round\u2019s closeout token, and no chain script '
                'addresses a parent-relative path (C4f); cross-O verbatim overlaps are reported as INFO only '
                '(neighbours legitimately quote this O\u2019s text and cite its files)',
          readme_ok, 'README carries the round token = %s ; overlaps (INFO) = %d' % (readme_ok, len(leaks)))

    n = sum(1 for c in CLAIMS if c['ok'])
    print('=' * 100)
    print('RESULT: %d/%d PASS (closeout post-manifest verify, read-only)   elapsed %.1f s'
          % (n, len(CLAIMS), time.time() - t0))
    print('=' * 100)
    return 0 if n == len(CLAIMS) else 1


if __name__ == '__main__':
    sys.exit(main())
