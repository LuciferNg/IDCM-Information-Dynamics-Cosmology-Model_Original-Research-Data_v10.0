#!/usr/bin/env python3
"""
O13 doc numeric crosscheck (2026-12-26) — L3 角色（唯讀文檔）
==========================================================
把 2026-08-20 以 interactive 方式做過嘅「獨立公式/數值核對」固化成腳本，
並加入 2026-12-26 上游更正後嘅新值。

只讀：本目錄 .md 文檔。期望值一律由本檔自行重算（唔 import 其他 script）。
"""
import math
import os
import re

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
phi = (1 + 5 ** 0.5) / 2


def gamma(n):
    return 4 * math.sin(math.pi * n / 88) ** 2


def rd(name):
    with open(os.path.join(BASE, name), encoding="utf-8") as f:
        return f.read()


DOCS = {d: rd(d) for d in ("01_problem_record.md", "02_structural_derivation.md",
                           "03_complete_closure.md", "final_result.md", "README.md",
                           "SESSION_START.md", "problem_start.md",
                           "AUDIT_VERIFY_20261226.md")}
ALL = "\n".join(DOCS.values())

results = []


def chk(name, cond, detail=""):
    results.append(bool(cond))
    print(("PASS " if cond else "FAIL ") + name + ((" :: " + detail) if detail else ""))


def tok(label, valstr, tol=0.0):
    """doc 內出現 valstr token（字面字串），且數值與重算一致已另行驗。"""
    ok = valstr in ALL
    chk("T %s :: token '%s' 在文檔" % (label, valstr), ok)
    return ok


print("=" * 72)
print("O13 doc numeric crosscheck (2026-12-26) — 重算 vs 文檔 token")
print("=" * 72)

# ── 基本結構數 ──
g7, g20 = gamma(7), gamma(20)
chk("1 γ₇ = 0.244642 (重算)", abs(g7 - 0.244642) < 1e-6, f"{g7:.6f}")
chk("2 γ₂₀ = 1.715370 (重算)", abs(g20 - 1.715370) < 1e-6, f"{g20:.6f}")
ratio = g7 / g20
chk("3 n/p = 0.142618 (重算)", abs(ratio - 0.142618) < 1e-6, f"{ratio:.6f}")
chk("4 Y_p = 0.249633 (重算)", abs(2 * ratio / (1 + ratio) - 0.249633) < 1e-6)
chk("5 γ₇²γ₂₀ = 0.102664", abs(g7 * g7 * g20 - 0.102664) < 1e-5,
    f"{g7*g7*g20:.6f}")
chk("6 γ₂₀²γ₇ = 0.719858", abs(g20 * g20 * g7 - 0.719858) < 1e-5,
    f"{g20*g20*g7:.6f}")
chk("7 γ₇+γ₃₇ = 4 (Z₂)", abs(g7 + gamma(37) - 4) < 1e-12)
chk("8 γ₂₀+γ₂₄ = 4 (Z₂)", abs(g20 + gamma(24) - 4) < 1e-12)
chk("9 7 = L₄ = φ⁴+φ⁻⁴", abs(phi**4 + phi**(-4) - 7) < 1e-10)
chk("10 20 = B×F₅ = 4×5", abs((phi**3 - phi**(-3)) - 4) < 1e-10 and 4 * 5 == 20)
chk("11 20 = M−F₇ = 33−13", 20 == 33 - 13)
chk("12 20 = 2F₆+B = 2×8+4", 20 == 2 * 8 + 4)
chk("13 7+20 = 27 = 3³", 7 + 20 == 27 == 3**3)
chk("14 20−7 = 13 = F₇", 20 - 7 == 13)
chk("15 37−24 = 13", 37 - 24 == 13)
chk("16 L₆ = 18 = φ⁶+φ⁻⁶", abs(phi**6 + phi**(-6) - 18) < 1e-10)
chk("17 L₁₀ = 123 = φ¹⁰+φ⁻¹⁰", abs(phi**10 + phi**(-10) - 123) < 1e-9)
chk("18 T_f = 1.293/ln(γ₂₀/γ₇) = 0.664", abs(1.293 / math.log(g20 / g7) - 0.664) < 1e-3)
chk("19 ε = φ⁻¹/4 = 0.154508", abs(phi**(-1) / 4 - 0.154508) < 1e-6)

# ── 上游更正新值 ──
eta_B = 6.2116238e-10
D_H = 2.53e-5 * (eta_B / 6.1e-10) ** (-phi)
chk("20 D/H = 2.456846e-5", abs(D_H - 2.456846e-5) / 2.456846e-5 < 1e-5, f"{D_H:.6e}")
He3_H = D_H * phi ** (-2)
chk("21 ³He/H = 9.384e-6", abs(He3_H - 9.384e-6) / 9.384e-6 < 1e-4, f"{He3_H:.6e}")
chk("22 ³He/D = φ⁻² = 0.381966", abs(phi**(-2) - 0.381966) < 1e-6)
eps = phi ** (-1) / 4
Li7 = eta_B * 2 * eps * (1 - eps)
chk("23 ⁷Li/H = 1.6229e-10", abs(Li7 / 1.6229e-10 - 1) < 1e-4, f"{Li7:.6e}")
z = abs(He3_H - 1.09e-5) / 0.18e-5
chk("24 Cooke z = 0.84σ", abs(z - 0.84) < 0.01, f"{z:.3f}")
chk("25 −φ = −1.618034", abs(-phi + 1.618034) < 1e-6)
chk("26 BBN T1 Ω_b h² 0.0227185937 in final_result",
    "0.0227185937" in DOCS["final_result.md"])

# ── N+m=27 唯一性表（13 行）──
rows = [(1, 26), (2, 25), (3, 24), (4, 23), (5, 22), (6, 21), (7, 20),
        (8, 19), (9, 18), (10, 17), (11, 16), (12, 15), (13, 14)]
exp = [0.0020, 0.0084, 0.0200, 0.0378, 0.0631, 0.0973, 0.1426,
       0.2016, 0.2777, 0.3755, 0.5010, 0.6628, 0.8724]
ok_rows = all(abs(gamma(n) / gamma(m) - e) < 1e-3 for (n, m), e in zip(rows, exp))
chk("27 n+m=27 唯一性表 13 行重算一致", ok_rows)
doc_tbl = DOCS["02_structural_derivation.md"]
chk("28 唯一性表 (7,20) 行喺 02 文檔", "**7** | **20**" in doc_tbl)

# ── doc token 存在性（現行值）──
TOKENS = ["0.244642", "1.715370", "0.142618", "0.249633",
          "2.456846", "9.384", "6.2116238", "1.6229", "0.84σ",
          "0.381966", "1.618034"]
missing = [t for t in TOKENS if t not in ALL]
chk("29 現行 token 全部喺文檔出現", not missing, "missing=" + str(missing))

# ── 舊值（append-only 保留）──
hist = DOCS["01_problem_record.md"] + DOCS["03_complete_closure.md"]
chk("30 舊值 9.759 / 2.555 保留喺歷史文檔", "9.759" in hist and "2.555" in hist)

print("\n" + "=" * 72)
np = sum(results)
nt = len(results)
print(f"RESULT: {np}/{nt} PASS")
raise SystemExit(0 if np == nt else 1)
