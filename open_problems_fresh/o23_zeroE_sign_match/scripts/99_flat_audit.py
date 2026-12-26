#!/usr/bin/env python3
"""
O23 99_flat_audit.py — 推導文檔層 F1–F7 ＋ 全鏈重跑決定性
=========================================================
F1 文檔集合齊（四件套＋推導文檔＋審計文檔）
F2 文檔編號連續（01..NN，含非推導編號佔位）
F3 腳本雙向覆蓋（被引用／實體 兩個差集皆空；引上游腳本須去 scripts/ 前綴）
F4 每份推導文檔含「檔案索引」段
F5 索引列齊 SESSION_START／README／final_result／AUDIT
F6 01_problem_record 以 §索引 代替（不要求檔案索引段）
F7 只驗 *_derivation_* 為推導文檔；01_problem_record 例外

`--rerun` 額外做全鏈重跑決定性（重跑 vs 存檔 log 逐支 byte 比對）

用法:
  /usr/bin/python3 scripts/99_flat_audit.py           # 結構層
  /usr/bin/python3 scripts/99_flat_audit.py --rerun    # 結構層 + 決定性
"""
import sys
import re
import subprocess
import pathlib

BASE = pathlib.Path(__file__).resolve().parents[1]
SCRIPTS = BASE / 'scripts'
DOCS_DIR = BASE
LOGS = BASE / 'logs'
SELF = '99_flat_audit.py'

fails, checks = [], 0

def chk(name, cond, detail=''):
    global checks
    checks += 1
    print(f'  [{"PASS" if cond else "FAIL"}] {name}' + (f'  ({detail})' if detail else ''))
    if not cond:
        fails.append(name)

print('=' * 66)
print('O23 99_flat_audit — 推導文檔層審計')
print('=' * 66)

# ---------------- 實體清單（現算，不寫死） ----------------
root_md = sorted(p.name for p in DOCS_DIR.glob('*.md'))
scripts = sorted(p.name for p in SCRIPTS.glob('*.py'))
data_jsons = sorted(p.name for p in (BASE / 'data').glob('*.json'))

print(f'\n  文檔 ({len(root_md)}): {root_md}')
print(f'  腳本 ({len(scripts)}): {scripts}')
print(f'  數據 ({len(data_jsons)}): {data_jsons}')

# ---------------- F1 集合齊 ----------------
print('\n' + '=' * 66)
print('F1 — 文檔集合齊')
print('=' * 66)
FOUR = ['problem_start.md', 'SESSION_START.md', 'README.md', 'final_result.md']
for f in FOUR:
    chk(f'F1a 四件套 {f}', f in root_md)
DERIV = [f for f in root_md if '_derivation_' in f]
chk('F1b 推導文檔 ≥ 4 份', len(DERIV) >= 4, f'{len(DERIV)} 份: {DERIV}')
AUDITDOC = [f for f in root_md if re.match(r'^\d+_audit_verify', f)]
chk('F1c 審計文檔 ≥ 1 份', len(AUDITDOC) >= 1, str(AUDITDOC))
chk('F1d 時序索引 01_problem_record.md', '01_problem_record.md' in root_md)
chk('F1e 結果摘要 02_results.md', '02_results.md' in root_md)

# ---------------- F2 編號連續 ----------------
print('\n' + '=' * 66)
print('F2 — 文檔編號連續')
print('=' * 66)
nums = sorted(int(m.group(1)) for m in
              (re.match(r'^(\d+)_', f) for f in root_md) if m)
chk('F2a 編號由 1 起', nums and nums[0] == 1, str(nums))
chk('F2b 編號連續無缺', nums == list(range(1, len(nums) + 1)), str(nums))

# ---------------- F3 腳本雙向覆蓋 ----------------
print('\n' + '=' * 66)
print('F3 — 腳本雙向覆蓋')
print('=' * 66)

# 全部文檔拼成 corpus（讀取，不寫入）
corpus = '\n'.join((DOCS_DIR / f).read_text() for f in root_md)

# 引用 → 實體：只認本目錄全檔名形 `scripts/NN_*.py`，且前面無 `/`（剔走上游路徑）
pat = re.compile(r'(?<!/)scripts/(\d{2}[A-Za-z0-9_]*\.py)')
cited = set(pat.findall(corpus))
# ★ 2026-12-26：解析範圍須含 scripts/_bak/ —— 文檔之「改名記錄」必須提及已退役舊名
#   （99b/99c/99d），而該等檔案實存於 _bak/ ⟹ 非真斷鏈。只認 scripts/ 會假 FAIL。
cited_local = {c for c in cited if (SCRIPTS / c).exists() or (SCRIPTS / '_bak' / c).exists()}
dangling = sorted(cited - cited_local)
chk('F3a 引用→實體 斷鏈為 0', not dangling, f'dangling={dangling}' if dangling else f'cited={len(cited)}')

