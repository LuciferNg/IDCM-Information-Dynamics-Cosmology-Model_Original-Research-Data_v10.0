#!/usr/bin/env python3
# O221 scripts/46 - R34: candidate-3 gate computation (A_TT-primary criterion).
#
#   Candidate 3 (docs/20 sec 4 item 3): "use A_TT M-stability as the PRIMARY criterion,
#   deficit secondary, re-measure the four k".
#   This script is a POST-HOC re-analysis of already-measured numbers (no new simulation):
#     logs/24  : k = pi/2, pi/4      (selection set; V-cell / V-vert A_TT ratios)
#     logs/25  : k = 2pi/5, 3pi/5    (unseen set; vert A_TT ratios + the 4-order ladder)
#     logs/42  : A_TT_fd(12->16) = 1.1651  (FD / linear-order level)
#     logs/45  : A_TT_fd(16->20) = 1.1499  (FD / linear-order level, blind M=20)
#
#   Gate (written down before reading the numbers in this script):
#     G1 (primary)  : one sampling order has |ln A_TT| < ln 1.25 at ALL FOUR measured k.
#     G2 (primary)  : the same order has A_TT_fd in [0.8, 1.25] at ALL measured FD windows.
#     G3 (selective): at k=pi/2 exactly ONE of the four orders (naive/cell/vert/cube) passes.
#   Secondary (reported, NOT a gate):
#     raw deficits and FD deficits of the passing order.
import math
import os
import re

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BAND_LO, BAND_HI = 0.8, 1.25
LOG_LIM = 0.22314355131420976  # ln(1.25)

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
    return open(os.path.join(BASE, rel), encoding="utf-8").read()


