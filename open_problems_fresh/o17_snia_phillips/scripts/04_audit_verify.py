#!/usr/bin/env python3
"""
O17: 全鏈 audit-verify (2026-12-26)
====================================
範圍: 本主題所有推導腳本與文檔（flat 型：root 文檔 + scripts/）。
判據:
  A 檔件層: 腳本清單 / 文檔清單 / 覆蓋雙向 / 時序索引
  B 重跑層: scripts/01,02,03 逐支重跑（PASS 數 + exit code）
  C 數值層: 由首原理獨立重算（mpmath 50 dps），再對文檔 token
  D 判詞層: Maser 0.01% 撤回指針 / 四件套狀態一致
  E register 層: state/verdict=partial；check 對 O17 零命命中
  F 版式層: final_result ≤25 行；README 無 emoji
產物: data/04_audit_verify.json；stdout 由 caller tee 去 logs/04_audit_verify.txt
"""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REG = Path("/home/wsl/Projects/IDCM-Original/problem_register")
checks = []


def ck(name, ok, detail=""):
    checks.append({"name": name, "pass": bool(ok), "detail": detail})
    print(f"  {'✅' if ok else '❌'} {name}" + (f" — {detail}" if detail else ""))


def read(p):
    try:
        return (ROOT / p).read_text(encoding="utf-8")
    except FileNotFoundError:
        return None


def norm(s):
    return s.replace("−", "-").replace("–", "-")


# ---------------------------------------------------------------- A 檔件層
print("\n[A] 檔件層")
actual_scripts = sorted(p.name for p in (ROOT / "scripts").glob("[0-9][0-9]_*.py"))
expected_scripts = ["01_verify.py", "02_maser_closure.py",
                    "03_maser_anchor_audit.py", "04_audit_verify.py",
                    "05_phillips_modern_audit.py"]
ck("A1 腳本清單齊", actual_scripts == expected_scripts,
   f"actual={actual_scripts}")

required_docs = ["01_derivation.md", "01_problem_record.md", "02_maser_closure.md",
                 "03_o16_handoff_adjudication.md", "04_audit_verify.md",
                 "README.md", "final_result.md", "problem_start.md", "SESSION_START.md"]
missing_docs = [d for d in required_docs if not (ROOT / d).exists()]
ck("A2 文檔清單齊", not missing_docs, f"missing={missing_docs}")

md_files = sorted(p for p in ROOT.glob("*.md"))
refs = set()
for p in md_files:
    t = read(p.name) or ""
    refs.update(re.findall(r"scripts/(\d{2}_[A-Za-z0-9_]+\.py)", t))
refs = {r for r in refs if not r.startswith("_")}
actual_set = set(actual_scripts)
ck("A3a 文檔→腳本零斷鏈", refs <= actual_set, f"dangling={sorted(refs - actual_set)}")
ck("A3b 腳本→文檔零孤兒", actual_set <= refs, f"orphan={sorted(actual_set - refs)}")

pr = read("01_problem_record.md") or ""
rows = re.findall(r"^\|\s*(\d+)\s*\|\s*2026-\d\d-\d\d", pr, re.M)
ck("A4 推導時序索引", len(rows) >= 8, f"rows={len(rows)}")
idx_refs = re.findall(r"`([0-9]{2}_[A-Za-z0-9_]+\.md|scripts/[0-9]{2}_[A-Za-z0-9_]+\.py)`", pr)
idx_missing = [r for r in set(idx_refs) if not (ROOT / r).exists()]
ck("A5 時序索引引用檔存在", not idx_missing, f"missing={idx_missing}")

# ---------------------------------------------------------------- B 重跑層
print("\n[B] 重跑層（scripts 01/02/03）")
run = {}
for stem, needle in [("01_verify.py", r"通過:\s*(\d+)/(\d+)"),
                     ("02_maser_closure.py", r"通過:\s*(\d+)/(\d+)"),
                     ("03_maser_anchor_audit.py", r"結果:\s*(\d+)/(\d+)"),
                     ("05_phillips_modern_audit.py", r"通過:\s*(\d+)/(\d+)")]:
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / stem)],
                       capture_output=True, text=True, encoding="utf-8", timeout=300)
    m = re.search(needle, r.stdout)
    run[stem] = {"rc": r.returncode, "pass": m.group(1) if m else None,
                 "total": m.group(2) if m else None}
    print(f"    {stem}: rc={r.returncode} pass={run[stem]['pass']}/{run[stem]['total']}")
