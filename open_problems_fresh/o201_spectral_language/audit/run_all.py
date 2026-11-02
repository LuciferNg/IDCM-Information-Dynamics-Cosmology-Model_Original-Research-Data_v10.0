#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O201 audit/run_all.py — Audit-verify 一鍵執行

L1  determinism: 每支 script 跑兩次, stdout byte-identical + rc=0
L2  independent : 零 import scripts / 零讀 docs 嘅獨立重算 (audit/l2_independent.py)
L3  doc claims  : doc 宣稱 vs L1 總計 + 數字對賬 + 跨檔一致性 (audit/l3_doc_claims.py)
A1  stale/chain : 已取代值掃描 + 反向鏈 + 全鏈計數 (audit/a1_stale_claims.py)

用法: /usr/bin/python3 audit/run_all.py
輸出: 四數 (L1/L2/L3/A1) + 總計; 任何 FAIL ⇒ exit 1
"""
import glob
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
PY = "/usr/bin/python3"
ENV = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")

def run(cmd, **kw):
    return subprocess.run(cmd, cwd=ROOT, env=ENV, capture_output=True, **kw)

def parse_total(out):
    import re
    m = re.findall(r"(?:總計|L2|L3|A1) = (\d+)/(\d+)", out)
    if m:
        return int(m[-1][0]), int(m[-1][1])
    m = re.findall(r"總計: (\d+)/(\d+) PASS", out)
    if m:
        return int(m[-1][0]), int(m[-1][1])
    return 0, 0

print("=" * 90)
print("O201 Audit-verify — L1 determinism")
print("=" * 90)
scripts = sorted(glob.glob(os.path.join(ROOT, "scripts/[0-9][0-9]_*.py")))
logdir = tempfile.mkdtemp(prefix="o201_l1_")
l1_ok = 0
l1_bad = []
for f in scripts:
    b = os.path.basename(f)[:-3]
    r1 = run([PY, f], timeout=600)
    r2 = run([PY, f], timeout=600)
    same = (r1.stdout == r2.stdout)
    rc_ok = (r1.returncode == 0 and r2.returncode == 0)
    with open(os.path.join(logdir, b + ".out"), "wb") as fh:
        fh.write(r1.stdout)
    ok = same and rc_ok
    l1_ok += ok
    if not ok:
        l1_bad.append((b, r1.returncode, r2.returncode, same))
    print("  [%s] %-34s rc=%d/%d identical=%s"
          % ("PASS" if ok else "FAIL", b, r1.returncode, r2.returncode, same))
print("\nL1 = %d/%d PASS" % (l1_ok, len(scripts)))
if l1_bad:
    print("L1 FAILS: %s" % l1_bad)

results = {"L1": (l1_ok, len(scripts))}
env2 = dict(ENV, O201_L1_LOGDIR=logdir)
for name, path in [("L2", "audit/l2_independent.py"),
                   ("L3", "audit/l3_doc_claims.py"),
                   ("A1", "audit/a1_stale_claims.py")]:
    print("\n" + "=" * 90)
    print("O201 Audit-verify — %s" % name)
    print("=" * 90)
    r = subprocess.run([PY, path], cwd=ROOT, env=env2, capture_output=True, text=True)
    print(r.stdout)
    if r.stderr.strip():
        print("[stderr] " + r.stderr.strip()[:2000])
    results[name] = parse_total(r.stdout)

print("\n" + "=" * 90)
print("AUDIT-VERIFY 四數")
print("=" * 90)
tot_p = tot_n = 0
for k in ("L1", "L2", "L3", "A1"):
    a, b = results[k]
    tot_p += a
    tot_n += b
    print("  %-3s %4d/%-4d  %s" % (k, a, b, "PASS" if a == b else "FAIL"))
print("  audit %d/%d  FAIL %d" % (tot_p, tot_n, tot_n - tot_p))
shutil.rmtree(logdir, ignore_errors=True)
sys.exit(0 if tot_p == tot_n else 1)