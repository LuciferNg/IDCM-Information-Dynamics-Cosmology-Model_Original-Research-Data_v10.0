#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O232 — scripts/07: audit-verify（全鏈審計；可重跑）
=====================================================
範圍：本 O 全部 scripts 01–06、docs 01–07、四件套、data/logs、MANIFEST、register 狀態。

L1  六支正典腳本重跑：stdout 對正典 log byte-identical ＋ 兩跑 JSON 冪等
L2  獨立重算 headline（唔 import 原 script）：τ、ω_ring、A_U、13.8/τ、A★−τ、
    t_age(z) 表、JADES 0/2,282 與包絡單調、Q3 0/7
L3  文檔漂移：2/4→3/4 更正指針、四件套狀態、O213/原設問題節、docs/data 引用覆蓋、
    文檔數字對 data/log 忠實捨入追溯
L4  引用鏈：scripts/docs/data/logs 全部存在
F   四件套存在、MANIFEST 覆蓋＋sha、register state/待承接
G   markdown 表格 pipe 完整性

紀律：本檔唔改任何文檔；只重跑 scripts 01–06（自寫 data，內容應冪等）。
"""
import os, sys, json, ast, re, hashlib, subprocess, glob
from decimal import Decimal, getcontext
from mpmath import mp, mpf, sqrt, quad

mp.dps = 40
getcontext().prec = 50

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, "data")
LOGS = os.path.join(BASE, "logs")
DOCS = os.path.join(BASE, "docs")

SCRIPTS = [
    "01_idcm_age_ladder", "02_stellar_age_tail_test", "03_ceiling_criterion",
    "04_jades_age_ceiling", "05_r3_r4_definition_ladder", "06_stellar_age_ceiling_candidates",
    "08_r6_age_z_null", "09_r6_mass_binned", "10_r6_selection_proxies", "11_r6_sample_splits", "12_r6_uncover_crosssample", "13_quiescent_redefinition", "14_ceers_crosssample", "15_r6_highz_meta",
]
DATA_MAP = {
    "01_idcm_age_ladder": "01_idcm_age_ladder",
    "02_stellar_age_tail_test": "02_stellar_age_tail",
    "03_ceiling_criterion": "03_ceiling_criterion",
    "04_jades_age_ceiling": "04_jades_age_ceiling",
    "05_r3_r4_definition_ladder": "05_r3_r4_definition_ladder",
    "06_stellar_age_ceiling_candidates": "06_stellar_age_candidates",
    "08_r6_age_z_null": "08_r6_age_z_null",
    "09_r6_mass_binned": "09_r6_mass_binned",
    "10_r6_selection_proxies": "10_r6_selection_proxies",
    "11_r6_sample_splits": "11_r6_sample_splits",
    "12_r6_uncover_crosssample": "12_r6_uncover_crosssample",
    "13_quiescent_redefinition": "13_quiescent_redefinition",
    "14_ceers_crosssample": "14_ceers_crosssample",
    "15_r6_highz_meta": "15_r6_highz_meta",
}
FOUR = ["01_problem_record.md", "SESSION_START.md", "README.md", "final_result.md"]

results = []


def ck(name, cond, detail=""):
    results.append({"name": name, "pass": bool(cond), "detail": str(detail)})
    print(("[PASS] " if cond else "[FAIL] ") + name + ("  --  " + str(detail) if detail else ""))


def rd(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_json(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


print("=" * 80)
print("O232 / 07 — audit-verify（全鏈）")
print("=" * 80)

# ---------------- A. 檔案鏈 ----------------
print("\n[A] 檔案鏈")
for i, s in enumerate(SCRIPTS, 1):
    ck(f"A1 scripts/{i:02d} 存在", os.path.isfile(os.path.join(BASE, "scripts", s + ".py")), s)
ck("A1 scripts/07_audit_verify.py 存在", os.path.isfile(os.path.join(BASE, "scripts", "07_audit_verify.py")), "")
for s in SCRIPTS:
    lp = os.path.join(LOGS, s + ".out")
    jp = os.path.join(DATA, DATA_MAP[s] + ".json")
    ck(f"A2 {s}: log+json 存在", os.path.isfile(lp) and os.path.isfile(jp),
       f"log={os.path.isfile(lp)} json={os.path.isfile(jp)}")
docs = sorted(glob.glob(os.path.join(DOCS, "*.md")))
nums = [int(os.path.basename(p)[:2]) for p in docs]
ck("A3 docs 01–07 連續", nums == list(range(1, 8)), f"docs={nums}")
for s in SCRIPTS:
    t = rd(os.path.join(LOGS, s + ".out"))
    ok = bool(re.search(r"RESULT:|判決:|0 robust violations", t))
    ck(f"A4 {s}: log 有判決/RESULT", ok, "marker found" if ok else "no marker")
bad_paths = []
for f in glob.glob(os.path.join(BASE, "scripts", "[01][0-9]_*.py")):
    if os.path.basename(f) == "07_audit_verify.py":
        continue
    src = rd(f)
    for pat in (r"/home/wsl/Projects/IDCM/IDCM-v10\.0[^-]", r"/tmp/", r"/home/wsl/idcm_ckpt"):
        if re.search(pat, src):
            bad_paths.append(os.path.basename(f) + ":" + pat)
ck("A5 無 ghost path / /tmp 依賴", not bad_paths, str(bad_paths))
vac = []
for f in glob.glob(os.path.join(BASE, "scripts", "[01][0-9]_*.py")):
    tree = ast.parse(rd(f))
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and getattr(node.func, "id", "") == "check":
            if len(node.args) > 1 and isinstance(node.args[1], ast.Constant) and node.args[1].value is True:
                vac.append(os.path.basename(f) + ":" + str(node.lineno))
ck("A6 無 check(..., True) 空洞", not vac, str(vac))

# ---------------- B. L1 重跑 ----------------
print("\n[B] L1 重跑（stdout 對正典 log ＋ JSON 冪等）")
RERUN = "--no-rerun" not in sys.argv
if RERUN:
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    first_hashes = {}
    for s in SCRIPTS:
        p = subprocess.run([sys.executable, os.path.join("scripts", s + ".py")],
                           cwd=BASE, capture_output=True, text=True, env=env, timeout=300)
        ck(f"B1 {s} exit 0", p.returncode == 0, f"exit={p.returncode}")
        canon = rd(os.path.join(LOGS, s + ".out"))
        ck(f"B2 {s} stdout byte-identical", p.stdout == canon,
           "identical" if p.stdout == canon else "DIFF")
        jp = os.path.join(DATA, DATA_MAP[s] + ".json")
        first_hashes[s] = sha(jp) if os.path.isfile(jp) else None
    for s in SCRIPTS:
        p = subprocess.run([sys.executable, os.path.join("scripts", s + ".py")],
                           cwd=BASE, capture_output=True, text=True, env=env, timeout=300)
        jp = os.path.join(DATA, DATA_MAP[s] + ".json")
        h2 = sha(jp) if os.path.isfile(jp) else None
        ck(f"B3 {s} JSON 兩跑冪等", p.returncode == 0 and h2 == first_hashes[s],
           "identical" if h2 == first_hashes[s] else "DIFF")
else:
    ck("B skipped (--no-rerun)", True, "user requested")

# ---------------- C. L2 獨立重算 ----------------
print("\n[C] L2 獨立重算（不 import 原 script）")
d1 = load_json(os.path.join(DATA, "01_idcm_age_ladder.json"))
d3 = load_json(os.path.join(DATA, "03_ceiling_criterion.json"))
d4 = load_json(os.path.join(DATA, "04_jades_age_ceiling.json"))
d5 = load_json(os.path.join(DATA, "05_r3_r4_definition_ladder.json"))
d6 = load_json(os.path.join(DATA, "06_stellar_age_candidates.json"))

c_km_s = mpf("299792.458")
MPC_km = mpf("3.0856775814913673e19")
GYR_s = mpf("3.15576e16")
Rw = mpf(str(d1["idcm"]["R_world_Mpc"]))
tau_ind = (Rw * MPC_km / c_km_s) / GYR_s
tau_dat = mpf(str(d1["idcm"]["tau_Gyr"]))
ck("C1 τ = R_world/c（獨立）", abs(tau_ind - tau_dat) / tau_dat < mpf("1e-12"),
   f"ind={mp.nstr(tau_ind,12)} data={mp.nstr(tau_dat,12)}")

w_ring = mpf(str(d1["idcm"]["omega_ring"]))
tau_w = mpf("977.79222168") / w_ring
ck("C2 τ = 977.79222168/ω_ring", abs(tau_w - tau_dat) / tau_dat < mpf("1e-8"),
   f"{mp.nstr(tau_w,12)} vs {mp.nstr(tau_dat,12)}")

H0 = mpf("67.4"); Om = mpf("0.315")
Ht = (MPC_km / H0) / GYR_s
AU_ind = Ht * quad(lambda z: 1 / ((1 + z) * sqrt(Om * (1 + z) ** 3 + (1 - Om))), [0, 5000])
AU_dat = mpf(str(d3["lcdm"]["A_U_Gyr"]))
ck("C3 A_U = 積分（Planck 67.4/0.315）", abs(AU_ind - AU_dat) / AU_dat < mpf("1e-8"),
   f"ind={mp.nstr(AU_ind,12)} data={mp.nstr(AU_dat,12)}")


def lookback(z):
    z = mpf(str(z))
    return Ht * quad(lambda zp: 1 / ((1 + zp) * sqrt(Om * (1 + zp) ** 3 + (1 - Om))), [0, z])


def t_age(z):
    return AU_ind - lookback(z)


A_CMB = mpf("13.8")
r_138 = A_CMB / tau_dat
ck("C4 13.8/τ = 1.0244941", abs(r_138 - mpf("1.0244941")) < mpf("1e-7"), mp.nstr(r_138, 12))

Astar = mpf(str(d1["paper_2607_00764"]["A_star"]))
Ahi = mpf(str(d1["paper_2607_00764"]["A_star_hi"]))
Alo = mpf(str(d1["paper_2607_00764"]["A_star_lo"]))
sig = (Ahi - Alo) / 2
dlt = Astar - tau_dat
nsig = dlt / sig
ck("C5 A★−τ 與 σ 距離", abs(dlt - mpf(str(d1["tension"]["A_star_minus_tau_Gyr"]))) < mpf("1e-12")
   and abs(nsig - mpf(str(d1["tension"]["A_star_minus_tau_sigma_star"]))) < mpf("1e-10"),
   f"Δ={mp.nstr(dlt,8)} nsig={mp.nstr(nsig,6)}")

tab = d3["t_age_table"]
ck("C6 t_age(10)/t_age(17) 獨立積分", abs(t_age(10) - mpf(str(tab["10"]))) < mpf("1e-9")
   and abs(t_age(17) - mpf(str(tab["17"]))) < mpf("1e-9"),
   f"t10={mp.nstr(t_age(10),10)} t17={mp.nstr(t_age(17),10)}")

# C7 JADES 原始檔獨立重算
raw = os.path.join(DATA, "raw", "dlv.txt")
viol = 0; nrow = 0
bins = {b: [] for b in ["0-1", "1-2", "2-3", "3-4", "4-5", "5-6", "6-8"]}
with open(raw) as f:
    f.readline()
    for line in f:
        p = line.split()
        if len(p) < 20:
            continue
        try:
            z = float(p[4]); a50 = float(p[14])  # mwa_50 (2026-12-05 fix)
        except ValueError:
            continue
        nrow += 1
        ta = float(t_age(z))
        if a50 > ta:
            viol += 1
        if z < 1: bins["0-1"].append(a50)
        elif z < 2: bins["1-2"].append(a50)
        elif z < 3: bins["2-3"].append(a50)
        elif z < 4: bins["3-4"].append(a50)
        elif z < 5: bins["4-5"].append(a50)
        elif z < 6: bins["5-6"].append(a50)
        elif z < 8: bins["6-8"].append(a50)
env = [max(bins[b]) for b in sorted(bins)]
mono = all(env[i] >= env[i + 1] for i in range(len(env) - 1))
ck("C7 JADES 0/2,282 且包絡單調（原始檔重算）",
   nrow == d4["N"] and viol == d4["violations"]["mwa50"] and mono,
   f"N={nrow} viol={viol} env={['%.2f' % x for x in env]}")

robust = [c for c in d6["candidates"] if c["verdict"].startswith("🔴")]
ck("C8 Q3 穩健超齡 0/7", len(robust) == 0, f"robust={len(robust)}/{len(d6['candidates'])}")

# ---------------- D. L3 文檔漂移 ----------------
print("\n[D] L3 文檔漂移")
doc02 = rd(os.path.join(DOCS, "02_r1_rendering_depth_verdict.md"))
p1 = rd(os.path.join(BASE, "01_problem_record.md"))
ss = rd(os.path.join(BASE, "SESSION_START.md"))
fr = rd(os.path.join(BASE, "final_result.md"))
rm = rd(os.path.join(BASE, "README.md")) if os.path.isfile(os.path.join(BASE, "README.md")) else ""


def stale_24_ok(text):
    lines = text.splitlines()
    bad = []
    for i, ln in enumerate(lines):
        if re.search(r"(?<![0-9])2/4(?![0-9])", ln):
            win = "\n".join(lines[max(0, i - 12):i + 13])
            if not re.search(r"3/4|更正|pre-patch|現行 code|作廢|§十四|見 §", win):
                bad.append(i + 1)
    return bad


b02 = stale_24_ok(doc02)
ck("D1 docs/02 的 2/4 均有更正指針（現行 3/4）", not b02 and "3/4" in doc02, f"bad_lines={b02}")
b01 = stale_24_ok(p1)
ck("D2 01_problem_record 的 2/4 均有更正指針", not b01, f"bad_lines={b01}")

for f, t in [("01_problem_record", p1), ("SESSION_START", ss), ("README", rm), ("final_result", fr)]:
    ck(f"D3 {f} 狀態行 closed+🟢", re.search(r"closed", t, re.I) is not None and "🟢" in t,
       f"closed={'closed' in t.lower()} green={'🟢' in t}")
ck("D4 SESSION_START 含 O213 裁決＋原設問題節",
   "O213" in ss and ("原設問題" in ss or "十六" in ss), "")
ck("D5 final_result 含 3/4 與正交裁決", "3/4" in fr and "正交" in fr, "")


def near_pointer(text, needle, ptr, window=8):
    lines = text.splitlines()
    bad = []
    for i, ln in enumerate(lines):
        if needle in ln:
            win = "\n".join(lines[max(0, i - window):i + window + 1])
            if not re.search(ptr, win):
                bad.append(i + 1)
    return bad


b9 = near_pointer(p1, "本 O 現未閉合", r"附註（2026-12-05 audit）", 6)
ck("D9 「未閉合」原文有就近更正指針", not b9, str(b9))
b10 = near_pointer(p1, "R5 🔄 已 handoff", r"O213|已裁定", 8)
ck("D10 R5 🔄 原文有就近裁定指針", not b10, str(b10))
doc03 = rd(os.path.join(DOCS, "03_r6_highz_ceiling_verdict.md"))
ck("D11 docs/03 有 mwa50 更正值＋mwa16 說明", "5.912" in doc03 and "mwa16" in doc03, "")
ck("D12 01 有 mwa50 更正值＋ρ 更正", "5.912" in p1 and "0.8045" in p1, "")

all_doc_names = [os.path.basename(p) for p in docs]
missing_doc_ref = [n for n in all_doc_names if n not in p1 and n not in rm]
ck("D6 全部 docs 被 01_problem_record/README 引用", not missing_doc_ref, str(missing_doc_ref))

jsons = sorted(glob.glob(os.path.join(DATA, "0[0-9]_*.json")))
alltext = p1 + ss + fr + rm + "".join(rd(p) for p in docs)
missing_json = [os.path.basename(j) for j in jsons if os.path.basename(j) not in alltext]
ck("D7 全部 data json 被文檔具名引用", not missing_json, str(missing_json))

# D8 數字追溯（忠實捨入配對）
pool = []
def collect(o):
    if isinstance(o, bool):
        return
    if isinstance(o, (int, float)):
        pool.append(float(o))
    elif isinstance(o, str):
        for m in re.findall(r"-?\d+\.\d+(?:[eE][+-]?\d+)?", o.replace("−", "-")):
            try: pool.append(float(m))
            except ValueError: pass
    elif isinstance(o, dict):
        for v in o.values(): collect(v)
    elif isinstance(o, list):
        for v in o: collect(v)

for j in jsons:
    collect(load_json(j))
for lf in glob.glob(os.path.join(LOGS, "*.out")):
    for m in re.findall(r"-?\d+\.\d{4,}", rd(lf).replace("−", "-")):
        try: pool.append(float(m))
        except ValueError: pass

ALLOW = {"0.8013", "0.6992"}  # 2026-12-05 索引更正前之歷史值（原文保留；現行 = 0.8045/0.7053，見 docs/03 §8）
untraced = []
ntok = 0
for p in docs + [os.path.join(BASE, f) for f in ["01_problem_record.md", "SESSION_START.md", "final_result.md", "README.md"]]:
    if not os.path.isfile(p):
        continue
    txt = rd(p).replace("−", "-")
    txt = re.sub(r"(?:arXiv[:\s]*|doi[:\s]*|10\.\d{4,}/)\S+", " ", txt, flags=re.I)
    for m in re.finditer(r"(?<![\d.])-?\d+\.\d{4,}(?:[eE][+-]?\d+)?", txt):
        tok = m.group(0)
        if tok.lstrip("-") in ALLOW:
            continue
        ntok += 1
        d = Decimal(tok)
        dec = len(tok.split(".")[-1].split("e")[0].split("E")[0])
        tol = Decimal(5) * Decimal(10) ** (-dec - 1)
        hit = False
        for v in pool:
            if abs(Decimal(str(v)) - d) <= tol + abs(d) * Decimal("1e-12"):
                hit = True; break
        if not hit:
            untraced.append(os.path.basename(p) + ":" + tok)
ck("D8 文檔 ≥4dp 數字可追溯（忠實捨入）", not untraced,
   f"tokens={ntok} untraced={len(untraced)} :: " + "; ".join(sorted(set(untraced))[:12]))

# ---------------- E. L4 引用鏈 ----------------
print("\n[E] L4 引用鏈")
refs = set(re.findall(r"(?<![\w/])((?:scripts|docs|data|logs)/[0-9]{2}_[A-Za-z0-9_\-]+\.(?:py|md|json|out))", alltext))
missing_refs = sorted(r for r in refs if not os.path.isfile(os.path.join(BASE, r)))
ck("E1 全部 scripts/docs/data/logs 引用存在", not missing_refs, f"refs={len(refs)} missing={missing_refs}")

# ---------------- F. 四件套 / MANIFEST / register ----------------
print("\n[F] 四件套 / MANIFEST / register")
for f in FOUR:
    ck(f"F1 四件套 {f} 存在", os.path.isfile(os.path.join(BASE, f)), "")
manp = os.path.join(DATA, "MANIFEST.json")
if os.path.isfile(manp):
    man = load_json(manp)
    listed = {e["path"]: e["sha256"] for e in man.get("files", [])}
    untracked = set(man.get("untracked_by_design", [])) | {"data/MANIFEST.json"}
    disk = []
    for root, dirs, files in os.walk(BASE):
        dirs[:] = [d for d in dirs if d != "__pycache__"]
        for fn in files:
            rel = os.path.relpath(os.path.join(root, fn), BASE)
            if rel in untracked:
                continue
            disk.append(rel)
    missing = [r for r in disk if r not in listed]
    bad = [r for r, h in listed.items() if os.path.isfile(os.path.join(BASE, r)) and sha(os.path.join(BASE, r)) != h]
    ck("F2 MANIFEST 覆蓋＋sha", not missing and not bad,
       f"disk={len(disk)} listed={len(listed)} missing={missing[:5]} sha_bad={bad[:5]}")
else:
    ck("F2 MANIFEST 存在", False, "data/MANIFEST.json missing")

reg_candidates = [
    os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(BASE))), "problem_register", "register.jsonl"),
    os.path.join(os.path.dirname(BASE), "..", "..", "problem_register", "register.jsonl"),
    os.path.join(BASE, "..", "..", "..", "..", "problem_register", "register.jsonl"),
]
regp = next((os.path.abspath(p) for p in reg_candidates if os.path.isfile(p)), None)
if regp:
    events = [json.loads(l) for l in open(regp, encoding="utf-8") if l.strip()]
    o232 = [e for e in events if e.get("pid") == "O232" or e.get("target_pid") == "O232"]
    last_state = None
    for e in o232:
        if e.get("pid") == "O232" and e.get("state"):
            last_state = e["state"]
    incoming = [e for e in o232 if e.get("kind") == "handed_off" and e.get("target_pid") == "O232"]
    ck("F3 register: O232 state=closed", last_state == "closed", f"last_state={last_state} reg={regp}")
    ck("F4 register: O232 待承接 handoff = 0", len(incoming) == 0, f"incoming={len(incoming)}")
else:
    ck("F3 register 可定位", False, "register.jsonl not found")

# ---------------- G. 表格完整性 ----------------
print("\n[G] markdown 表格")
bad_tables = []
for p in docs + [os.path.join(BASE, f) for f in ["01_problem_record.md", "SESSION_START.md", "final_result.md", "README.md"]]:
    if not os.path.isfile(p):
        continue
    lines = rd(p).splitlines()
    i = 0
    while i < len(lines):
        if lines[i].strip().startswith("|") and i + 1 < len(lines) and re.match(r"^\s*\|[\s:\-|]+\|\s*$", lines[i + 1]):
            ncol = lines[i].count("|")
            j = i + 2
            while j < len(lines) and lines[j].strip().startswith("|"):
                if lines[j].count("|") != ncol:
                    bad_tables.append(f"{os.path.basename(p)}:{j+1}")
                j += 1
            i = j
        else:
            i += 1
ck("G1 表格 pipe 完整性", not bad_tables, str(bad_tables[:8]))

# ---------------- 匯總 ----------------
npass = sum(1 for r in results if r["pass"])
nfail = len(results) - npass
print("\n" + "=" * 80)
print(f"RESULT: {npass}/{len(results)} PASS, {nfail} FAIL")
print("=" * 80)

out = {
    "script": "07_audit_verify.py",
    "scope": "O232 full-chain audit (scripts 01-06, docs 01-07, four-piece, MANIFEST, register)",
    "n_pass": npass,
    "n_fail": nfail,
    "n_total": len(results),
    "checks": results,
}
with open(os.path.join(DATA, "07_audit_verify.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)
print("data/07_audit_verify.json written.")
sys.exit(0 if nfail == 0 else 1)