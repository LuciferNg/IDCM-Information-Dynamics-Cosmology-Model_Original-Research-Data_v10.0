#!/usr/bin/env python3
"""25_stage_closeout_runs.py — 階段性收尾 L1 全鏈兩跑 driver

每次跑一支 script 兩次，比較 stdout byte-identical（canonical = 第一跑）。
輸出 data/stage_closeout/summary.json + 逐支 log（唔寫 /tmp）。
"""
import json
import os
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "scripts")
OUT = os.path.join(ROOT, "data", "stage_closeout")
os.makedirs(OUT, exist_ok=True)

# L1 生產者: 01-19 + 22; 排除工具 20(audit)/21(fix)/23(paths)/24(drift)/25(self)
EXCLUDE = {"20_audit_independent.py", "21_fix_02_results_table.py",
           "23_fix_paths_persistent.py", "24_numeric_drift_scan.py",
           "25_stage_closeout_runs.py", "26_legacy_tree_probe.py",
           "26b_legacy_context.py", "27_handoff_receipts.py"}
bases = sorted(f for f in os.listdir(SCRIPTS)
               if f.endswith(".py") and f not in EXCLUDE
               and f[0].isdigit())

results = []
t_all = time.time()
for i, base in enumerate(bases, 1):
    path = os.path.join(SCRIPTS, base)
    stem = base[:-3]
    rec = {"script": base}
    outs = []
    for run in (1, 2):
        log = os.path.join(OUT, f"{stem}.r{run}.log")
        t0 = time.time()
        try:
            p = subprocess.run(["/usr/bin/python3", path], cwd=ROOT,
                               capture_output=True, timeout=1800)
            rc, out, err = p.returncode, p.stdout, p.stderr
        except subprocess.TimeoutExpired:
            rc, out, err = -9, b"", b"TIMEOUT 1800s"
        rec[f"rc{run}"] = rc
        rec[f"sec{run}"] = round(time.time() - t0, 2)
        with open(log, "wb") as fh:
            fh.write(out + (b"\n[STDERR]\n" + err if err else b""))
        outs.append(out)
    rec["identical"] = (outs[0] == outs[1]) if len(outs) == 2 else False
    rec["bytes"] = len(outs[0])
    rec["traceback"] = (b"Traceback" in outs[0]) or (b"Traceback" in outs[1])
    results.append(rec)
    print(f"[{i:02d}/{len(bases)}] {base:<42} rc={rec['rc1']}/{rec['rc2']} "
          f"identical={rec['identical']} bytes={rec['bytes']} "
          f"{rec['sec1']}s/{rec['sec2']}s", flush=True)

summary = {
    "total": len(results),
    "rc0_both": sum(1 for r in results if r["rc1"] == 0 and r["rc2"] == 0),
    "identical": sum(1 for r in results if r["identical"]),
    "tracebacks": [r["script"] for r in results if r["traceback"]],
    "elapsed_s": round(time.time() - t_all, 1),
    "results": results,
}
with open(os.path.join(OUT, "summary.json"), "w") as fh:
    json.dump(summary, fh, indent=2, ensure_ascii=False)
print(f"\nRESULT: L1 {summary['rc0_both']}/{summary['total']} rc=0(both) | "
      f"identical {summary['identical']}/{summary['total']} | "
      f"tracebacks {len(summary['tracebacks'])} | {summary['elapsed_s']}s")