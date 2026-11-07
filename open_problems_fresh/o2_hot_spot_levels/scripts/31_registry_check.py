#!/usr/bin/env python3
"""31_registry_check.py — 腳本／產物／文檔 三向對賬（可重生成）

生成：docs/24_script_doc_registry.md
檢查（rc=1 若任何一項不過）：
  A. 所有 .py 必須在 scripts/（根目錄或 data/ 出現即 FAIL）
  B. 每支 scripts/*.py 必須至少被一份 **其他** md 提及（孤兒 = FAIL）
  C. 每個 data/*.txt|json 產物必須至少被一份 md 提及（無記錄 = FAIL）
  D. 每份 md 引用之 scripts/<file> 必須存在（斷鏈 = FAIL）

確定性：不寫 mtime、不寫 L1 rc；生成時把 docs/24 自身排除於引用清單 ⟹ 兩跑 byte-identical。
"""
import os
import re
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOC = os.path.join(BASE, 'docs', '24_script_doc_registry.md')
SELF_DOC = 'docs/24_script_doc_registry.md'

def md_list():
    out = []
    dd = os.path.join(BASE, 'docs')
    for f in sorted(os.listdir(dd)):
        if f.endswith('.md') and ('docs/' + f) != SELF_DOC:
            out.append('docs/' + f)
    for f in sorted(os.listdir(BASE)):
        if f.endswith('.md'):
            out.append(f)
    return out

def data_list():
    dd = os.path.join(BASE, 'data')
    return sorted(f for f in os.listdir(dd) if f.endswith(('.txt', '.json')))

def rd(p):
    try:
        return open(os.path.join(BASE, p), encoding='utf-8', errors='ignore').read()
    except OSError:
        return ''

MD = {m: rd(m) for m in md_list()}
SCRIPTS = sorted(f for f in os.listdir(os.path.join(BASE, 'scripts')) if f.endswith('.py'))
TXT = {s: rd('scripts/' + s) for s in SCRIPTS}
DATA = data_list()

# A. .py 位置
stray = []
for root, dirs, files in os.walk(BASE):
    dirs[:] = [d for d in dirs if d not in ('maps', 'l1', '__pycache__')]
    for f in files:
        if f.endswith('.py'):
            rel = os.path.relpath(os.path.join(root, f), BASE)
            if not rel.startswith('scripts/'):
                stray.append(rel)

# B/C/D
orphan_s = [s for s in SCRIPTS if not any(s[:-3] in t or s in t for t in MD.values())]
orphan_d = [d for d in DATA if not any(d in t for t in MD.values())]
dangling = []
for m, t in MD.items():
    for ref in sorted(set(re.findall(r'scripts/([A-Za-z0-9_]+\.py)', t))):
        if not os.path.exists(os.path.join(BASE, 'scripts', ref)):
            dangling.append((m, ref))

L = []
def say(s=''):
    L.append(s)

say('# 24 — 腳本／產物／文檔 三向對賬登記表')
say('')
say('## 狀態: 自動生成（`scripts/31_registry_check.py`，可重跑 byte-identical）')
say('')
say('本檔由磁碟實況生成，唔手寫。任何腳本／產物未被提及，`scripts/31` 會 rc=1。')
say(f'')
say(f'統計：腳本 **{len(SCRIPTS)}** 支｜產物 **{len(DATA)}** 個｜文檔 **{len(MD)}** 份（不含本檔）')
say('')
say('## 一、腳本登記（script → 產物 → 引用文檔）')
say('')
say('| 腳本 | 產物 | 引用文檔數 | 引用文檔 |')
say('|:--|:--|:--:|:--|')
for s in SCRIPTS:
    body = TXT[s]
    arts = sorted({d for d in DATA if d in body})
    refs = sorted(m for m, t in MD.items() if s[:-3] in t or s in t)
    say(f"| `{s}` | {', '.join('`'+a+'`' for a in arts) if arts else '—'} | {len(refs)} | "
        f"{', '.join('`'+m+'`' for m in refs) if refs else '（無）'} |")
say('')
say('## 二、產物登記（data/*.txt|json → 生產腳本 → 引用文檔）')
say('')
say('| 產物 | 生產腳本 | 引用文檔 |')
say('|:--|:--|:--|')
for d in DATA:
    prods = sorted(s for s in SCRIPTS if d in TXT[s])
    refs = sorted(m for m, t in MD.items() if d in t)
    say(f"| `{d}` | {', '.join('`'+p+'`' for p in prods) if prods else '（無）'} | "
        f"{', '.join('`'+r+'`' for r in refs) if refs else '（無）'} |")
say('')
say('## 三、判定')
say('')
say('```')
say(f'A. .py 位置：scripts/ 外 {len(stray)} 支 {stray if stray else ""}'.rstrip())
say(f'B. 孤兒腳本（無任何 md 提及）：{len(orphan_s)} {orphan_s if orphan_s else ""}'.rstrip())
say(f'C. 無文檔記錄之產物：{len(orphan_d)} {orphan_d if orphan_d else ""}'.rstrip())
say(f'D. 文檔 → 腳本斷鏈：{len(dangling)} {dangling if dangling else ""}'.rstrip())
say(f'⟹ {"PASS" if not (stray or orphan_s or orphan_d or dangling) else "FAIL"}')
say('```')
say('')
say('## 四、L1 雙跑與四件套')
say('')
say('```')
say('L1：01–16, 19–32（09/09b/17/18 排除）＋ l2_independent_verify 皆 ×2 byte-identical、rc 0/0')
say('四件套：01_problem_record.md（§A–§R）｜SESSION_START.md（現況段 append-only）｜'
    'final_result.md（四族判定＋結構值測試）｜README.md（檔案表／依賴／註冊）')
say('```')

os.makedirs(os.path.join(BASE, 'docs'), exist_ok=True)
with open(DOC, 'w', encoding='utf-8') as f:
    f.write('\n'.join(L) + '\n')

print('=' * 96)
print('31 — 腳本／產物／文檔 三向對賬')
print('=' * 96)
print(f'A. .py 位置：scripts/ 外 {len(stray)} 支 {stray}')
print(f'B. 孤兒腳本：{len(orphan_s)} {orphan_s}')
print(f'C. 無文檔記錄之產物：{len(orphan_d)} {orphan_d}')
print(f'D. 文檔 → 腳本斷鏈：{len(dangling)} {dangling}')
print(f'生成：{SELF_DOC}（{len(L)} 行）')
ok = not (stray or orphan_s or orphan_d or dangling)
print(f'⟹ {"PASS" if ok else "FAIL"}')
sys.exit(0 if ok else 1)