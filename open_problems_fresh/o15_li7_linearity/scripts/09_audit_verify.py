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

# ============================================================
# F. 推導文檔層 (2026-12-26 新增: O15 原無 docs, 本輪補 flat 推導文檔)
# ============================================================
print("\n[F] 推導文檔層 (flat 編號 02–08 ＋ 審計文檔)")
EXPECT_DOCS = ["02_derivation_eta_b_sensitivity.md",
               "03_derivation_alternative_paths.md",
               "04_derivation_2eps_channel.md",
               "05_derivation_eps_first_principles.md",
               "06_derivation_he3_independence.md",
               "07_derivation_geometric_locking.md",
               "08_derivation_upstream_o5_3_recompute.md",
               "AUDIT_VERIFY_20261226.md"]
have_docs = sorted(f for f in os.listdir(ROOT) if f.endswith(".md") and f not in
                   ("01_problem_record.md", "SESSION_START.md", "README.md", "final_result.md"))
chk("F1 推導文檔集合齊", have_docs == sorted(EXPECT_DOCS), "have=%d" % len(have_docs))

nums = sorted(int(f[:2]) for f in have_docs if f[:2].isdigit())
chk("F2 編號連續 02–08 無缺", nums == list(range(2, 9)), "nums=%s" % nums)

doc_text = {f: read(f) for f in have_docs}
_doc_scripts = set()
for _t in doc_text.values():
    _doc_scripts |= set(_re.findall(r"scripts/([0-9A-Za-z_]+\.py)", _t))
chk("F3 文檔→腳本引用存在 (無斷鏈)", not (_doc_scripts - _have_set),
    "斷鏈=%s" % sorted(_doc_scripts - _have_set))
chk("F4 腳本→文檔覆蓋 (每支 script 至少被一份推導文檔引用)",
    not (_have_set - _doc_scripts), "未覆蓋=%s" % sorted(_have_set - _doc_scripts))

missing_in_rd = [f for f in EXPECT_DOCS if f not in RD]
chk("F5 全部推導文檔列於 README 索引", not missing_in_rd, "漏=%s" % missing_in_rd)
missing_in_rec = [f for f in EXPECT_DOCS if f not in REC]
chk("F6 全部推導文檔列於 01_problem_record.md §七 索引", not missing_in_rec, "漏=%s" % missing_in_rec)
chk("F7 每份推導文檔有座標/檔案索引段",
    all(("檔案索引" in t) or ("## 七、檔案索引" in t) or ("## 十" in t) for t in doc_text.values()))

print("\n" + "=" * 72)
print("AUDIT RESULT: %d/%d PASS" % (PASS, PASS + FAIL))
print("=" * 72)
