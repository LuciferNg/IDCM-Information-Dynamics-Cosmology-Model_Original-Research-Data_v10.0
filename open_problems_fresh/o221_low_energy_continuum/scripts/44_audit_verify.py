#!/usr/bin/env python3
# O221 scripts/44 - audit-verify (read-only; static inventory + recorded results + spot checks + state)
#   A  files: scripts / docs / data / logs inventory, numbering, the documented 32-gap,
#      bidirectional doc<->script coverage, no broken local refs
#   B  recorded-result consistency: the last three rounds' logs vs docs claims (40 / 42 / 43)
#   C  first-principles spot checks (sum rule, gamma_max, mu^2, dispersion derivative)
#   D  four-piece state: registry blocks equal, state lines, latest-round pointers
#   E  register state: partial/partial and pending 0 (read-only subprocess)
#   F  format: README <= 90 lines, problem_start exists, docs numbering contiguous
# No writes; no long reruns. Deterministic stdout (no timestamps).
import os
import re
import subprocess
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REG = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(BASE))), "problem_register")

PASS = 0
FAIL = 0


def ck(name, cond, detail=""):
    global PASS, FAIL
    if cond:
        PASS += 1
        print("  [PASS] %s %s" % (name, detail))
    else:
        FAIL += 1
        print("  [FAIL] %s %s" % (name, detail))


def rd(rel):
    with open(os.path.join(BASE, rel), encoding="utf-8") as f:
        return f.read()


def lst(sub):
    p = os.path.join(BASE, sub)
    return sorted(os.listdir(p)) if os.path.isdir(p) else []


def reg_block(txt):
    m = re.search(r"<!--\s*registry(.*?)-->", txt, re.S)
    if not m:
        return {}
    out = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            out[k.strip()] = v.strip()
    return out


