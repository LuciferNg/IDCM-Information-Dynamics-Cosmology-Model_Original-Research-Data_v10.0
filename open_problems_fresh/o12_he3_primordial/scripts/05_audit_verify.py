#!/usr/bin/env python3
"""
O12 audit-verify (2026-12-26)
=============================
目標: 本主題全部 scripts 重跑 + 文檔數字/引用一致性 + 四件套完整性。

只讀: 唔修改任何文檔。輸出決定性 (冇時間戳/隨機)。
"""
import os
import re
import subprocess
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS_DIR = os.path.join(BASE, "scripts")

results = []


def chk(name, cond, detail=""):
    ok = bool(cond)
    results.append((name, ok))
    print(("[PASS] " if ok else "[FAIL] ") + name + ((" :: " + detail) if detail else ""))
    return ok


# ── 0. 四件套存在 ──
print("== A. 四件套存在 ==")
for f in ("01_problem_record.md", "SESSION_START.md", "README.md", "final_result.md"):
    p = os.path.join(BASE, f)
    chk(f"exists {f}", os.path.isfile(p) and os.path.getsize(p) > 0,
        f"{os.path.getsize(p) if os.path.isfile(p) else 0} bytes")

# ── 1. 全部 scripts 重跑 ──
print("== B. 全部 scripts 重跑 (exit 0) ==")
SCRIPTS = ["01_resolution_analysis.py", "02_verifier.py",
           "03_doc_crosscheck.py", "04_downstream_recompute.py"]
outs = {}
for s in SCRIPTS:
    p = os.path.join(SCRIPTS_DIR, s)
    if not os.path.isfile(p):
        chk(f"script {s} exists", False)
        continue
    r = subprocess.run([sys.executable, p], capture_output=True, text=True, timeout=600)
    outs[s] = r.stdout
    chk(f"script {s} exit 0", r.returncode == 0, f"rc={r.returncode}")

# 03 crosscheck: ✅ count >= 23 and no ❌
if "03_doc_crosscheck.py" in outs:
    o = outs["03_doc_crosscheck.py"]
    n_ok = len([l for l in o.splitlines() if "✅" in l])
    chk("03_doc_crosscheck ✅ >= 23", n_ok >= 23, f"n={n_ok}")
    chk("03_doc_crosscheck 無 ❌", "❌" not in o)

# 04 recompute: upstream consistency message & new 3He/H
if "04_downstream_recompute.py" in outs:
    o = outs["04_downstream_recompute.py"]
    chk("04 recompute 上游一致性通過", "上游一致性檢查通過" in o)
    m = re.search(r"³He/H_new = (\S+)", o)
    val = float(m.group(1)) if m else 0.0
    chk("04 新 ³He/H = 9.384e-6", abs(val - 9.384318e-6) / 9.384318e-6 < 1e-5, f"val={val:.6e}")

# ── 2. 新權威數字喺全部主要文檔出現 ──
print("== C. 新權威數字覆蓋 ==")
MAIN_DOCS = ["01_problem_record.md", "02_results.md", "03_verification_record.md",
             "final_result.md", "README.md", "SESSION_START.md"]
NEW_TOKENS = ["9.384", "2.456846", "9.77", "0.84σ", "0.58σ", "1.1285", "7.6σ", "3.90σ"]
for tok in NEW_TOKENS:
    missing = [d for d in MAIN_DOCS
               if tok not in open(os.path.join(BASE, d), encoding="utf-8").read()]
    chk(f"新值 token '{tok}' 覆蓋 6 文檔", not missing, f"missing={missing}")

# ── 3. 舊值保留 (歷史原文) ──
print("== D. 舊值歷史保留 ==")
old_doc = open(os.path.join(BASE, "02_results.md"), encoding="utf-8").read()
chk("02_results 保留舊值 9.76", "9.76" in old_doc)
chk("02_results 標明 已作廢", "已作廢" in old_doc)

# ── 4. 引用無斷鏈 (docs → scripts) ──
print("== E. 引用覆蓋 (雙向) ==")
refs = set()
for d in MAIN_DOCS:
    txt = open(os.path.join(BASE, d), encoding="utf-8").read()
    refs |= set(re.findall(r"(?<![/\w])scripts/(\d{2}_[A-Za-z0-9_]+\.py)", txt))

on_disk = set(f for f in os.listdir(SCRIPTS_DIR) if f.endswith(".py"))
missing_files = sorted(r for r in refs if r not in on_disk)
chk("docs 引用 scripts 全部存在", not missing_files, f"missing={missing_files}")
orphans = sorted(f for f in on_disk if f not in refs)
chk("全部 scripts 被文檔引用 (無孤兒)", not orphans, f"orphans={orphans}")

# ── 5. 上游路徑引用存在 ──
print("== F. 上游路徑引用 ==")
up1 = os.path.join(os.path.dirname(BASE), "..", "main_problems", "p1_bbn", "06_complete_record.md")
up1 = os.path.normpath(up1)
chk("上游 p1_bbn/06_complete_record.md 存在", os.path.isfile(up1))
up2 = os.path.normpath(os.path.join(os.path.dirname(BASE), "..",
                                    "main_problems", "p1_bbn", "11_o163_handoff_absorption.md"))
chk("上游 p1_bbn/11_o163 存在", os.path.isfile(up2))

# ── 6. 結論判詞一致 ──
print("== G. 判詞一致 ==")
for d in ("01_problem_record.md", "final_result.md", "README.md"):
    t = open(os.path.join(BASE, d), encoding="utf-8").read()
    chk(f"{d} 判詞 🟡 分辨唔到", "🟡" in t and "分辨唔到" in t)

# ── 匯總 ──
n_pass = sum(1 for _, ok in results if ok)
n_tot = len(results)
print()
print(f"AUDIT RESULT: {n_pass}/{n_tot} PASS")
if n_pass != n_tot:
    print("FAILED:")
    for name, ok in results:
        if not ok:
            print("  -", name)
    sys.exit(1)