ck("B1 01_verify 6/6", run["01_verify.py"]["pass"] == "6" and run["01_verify.py"]["total"] == "6")
ck("B2 02_maser_closure 5/5", run["02_maser_closure.py"]["pass"] == "5" and run["02_maser_closure.py"]["total"] == "5")
ck("B3 03_maser_anchor_audit 7/7", run["03_maser_anchor_audit.py"]["pass"] == "7" and run["03_maser_anchor_audit.py"]["total"] == "7")
ck("B4 三支 exit 0", all(v["rc"] == 0 for v in run.values()),
   f"{ {k: v['rc'] for k, v in run.items()} }")
ck("B5 05_phillips_modern 7/7",
   run["05_phillips_modern_audit.py"]["pass"] == "7" and run["05_phillips_modern_audit.py"]["total"] == "7")

# ---------------------------------------------------------------- C 數值層
print("\n[C] 數值層（首原理獨立重算，mpmath 50 dps）")
try:
    import mpmath as mp
    mp.mp.dps = 50
    phi = mp.mpf((1 + mp.sqrt(5)) / 2)
    sqrt5 = mp.sqrt(5)
    log10 = lambda x: mp.log(x, 10)
except Exception:
    phi = (1 + 5 ** 0.5) / 2
    sqrt5 = 5 ** 0.5
    log10 = lambda x: __import__("math").log10(x)

phi_inv = 1 / phi
kappa = mp.mpf(1) / 16
R_world = mp.mpf("4129.94")
lsync = mp.pi * R_world / 44
c = mp.mpf("299792.458")
H0 = mp.mpf("72.59")
H0_exact = c / R_world

ck("C1 黃金比恆等式", abs(phi ** 2 - phi - 1) < mp.mpf("1e-45"),
   f"phi={mp.nstr(phi, 20)}")
ck("C2 λ_sync = πR_world/44 = 294.88", abs(lsync - mp.mpf("294.88")) < mp.mpf("0.01"),
   f"λ={mp.nstr(lsync, 10)}")
ck("C3 c/R_world = 72.5900", abs(H0_exact - H0) < mp.mpf("0.001"),
   f"c/R_world={mp.nstr(H0_exact, 10)} vs H0_idcm=72.59")

coupling = lsync * kappa * 44
MB = -mp.mpf("2.5") * log10(coupling) - 12
MB_obs = mp.mpf("-19.253")
dev = abs(MB - MB_obs) / abs(MB_obs) * 100
ck("C4 M_B = −19.2724（dev 0.10%）",
   abs(MB - mp.mpf("-19.2724")) < mp.mpf("1e-3") and abs(dev - mp.mpf("0.10")) < mp.mpf("0.01"),
   f"coupling={mp.nstr(coupling, 8)}, M_B={mp.nstr(MB, 8)}, dev={mp.nstr(dev, 5)}%")

trgb = H0 * (1 - kappa * phi_inv)
miras = H0 * (1 + kappa * phi_inv / 4)
sh0es = H0 * (1 + phi_inv / 100)
maser = H0 * (1 + phi_inv / 34)
f9 = (phi ** 9 + phi ** (-9)) / sqrt5
ck("C5 五個 H₀ 預言",
   abs(trgb - mp.mpf("69.786")) < mp.mpf("0.002") and
   abs(miras - mp.mpf("73.291")) < mp.mpf("0.002") and
   abs(sh0es - mp.mpf("73.039")) < mp.mpf("0.002") and
   abs(maser - mp.mpf("73.9095")) < mp.mpf("0.001"),
   f"TRGB={mp.nstr(trgb, 6)} Miras={mp.nstr(miras, 6)} SH0ES={mp.nstr(sh0es, 6)} Maser={mp.nstr(maser, 8)}")
ck("C6 代數 34 = F₉ = N_d − 10", abs(f9 - 34) < mp.mpf("1e-40") and (44 - 10) == 34,
   f"F9={mp.nstr(f9, 12)}")