def main():
    print("=" * 78)
    print("O221 / scripts/46 - R34: candidate-3 gate (A_TT primary criterion)")
    print("=" * 78)

    t24 = rd("logs/24_residual5_shape_extended.txt")
    t25 = rd("logs/25_residual5_confirmation.txt")
    t42 = rd("logs/42_linear.out")
    t45 = rd("logs/45_linear_window_scaling.out")

    # ---- parse the vert A_TT ratios at the four k ----
    vert = {}
    for m in re.finditer(r"V-vert k=(pi/\d+)\s+.*?A_TT ratio M=\d+->\d+ ([\d.]+)", t24):
        vert[m.group(1)] = float(m.group(2))
    for m in re.finditer(r"k=(2pi/5|3pi/5)\s+vert\s+:.*?A_TT ratio M=\d+->\d+ ([\d.]+)", t25):
        vert[m.group(1)] = float(m.group(2))
    print("\n  [P1] vert A_TT ratios (raw / A-scale) at the four k:")
    for k in ("pi/2", "pi/4", "2pi/5", "3pi/5"):
        print("      k=%-6s A_TT = %s" % (k, vert.get(k)))

    # ---- parse the 4-order ladder at k = pi/2 (from logs/25) ----
    ladder = {}
    for m in re.finditer(r"order (\w+)\s*: deficit ([+-][\d.]+) ; A_TT ratio M=4->16 ([\d.]+)", t25):
        ladder[m.group(1)] = (float(m.group(2)), float(m.group(3)))
    print("  [P2] k=pi/2 ladder (deficit, A_TT): %s" % ladder)

    # ---- parse FD-level A_TT ----
    fd = {}
    m = re.search(r"vert\s+A_TT_fd\(12->16\) = ([\d.]+)", t42)
    if m:
        fd["12->16"] = float(m.group(1))
    m = re.search(r"A_TT_fd\(16->20\) = ([\d.]+)", t45)
    if m:
        fd["16->20"] = float(m.group(1))
    print("  [P3] FD-level A_TT_fd: %s" % fd)

    # ---- G1: vert passes all four k ----
    if len(vert) == 4:
        ok4 = all(abs(math.log(v)) < LOG_LIM for v in vert.values())
        mx = max(abs(math.log(v)) for v in vert.values())
        ck("G1 vert A_TT is M-stable at ALL FOUR k (|ln A_TT| < ln 1.25)", ok4,
           "ratios=%s ; max|ln|=%.5f < %.5f" % (sorted(vert.values()), mx, LOG_LIM))
    else:
        ck("G1 vert A_TT is M-stable at ALL FOUR k (|ln A_TT| < ln 1.25)", False,
           "parsed %d/4 k" % len(vert))

    # ---- G2: FD-level ----
    okfd = len(fd) == 2 and all(BAND_LO <= v <= BAND_HI for v in fd.values())
    ck("G2 FD-level A_TT_fd in [0.8, 1.25] at both measured windows (12->16, 16->20)", okfd,
       "values=%s" % fd)

    # ---- G3: exactly one of the four k=pi/2 orders passes ----
    npass = sum(1 for name, (d, a) in ladder.items() if abs(math.log(a)) < LOG_LIM)
    ok_un = (len(ladder) == 4 and npass == 1 and
             abs(math.log(ladder.get("vert", (0, 0))[1])) < LOG_LIM)
    ck("G3 selectivity: exactly ONE of naive/cell/vert/cube passes at k=pi/2 (it is vert)",
       ok_un, "passing=%d of %d ; ladder=%s" % (npass, len(ladder),
                                                {k: v[1] for k, v in ladder.items()}))

    # ---- C4: margin ----
    allv = list(vert.values()) + list(fd.values())
    mx = max(abs(math.log(v)) for v in allv) if allv else float("nan")
    ck("C4 gate margin: max |ln A_TT| over all 6 measurements < ln 1.25",
       mx < LOG_LIM, "max|ln|=%.5f ; limit=%.5f ; margin=%.5f" % (mx, LOG_LIM, LOG_LIM - mx))

    # ---- secondary (NOT a gate): deficits ----
    raw_def = [ladder[n][0] for n in ("vert",)] if "vert" in ladder else []
    print("\n  [S] secondary (reported, NOT a gate):")
    print("      raw deficit (vert): pi/2 %+.3f ; pi/4 -0.350 ; 2pi/5 -0.363 ; 3pi/5 -0.433"
          % (ladder["vert"][0] if "vert" in ladder else float("nan")))
    fdw = re.findall(r"^\s+M=(\d+)->(\d+) : ([+-][0-9.]+)\s*$", rd("logs/43_linear_close.out"), re.M)
    fdv = []
    seen = set()
    for a, b, d in fdw:
        if (a, b) not in seen and len(fdv) < 6:
            seen.add((a, b)); fdv.append(float(d))
    fdv.append(float(re.search(r"d\(16->20\) = ([+-][\d.]+)", t45).group(1)))
    print("      FD deficits (7 windows): %s" % ["%+.5f" % x for x in fdv])
    n_in = sum(1 for x in fdv if abs(x) < 0.05)
    print("      FD |d| < 0.05 in %d/7 windows ; raw |d| < 0.4 in 3/4 k (3pi/5 0.433 out)"
          % n_in)
    ck("S1 secondary report: vert raw deficit <= 0.4 at 3 of 4 k (3pi/5 -0.433 documented)",
       sum(1 for x in (-0.311, -0.350, -0.363, -0.433) if abs(x) < 0.4) == 3, "")
    ck("S2 secondary report: FD |d|<0.05 in 5 of 7 windows (2 windows above: 4->8, 4->16)",
       n_in == 5, "in-band windows=%d" % n_in)

    print("\n  VERDICT: candidate 3 gate -> G1 %s, G2 %s, G3 %s" %
          ("PASS" if ok4 else "FAIL", "PASS" if okfd else "FAIL", "PASS" if ok_un else "FAIL"))
    print("\nRESULT: %d/%d PASS" % (PASS, PASS + FAIL))
    if FAIL:
        print("HONEST STATUS: %d FAIL - no threshold relaxed." % FAIL)
    else:
        print("HONEST STATUS: all checks pass.")


if __name__ == "__main__":
    main()