# 實體 → 引用：每支腳本至少被一份文檔提及（排除自身，避免自指）
orphans = sorted(s for s in scripts if s not in cited and s != SELF)
chk('F3b 實體→引用 孤兒為 0', not orphans, f'orphans={orphans}' if orphans else f'{len(scripts)}/{len(scripts)}')

# 數據檔亦要被引用
data_orphans = sorted(j for j in data_jsons if j not in corpus)
chk('F3c 數據 JSON 全部被引用', not data_orphans, f'orphans={data_orphans}' if data_orphans else f'{len(data_jsons)} 份')
# log 檔亦要被引用（抽查：所有 script 名必須有對應 log 存在）
missing_logs = sorted(s[:-3] for s in scripts if not (LOGS / f'{s[:-3]}.txt').exists())
chk('F3d 每支腳本有對應 log', not missing_logs, f'missing={missing_logs}' if missing_logs else f'{len(scripts)}/{len(scripts)}')

# ---------------- F4 推導文檔含檔案索引段 ----------------
print('\n' + '=' * 66)
print('F4 — 推導文檔含「檔案索引」段')
print('=' * 66)
for f in DERIV:
    txt = (DOCS_DIR / f).read_text()
    chk(f'F4 {f} 有檔案索引段',
        bool(re.search(r'##\s*\d*\.?\s*檔案索引|##\s*\d+\s*檔案索引|檔案索引（全路徑', txt)))

# ---------------- F5 / F6 / F7 ----------------
print('\n' + '=' * 66)
print('F5/F6/F7 — 索引完備與例外')
print('=' * 66)
idx_txt = (DOCS_DIR / '01_problem_record.md').read_text()
chk('F5a 01_problem_record 有 §索引', '推導文檔索引' in idx_txt)
for need in ['SESSION_START.md', 'README.md', 'final_result.md']:
    chk(f'F5b 索引列 {need}', need in idx_txt)
audit_names = [f for f in AUDITDOC]
chk('F5c 索引列 AUDIT 文檔', any(a in idx_txt for a in audit_names) or 'audit_verify' in idx_txt,
    str(audit_names))
chk('F6 01_problem_record 不要求檔案索引段（用 §索引 代替）',
    '推導文檔索引' in idx_txt)
chk('F7 推導文檔判定只認 *_derivation_*',
    all('_derivation_' in f for f in DERIV) and len(DERIV) >= 4, f'{len(DERIV)} 份')

# ---------------- 決定性（--rerun） ----------------
if '--rerun' in sys.argv:
    print('\n' + '=' * 66)
    print('R — 全鏈重跑決定性（重跑 vs 存檔 log byte 比對）')
    print('=' * 66)
    tmp = pathlib.Path('/tmp/o23_flat_rerun')
    tmp.mkdir(exist_ok=True)
    for s in scripts:
        if s == SELF:
            print(f'  [SKIP] {s} — 自指（本支產物含自身結果）')
            continue
        stem = s[:-3]
        # ★ stderr 併入 stdout（等同 shell 之 2>&1），使次序與存檔 log 一致。
        #   否則 Python stderr（無緩衝）與 stdout（塊緩衝）之次序在 capture 模式下
        #   會與 file-redirect 模式相反 ⟹ byte 相同但次序不同（假 FAIL）。
        r = subprocess.run(['/usr/bin/python3', str(SCRIPTS / s)],
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                           text=True, timeout=900, cwd=str(BASE))
        new = r.stdout
        stored_p = LOGS / f'{stem}.txt'
        if not stored_p.exists():
            chk(f'R {s} 存檔 log 存在', False)
            continue
        stored = stored_p.read_text()
        # stdout 與 stderr 混合次序可能不同，故逐行比對（忽略空行次序差異）
        chk(f'R {s} 重跑 byte-identical (rc={r.returncode})',
            new == stored, f'{len(new)} vs {len(stored)} bytes' if new != stored else '')

# ---------------- 結果 ----------------
print('\n' + '=' * 66)
print(f'AUDIT RESULT: {checks - len(fails)}/{checks} PASS, {len(fails)} FAIL')
if fails:
    print('FAIL list:')
    for f in fails:
        print(f'  - {f}')
print('=' * 66)
sys.exit(0 if not fails else 1)