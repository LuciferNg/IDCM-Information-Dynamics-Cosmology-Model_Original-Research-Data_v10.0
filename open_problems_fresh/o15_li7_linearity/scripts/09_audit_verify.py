#!/usr/bin/env python3
"""
O15 scripts/09 — 全鏈審計 (audit-verify, 2026-12-26)
=====================================================
覆蓋: 檔案覆蓋 (scripts ↔ 文檔雙向)、現行值一致 (O5-3 η_B)、舊值已標作廢、
      結構不變量、時序節存在。

判據全部獨立重算 (mpmath), 唔借用 08 之中間值。
輸出末行: AUDIT RESULT: n/n PASS
"""
import os
import mpmath as mp

mp.mp.dps = 40

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

PASS = 0
FAIL = 0


def chk(name, cond, detail=""):
    global PASS, FAIL
    if cond:
        PASS += 1
        print("  [PASS] %s%s" % (name, ("  — " + detail) if detail else ""))
    else:
        FAIL += 1
        print("  [FAIL] %s%s" % (name, ("  — " + detail) if detail else ""))


def read(fn):
    with open(os.path.join(ROOT, fn), encoding="utf-8") as f:
        return f.read()


def read_script(fn):
    with open(os.path.join(HERE, fn), encoding="utf-8") as f:
        return f.read()


REC = read("01_problem_record.md")
SS = read("SESSION_START.md")
RD = read("README.md")
FR = read("final_result.md")
ALLDOC = REC + SS + RD + FR


def has_any(text, *pats):
    return any(p in text for p in pats)


print("=" * 72)
print("O15 scripts/09 — 全鏈審計 (audit-verify, 2026-12-26)")
print("=" * 72)

# ============================================================
# A. 檔案覆蓋
# ============================================================
print("[A] 檔案覆蓋")
EXPECT = ["01_li7_eta_sensitivity.py", "02_alternative_paths.py", "03_derive_2eps_mechanism.py",
          "04_he3_stability.py", "05_derive_eps_origin.py", "06_geometric_locking.py",
          "07_geometric_locking.py", "08_o5_3_upstream_recompute.py", "09_audit_verify.py",
          "99_verify_all.py", "99_final_audit.py"]
have = sorted(f for f in os.listdir(HERE) if f.endswith(".py"))
chk("A1 scripts 11 支齊", have == sorted(EXPECT), "have=%d" % len(have))

total = sum(1 for _ in [0])
import re as _re
tok = set()
for _t in (REC, SS, RD, FR):
    tok |= set(_re.findall(r"scripts/([0-9A-Za-z_]+\.py)", _t))
_have_set = set(have)
chk("A4 雙向覆蓋 (文檔引用集合 == scripts 實體集合)", tok == _have_set,
    "缺檔=%s 未引=%s" % (sorted(tok - _have_set), sorted(_have_set - tok)))

logs = os.listdir(os.path.join(ROOT, "logs"))
missing_logs = [f[:-3] for f in EXPECT if (f[:-3] + ".log") not in logs]
chk("A5 每支 script 有 logs/<stem>.log", not missing_logs, "缺 log=%s" % missing_logs)

for fn in ("01_problem_record.md", "SESSION_START.md", "README.md", "final_result.md"):
    chk("A3 四件套 %s 存在" % fn, os.path.isfile(os.path.join(ROOT, fn)))
chk("A3b backups/ + logs/ 存在",
    os.path.isdir(os.path.join(ROOT, "backups")) and os.path.isdir(os.path.join(ROOT, "logs")))

# ============================================================
# B. 現行值 (獨立重算)
# ============================================================
print("\n[B] 現行值 (mpmath 獨立重算)")
phi = (1 + mp.sqrt(5)) / 2
pinv = 1 / phi
eps = pinv / 4
two = 2 * eps
om = 1 - eps
chk("B1a ε = φ⁻¹/4", abs(eps - mp.mpf("0.1545084971874737")) < mp.mpf("1e-15"))
chk("B1b 2ε = 0.309017", abs(two - mp.mpf("0.309017")) < mp.mpf("1e-6"))
chk("B1c 1−ε = 0.8454915", abs(om - mp.mpf("0.8454915028125263")) < mp.mpf("1e-15"))
chk("B1d κ = 1/16", abs(1 / (phi**3 - phi**-3)**2 - mp.mpf("0.0625")) < mp.mpf("1e-30"))

eta = mp.mpf("6.2116238456595343651392e-10")
Li7 = eta * two * om
D_H = mp.mpf("2.53e-5") * (eta / mp.mpf("6.1e-10")) ** (-phi)
He3 = pinv**2 * D_H
chk("B2 η_B 現行 6.2116238×10⁻¹⁰ 入四件套",
    has_any(ALLDOC, "6.2116238×10⁻¹⁰", "6.2116238e-10"))
