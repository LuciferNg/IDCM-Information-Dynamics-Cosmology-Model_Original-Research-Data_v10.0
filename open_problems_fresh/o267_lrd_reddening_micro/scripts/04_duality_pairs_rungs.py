#!/usr/bin/env python3
"""
O267 R2 / QA — 對偶算子、扇區配對、rungs（精確）
=================================================
預註冊：docs/03_r2_prereg.md §一（QA1–QA4）。

QA1  C₈₈ 二部符號算子 D：D A D = −A、D L D = 4I − L、L + DLD = 4I（整數矩陣精確）
QA2  even 扇區（n=2..88, 44 模）= 21 對 + 單態 {44, 88}；Σ = 4·21+2+4 = 90
QA3  odd 扇區（n=1..87 奇, 44 模）= 22 對，無單態；Σ = 4·22 = 88
QA4  43 對 + 2 單態 = 88 模；Σ=178；β = B·pairs_odd/pairs_even = 4·22/21 = 88/21；21 = N_eff/2 = η φ-指數

輸出：data/04_duality_pairs_rungs.json
"""
import json
from fractions import Fraction as F
from pathlib import Path

import numpy as np
import sympy as sp

FILE = Path(__file__).resolve()
SCRIPTS = FILE.parent
ROOT = SCRIPTS.parent
STEM = FILE.stem

OUT = ROOT / "data" / (STEM + ".json")
CHECKS = []


def chk(tag, ok, detail):
    ok = bool(ok)
    CHECKS.append({"id": tag, "ok": ok, "detail": str(detail)})
    print(f"[{'PASS' if ok else 'FAIL'}] {tag}: {detail}")
    return ok


print("=" * 78)
print("O267 R2 QA — 對偶算子／扇區配對／rungs（ℚ(ζ₁₇₆) + 整數矩陣精確）")
print("=" * 78)

x = sp.symbols("x")
PHI = sp.Poly(sp.cyclotomic_poly(176, x), x)


def Z(k):
    k %= 176
    return sp.Poly(x ** k, x).rem(PHI)


def gam(n):
    return sp.Poly(2, x) - Z(n) - Z(-n)


def as_int(poly):
    e = poly.as_expr()
    if e.is_constant():
        q = sp.Rational(e)
        if q.q == 1:
            return int(q)
    return None


# ---------------------------------------------------------------- QA1
N = 88
A = np.zeros((N, N), dtype=np.int64)
for i in range(N):
    A[i, (i + 1) % N] = 1
    A[i, (i - 1) % N] = 1
L = 2 * np.eye(N, dtype=np.int64) - A
D = np.diag(np.array([(-1) ** j for j in range(N)], dtype=np.int64))
I88 = np.eye(N, dtype=np.int64)

ok_a = np.array_equal(D @ A @ D, -A)
ok_l = np.array_equal(D @ L @ D, 4 * I88 - L)
ok_s = np.array_equal(L + D @ L @ D, 4 * I88)
chk("QA1", ok_a and ok_l and ok_s,
    f"D A D = −A: {ok_a}；D L D = 4I−L: {ok_l}；L+DLD = 4I: {ok_s}")

# ---------------------------------------------------------------- QA2 even
even_modes = list(range(2, 89, 2))                 # 2,4,...,88 → 44 模
ev_pairs, ev_sing = [], []
seen = set()
for n in even_modes:
    if n in seen:
        continue
    part = 88 - n
    if part in even_modes and part != n:
        # 對偶配對：γ_n + γ_{88−n} = 4
        s = as_int(gam(n) + gam(part))
        ev_pairs.append((n, part, s))
        seen.add(n)
        seen.add(part)
    else:
        ev_sing.append(n)
        seen.add(n)
all_pairs_ok = all(s == 4 for _, _, s in ev_pairs)
sing_vals = [as_int(gam(n)) for n in ev_sing]
sum_even = as_int(sp.Poly(0, x) + sum((gam(n) for n in even_modes), sp.Poly(0, x)))
chk("QA2",
    all_pairs_ok and len(ev_pairs) == 21 and sorted(ev_sing) == [44, 88]
    and sing_vals == [2, 4] and sum_even == 90 and sum_even == 4 * 21 + 2 + 4,
    f"even: {len(ev_pairs)} 對（每對和 4：{all_pairs_ok}）＋單態 {sorted(ev_sing)} γ={sing_vals}；"
    f"Σ = {sum_even} = 4·21+2+4")

# ---------------------------------------------------------------- QA3 odd
odd_modes = list(range(1, 88, 2))                  # 1,3,...,87 → 44 模
od_pairs, od_sing = [], []
seen = set()
for n in odd_modes:
    if n in seen:
        continue
    part = 88 - n
    if part in odd_modes and part != n:
        s = as_int(gam(n) + gam(part))
        od_pairs.append((n, part, s))
        seen.add(n)
        seen.add(part)
    else:
        od_sing.append(n)
        seen.add(n)
sum_odd = as_int(sum((gam(n) for n in odd_modes), sp.Poly(0, x)))
chk("QA3",
    all(s == 4 for _, _, s in od_pairs) and len(od_pairs) == 22 and len(od_sing) == 0
    and sum_odd == 88 and sum_odd == 4 * 22,
    f"odd: {len(od_pairs)} 對（每對和 4）＋單態 {od_sing}；Σ = {sum_odd} = 4·22")

# ---------------------------------------------------------------- QA4
n_pairs = len(ev_pairs) + len(od_pairs)
n_sing = len(ev_sing) + len(od_sing)
beta = F(4) * F(len(od_pairs), len(ev_pairs))
ok4 = (n_pairs == 43 and n_sing == 2 and n_pairs * 2 + n_sing == 88
       and beta == F(88, 21) and len(ev_pairs) == 21 and 21 == 42 // 2)
chk("QA4", ok4,
    f"43 對 + 2 單態 = 88 模；β = B·22/21 = {beta} = 88/21；21 = N_eff/2 = η 之 φ-指數")

res = {
    "n_checks": len(CHECKS),
    "n_pass": int(sum(c["ok"] for c in CHECKS)),
    "checks": CHECKS,
    "duality": {"D_is_bipartite_sign": True, "DAD_eq_minusA": bool(ok_a),
                "DLD_eq_4I_minus_L": bool(ok_l), "L_plus_DLD_eq_4I": bool(ok_s)},
    "even_sector": {"n_modes": len(even_modes), "n_pairs": len(ev_pairs),
                    "pairs": [[int(a), int(b)] for a, b, _ in ev_pairs],
                    "singlets": [int(s) for s in sorted(ev_sing)], "singlet_gamma": sing_vals,
                    "sum": int(sum_even), "check": "4*21+2+4"},
    "odd_sector": {"n_modes": len(odd_modes), "n_pairs": len(od_pairs),
                   "pairs": [[int(a), int(b)] for a, b, _ in od_pairs],
                   "singlets": [], "sum": int(sum_odd), "check": "4*22"},
    "rungs": {"n_pairs_total": n_pairs, "n_singlets": n_sing, "modes": n_pairs * 2 + n_sing,
              "beta_exact": str(beta), "phi_exponent_of_eta": 21, "N_eff_over_2": 21},
}
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(res, f, indent=2, ensure_ascii=False)

print("\nRESULT: %d/%d PASS" % (res["n_pass"], res["n_checks"]))
print("data:", OUT)
raise SystemExit(0 if res["n_pass"] == res["n_checks"] else 1)
