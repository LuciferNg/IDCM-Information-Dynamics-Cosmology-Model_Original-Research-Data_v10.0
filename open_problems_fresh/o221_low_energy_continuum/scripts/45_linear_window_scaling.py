#!/usr/bin/env python3
# O221 scripts/45 - R33: the 1/M^2 window-scaling law of the linear-order deficit
#   + the blind M=20 point (pre-registered: docs/41_linear_window_scaling_pre.md).
#
#   Part A (post-hoc, labelled): fit d(M1,M2) = d_inf + a/M1^2 + b/M2^2 on the six
#       R32b vert-FD window values parsed from logs/43_linear_close.out.
#   Part B (blind): run the vert ladder at M=20 (n=10) -> q_fd(conf, TT), and re-run
#       M=16 (n=8) only to get A_fd(16) (needed for the amplitude ratio test).
#   Checks BL1-BL4 exactly as pre-registered (no threshold relaxed).
import importlib.util
import os
import re

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
_spec = importlib.util.spec_from_file_location(
    "o221_s42", os.path.join(HERE, "42_linearized_deficit.py"))
s42 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(s42)
run_lin = s42.run_lin
qv = s42.qv
expo = s42.expo

PASS = 0
FAIL = 0


def ck(name, cond, detail=""):
    global PASS, FAIL
    if cond:
        PASS += 1
        print("  [PASS] %s %s" % (name, detail), flush=True)
    else:
        FAIL += 1
        print("  [FAIL] %s %s" % (name, detail), flush=True)


def deficit_of(qc1, qt1, qc2, qt2, m1, m2):
    return expo(qc1, qc2, m1, m2) - expo(qt1, qt2, m1, m2)


def main():
    print("=" * 78)
    print("O221 / scripts/45 - R33: window-scaling law (1/M^2) + blind M=20 (docs/41)")
    print("=" * 78)

    # ---------- A: parse the six R32b vert-FD window values from the log ----------
    log = open(os.path.join(BASE, "logs", "43_linear_close.out"), encoding="utf-8").read()
    vals = []
    for mm in re.finditer(r"^\s+M=(\d+)->(\d+) : ([+-][0-9.]+)\s*$", log, re.M):
        m1, m2, d = int(mm.group(1)), int(mm.group(2)), float(mm.group(3))
        if (m1, m2) not in [(a, b) for a, b, _ in vals]:
            vals.append((m1, m2, d))
        if len(vals) == 6:
            break
    print("\n  [A] R32b vert FD window values (parsed from logs/43):")
    for m1, m2, d in vals:
        print("      M=%d->%d : %+.5f" % (m1, m2, d))
    ck("A1 six R32b window values parsed", len(vals) == 6 and
       [(a, b) for a, b, _ in vals] == [(4, 8), (8, 16), (6, 12), (12, 16), (4, 16), (6, 16)],
       "n=%d" % len(vals))

    A = np.array([[1.0, 1.0 / m1 ** 2, 1.0 / m2 ** 2] for m1, m2, _ in vals])
    y = np.array([d for _, _, d in vals])
    coef, *_ = np.linalg.lstsq(A, y, rcond=None)
    res = A @ coef - y
    d_inf, ca, cb = float(coef[0]), float(coef[1]), float(coef[2])
    resid_std = float(res.std())
    print("      fit: d_inf = %+.5f  a = %.4f  b = %.4f  resid_std = %.3e" %
          (d_inf, ca, cb, resid_std))
    ck("A2 post-hoc fit reproduces the pre-registered numbers (d_inf -0.0269, resid 1.99e-3)",
       abs(d_inf - (-0.02692)) < 5e-4 and abs(resid_std - 1.99e-3) < 1e-4,
       "d_inf=%+.5f resid=%.2e" % (d_inf, resid_std))

    pred = {}
    for m1 in (8, 12, 16):
        x = np.array([1.0, 1.0 / m1 ** 2, 1.0 / 20.0 ** 2])
        pred[m1] = float(x @ coef)
    print("      frozen predictions (docs/41): d(8->20)=%+.5f d(12->20)=%+.5f d(16->20)=%+.5f"
          % (pred[8], pred[12], pred[16]))

    # ---------- B: blind M=20 (and M=16 for A_fd) ----------
    print("\n  [B] blind runs (vert family)", flush=True)
    R16 = run_lin(16, 8, variant="vert")
    print("      M=16: conf fd %.6e  TT fd %.6e  A_fd TT %.5f"
          % (qv(R16, "conf", "fd"), qv(R16, "TT", "fd"), R16["A_fd"]["TT"]), flush=True)
    R20 = run_lin(20, 10, variant="vert")
    print("      M=20: conf fd %.6e  TT fd %.6e  A_fd TT %.5f"
          % (qv(R20, "conf", "fd"), qv(R20, "TT", "fd"), R20["A_fd"]["TT"]), flush=True)

    d16_20 = deficit_of(qv(R16, "conf", "fd"), qv(R16, "TT", "fd"),
                        qv(R20, "conf", "fd"), qv(R20, "TT", "fd"), 16, 20)
    print("      d(16->20) = %+.5f  (pred %+.5f)" % (d16_20, pred[16]), flush=True)

    att = R16["A_fd"]["TT"] / R20["A_fd"]["TT"]
    print("      A_TT_fd(16->20) = %.4f" % att, flush=True)

    ck("BL1 blind d(16->20) within 3*resid_std of the frozen prediction",
       abs(d16_20 - pred[16]) <= 3.0 * resid_std,
       "d=%+.5f pred=%+.5f |diff|=%.5f band=%.4f" %
       (d16_20, pred[16], abs(d16_20 - pred[16]), 3.0 * resid_std))
    ck("BL2 d(16->20) negative (sign)", d16_20 < 0, "d=%+.5f" % d16_20)
    ck("BL3 |d(16->20)| < 0.05 (docs/20 first axis, blind window)",
       abs(d16_20) < 0.05, "|d|=%.5f" % abs(d16_20))
    ck("BL4 A_TT_fd(16->20) in [0.8, 1.25] (docs/20 second axis)",
       0.8 <= att <= 1.25, "A_TT_fd=%.4f" % att)

    print("\n  BL5 (declaration): if BL1-BL4 all pass, the vert FD family satisfies the docs/20"
          " two-axis criterion at the blind window (16->20)."
          "  Promotion to CLOSED is the 調律者's ruling (not claimed here).")
    print("\nRESULT: %d/%d PASS" % (PASS, PASS + FAIL))
    if FAIL:
        print("HONEST STATUS: %d FAIL - no threshold relaxed." % FAIL)
    else:
        print("HONEST STATUS: all checks pass.")


if __name__ == "__main__":
    main()
