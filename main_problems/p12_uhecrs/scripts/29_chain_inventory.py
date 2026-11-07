#!/usr/bin/env python3
"""
P12 全鏈審計 — script↔data↔docs provenance 掃描 (2026-10-20)
============================================================
產出 data/p12_chain_inventory.json：
  scripts[]: 讀取檔 / 寫入檔 / 絕對路徑(死路徑) / 有無 doc 引用 / 輸出是否存在
  orphan_data[]: 冇 script 寫、又冇 doc 引用
  orphan_scripts[]: 冇任何 doc 引用
純唯讀掃描 (只讀檔 + 寫 inventory json)。
"""
import os, re, json, glob

HERE = os.path.dirname(os.path.abspath(__file__))
P12 = os.path.dirname(HERE)
DOCS = os.path.join(P12, 'docs'); DATA = os.path.join(P12, 'data')
ROOT_DOCS = [os.path.join(P12, f) for f in ('01_problem_record.md', 'SESSION_START.md', 'README.md', 'final_result.md')]

FILE_RE = re.compile(r'["\']([A-Za-z0-9_./\-]+\.(?:json|csv|txt|fits))["\']')
WRITE_PAT = [
    re.compile(r'json\.dump\s*\([^)]*open\s*\(\s*["\']([^"\']+)'),
    re.compile(r'open\s*\(\s*["\']([^"\']+)["\']\s*,\s*["\'][wa]'),
    re.compile(r'to_csv\s*\(\s*["\']([^"\']+)'),
    re.compile(r'savetxt\s*\(\s*["\']([^"\']+)'),
    re.compile(r'json\.dump\s*\([^)]*,\s*([A-Za-z_][A-Za-z0-9_]*)'),
]
ABS_DEAD = re.compile(r'/home/wsl/Projects/(?!IDCM-Original/IDCM-v10\.0--It-From-Beat)[A-Za-z0-9_.\-]+')
NUM_RE = re.compile(r'scripts/(\d{2})[_A-Za-z0-9]*\.py')

scripts = []
for p in sorted(glob.glob(os.path.join(HERE, '*.py'))):
    name = os.path.basename(p)
    if name.startswith('29_'):  # 自身唔計
        continue
    txt = open(p, encoding='utf-8', errors='replace').read()
    reads = []
    for m in FILE_RE.finditer(txt):
        f = m.group(1)
        if f not in reads: reads.append(f)
    writes = []
    for rx in WRITE_PAT[:4]:
        for m in rx.finditer(txt):
            f = m.group(1)
            if f not in writes: writes.append(f)
    writes = [w for w in writes if w.endswith(('.json', '.csv', '.txt'))]
    dead = sorted(set(ABS_DEAD.findall(txt)))
    scripts.append({
        'script': name, 'num': name[:2],
        'files_mentioned': reads,
        'writes': writes,
        'dead_abs_paths': dead,
        'outputs_present': {os.path.basename(w): os.path.exists(os.path.join(DATA, os.path.basename(w))) for w in writes},
    })

doc_txt = {}
for p in sorted(glob.glob(os.path.join(DOCS, '*.md'))) + ROOT_DOCS:
    doc_txt[os.path.relpath(p, P12)] = open(p, encoding='utf-8', errors='replace').read()

cited_scripts = set(); cited_data = set()
for name, txt in doc_txt.items():
    cited_scripts |= set('scripts/' + m.group(0) for m in NUM_RE.finditer(txt))
    for m in FILE_RE.finditer(txt):
        if m.group(1).endswith(('.json', '.csv', '.txt')): cited_data.add(os.path.basename(m.group(1)))

for s in scripts:
    s['cited_in_docs'] = ('scripts/' + s['script']) in cited_scripts or any(s['num'] in c for c in cited_scripts if c.startswith('scripts/' + s['num']))

written = {os.path.basename(w) for s in scripts for w in s['writes']}
data_files = sorted(os.listdir(DATA))
orphan_data = [f for f in data_files if f not in written and f not in cited_data]
orphan_scripts = [s['script'] for s in scripts if not s['cited_in_docs']]
dead_scripts = [s['script'] for s in scripts if s['dead_abs_paths']]

out = {
    'generated': '2026-10-20',
    'n_scripts': len(scripts), 'n_data': len(data_files),
    'scripts': scripts,
    'dead_path_scripts': dead_scripts,
    'orphan_data': orphan_data,
    'orphan_scripts': orphan_scripts,
    'docs': {k: {'cited_scripts': sorted(set(NUM_RE.findall(v))), } for k, v in doc_txt.items()},
}
json.dump(out, open(os.path.join(DATA, 'p12_chain_inventory.json'), 'w'), indent=2, ensure_ascii=False)

print(f"scripts={len(scripts)}  data={len(data_files)}")
print(f"死路徑 scripts ({len(dead_scripts)}): {dead_scripts}")
print(f"orphan data ({len(orphan_data)}): {orphan_data}")
print(f"orphan scripts ({len(orphan_scripts)}): {orphan_scripts}")
print("\nscript | writes | outputs_present | cited")
for s in scripts:
    w = ','.join(os.path.basename(x) for x in s['writes']) or '-'
    ok = all(s['outputs_present'].values()) if s['writes'] else None
    print(f"{s['script'][:34]:34s} | {w[:52]:52s} | {str(ok):5s} | {s['cited_in_docs']}")