chk("B3 ⁷Li 現行 1.6229×10⁻¹⁰ 入四件套",
    has_any(ALLDOC, "1.6229×10⁻¹⁰", "1.6229e-10") and abs(Li7 - mp.mpf("1.6229e-10")) / Li7 < mp.mpf("1e-4"),
    "重算=%s" % mp.nstr(Li7, 10))
chk("B4 D/H 現行 2.4568×10⁻⁵ 入四件套",
    has_any(ALLDOC, "2.4568×10⁻⁵", "2.4568e-5") and abs(D_H - mp.mpf("2.4568e-5")) / D_H < mp.mpf("1e-4"),
    "重算=%s" % mp.nstr(D_H, 10))
chk("B5 ³He 現行 9.3843×10⁻⁶ 入四件套",
    has_any(ALLDOC, "9.3843×10⁻⁶", "9.3843e-6") and abs(He3 - mp.mpf("9.3843e-6")) / He3 < mp.mpf("1e-4"),
    "重算=%s" % mp.nstr(He3, 10))

# DLA χ² 重算
dla = [("2.45e-5", "0.15e-5"), ("2.53e-5", "0.11e-5"), ("2.52e-5", "0.13e-5"), ("2.40e-5", "0.20e-5"),
       ("2.58e-5", "0.18e-5"), ("2.43e-5", "0.14e-5"), ("2.44e-5", "0.16e-5"), ("2.42e-5", "0.19e-5"),
       ("2.55e-5", "0.21e-5"), ("2.48e-5", "0.17e-5")]
chi2 = sum(((mp.mpf(v) - D_H) / mp.mpf(e)) ** 2 for v, e in dla)
dof = len(dla) - 1
chi2dof = float(chi2) / dof
chk("B6 DLA χ²/dof = 0.170 (新 D/H)",
    abs(chi2dof - 0.170) < 0.002 and has_any(ALLDOC, "0.170"), "重算=%.3f" % chi2dof)

# ============================================================
# C. 舊值已標作廢
# ============================================================
print("\n[C] 舊律值 (🔴 已作廢) 標記")
okC1 = has_any(REC, "6.0622×10⁻¹⁰") and ("已作廢" in REC)
chk("C1 舊 η_B 6.0622×10⁻¹⁰ 已在本檔並有作廢標記", okC1)
chk("C2 舊 ⁷Li 1.5839×10⁻¹⁰ 標作廢", "1.5839×10⁻¹⁰" in REC and "已作廢" in REC)
chk("C3 舊 D/H 2.555×10⁻⁵ 標作廢", "2.555×10⁻⁵" in REC and "已作廢" in REC)
chk("C4 舊 ³He 9.6523×10⁻⁶ 標作廢", "9.6523×10⁻⁶" in REC and "已作廢" in REC)
chk("C5 ³He 循環引用更正句 (Cooke 2022 上限)", "循環引用" in REC and "Cooke 2022" in REC)
chk("C6 頂部更正 banner 存在", "更正 banner" in REC)
chk("C7 §六 更正節存在", "## 六、" in REC and "6.1" in REC)

# ============================================================
# D. 結構不變量 (η_B 無關)
# ============================================================
print("\n[D] 結構不變量")


def gam(n):
    return 4 * mp.sin(mp.pi * n / 88) ** 2


npr = gam(7) / gam(20)
Yp = 2 * npr / (1 + npr)
sg = sum(gam(n) for n in range(1, 45))
chk("D1 2ε(1−ε) = 0.26127124", abs(two * om - mp.mpf("0.26127124296868426")) < mp.mpf("1e-15"))
chk("D2 n/p = γ₇/γ₂₀ = 0.1426176", abs(npr - mp.mpf("0.142617613")) < mp.mpf("1e-9"))
chk("D3 Y_p = 0.2496331", abs(Yp - mp.mpf("0.24963314")) < mp.mpf("1e-7"))
chk("D4 Σγ = 90 (n=1..44)", abs(sg - 90) < mp.mpf("1e-25"))
chk("D5 不變量見文檔", "0.14262" in REC and "0.2496" in REC and "90.0" in REC)

# ============================================================
# E. 舊支 docstring 註 / 四件套狀態
# ============================================================
print("\n[E] 註記與狀態")
n_note = sum(1 for f in EXPECT if "⚠️ 2026-12-26 註:" in read_script(f))
chk("E1 舊支 docstring 2026-12-26 註 (≥8 支)", n_note >= 8, "有註=%d/11" % n_note)
chk("E2 SESSION_START 處理狀況節", "處理狀況" in SS and "O13" in SS)
chk("E3 四件套狀態 = 已閉合 (無「## 狀態: 開放」標題行)", "## 狀態: 開放" not in RD and "已閉合" in RD and "已閉合" in FR)
chk("E4 register 入站 O13 已記入本檔", "O13" in REC)

print("\n" + "=" * 72)
print("AUDIT RESULT: %d/%d PASS" % (PASS, PASS + FAIL))
print("=" * 72)
