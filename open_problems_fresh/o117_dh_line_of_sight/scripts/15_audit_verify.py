#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O117/15 -- AUDIT-VERIFY (2026-12-31)
====================================
Layers:
  A  inventory & coverage (scripts 01..16, docs 01..09, data, four-piece)
  B  rerun 01-14 + 16 in a temp sandbox: rc + PASS counts + by-design FAILs
  C  first-principles recomputation (mpmath 40 dps; independent of L1 scripts)
  D  doc-token checks (current docs contain the canonical numbers)
  E  state / four-piece consistency & ghost-handoff handling markers
  F  problem_register state (O117 closed, pending 0)

Writes data/15_audit_verify.json.  Prints PASS: n/n.
"""
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import mpmath as mp

mp.mp.dps = 40
PI = mp.pi

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SCR = HERE
DOCS = ROOT / "docs"
DAT = ROOT / "data"
REGDIR = Path("/home/wsl/Projects/IDCM-Original/problem_register")

PASS = 0
FAIL = 0
DETAIL = []


def chk(name, cond, detail=""):
    global PASS, FAIL
    if cond:
        PASS += 1
        flag = "  [PASS] "
    else:
        FAIL += 1
        flag = "  [FAIL] "
    line = flag + name + (("  -- " + str(detail)) if detail != "" else "")
    print(line)
    DETAIL.append(line)
    return bool(cond)


def rd(p):
    return Path(p).read_text(encoding="utf-8")


print("=" * 78)
print("  O117/15 -- AUDIT-VERIFY (2026-12-31)")
print("=" * 78)

print("\nA. INVENTORY & COVERAGE")
scripts = sorted(f for f in os.listdir(SCR) if f.endswith(".py"))
snums = sorted(int(f[:2]) for f in scripts)
chk("A1 scripts/ == 01..16 contiguous (n=16)", snums == list(range(1, 17)), f"n={len(scripts)}")
docs = sorted(f for f in os.listdir(DOCS) if f.endswith(".md"))
dnums = sorted(int(f[:2]) for f in docs)
chk("A2 docs/ == 01..09 contiguous", dnums == list(range(1, 10)), f"{len(docs)} docs")

texts = {"docs/" + f: rd(DOCS / f) for f in docs}
for f in ["README.md", "final_result.md", "problem_start.md"]:
    if (ROOT / f).exists():
        texts[f] = rd(ROOT / f)

refnums = set()
bad = []
for name, txt in texts.items():
    for m in re.finditer(r"scripts/(\d{2})(?:\s*[–-]\s*(\d{2}))?", txt):
        a = int(m.group(1))
        b = int(m.group(2)) if m.group(2) else a
        for n in range(a, b + 1):
            refnums.add(n)
            if n not in set(snums):
                bad.append((name, n))
chk("A3 docs/root script refs all resolve (no dangling)", not bad, str(bad[:6]))
missing_ref = sorted(set(range(1, 17)) - refnums)
chk("A4 every script 01..16 is referenced in docs/root", not missing_ref, missing_ref)

data_files = sorted(f for f in os.listdir(DAT) if f.endswith(".json"))
prod = []
for f in scripts:
    txt = rd(SCR / f)
    if "data/" in txt:
        prod.append(int(f[:2]))
missing_data = [n for n in prod if n != 15 and not any(x.startswith(f"{n:02d}") for x in data_files)]
chk("A5 data/*.json exists for each data-writing script (excl. self)", not missing_data, missing_data)
badjson = []
for f in data_files:
    try:
        json.loads(rd(DAT / f))
    except Exception as e:
        badjson.append((f, str(e)))
chk("A6 all data/*.json parse as valid JSON", not badjson, str(badjson[:3]))

four = ["problem_start.md", "SESSION_START.md", "README.md", "final_result.md"]
missing_four = [f for f in four if not (ROOT / f).exists()]
chk("A7 four-piece present (problem_start/SESSION_START/README/final_result)", not missing_four, missing_four)
chk("A8 01_problem_record.md present in docs/", (DOCS / "01_problem_record.md").exists())

# ---------------------------------------------------------------- B
print("\nB. RERUN 01-14 + 16 IN SANDBOX (rc / PASS counts)")
tmp = tempfile.mkdtemp(prefix="o117_audit_")
os.makedirs(os.path.join(tmp, "data"), exist_ok=True)
exp = {"01": (7, 8), "02": (4, 4), "03": (3, 4), "04": (1, 1),
       "10": (7, 7), "11": (6, 6), "12": (4, 4), "13": (6, 6), "14": (6, 6), "16": (9, 9)}
outs = {}
rc_bad = []
pair_bad = []
for fn in scripts:
    n = fn[:2]
    if n == "15":
        continue
    p = subprocess.run([sys.executable, str(SCR / fn)], cwd=tmp, capture_output=True, text=True, timeout=300)
    out = p.stdout + p.stderr
    outs[n] = out
    if p.returncode != 0:
        rc_bad.append((fn, p.returncode))
    m = re.findall(r"PASS:\s*(\d+)/(\d+)", out)
    if n in exp:
        got = (int(m[-1][0]), int(m[-1][1])) if m else None
        if got != exp[n]:
            pair_bad.append((fn, got, exp[n]))
chk("B1 all 15 rerun scripts exit 0", not rc_bad, str(rc_bad[:4]))
chk("B2 PASS counts match expectations (01 7/8, 03 3/4 are by-design)",
    not pair_bad, str(pair_bad[:4]))
chk("B3 script 01 expected FAIL present (should-fail baseline)",
    ("DH/rd χ² < 30 (should fail)" in outs.get("01", "")) and ("FAIL" in outs.get("01", "")))
chk("B4 script 03 expected FAIL present (C1 != C_DM diagnostic)",
    ("C₁ derived ≈ C_DM" in outs.get("03", "")) and ("FAIL" in outs.get("03", "")))
chk("B5 script 05 cos-sum analytic now Match: True", "Match: True" in outs.get("05", ""))
chk("B6 scripts 05-09, 14, 16 outputs have no Traceback",
    all("Traceback" not in outs.get(k, "") for k in ["05", "06", "07", "08", "09", "14", "16"]))

# ---------------------------------------------------------------- C
print("\nC. FIRST-PRINCIPLES RECOMPUTATION (mpmath 40 dps)")

R = mp.mpf("4129.94")
RD = PI * R / 88 * mp.mpf(420) / 421
PHI = (1 + mp.sqrt(5)) / 2
PHI_INV = 1 / PHI
SIG_PHI = mp.mpf("0.5") * mp.log(PHI) / mp.log(4)
C_DM = mp.mpf("-0.1697331557")
C_DH = C_DM * 4 / 3

T6 = [
    ("LRG1", "0.510", "1.6300", "0.0317", "21.863", "0.425", "0.429"),
    ("LRG2", "0.706", "1.6387", "0.0278", "19.455", "0.330", "0.334"),
    ("LRG3+ELG1", "0.934", "1.6845", "0.0184", "17.641", "0.193", "0.201"),
    ("ELG2", "1.321", "1.6245", "0.0253", "14.176", "0.221", "0.225"),
    ("QSO", "1.484", "1.5719", "0.0633", "12.817", "0.516", "0.518"),
    ("Lyalpha", "2.330", "1.4192", "0.0166", "8.632", "0.101", "0.532"),
]


def ell(z):
    return mp.log(1 + z) / mp.log(4)


def dk(l):
    return PHI_INV ** 3 * mp.exp(-(l - mp.mpf("0.5")) ** 2 / (2 * SIG_PHI ** 2))


def dg(l):
    return C_DH * (l - mp.mpf("0.5")) * (1 - mp.mpf(4) ** (-l))


def DH_o117(z):
    l = ell(z)
    return R * (1 + dk(l) + dg(l)) / (1 + z)


def arch_M(l):
    lt = mp.log(3) / mp.log(4)
    nc = 22 + 4 * mp.sin(PI * l) if l < lt else mp.mpf(22)
    return mp.sec(PI * nc / 88)


def DH_arch(z):
    l = ell(z)
    return R * mp.mpf(4) ** (-l) * arch_M(l) / mp.log(4)


chi_dh_t6 = mp.mpf(0)
chi_dh_o117 = mp.mpf(0)
chi_arch = mp.mpf(0)
rr = []
for nm, zs, mos, sg, dhs, sht, sho in T6:
    z = mp.mpf(zs)
    chi_dh_t6 += ((DH_o117(z) / RD - mp.mpf(dhs)) / mp.mpf(sht)) ** 2
    chi_dh_o117 += ((DH_o117(z) / RD - mp.mpf(dhs)) / mp.mpf(sho)) ** 2
    arch_pred = DH_arch(z) / RD
    pu = (arch_pred - mp.mpf(dhs)) / mp.mpf(sht)
    chi_arch += pu ** 2
    rr.append(float(pu))

chk("C1 chi2(D_H) O117 param + Table-6 sigma = 29.5047",
    abs(chi_dh_t6 - mp.mpf("29.5047")) < mp.mpf("1e-3"), mp.nstr(chi_dh_t6, 10))
chk("C2 chi2(D_H) O117 param + O117 error set = 7.4124",
    abs(chi_dh_o117 - mp.mpf("7.4124")) < mp.mpf("1e-3"), mp.nstr(chi_dh_o117, 10))
chk("C3 chi2(D_H) O170 arch kernel = 3.4711966",
    abs(chi_arch - mp.mpf("3.4711966")) < mp.mpf("1e-5"), mp.nstr(chi_arch, 12))
rr = rr  # model-obs convention (DH pulls; identical to M pulls)
exp_res = [-0.66, 0.35, -0.91, 1.05, 0.95, -0.30]
chk("C4 arch six residuals (model-obs): -0.66/+0.35/-0.91/+1.05/+0.95/-0.30",
    all(abs(a - b) < 0.011 for a, b in zip(rr, exp_res)), [round(x, 3) for x in rr])
zL = mp.mpf("2.330")
ly_dh_arch = DH_arch(zL) / RD
chk("C5 Lyalpha arch D_H pred=8.6016, pull=-0.30 sigma",
    abs(ly_dh_arch - mp.mpf("8.6016")) < mp.mpf("5e-4")
    and abs((ly_dh_arch - mp.mpf("8.632")) / mp.mpf("0.101") + mp.mpf("0.30")) < mp.mpf("0.02"),
    mp.nstr(ly_dh_arch, 8))
chk("C6 r_d = pi R/88 * 420/421 = 147.088303", abs(RD - mp.mpf("147.088303")) < mp.mpf("1e-6"), mp.nstr(RD, 10))
chk("C7 C_DM=-0.1697331557, C_DH=C_DM*4/3=-0.2263108743",
    abs(C_DM + mp.mpf("0.1697331557")) < mp.mpf("1e-10") and abs(C_DH + mp.mpf("0.2263108743")) < mp.mpf("1e-10"))
S = mp.fsum(mp.tan(PI * n / 88) ** 2 for n in range(1, 44))
chk("C8 sum tan^2(n pi/88), n=1..43 == 1247 EXACT", abs(S - 1247) < mp.mpf("1e-30"), mp.nstr(S, 20))
chk("C9 octagon sec: sec(pi/4)=sqrt2; sec(pi/8)^2=4-2sqrt2; sec(3pi/8)^2=4+2sqrt2",
    abs(mp.sec(PI / 4) ** 2 - 2) < mp.mpf("1e-30")
    and abs(mp.sec(PI / 8) ** 2 - (4 - 2 * mp.sqrt(2))) < mp.mpf("1e-30")
    and abs(mp.sec(3 * PI / 8) ** 2 - (4 + 2 * mp.sqrt(2))) < mp.mpf("1e-30"))
Mmax = mp.sec(PI * 26 / 88)
chk("C10 M_max = sec(pi*26/88) = 1.668675567", abs(Mmax - mp.mpf("1.668675567")) < mp.mpf("1e-9"), mp.nstr(Mmax, 12))
ncend = 22 + 4 * mp.sin(PI * mp.log(3) / mp.log(4))
chk("C11 n_c domain max 26 at ell=1/2; endpoint 24.4269",
    abs(ncend - mp.mpf("24.4269167")) < mp.mpf("1e-6"), mp.nstr(ncend, 10))
chk("C12 1247 mod 88 = 15; 1247 = 29*43", (1247 % 88 == 15) and (29 * 43 == 1247))

# O169 law (for docs/08 / handoff)
BNEW = 22 / mp.fsum(mp.cos(PI * n / 88) for n in range(1, 23))
SEC = {n: 1 / mp.cos(PI * n / 88) for n in range(1, 45)}


def bsec(K):
    return mp.fsum(SEC[n] for n in range(1, K + 1)) / K


def E6(l):
    z = mp.mpf(4) ** l - 1
    K = int(mp.nint(21 + 7 * z / 17))
    return 1 + l + (bsec(K) - 1) * (1 - mp.mpf(4) ** (-6 * l))


def DM6(l):
    return R * (1 - mp.mpf(4) ** (-l)) * E6(l)


def DH6_der(z):
    dz = mp.mpf("1e-8")
    return (DM6(ell(z + dz)) - DM6(ell(z - dz))) / (2 * dz)


c_dm6 = mp.mpf(0)
c_dh6 = mp.mpf(0)
for nm, zs, mos, sg, dhs, sht, sho in T6:
    z = mp.mpf(zs)
    dm_o = mp.mpf({"LRG1": "13.588", "LRG2": "17.351", "LRG3+ELG1": "21.576",
                   "ELG2": "27.601", "QSO": "30.512", "Lyalpha": "38.988"}[nm])
    sm = mp.mpf({"LRG1": "0.167", "LRG2": "0.177", "LRG3+ELG1": "0.152",
                 "ELG2": "0.318", "QSO": "0.760", "Lyalpha": "0.531"}[nm])
    c_dm6 += ((DM6(ell(z)) / RD - dm_o) / sm) ** 2
    c_dh6 += ((DH6_der(z) / RD - mp.mpf(dhs)) / mp.mpf(sht)) ** 2
chk("C13 O169 m=6 law D_M chi2 = 3.6256; D_H(dD_M/dz) = 55.6967",
    abs(c_dm6 - mp.mpf("3.6256")) < mp.mpf("5e-4") and abs(c_dh6 - mp.mpf("55.6967")) < mp.mpf("5e-3"),
    f"DM={mp.nstr(c_dm6, 8)} DHder={mp.nstr(c_dh6, 8)}")

# ---------------------------------------------------------------- D
print("\nD. DOC-TOKEN CHECKS")
needles = [
    ("03", "29.50"), ("03", "7.41"), ("03", "−4.76"), ("03", "12.81"), ("03", "9.65"), ("03", "7/7 PASS"),
    ("04", "3.4712"), ("04", "0.5785"), ("04", "17.2375"), ("04", "71.157"), ("04", "6/6 PASS"),
    ("05", "4.65"), ("05", "1.71"), ("05", "4/4 PASS"),
    ("06", "1247"), ("06", "1.0824"), ("06", "6/6 PASS"),
    ("07", "1.6686756"), ("07", "1.5546"), ("07", "26.0"), ("07", "6/6 PASS"),
    ("08", "3.6256"), ("08", "55.6967"), ("08", "3.4712"), ("08", "9/9 PASS"),
]
bad_n = []
for dn, tok in needles:
    fn = next((f for f in docs if f.startswith(dn)), None)
    if fn is None or tok not in rd(DOCS / fn):
        bad_n.append((dn, tok))
chk("D1 current-doc numeric tokens all present", not bad_n, str(bad_n[:6]))

# ---------------------------------------------------------------- E
print("\nE. STATE / FOUR-PIECE CONSISTENCY & GHOST-HANDOFF HANDLING")
readme = rd(ROOT / "README.md") if (ROOT / "README.md").exists() else ""
finalr = rd(ROOT / "final_result.md") if (ROOT / "final_result.md").exists() else ""
start = rd(ROOT / "problem_start.md") if (ROOT / "problem_start.md").exists() else ""
sess = rd(ROOT / "SESSION_START.md")
doc01 = rd(DOCS / "01_problem_record.md")
chk("E1 README/final_result/problem_start state line says 🟢 closed",
    all(("🟢" in t and "已閉合" in t) for t in (readme, finalr, start)))
chk("E2 docs/01 header keeps 🟢 已閉合（診斷性）", "🟢 已閉合（診斷性）" in doc01)
chk("E3 SESSION_START carries final state pointer (🟢 已閉合（診斷性）)",
    "🟢 已閉合（診斷性）" in sess)
chk("E4 ghost-handoff handling markers appended to SESSION_START (>=2)",
    sess.count("處理狀況") >= 2, sess.count("處理狀況"))
chk("E5 stale-claim pointers present in docs/01,03,04",
    all("2026-12-31 審計補註" in rd(DOCS / f) for f in
        ["01_problem_record.md", "03_desi_table6_error_correction.md", "04_radial_kernel_supersession.md"]))
chk("E6 timeline index extended (T11..T14 present in docs/01)",
    all(t in doc01 for t in ["T11", "T12", "T13", "T14"]))

# ---------------------------------------------------------------- F
print("\nF. REGISTER STATE (O117)")
try:
    rr = subprocess.run([sys.executable, str(REGDIR / "register.py"), "status", "--pid", "O117"],
                        cwd=str(REGDIR), capture_output=True, text=True, timeout=120)
    regout = rr.stdout + rr.stderr
    chk("F1 register.py status --pid O117 exit 0", rr.returncode == 0, rr.returncode)
    lines = [ln for ln in regout.splitlines() if "O117" in ln and "v10.0" in ln]
    okstate = bool(lines) and ("closed" in lines[0].lower())
    chk("F2 register state O117 = closed", okstate, lines[0] if lines else "no row")
    chk("F3 register pending = 0", "待承接 0" in regout,
        (re.search(r"待承接\s*\d+", regout).group(0) if re.search(r"待承接\s*\d+", regout) else "?"))
except Exception as e:
    chk("F1 register.py status --pid O117 exit 0", False, str(e))
    chk("F2 register state O117 = closed", False)
    chk("F3 register pending = 0", False)

# ---------------------------------------------------------------- summary
print("\n" + "=" * 78)
print("  SUMMARY")
print("=" * 78)
print(f"  PASS: {PASS}/{PASS+FAIL}")
out = {"script": "15_audit_verify.py", "date": "2026-12-31",
       "pass": PASS, "fail": FAIL, "checks": DETAIL}
with open(DAT / "15_audit_verify.json", "w", encoding="utf-8") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("  saved -> data/15_audit_verify.json")
