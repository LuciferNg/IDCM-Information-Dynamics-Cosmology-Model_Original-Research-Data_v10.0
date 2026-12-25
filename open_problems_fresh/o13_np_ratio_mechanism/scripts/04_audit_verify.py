#!/usr/bin/env python3
"""
O13 audit-verify (2026-12-26)
=============================
全鏈審計：清冊 + script 重現 + 數字獨立重算 + 文檔一致性 + 引用完整性 + 四件套。

只讀：唔修改任何文檔。輸出決定性（冇時間戳/隨機）。
"""
import hashlib
import json
import os
import re
import subprocess
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS_DIR = os.path.join(BASE, "scripts")
DATA_DIR = os.path.join(BASE, "data")

results = []


def chk(name, cond, detail=""):
    ok = bool(cond)
    results.append((name, ok))
    print(("PASS " if ok else "FAIL ") + name + ((" :: " + detail) if detail else ""))
    return ok


def read(name):
    with open(os.path.join(BASE, name), encoding="utf-8") as f:
        return f.read()


DOCS = ["01_problem_record.md", "02_structural_derivation.md", "03_complete_closure.md",
        "final_result.md", "README.md", "SESSION_START.md", "problem_start.md",
        "AUDIT_VERIFY_20261226.md"]
MAIN6 = DOCS[:6]
SCRIPTS = ["01_verify_structural_derivation.py", "02_complete_verification.py",
           "03_downstream_recompute.py", "04_audit_verify.py",
           "05_doc_numeric_crosscheck.py"]

# ── A. 清冊 ──
print("== A. 檔案清冊 ==")
for d in DOCS:
    p = os.path.join(BASE, d)
    chk("A1 文檔存在 " + d, os.path.isfile(p) and os.path.getsize(p) > 0,
        str(os.path.getsize(p) if os.path.isfile(p) else 0) + " bytes")
on_disk = sorted(f for f in os.listdir(SCRIPTS_DIR) if f.endswith(".py"))
chk("A2 scripts 清單 = 01..04", on_disk == SCRIPTS, str(on_disk))

# ── B. script 重現 ──
print("\n== B. script 重現 (exit 0 + 兩跑一致) ==")
for s in [SCRIPTS[0], SCRIPTS[1], SCRIPTS[2], SCRIPTS[4]]:
    p = os.path.join(SCRIPTS_DIR, s)
    r1 = subprocess.run([sys.executable, p], capture_output=True, text=True, timeout=600)
    r2 = subprocess.run([sys.executable, p], capture_output=True, text=True, timeout=600)
    h1 = hashlib.sha256(r1.stdout.encode()).hexdigest()
    h2 = hashlib.sha256(r2.stdout.encode()).hexdigest()
    chk("B1 " + s + " exit 0", r1.returncode == 0 and r2.returncode == 0,
        "rc=" + str(r1.returncode))
    chk("B2 " + s + " 兩跑 byte-identical", h1 == h2 and h1 != "")
m = re.search(r"(\d+)/(\d+) 通過", subprocess.run(
    [sys.executable, os.path.join(SCRIPTS_DIR, SCRIPTS[0])],
    capture_output=True, text=True, timeout=600).stdout)
chk("B3 01 報 14/14", m and (m.group(1), m.group(2)) == ("14", "14"), str(m.group(0)) if m else "")
m2 = re.search(r"(\d+)/(\d+) 通過", subprocess.run(
    [sys.executable, os.path.join(SCRIPTS_DIR, SCRIPTS[1])],
    capture_output=True, text=True, timeout=600).stdout)
chk("B4 02 報 20/20", m2 and (m2.group(1), m2.group(2)) == ("20", "20"), str(m2.group(0)) if m2 else "")
m3 = re.search(r"RESULT: (\d+)/(\d+) PASS", subprocess.run(
    [sys.executable, os.path.join(SCRIPTS_DIR, SCRIPTS[2])],
    capture_output=True, text=True, timeout=600).stdout)
chk("B5 03 報 13/13", m3 and (m3.group(1), m3.group(2)) == ("13", "13"), str(m3.group(0)) if m3 else "")
m4 = re.search(r"RESULT: (\d+)/(\d+) PASS", subprocess.run(
    [sys.executable, os.path.join(SCRIPTS_DIR, SCRIPTS[4])],
    capture_output=True, text=True, timeout=600).stdout)
chk("B6 05 報 30/30", m4 and (m4.group(1), m4.group(2)) == ("30", "30"), str(m4.group(0)) if m4 else "")

# ── C. 數字獨立重算 ──
print("\n== C. 數字獨立重算 (唔 import 任何本目錄 script) ==")
import math
phi = (1 + 5 ** 0.5) / 2


def gamma(n):
    return 4 * math.sin(math.pi * n / 88) ** 2


