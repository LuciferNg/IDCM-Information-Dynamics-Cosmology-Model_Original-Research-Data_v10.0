#!/usr/bin/env python3
"""
O14 — scripts/06: audit-verify 閘 (2026-12-26)
==============================================
檢查:
  A. 腳本齊全 (01–05)、parse OK、重跑 exit 0
  B. 文檔齊全 (docs/01, docs/02) + 錨字串
  C. 四件套現行狀態 (撤回 / 現行 3/60)
  D. claim↔撤回 掃描: 每個 0.042229 / φ-form 命中行都要有撤回語境
  E. 檔案清單 (scripts = 6, docs = 2)
Deterministic (無時間戳), exit 0 ⟺ 全 PASS
"""
import ast
import os
import subprocess
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SCRIPTS = [
    'scripts/01_omegab_direct_derive.py',
    'scripts/02_omegab_closure_verify.py',
    'scripts/03_full_verify.py',
    'scripts/04_independent_verify.py',
    'scripts/05_o169_handoff_reverify.py',
]
DOCS = ['docs/01_audit_verify_2026-12-26.md', 'docs/02_o169_ghost_handoff_2026-12-26.md']
PIECES = ['01_problem_record.md', 'SESSION_START.md', 'README.md', 'final_result.md']

passed = 0
failed = 0

def chk(name, cond, detail=""):
    global passed, failed
    if cond:
        passed += 1
        print(f"  ✅ {name}  {detail}")
    else:
        failed += 1
        print(f"  ❌ {name}  {detail}")

def read(p):
    fp = os.path.join(BASE, p)
    if not os.path.exists(fp):
        return ''
    return open(fp, encoding='utf-8').read()

print("=" * 78)
print("O14 scripts/06 — audit-verify gate (2026-12-26)")
print("=" * 78)

# ---------- A: scripts ----------
print("\n[A] 腳本齊全 + parse + 重跑")
chk("GA1 scripts 01–05 齊全", all(os.path.exists(os.path.join(BASE, s)) for s in SCRIPTS),
    f"({len(SCRIPTS)} 支)")
parses = True
for s in SCRIPTS:
    try:
        ast.parse(read(s))
    except Exception as e:
        parses = False
        print(f"    parse fail: {s}: {e}")
chk("GA2 全部 parse OK", parses)

allzero = True
for s in SCRIPTS:
    try:
        r = subprocess.run([sys.executable, os.path.join(BASE, s)],
                           capture_output=True, text=True, timeout=180, cwd=BASE)
        if r.returncode != 0:
            allzero = False
            print(f"    exit {r.returncode}: {s}")
    except Exception as e:
        allzero = False
        print(f"    run fail: {s}: {e}")
chk("GA3 全部重跑 exit 0", allzero)

# ---------- B: docs ----------
print("\n[B] docs 01/02 存在 + 錨")
chk("GB1 docs/01, docs/02 存在", all(os.path.exists(os.path.join(BASE, d)) for d in DOCS))
d2 = read(DOCS[1])
chk("GB2 docs/02 錨: 撤回 / 3/60 / 4.88 / 17.58 / 14.47",
    all(k in d2 for k in ('撤回', '3/60', '4.88', '17.58', '14.47')))
chk("GB3 docs/02 現行值錨: 16/3 / 3/19 / 1/45 / 6.2116e-10 / 41/60 / 19/60",
    all(k in d2 for k in ('16/3', '3/19', '1/45', '6.2116e-10', '41/60', '19/60')))
d1 = read(DOCS[0])
chk("GB4 docs/01 audit 錨: 37/37 / 36/36 / 21/21 / mtime",
    all(k in d1 for k in ('37/37', '36/36', '21/21', 'mtime')))

# ---------- C: 四件套 ----------
print("\n[C] 四件套現行狀態")
ss = read('SESSION_START.md')
rec = read('01_problem_record.md')
clo = read('03_omegab_direct_closure.md')
fin = read('final_result.md')
rdm = read('README.md')

chk("GC1 SESSION_START: 已重驗 [x] + O14 處理狀況",
    ('[x] 已重驗' in ss) and ('O14 處理狀況' in ss))
chk("GC2 01_problem_record: 撤回及更正節 + 3/60", ('撤回及更正' in rec) and ('3/60' in rec))
chk("GC3 03_omegab_direct_closure: 撤回註", '撤回註' in clo)
chk("GC4 final_result: 3/60 + 撤回", ('3/60' in fin) and ('撤回' in fin))
chk("GC5 README: 3/60 + 撤回", ('3/60' in rdm) and ('撤回' in rdm))
chk("GC6 四件套齊全", all(os.path.exists(os.path.join(BASE, p)) for p in PIECES))

# ---------- D: claim↔撤回 掃描 ----------
print("\n[D] claim↔撤回 掃描 (每命中行須有撤回語境)")
KEYS = ('0.042229', '2φ⁻¹/(5(φ⁴')
RETIRE = ('撤回', '作廢', '禁引', '排除', '現行 3/60', '已撤回', '~~')
orphan = []
for fn in ['03_omegab_direct_closure.md', '01_problem_record.md', 'README.md',
           'final_result.md', 'SESSION_START.md'] + DOCS:
    txt = read(fn)
    for i, line in enumerate(txt.split('\n'), 1):
        if any(k in line for k in KEYS) and not any(r in line for r in RETIRE):
            orphan.append((fn, i, line.strip()[:80]))
chk("GD1 零孤立舊值主張 (每行有撤回語境)", len(orphan) == 0,
    f"(orphans = {len(orphan)})")
for fn, i, s in orphan[:10]:
    print(f"    orphan: {fn}:{i}: {s}")

# ---------- E: 檔案清單 ----------
print("\n[E] 檔案清單")
sc = sorted(f for f in os.listdir(os.path.join(BASE, 'scripts')) if f.endswith('.py'))
dc = sorted(f for f in os.listdir(os.path.join(BASE, 'docs')) if f.endswith('.md'))
# 07_register_sync.py 係一次性 register 動作支 — 唔入重跑迴圈 (重跑會重發事件)
chk("GE1 scripts/*.py == 7", len(sc) == 7, f"({len(sc)}: {sc})")
chk("GE2 docs/*.md == 2", len(dc) == 2, f"({len(dc)}: {dc})")

print("\n" + "=" * 78)
print(f"RESULT: {passed}/{passed+failed} PASS")
print("=" * 78)
if failed:
    raise SystemExit(1)
