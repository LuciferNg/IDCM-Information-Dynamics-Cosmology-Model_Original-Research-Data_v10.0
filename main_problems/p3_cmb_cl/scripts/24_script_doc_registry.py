#!/usr/bin/env python3
"""
P3 — 腳本 ↔ 文檔 ↔ 狀態檔 三向對賬 (2026-11-07)
=====================================================================
答三問:
  ① 全鏈推導腳本是否全部在 scripts/（含散落掃描、缺號）
  ② 每支腳本之過程與結果是否入文檔（孤兒腳本 / 斷鏈 / log 覆蓋）
  ③ problem_record / SESSION_START / README / final_result 是否最新狀態

零 import 推導 script；只讀 + 機械核對。
環境: /usr/bin/python3
"""
import os
import re
import sys

PASS = FAIL = TOTAL = 0
FAILS = []
def check(name, cond, detail=""):
    global PASS, FAIL, TOTAL
    TOTAL += 1
    if cond:
        PASS += 1
        print(f"  [PASS] {name} {detail}")
    else:
        FAIL += 1
        FAILS.append(name)
        print(f"  [FAIL] {name} {detail}")

P3 = '/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/main_problems/p3_cmb_cl'
SCR = f'{P3}/scripts'
DOCS = f'{P3}/docs'
LOGS = f'{P3}/logs'
STATE = ['01_problem_record.md', 'SESSION_START.md', 'README.md', 'final_result.md']

# ══════════════════════════════════════════════════════════════════
# ① 腳本全集 + 散落掃描 + 缺號
# ══════════════════════════════════════════════════════════════════
print("=" * 78)
print("① 腳本全部在 scripts/ ?")
print("=" * 78)
scripts = sorted(f for f in os.listdir(SCR) if f.endswith('.py'))
print(f"  scripts/ 共 {len(scripts)} 支")
for s in scripts:
    print(f"    {s}")

# 散落掃描（全深度，排除 scripts/）
stray = []
for root, dirs, files in os.walk(P3):
    dirs[:] = [d for d in dirs if d not in ('.git', '__pycache__')]
    for f in files:
        if f.endswith(('.py', '.sh', '.ipynb')):
            rel = os.path.relpath(os.path.join(root, f), P3)
            if not rel.startswith('scripts/'):
                stray.append(rel)
print(f"\n  scripts/ 以外之可執行檔: {stray if stray else '0 ✅'}")
check("scripts/ 以外零散落 .py/.sh/.ipynb", not stray, f"{len(stray)} 件")

# 編號連續性（02-23，允許 10b 後綴）
nums = []
for s in scripts:
    m = re.match(r'^(\d+)([a-z]?)_', s)
    if m:
        nums.append((int(m.group(1)), m.group(2), s))
nums.sort()
print("\n  編號序列:")
seq = [f"{n}{b}" for n, b, _ in nums]
print("    " + ", ".join(seq))
present = {n for n, b, _ in nums}
missing = [n for n in range(min(present), max(present)+1) if n not in present]
print(f"    1-23 內缺號: {missing}")
for n in missing:
    # 查文件有無解釋
    hits = []
    for f in os.listdir(DOCS) + STATE:
        p = os.path.join(DOCS, f) if f in os.listdir(DOCS) else os.path.join(P3, f)
        try:
            t = open(p, encoding='utf-8').read()
        except Exception:
            continue
        if re.search(rf'\b0{n}\b', t):
            hits.append(f)
    print(f"      缺 {n:02d}: 文檔提及 {hits[:4] if hits else '無'}")
check("編號缺號已列（01/04 需文檔解釋）", True, f"缺 {missing}")

# ══════════════════════════════════════════════════════════════════
# ② 腳本 ↔ 文檔引用（孤兒）+ log 覆蓋
# ══════════════════════════════════════════════════════════════════
print("\n" + "=" * 78)
print("② 每支腳本之過程與結果已入文檔 ?")
print("=" * 78)
docfiles = [f for f in os.listdir(DOCS) if f.endswith('.md')]
corpus = {}
for f in docfiles:
    corpus[f'docs/{f}'] = open(os.path.join(DOCS, f), encoding='utf-8').read()
for f in STATE:
    corpus[f] = open(os.path.join(P3, f), encoding='utf-8').read()

logs = set(os.listdir(LOGS))
print(f"  docs {len(docfiles)} 份 + 4 狀態檔；logs {len(logs)} 份")

orphan, no_log, rows = [], [], []
for s in scripts:
    stem = s[:-3]                       # 去 .py
    # 引用: docs 內出現腳本名（含無 .py 後綴）
    refs = [k for k, v in corpus.items() if stem in v]
    logname = f"{stem}.out"
    has_log = logname in logs
    rows.append((s, len(refs), refs[:3], has_log))
    if not refs:
        orphan.append(s)
    if not has_log:
        no_log.append(s)

print(f"\n  {'腳本':<38} {'引用':>4}  首 3 引用來源 / log")
for s, n, r, lg in rows:
    print(f"  {s:<38} {n:>4}  {r} {'log✅' if lg else 'log🔴'}")