chk("C1 γ₇=0.244642", abs(gamma(7) - 0.244642) < 1e-6, f"{gamma(7):.6f}")
chk("C2 γ₂₀=1.715370", abs(gamma(20) - 1.715370) < 1e-6, f"{gamma(20):.6f}")
ratio = gamma(7) / gamma(20)
chk("C3 n/p=0.142618", abs(ratio - 0.142618) < 1e-6, f"{ratio:.6f}")
chk("C4 Y_p=0.249633", abs(2 * ratio / (1 + ratio) - 0.249633) < 1e-6)
eta_B = 6.2116238e-10
D_H = 2.53e-5 * (eta_B / 6.1e-10) ** (-phi)
chk("C5 D/H=2.456846e-5", abs(D_H / 2.456846e-5 - 1) < 1e-6, f"{D_H:.6e}")
He3_H = D_H * phi ** (-2)
chk("C6 ³He/H=9.384318e-6", abs(He3_H / 9.384318e-6 - 1) < 1e-6, f"{He3_H:.6e}")
chk("C7 ³He/D=φ⁻²", abs(9.384318e-6 / 2.456846e-5 - phi ** (-2)) < 1e-6)
eps = phi ** (-1) / 4
Li7 = eta_B * 2 * eps * (1 - eps)
chk("C8 ⁷Li/H=1.622919e-10", abs(Li7 / 1.622919e-10 - 1) < 1e-5, f"{Li7:.6e}")
z = abs(He3_H - 1.09e-5) / 0.18e-5
chk("C9 ³He/H Cooke 上限 0.84σ 且在 1σ 範圍",
    abs(z - 0.84) < 0.01 and 1.09e-5 - 0.18e-5 <= He3_H <= 1.09e-5 + 0.18e-5, f"z={z:.3f}")

# ── D. 文檔 token 覆蓋 ──
print("\n== D. 文檔 token 覆蓋 ==")
NEW_TOKENS = ["2.456846", "9.384", "6.2116238", "1.6229", "0.84σ"]
for tok in NEW_TOKENS:
    missing = [d for d in MAIN6 if tok not in read(d)]
    chk("D1 新 token '" + tok + "' 覆蓋 6 主文檔", not missing, "missing=" + str(missing))
for d in ("01_problem_record.md", "03_complete_closure.md"):
    t = read(d)
    chk("D2 " + d + " 保留舊值 9.759 (append-only)", "9.759" in t)
    chk("D3 " + d + " 有 上游更正傳播 塊", "上游更正傳播" in t and "已作廢" in t)
chk("D4 SESSION_START 有 狀態快照補正 塊", "狀態快照補正" in read("SESSION_START.md"))
chk("D5 01_problem_record 時序索引有 T9", "T9" in read("01_problem_record.md"))
chk("D6 上游新路徑 main_problems/p1_bbn 喺文檔出現",
    any("main_problems/p1_bbn" in read(d) for d in DOCS))

# ── E. 引用完整性 ──
print("\n== E. 引用完整性 ==")
refs = set()
for d in DOCS:
    refs |= set(re.findall(r"(?<![/\w])scripts/(\d{2}_[A-Za-z0-9_]+\.py)", read(d)))
missing_files = sorted(r for r in refs if r not in on_disk)
chk("E1 docs→scripts 引用全部存在", not missing_files, "missing=" + str(missing_files))
orphans = sorted(s for s in on_disk if s not in refs)
chk("E2 全部 scripts 被文檔引用", not orphans, "orphans=" + str(orphans))
up1 = os.path.normpath(os.path.join(BASE, "..", "..", "main_problems", "p1_bbn", "06_complete_record.md"))
up2 = os.path.normpath(os.path.join(BASE, "..", "..", "main_problems", "p1_bbn",
                                     "11_o163_handoff_absorption.md"))
chk("E3 上游 p1_bbn/06_complete_record.md 存在", os.path.isfile(up1))
chk("E4 上游 11_o163_handoff_absorption.md 存在", os.path.isfile(up2))
bbs = [d for d in DOCS if re.search(r"(?<![\w/])bbn/06_complete_record\.md", read(d))]
chk("E5 舊路徑 bbn/06_complete_record.md 引用已標註新址 (非靜默斷鏈)",
    all("main_problems/p1_bbn" in read(d) or "已唔存在" in read(d) for d in bbs),
    "files=" + str(bbs))

# ── F. 四件套狀態一致 ──
print("\n== F. 四件套狀態一致 ==")
for d in ("README.md", "final_result.md", "problem_start.md"):
    chk("F1 " + d + " 狀態 🟢", "🟢" in read(d).splitlines()[0] or "🟢" in read(d).splitlines()[2])
t01 = read("01_problem_record.md")
chk("F2 01_problem_record 有 上游更正傳播 §", "上游更正傳播" in t01)
chk("F3 01_problem_record 保留 原文 3/3 子問題 🟢", "3/3 子問題" in t01 or "子問題 1" in t01)
chk("F4 final_result 含 BBN 現行判詞 T1–T7", "T1" in read("final_result.md") and "T7" in read("final_result.md"))
chk("F5 README ≤ 60 行", len(read("README.md").splitlines()) <= 60,
    str(len(read("README.md").splitlines())))

# ── 匯總 ──
n_pass = sum(1 for _, ok in results if ok)
n_tot = len(results)
print("\n" + "=" * 60)
print(f"AUDIT RESULT: {n_pass}/{n_tot} PASS")
if n_pass != n_tot:
    print("FAILED:")
    for name, ok in results:
        if not ok:
            print("  -", name)

if os.path.isdir(DATA_DIR):
    with open(os.path.join(DATA_DIR, "04_audit_verify.json"), "w", encoding="utf-8") as f:
        json.dump({"n_pass": n_pass, "n_total": n_tot,
                   "checks": [[n, bool(ok)] for n, ok in results]},
                  f, ensure_ascii=False, indent=1)
    print("寫入 data/04_audit_verify.json")

if n_pass != n_tot:
    sys.exit(1)
