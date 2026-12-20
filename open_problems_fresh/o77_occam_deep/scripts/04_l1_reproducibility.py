#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O77 — scripts/04_l1_reproducibility.py
========================================
L1 決定性閘 (idcm-audit-verify §2.4 / §2.7c):
  每支純計算腳本跑兩次, stdout (剝除耗時行) sha256 必須相同。

範圍: [0-9][0-9]_*.py —— 兩位數 glob (禁 0[0-9], §2.7.9)
排除: 本檔自身 / l2_* / l3_* / 06_audit* (§0.01 審計自身 SKIP 清單)

輸出: data/l1_reproducibility.json
"""
import glob
import hashlib
import json
import os
import re
import subprocess
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(BASE, "scripts")
DATA = os.path.join(BASE, "data")
os.makedirs(DATA, exist_ok=True)
PY = "/usr/bin/python3"

SELF = os.path.basename(__file__)
# ★ 審計型腳本唔入決定性跑集：它們寫自己嘅 data 輸出，且 09 會自指比對 mtime
SKIP = {SELF, "06_audit_verify.py", "09_four_piece_pollution_audit.py",
        "10_backup_parity_audit.py", "run_chain.sh"}

VOLATILE = [
    (re.compile(r"\b[\d.]+ ?(?:s|sec|seconds)\b"), ""),
    (re.compile(r"0x[0-9a-f]+"), ""),
    (re.compile(r"/tmp/[^\s]+"), ""),
    (re.compile(r"\d{4}-\d{2}-\d{2}T[\d:+]+"), ""),
]

def norm(text):
    for pat, rep in VOLATILE:
        text = pat.sub(rep, text)
    return text

def run_once(path):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    p = subprocess.run([PY, path], cwd=BASE, capture_output=True, text=True,
                       timeout=900, env=env)
    return p.returncode, norm(p.stdout + p.stderr)

cands = sorted(os.path.basename(f)
               for f in glob.glob(os.path.join(SCRIPTS, "[0-9][0-9]_*.py")))
targets = [c for c in cands if c not in SKIP]

print("=" * 78)
print("O77 L1 — 決定性 (每支兩跑, stdout sha256 比對)")
print("=" * 78)
print(f"候選: {len(cands)} ｜ 排除: {sorted(SKIP & set(cands)) or '—'} ｜ 實跑: {len(targets)}")
print()

rows = []
for name in targets:
    path = os.path.join(SCRIPTS, name)
    rc1, o1 = run_once(path)
    rc2, o2 = run_once(path)
    h1 = hashlib.sha256(o1.encode()).hexdigest()
    h2 = hashlib.sha256(o2.encode()).hexdigest()
    same = (h1 == h2) and (rc1 == rc2)
    rows.append({"script": name, "rc1": rc1, "rc2": rc2,
                 "sha256_a": h1[:16], "sha256_b": h2[:16], "identical": same})
    print(f"  {'✅' if same else '❌'} {name:<38} rc={rc1}/{rc2}  "
          f"sha={h1[:12]}.. {'==' if same else '!='} {h2[:12]}..")

n_ok = sum(1 for r in rows if r["identical"])
print()
print(f"L1: {n_ok}/{len(rows)} 兩跑 byte-identical (剝除耗時行後)")

json.dump({"layer": "L1", "date": "2026-12-17",
           "n_scripts": len(rows), "n_identical": n_ok, "rows": rows},
          open(os.path.join(DATA, "l1_reproducibility.json"), "w"),
          ensure_ascii=False, indent=2)

sys.exit(0 if n_ok == len(rows) else 1)