docs = {d: norm(read(d) or "") for d in required_docs}
tok_ok = True
detail = []
for d, toks in {
    "01_derivation.md": ["-19.272", "810.92", "294.88", "0.10%"],
    "01_problem_record.md": ["-19.272"],
    "final_result.md": ["-19.272", "810.92", "-19.253"],
}.items():
    miss = [t for t in toks if t not in docs[d]]
    tok_ok &= not miss
    detail.append(f"{d}:miss={miss}")
ck("C7 主文檔數值 token 一致", tok_ok, "; ".join(detail))

phil = [t for t in ["0.161", "3.12", "65.5", "φ⁻²/4"] if t not in docs["01_derivation.md"]]
ck("C8 Phillips 現代值 token（01_derivation §11）", not phil, f"miss={phil}")

# ---------------------------------------------------------------- D 判詞層
print("\n[D] 判詞層")
desc = ["README.md", "final_result.md", "01_problem_record.md",
        "SESSION_START.md", "problem_start.md"]
bad = []
for d in desc:
    for ln in docs[d].splitlines():
        if "0.01%" in ln and "Maser" in ln:
            if not any(k in ln for k in ("撤回", "失效", "只對", "raw", "★2026-12-25")):
                bad.append((d, ln.strip()[:80]))
ck("D1 Maser 0.01% 全帶撤回指針", not bad, f"stale={bad[:3]}")

bad_ph = []
for d in desc:
    for ln in docs[d].splitlines():
        if "α" in ln and ("0.096" in ln or "0.0955" in ln):
            if not any(k in ln for k in ("排除", "2026-12-28", "🔴", "作廢")):
                bad_ph.append((d, ln.strip()[:80]))
ck("D4 Phillips α 舊值全帶排除指針", not bad_ph, f"stale={bad_ph[:3]}")

status_ok = True
for d in ["README.md", "final_result.md", "problem_start.md", "SESSION_START.md"]:
    status_ok &= "部分閉合" in docs[d]
ck("D2 四件套狀態 = 部分閉合", status_ok)

adj = read("03_o16_handoff_adjudication.md") or ""
ck("D3 裁定文檔含 PV-corrected / 中位 70.8 / 4/4",
   all(k in adj for k in ["PV-corrected", "70.8", "4/4", "1.112"]))

# ---------------------------------------------------------------- E register
print("\n[E] register 層")
try:
    st = subprocess.run([sys.executable, str(REG / "register.py"), "status",
                         "--pid", "O17", "--json"], capture_output=True, text=True,
                        encoding="utf-8", timeout=120)
    arr = json.loads(st.stdout)
    row = arr[0]
    ck("E1 register state/verdict=partial",
       row.get("state") == "partial" and row.get("verdict") == "partial",
       f"state={row.get('state')} verdict={row.get('verdict')}")
    chk = subprocess.run([sys.executable, str(REG / "register.py"), "check"],
                         capture_output=True, text=True, encoding="utf-8", timeout=300)
    hits = [ln for ln in chk.stdout.splitlines()
            if re.search(r"(?<![0-9])O17(?![0-9])|o17_snia_phillips", ln)]
    ck("E2 check 對 O17 零命中", not hits, f"hits={hits[:3]}")
except Exception as e:
    ck("E1 register state/verdict=partial", False, f"error={e}")
    ck("E2 check 對 O17 零命中", False, f"error={e}")

# ---------------------------------------------------------------- F 版式層
print("\n[F] 版式層")
fr_lines = len(read("final_result.md").splitlines())
ck("F1 final_result ≤25 行", fr_lines <= 25, f"lines={fr_lines}")
emoji = re.compile(r"[\U0001F300-\U0001FAFF\u2600-\u27BF]")
rm_em = emoji.findall(read("README.md") or "")
ck("F2 README 無 emoji", not rm_em, f"found={sorted(set(rm_em))}")

# ---------------------------------------------------------------- 結果
n = len(checks)
p = sum(1 for c in checks if c["pass"])
out = {"script": "scripts/04_audit_verify.py", "generated": "2026-12-26",
       "total": n, "passed": p, "checks": checks}
(ROOT / "data").mkdir(exist_ok=True)
(ROOT / "data" / "04_audit_verify.json").write_text(
    json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")

print("\n" + "=" * 78)
print(f"AUDIT RESULT: {p}/{n} PASS")
print("data → data/04_audit_verify.json")
print("=" * 78)
raise SystemExit(0 if p == n else 1)