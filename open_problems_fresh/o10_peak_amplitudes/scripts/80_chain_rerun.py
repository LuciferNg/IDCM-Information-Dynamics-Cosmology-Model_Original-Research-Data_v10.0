#!/usr/bin/env python3
"""
O10 80: 全鏈重跑 audit-verify（兩跑一致 ＋ 產物零漂移）  2026-12-26
=================================================================
1. 全 O 目錄備份 → <HOME>/backups/o10_pre_audit_<date>（已存在即略，唔覆蓋舊備份）
2. 逐支 scripts/01..77（**推導鏈**；78/79/80 = 審計層，另跑，避免自引漂移噪音）跑兩次
   （cwd = 本 O 目錄，PYTHONDONTWRITEBYTECODE=1，timeout 180s）
   記錄：rc、stdout sha256（兩跑是否 identical）、stderr 尾 2 行
   已知作廢腳本（rc≠0 但判詞無關，見 AUDIT_VERIFY_20261226.md §三）列入 KNOWN_OBSOLETE
3. 跑完逐個 data/*.json ＋ 根目錄 *.md 與備份逐 byte 比對 → 漂移清單
4. 產物：data/80_rerun_summary.json ／ logs/80/<script>.txt（逐支 stdout）

跑法：cd open_problems_fresh/o10_peak_amplitudes && /usr/bin/python3 scripts/80_chain_rerun.py
"""
import os, sys, json, hashlib, shutil, subprocess, time, platform

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SD = os.path.join(HERE, "scripts")
DD = os.path.join(HERE, "data")
LOGS = os.path.join(HERE, "logs", "80")
BK = os.path.join(os.path.expanduser("~"), "backups", "o10_pre_audit_20261226")
PY = "/usr/bin/python3"
DATE = "2026-12-26"

os.makedirs(LOGS, exist_ok=True)

# ── 1. 備份 ────────────────────────────────────────────────────────────────
if not os.path.isdir(BK):
    os.makedirs(BK, exist_ok=True)
    for sub in ("", "scripts", "data", "logs"):
        s = os.path.join(HERE, sub) if sub else HERE
        d = os.path.join(BK, sub) if sub else BK
        if not os.path.isdir(s):
            continue
        os.makedirs(d, exist_ok=True)
        for f in os.listdir(s):
            p = os.path.join(s, f)
            if os.path.isfile(p):
                shutil.copy2(p, os.path.join(d, f))
    print("[backup] 已建備份 ->", BK)
else:
    print("[backup] 備份已存在（保留原備份，唔覆蓋）->", BK)

def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()

def snap():
    m = {}
    for d in (DD, HERE):
        for f in sorted(os.listdir(d)):
            p = os.path.join(d, f)
            if os.path.isfile(p):
                m[os.path.relpath(p, HERE)] = sha(p)
    return m

before = snap()

# ── 2. 全鏈兩跑 ────────────────────────────────────────────────────────────
AUDIT_LAYER = ("78_register_inbound_verify.py", "79_audit_verify.py", "80_chain_rerun.py")
KNOWN_OBSOLETE = {
    "16_spt_parse.py": "已由 17_spt_parse_fix.py 取代（rc=0）",
    "22_pair_asymmetry.py": "簡併對前提已作廢（真峰 5 個）",
    "27_dip_correction.py": "簡併對前提已作廢（真峰 5 個）",
    "51_prime_silk.py": "已由 52_prime_silk_fixed.py 取代（rc=0）",
}
scripts = [f for f in sorted(os.listdir(SD))
           if f.endswith(".py") and f not in AUDIT_LAYER]
env = dict(os.environ)
env["PYTHONDONTWRITEBYTECODE"] = "1"
res = []
print(f"[run] {len(scripts)} 支推導鏈 scripts（01–77）× 2 跑（timeout 180s each）；"
      f"審計層 {AUDIT_LAYER} 另跑")
for i, f in enumerate(scripts, 1):
    p = os.path.join(SD, f)
    hs, rcs, errs, out1 = [], [], [], ""
    for k in (1, 2):
        try:
            r = subprocess.run([PY, p], cwd=HERE, capture_output=True, text=True,
                               timeout=180, env=env)
            hs.append(hashlib.sha256(r.stdout.encode()).hexdigest())
            rcs.append(r.returncode)
            errs.append((r.stderr or "").strip().splitlines()[-2:] if r.stderr else [])
            if k == 1:
                out1 = r.stdout
        except subprocess.TimeoutExpired:
            hs.append("TIMEOUT"); rcs.append(-9); errs.append(["TIMEOUT"]); out1 = ""
    open(os.path.join(LOGS, f + ".txt"), "w").write(out1)
    same = (hs[0] == hs[1]) and hs[0] != "TIMEOUT"
    rec = {"script": f, "rc": rcs, "identical": same,
           "stdout_sha": hs[0][:16], "stderr_tail": errs[0] if errs else []}
    res.append(rec)
    print(f"  [{i:>2}/{len(scripts)}] {f:<40} rc={rcs} identical={same}")
    if rcs[0] != 0:
        print("        stderr:", (errs[0] or [])[-1] if errs and errs[0] else "")

# ── 3. 漂移比對 ────────────────────────────────────────────────────────────
after = snap()
SELF_OUT = {"data/78_register_inbound.json", "data/79_audit_verify.json", "data/80_rerun_summary.json"}
drift = {k: (before.get(k), after.get(k)) for k in after
         if before.get(k) != after.get(k) and k not in SELF_OUT}
self_changed = sorted(k for k in after if before.get(k) != after.get(k) and k in SELF_OUT)
newf = [k for k in after if k not in before]
print(f"\n[drift] 推導鏈產物內容變動 {len(drift)} 個；新增 {len(newf)} 個")
for k in sorted(drift):
    print("   CHANGED", k)
for k in sorted(newf):
    print("   NEW    ", k)
print(f"   （審計層自身輸出 {len(self_changed)} 個 {self_changed} —— 佢們內容含動態計數／自引清單，"
      f"逐跑必變，唔計入漂移）")

npass = sum(1 for r in res if r["rc"][0] == 0)
nident = sum(1 for r in res if r["identical"])
fails = [r["script"] for r in res if r["rc"][0] != 0]
known = [f for f in fails if f in KNOWN_OBSOLETE]
unexpected = [f for f in fails if f not in KNOWN_OBSOLETE]
print(f"\n[fail] rc≠0: {fails}")
print(f"       已知作廢 {len(known)}: {[(f, KNOWN_OBSOLETE[f]) for f in known]}")
print(f"       ⚠ 未預期 {len(unexpected)}: {unexpected}")
print(f"\n[summary] rc0 {npass}/{len(res)} ｜ 兩跑 identical {nident}/{len(res)} ｜ 漂移檔 {len(drift)}")

extra = {}
for d in ("16_spt_parse.py", "22_pair_asymmetry.py", "27_dip_correction.py", "51_prime_silk.py"):
    extra[d] = KNOWN_OBSOLETE[d]

summary = {"date": DATE, "python": PY, "python_version": platform.python_version(),
           "scripts_total": len(scripts), "rc0": npass, "identical": nident,
           "known_obsolete": extra, "fail": fails, "unexpected_fail": unexpected,
           "backup_dir": BK, "drift": sorted(drift), "new_files": sorted(newf),
           "audit_layer_self_outputs_excluded": self_changed,
           "results": res}
with open(os.path.join(DD, "80_rerun_summary.json"), "w") as fh:
    json.dump(summary, fh, indent=2, ensure_ascii=False)
print("已儲存: data/80_rerun_summary.json")
