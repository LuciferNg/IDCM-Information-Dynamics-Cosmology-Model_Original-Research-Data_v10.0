#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""L1 全鏈重跑：82 scripts → logs/L1_<NN>.txt，記 RESULT/exit/duration。

用法: /usr/bin/python3 scripts/run_l1_all.py [--only NN,NN]
鎖 BLAS 單線程（WSL 多線程互搶 → timeout）。
"""
import os, re, subprocess, sys, time, json, glob

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
LOGD = os.path.join(ROOT, "logs", "L1")
os.makedirs(LOGD, exist_ok=True)

env = dict(os.environ)
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
          "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    env[k] = "1"
env["PYTHONDONTWRITEBYTECODE"] = "1"

only = None
if "--only" in sys.argv:
    only = set(sys.argv[sys.argv.index("--only") + 1].split(","))

scripts = sorted(p for p in glob.glob(os.path.join(HERE, "[0-9]*.py"))
                 if re.match(r"\d", os.path.basename(p)))
if only:
    scripts = [p for p in scripts if os.path.basename(p)[:2] in only or
               os.path.basename(p).split("_")[0] in only]

results = []
t_all = time.time()
for p in scripts:
    name = os.path.basename(p)
    tag = name.split("_")[0]
    outf = os.path.join(LOGD, f"L1_{name.replace('.py','')}.txt")
    t0 = time.time()
    try:
        r = subprocess.run([sys.executable, p], capture_output=True, text=True,
                           timeout=900, env=env, cwd=ROOT)
        rc, out, err = r.returncode, r.stdout, r.stderr
    except subprocess.TimeoutExpired as e:
        rc, out, err = "TIMEOUT", (e.stdout or b"").decode("utf-8", "replace") if isinstance(e.stdout, bytes) else (e.stdout or ""), "TIMEOUT after 900s"
    dur = time.time() - t0
    open(outf, "w", encoding="utf-8").write(out + ("\n--- STDERR ---\n" + err if err.strip() else ""))
    m = re.findall(r"(?:RESULT:\s*|PASS\s+)([0-9]+)/([0-9]+)", out)
    npass = int(m[-1][0]) if m else None
    ntot = int(m[-1][1]) if m else None
    fails = len(re.findall(r"^\s*(?:✘|\[FAIL\]|FAIL\b)", out, re.M))
    results.append(dict(script=name, rc=(rc if isinstance(rc, int) else -99), rc_raw=str(rc),
                        dur=round(dur, 2), npass=npass, ntot=ntot, fail_marks=fails,
                        log=os.path.relpath(outf, ROOT), tail=(out.strip().splitlines() or [""])[-1][:160]))
    flag = "OK" if (npass is not None and npass == ntot and rc == 0) else "CHECK"
    print(f"[{flag:5s}] {name:42s} rc={rc} {dur:7.2f}s RESULT={npass}/{ntot} fails={fails}")

summary = dict(total=len(results), elapsed=round(time.time() - t_all, 1),
               clean=sum(1 for r in results if r["npass"] is not None and r["npass"] == r["ntot"] and r["rc"] == 0),
               nonzero_rc=sum(1 for r in results if r["rc"] != 0),
               no_result_line=sum(1 for r in results if r["npass"] is None),
               results=results)
json.dump(summary, open(os.path.join(ROOT, "data", "l1_rerun.json"), "w"), indent=1, ensure_ascii=False)
print()
print(f"=== L1 SUMMARY: {summary['clean']}/{summary['total']} clean | "
      f"rc!=0: {summary['nonzero_rc']} | 無 RESULT 行: {summary['no_result_line']} | "
      f"{summary['elapsed']}s ===")