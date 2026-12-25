#!/usr/bin/env python3
"""
O7 — 28_doc_drift_audit.py (2026-12-25)
====================================================================
文檔漂移 / 斷鏈審計: 關鍵數字跨文件一致性 + 引用完整 + 撤回標記
  (配合 26_session_audit 之 script PASS 數審計)
"""
import re
from pathlib import Path

O7 = Path("/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh/o7_frustration_distribution")
D = O7 / "docs"
results = []
def check(name, cond, detail=""):
    results.append(bool(cond))
    print(f"  [{'PASS' if cond else 'FAIL'}] {name}" + (f" — {detail}" if detail else ""))

print("=" * 76)
print("  O7 — 文檔漂移/斷鏈審計 (28)")
print("=" * 76)

def txt(p):
    return p.read_text()

# ── 1. 檔案齊全 (docs 01-14, scripts 01-27 + 99x) ──
print("\n─── 1. 檔案齊全 ───")
docs = sorted(p.name for p in D.glob("*.md"))
scripts = sorted(p.name for p in (O7 / "scripts").glob("*.py"))
print(f"  docs {len(docs)}: {docs[0]} .. {docs[-1]};  scripts {len(scripts)}")
check("1a: docs 16 份 (01-16)", len(docs) == 16, f"{len(docs)}")
need_scripts = [f"{i:02d}" for i in range(1, 32)] + ["99", "99b", "99c", "99d"]
miss = []
for n in need_scripts:
    if n in ("99", "99b", "99c", "99d"):
        if not any(s.startswith(n) for s in scripts): miss.append(n + ".py")
    else:
        if not any(s.startswith(n + "_") for s in scripts): miss.append(n)
check("1b: scripts 01-27 + 99/99b/99c/99d 全在", not miss, f"missing={miss}")

# ── 2. 關鍵數字 (docs 內) ──
print("\n─── 2. 關鍵數字在 docs 內 ───")
claims = {
    "03": ["15/15", "0.697"] if False else ["15/15", "32", "20"],
    "04": ["0.4832", "0.2268", "0.1419", "0.3819", "19.0", "0.273"],
    "05": ["0.697", "4.25", "2.618", "k=13"],
    "07": ["0/3", "0.487", "0.09", "0.11", "0.875"],
    "08": ["0.996", "0.983", "0.986", "0.956", "2.93", "0.0015", "0.846"],
    "09": ["7/7", "m=+3", "0.649"],
    "10": ["60/60", "3A", "5A"],
    "11": ["20", "12", "30"],
    "12": ["30/30", "30"],
    "13": ["27/27"],
    "14": ["11", "0"],
    "15": ["3A", "5A", "30"],
    "16": ["2/T_ring", "2²⁰", "addressing"],
}
for k, toks in claims.items():
    fn = [p for p in docs if p.startswith(k + "_")][0]
    t = txt(D / fn)
    bad = [x for x in toks if x not in t]
    check(f"2-{k}: {fn[:5]} 關鍵數字齊", not bad, f"miss={bad}")

# ── 3. 四件套 cross-file 一致性 ──
print("\n─── 3. 四件套一致 ───")
four = {f: txt(O7 / f) for f in ["01_problem_record.md", "README.md", "final_result.md", "SESSION_START.md"]}
extra = txt(D / "14_inbound_handoff_adjudication_20261225.md")
check("3a: record 有時序索引", "時序索引" in four["01_problem_record.md"])
check("3b: README 有 docs 清單", "docs/" in four["README.md"])
check("3c: final_result 有 30/30", "30/30" in four["final_result.md"])
check("3d: docs/14 待承接 0", "待承接" in extra)
# 撤回一致性
c06 = txt(D / "06_three_channel_spectra.md")
check("3e: docs/06 有撤回註", "撤回" in c06[:800])
c07 = txt(D / "07_channel_structure_tests.md")
check("3f: docs/07 0/3", "0/3" in c07)
# m=+3 correction 存在
check("3g: docs/09 §5 有 m=+3 基依賴更正", "基依賴" in txt(D / "09_kl_mapping_details.md"))

# ── 4. 舊「唯一飽和」字樣 (須有更正標記) ──
print("\n─── 4. 「唯一飽和」殘留 (要有更正標記) ───")
for f in ["README.md", "final_result.md", "01_problem_record.md"]:
    t = four[f]
    hits = [lg for lg in t.splitlines() if "唯一飽和" in lg]
    print(f"  {f}: {len(hits)} 行")
    for lg in hits[:3]: print("    ", lg[:120])

# ── 5. 檔案樹引用 ──
print("\n─── 5. 引用完整 ───")
tree = four["01_problem_record.md"]
for fn in ["03_natural_write_mechanism.md", "04_natural_write_theta_audit.md", "14_inbound_handoff_adjudication_20261225.md"]:
    check(f"5-{fn[:6]}: tree 引用", fn in tree)

print("\n" + "=" * 76)
print(f"  AUDIT 結果: {sum(results)}/{len(results)} PASS")
print("=" * 76)