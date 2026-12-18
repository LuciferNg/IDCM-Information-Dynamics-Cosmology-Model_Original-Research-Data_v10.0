#!/usr/bin/env python3
"""L1 — P1 scripts 重跑一致性 (byte-identical)
==============================================
每支 script 跑兩次, stdout 必須 byte-identical 且 rc=0。
canonical log 存 audit/l1_logs/<script>.log，第二次與第一次 cmp。

輸出: audit/l1_results.json
"""
import hashlib, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)                      # main_problems/p1_bbn
LOGD = os.path.join(HERE, "l1_logs")
os.makedirs(LOGD, exist_ok=True)
PY = "/usr/bin/python3"
SCRIPTS = ["scripts/02_eta_b_structural.py",
           "scripts/03_first_results_legacy.py",
           "scripts/04_li7_suppression.py",
           "scripts/07_he3_and_omegab.py",
           "scripts/08_omegab_structural.py",
           "scripts/10_residual_checks.py",
           "scripts/11_o163_recompute.py",
           "scripts/15_predictive_power.py"]

env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
results = []
ok = 0
for rel in SCRIPTS:
    path = os.path.join(ROOT, rel)
    runs = []
    for i in (1, 2):
        p = subprocess.run([PY, path], cwd=ROOT, capture_output=True, text=True, env=env)
        runs.append((p.returncode, p.stdout, p.stderr))
    rc1, out1, err1 = runs[0]
    rc2, out2, err2 = runs[1]
    identical = (out1 == out2) and (rc1 == rc2 == 0)
    h = hashlib.sha256(out1.encode()).hexdigest()[:16]
    logname = rel.replace("/", "__") + ".log"
    with open(os.path.join(LOGD, logname), "w") as f:
        f.write(out1)
    results.append({"script": rel, "rc1": rc1, "rc2": rc2,
                    "byte_identical": identical, "sha256_16": h,
                    "stdout_lines": len(out1.splitlines()),
                    "stderr": (err1 or err2)[:300]})
    if identical:
        ok += 1
    print(f"  {'✅' if identical else '❌'} {rel:42s} rc={rc1}/{rc2} "
          f"lines={len(out1.splitlines())} sha={h}")

with open(os.path.join(HERE, "l1_results.json"), "w") as f:
    json.dump(results, f, indent=1, ensure_ascii=False)
print(f"\nL1 = {ok}/{len(SCRIPTS)} byte-identical")
sys.exit(0 if ok == len(SCRIPTS) else 1)