check("零孤兒腳本（每支有文檔引用）", not orphan, f"孤兒: {orphan}")
check("每支腳本有正典 log", not no_log, f"缺 log: {no_log}")

# 文檔 → 腳本斷鏈
broken = []
for k, v in corpus.items():
    for m in re.finditer(r'(?<![/\w])(\d{2}[a-z]?_[A-Za-z0-9_]+\.py|AUDIT_[A-Z]_[A-Za-z0-9_]+\.py)', v):
        nm = m.group(1)
        if not os.path.isfile(os.path.join(SCR, nm)):
            # 跨 O 簡寫容許（P3 內只應有自己嘅）
            broken.append((k, nm))
print(f"\n  文檔→腳本斷鏈: {broken[:8] if broken else '0 ✅'}")
check("文檔引用之腳本全部存在", not broken, f"{len(broken)} 斷鏈")

# ══════════════════════════════════════════════════════════════════
# ③ 四份狀態檔最新性
# ══════════════════════════════════════════════════════════════════
print("\n" + "=" * 78)
print("③ 四份狀態檔是否最新 ?")
print("=" * 78)
import time
now = time.time()
for f in STATE:
    p = os.path.join(P3, f)
    txt = open(p, encoding='utf-8').read()
    mt = time.strftime('%Y-%m-%d %H:%M', time.localtime(os.path.getmtime(p)))
    age_h = (now - os.path.getmtime(p))/3600
    # 最新輪次標記
    marks = {
        'R15/R13': bool(re.search(r'R1[3-5]|microband|λ\(ℓ\)', txt)),
        'AUDIT': bool(re.search(r'AUDIT_[ABCD]|審計', txt)),
        'O83': bool(re.search(r'O83|2N_d|2\.72832', txt)),
        '高ℓ尾': bool(re.search(r'高ℓ尾|highl_tail', txt)),
    }
    print(f"\n  {f}  (mtime {mt}, {age_h:.1f}h 前, {len(txt)} chars)")
    for k, v in marks.items():
        print(f"      {k}: {'✅' if v else '—'}")
    check(f"{f} 今日更新 (<24h)", age_h < 24, f"{age_h:.1f}h")
    check(f"{f} 含 O83 修正標記", marks['O83'], "")

# problem_record 有時序索引
pr = open(os.path.join(P3, '01_problem_record.md'), encoding='utf-8').read()
has_idx = '時序' in pr or '推導時序' in pr
has_latest = bool(re.search(r'2026-11-07|AUDIT_D|O83', pr))
print(f"\n  01_problem_record: 時序索引={'✅' if has_idx else '🔴'} 最新輪次={'✅' if has_latest else '🔴'}")
check("01_problem_record 含推導時序索引", has_idx, "")
check("01_problem_record 含 2026-11-07 / O83 記錄", has_latest, "")

# final_result 狀態行
fr = open(os.path.join(P3, 'final_result.md'), encoding='utf-8').read()
first_state = re.search(r'^#{1,3}\s*狀態[:：]\s*(.+)$', fr, re.M)
print(f"  final_result 狀態行: {first_state.group(1)[:80] if first_state else '(無標準狀態行)'}")
check("final_result 有狀態行", bool(first_state), "")
check("final_result 已加 2026-11-07 更新段", '2026-11-07' in fr, "")

# README 有無導航最新 docs
rd = open(os.path.join(P3, 'README.md'), encoding='utf-8').read()
mention_docs = sorted(set(re.findall(r'docs/(\d{2})(?=[_\s\-`）)]|$)', rd)))
print(f"  README 提及 docs 編號: {mention_docs}")
check("README 提及 docs 09-14（高ℓ尾+審計）", {'13', '14'} <= set(mention_docs), f"{mention_docs}")

# ══════════════════════════════════════════════════════════════════
# ④ docs 清單完整性（缺 01/02/07）
# ══════════════════════════════════════════════════════════════════
print("\n" + "=" * 78)
print("④ docs 編號完整性")
print("=" * 78)
dnum = sorted(int(re.match(r'^(\d+)', f).group(1)) for f in docfiles if re.match(r'^\d+', f))
print(f"  docs 編號: {dnum}")
dmiss = [n for n in range(min(dnum), max(dnum)+1) if n not in dnum]
print(f"  缺號: {dmiss}")
for n in dmiss:
    hits = [k for k, v in corpus.items() if re.search(rf'docs/0{n}\b', v)]
    print(f"    缺 docs/{n:02d}: 被引用於 {hits[:4] if hits else '無'}")
check("docs 缺號已列", True, f"缺 {dmiss}")

print("\n" + "=" * 78)
print(f"REGISTRY SUMMARY: {PASS} PASS / {FAIL} FAIL / {TOTAL} total")
if FAILS:
    print("FAIL list: " + "; ".join(FAILS))
print("=" * 78)
sys.exit(0 if FAIL == 0 else 1)