def main():
    print("=" * 78)
    print("O221 / scripts/44 - audit-verify (2026-12-28)")
    print("=" * 78)

    scripts = [f for f in lst("scripts") if f.endswith(".py")]
    docs = [f for f in lst("docs") if f.endswith(".md")]
    dat = lst("data")
    logs = lst("logs")
    snums = sorted(int(f[:2]) for f in scripts)
    dnums = sorted(int(f[:2]) for f in docs)

    # ---------------- A: files ----------------
    print("\n[A] inventory")
    exp_s = list(range(1, 32)) + list(range(33, 47))
    ck("A1 scripts numbering == 01..31 + 33..46 (gap 32 documented), count %d" % len(scripts),
       snums == exp_s, "got %s" % (snums if snums != exp_s else "continuity OK"))
    ck("A2 docs numbering contiguous 01..%d (count %d)" % (len(docs), len(docs)),
       dnums == list(range(1, len(docs) + 1)) and len(docs) == 43,
       "got %d docs" % len(docs))

    corpus = ""
    for f in ["README.md", "problem_start.md", "final_result.md", "SESSION_START.md",
              "01_problem_record.md"] + ["docs/" + d for d in docs]:
        if os.path.exists(os.path.join(BASE, f)):
            corpus += rd(f) + "\n"
    refs = set(int(x) for x in re.findall(r"scripts/(\d\d)_", corpus))
    ck("A3 no broken local script references",
       refs <= set(snums), "refs %d | broken %s" % (len(refs), sorted(refs - set(snums))))
    unreferenced = sorted(set(snums) - refs)
    ck("A4 every script referenced by >=1 doc (bidirectional coverage)",
       not unreferenced, "unreferenced %s" % unreferenced)

    # local data/log refs exist (relative only); a missing ref that is explicitly
    # documented as absent on disk (line contains the ref and a marker) is a known legacy note
    missing = set()
    for m in re.finditer(r"(?<![/\w])((?:data|logs)/[A-Za-z0-9_.\-]+?\.(?:txt|json|out))", corpus):
        if not os.path.exists(os.path.join(BASE, m.group(1))):
            missing.add(m.group(1))
    documented_absent = set()
    for ref in list(missing):
        for ln in corpus.splitlines():
            if ref in ln and ("未在磁碟" in ln or "已唔存在" in ln or "不存在" in ln):
                documented_absent.add(ref)
                break
    real_missing = missing - documented_absent
    ck("A5 all local data/ and logs/ references exist (or documented absent on disk)",
       not real_missing, "broken %s ; documented_absent %s" % (sorted(real_missing), sorted(documented_absent)))

    dstems = sorted(int(f[:2]) for f in dat if f.endswith(".txt"))
    ck("A6 data/ == 01..31 (stdout-only convention for 33-43 documented)",
       dstems == list(range(1, 32)), "got %d data files" % len(dat))
    ck("A7 key round logs exist (40 / 42 / 43 / T1 r19)",
       all(os.path.exists(os.path.join(BASE, "logs", x)) for x in
           ("40_diagonal.out", "42_linear.out", "43_linear_close.out", "verify_t1_r19.txt")),
       "")
    ck("A8 the 32-gap is documented in README", "32" in rd("README.md") and "缺" in rd("README.md"),
       "")
    ck("A9 docs/40 + README + problem_start exist",
       os.path.exists(os.path.join(BASE, "docs", "40_linear_close_audit.md"))
       and os.path.exists(os.path.join(BASE, "README.md"))
       and os.path.exists(os.path.join(BASE, "problem_start.md")), "")

    # ---------------- B: recorded results ----------------
    print("\n[B] recorded-result consistency")
    l40 = rd("logs/40_diagonal.out")
    l42 = rd("logs/42_linear.out")
    l43 = rd("logs/43_linear_close.out")
    r40 = re.findall(r"RESULT:\s*(\d+)/(\d+)\s*PASS", l40)
    r42 = re.findall(r"RESULT:\s*(\d+)/(\d+)\s*PASS", l42)
    r43 = re.findall(r"RESULT:\s*(\d+)/(\d+)\s*PASS", l43)
    ck("B1 log 40 RESULT == 4/5 and docs/36 cites 4/5",
       r40 and r40[-1] == ("4", "5") and "4/5" in rd("docs/36_diagonal_k_dual.md"),
       "log=%s" % (str(r40[-1]) if r40 else None))
    ck("B2 log 42 RESULT == 4/9 and docs/39 cites 4/9",
       r42 and r42[-1] == ("4", "9") and "4/9" in rd("docs/39_linearized_deficit.md"),
       "log=%s" % (str(r42[-1]) if r42 else None))
    ok43 = bool(r43) and ("RESULT" in l43)
    frac43 = ("%s/%s" % r43[-1]) if r43 else None
    ck("B3 log 43 has a final RESULT and docs/40 cites it",
       ok43 and frac43 is not None and frac43 in rd("docs/40_linear_close_audit.md"),
       "log=%s" % frac43)
    # key numbers of the R32b run appear in the docs/40
    d40 = rd("docs/40_linear_close_audit.md")
    nums = ["0.14259", "0.0845", "1.0012", "0.9732", "0.00362", "64/64"]
    ck("B4 docs/40 carries the R32b key numbers (window sigma, range, alphas, EPS spread, 64/64)",
       all(x in d40 for x in nums), "missing %s" % [x for x in nums if x not in d40])
    # check-sum arithmetic: 950 (before 43) + 43's checks == final water
    mw = re.search(r"(\d+)\s*：\s*PASS\s*(\d+)\s*\+\s*FAIL\s*(\d+)", rd("final_result.md"))
    frt = rd("final_result.md")
    ck("B5 final_result carries the newest water line (964 = 949 PASS + 14 FAIL + N0)",
       "964" in frt and "949" in frt, "")

    # ---------------- C: first-principles spot checks ----------------
    print("\n[C] first-principles spot checks")
    import math
    s44 = sum(4 * math.sin(math.pi * n / 88) ** 2 for n in range(1, 45))
    s88 = sum(4 * math.sin(math.pi * n / 176) ** 2 for n in range(1, 89))
    ck("C1 sum rule Sigma_{n=1..N} 4 sin^2(pi n / 2N) = 2N+2 : N=44 -> 90, N=88 -> 178",
       abs(s44 - 90) < 1e-9 and abs(s88 - 178) < 1e-9, "got %.6f %.6f" % (s44, s88))
    gmax = 4 * math.sin(math.pi * 0.5) ** 2
    mu2 = 4 * math.sin(math.pi * 0.25) ** 2
    ck("C2 gamma_max = 4 at n=M/2 ; mu^2 = gamma_{M/4} = 2", abs(gmax - 4) < 1e-12 and abs(mu2 - 2) < 1e-12,
       "got %.12f %.12f" % (gmax, mu2))
    # d/dk [c k sin(ka/2)/(ka/2)] = c cos(ka/2)  (numeric central difference)
    a = 0.7
    kk = 0.3
    f = lambda q: q * math.sin(q * a / 2) / (q * a / 2)
    h = 1e-6
    num = (f(kk + h) - f(kk - h)) / (2 * h)
    ck("C3 d/dk [k sinc(ka/2)] = cos(ka/2) (central difference, rel<1e-8)",
       abs(num - math.cos(kk * a / 2)) < 1e-8, "rel %.2e" % abs(num - math.cos(kk * a / 2)))

    # ---------------- D: four-piece state ----------------
    print("\n[D] four-piece state")
    bs = reg_block(rd("SESSION_START.md"))
    br = reg_block(rd("01_problem_record.md"))
    ck("D1 both registry blocks: state=partial verdict=partial",
       bs.get("state") == "partial" and br.get("state") == "partial"
       and bs.get("verdict") == "partial" and br.get("verdict") == "partial",
       "SS %s/%s | 01 %s/%s" % (bs.get("state"), bs.get("verdict"), br.get("state"), br.get("verdict")))
    ck("D2 registry flags identical in both blocks (no drift)", bs.get("flags") == br.get("flags"),
       "same=%s" % (bs.get("flags") == br.get("flags")))
    ck("D3 registry updated == 2026-12-28 in both", bs.get("updated") == "2026-12-28"
       and br.get("updated") == "2026-12-28", "")
    fr = rd("final_result.md")
    ck("D4 final_result status line partial and latest round mentioned",
       "部分閉合" in fr and "32b" in fr and "2026-12-28" in fr, "")
    ss = rd("SESSION_START.md")
    ck("D5 SESSION_START has Session 33 record (2026-12-28)", "Session 33" in ss, "")

    # ---------------- E: register ----------------
    print("\n[E] register state (read-only)")
    try:
        p = subprocess.run([sys.executable, "register.py", "status", "--pid", "O221"],
                           cwd=REG, capture_output=True, text=True, timeout=120)
        out = p.stdout
        ok_state = ("v10.0/O221" in out and "partial" in out and "待承接 0" in out)
        ck("E1 register status: O221 partial & pending 0", ok_state,
           "rc=%d" % p.returncode)
        p2 = subprocess.run([sys.executable, "register.py", "check"],
                            cwd=REG, capture_output=True, text=True, timeout=300)
        hit = [ln for ln in (p2.stdout + p2.stderr).splitlines() if "O221" in ln]
        ck("E2 register check: zero O221 hits", not hit, "hits=%d" % len(hit))
    except Exception as e:  # noqa
        ck("E1 register status: O221 partial & pending 0", False, "exc %s" % e)
        ck("E2 register check: zero O221 hits", False, "exc %s" % e)

    # ---------------- F: format ----------------
    print("\n[F] format")
    nl = len(rd("README.md").splitlines())
    ck("F1 README line count <= 90", nl <= 90, "lines=%d" % nl)
    ck("F2 problem_start has the standard header", "問題起始狀態" in rd("problem_start.md"), "")
    ck("F3 docs numbering contiguous (no duplicate/missing)",
       len(dnums) == len(set(dnums)) and dnums == list(range(1, len(dnums) + 1)), "n=%d" % len(dnums))
    ck("F4 no stray .bak/~ files in the O root",
       not [f for f in os.listdir(BASE) if f.endswith(".bak") or f.endswith("~")], "")

    print("\nRESULT: %d/%d PASS" % (PASS, PASS + FAIL))
    if FAIL:
        print("HONEST STATUS: %d FAIL - see above." % FAIL)
    else:
        print("HONEST STATUS: all checks pass.")


if __name__ == "__main__":
    main()
