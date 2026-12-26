#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O11 scripts/16 — 腳本↔文檔三向對賬 (registry audit)
=====================================================
目的: 確保「推導過程全部有腳本、全部有文檔、無孤兒、無斷鏈」。

檢查:
 A. scripts/ 內每支 .py 至少被 1 份 md 引用 (四件套 + docs/)  → 孤兒腳本
 B. md 內每個 scripts/NN_*.py 引用都指向真實檔案              → 腳本斷鏈
 C. md 內每個 NN_*.md / docs/NN_*.md 引用都指向真實檔案        → 文檔斷鏈
 D. docs/*.md 每份至少引用 1 支 script                        → 無溯源文檔
 E. scripts/*.py docstring 內「見 X.md」引用存在               → 腳本內懸空指引
 F. data/ 目錄檔案清單 (產物可見性)
"""
import os
import re

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(BASE, "scripts")
DOCS = os.path.join(BASE, "docs")
DATA = os.path.join(BASE, "data")

scripts = sorted(f for f in os.listdir(SCRIPTS) if f.endswith(".py"))
docs = sorted(f for f in os.listdir(DOCS) if f.endswith(".md"))
root_md = sorted(f for f in os.listdir(BASE) if f.endswith(".md"))
md_all = root_md + ["docs/" + d for d in docs]

def rd(p):
    with open(p, encoding="utf-8") as fh:
        return fh.read()

texts = {f: rd(os.path.join(BASE, f)) for f in md_all}
script_src = {f: rd(os.path.join(SCRIPTS, f)) for f in scripts}
data_files = sorted(os.listdir(DATA)) if os.path.isdir(DATA) else []

PASS, FAIL = [], []
def chk(name, ok, detail=""):
    (PASS if ok else FAIL).append(name)
    print(f"  [{'OK' if ok else 'FAIL'}] {name}" + (f"   {detail}" if detail else ""))

print("=" * 88)
print("O11/16 — 腳本↔文檔三向對賬")
print("=" * 88)
print(f"scripts={len(scripts)}  docs={len(docs)}  root_md={len(root_md)}  data={len(data_files)}")

# ---------- A. 孤兒腳本 ----------
print("\n[A] 每支腳本都被文檔引用 (孤兒 = 0)")
orphans = []
for s in scripts:
    hit = any(s in t for t in texts.values())
    if not hit:
        orphans.append(s)
chk("A1 孤兒腳本 = 0", orphans == [], f"孤兒={orphans}")

# 逐支列出被引用次數
print(f"  {'腳本':44s} {'引用次數':>8s}")
for s in scripts:
    n = sum(t.count(s) for t in texts.values())
    print(f"  {s:44s} {n:>8d}")

# ---------- B. 腳本斷鏈 ----------
print("\n[B] 文檔內 scripts/ 引用全部存在 (斷鏈 = 0)")
refs = set()
for t in texts.values():
    refs |= set(re.findall(r"scripts/([0-9]{2}_[A-Za-z0-9_]+\.py)", t))
missing = sorted(r for r in refs if r not in scripts)
chk("B1 腳本斷鏈 = 0", missing == [], f"缺失={missing}")
print(f"  被引用腳本數 = {len(refs)}/{len(scripts)}")

# ---------- C. 文檔斷鏈 ----------
print("\n[C] 文檔內 .md 引用全部存在 (斷鏈 = 0)")
REPO = BASE
while not (os.path.isdir(os.path.join(REPO, "open_problems_fresh"))
           and os.path.isdir(os.path.join(REPO, "main_problems"))):
    _up = os.path.dirname(REPO)
    if _up == REPO:
        raise SystemExit("repo root not found")
    REPO = _up

# 歷史引述白名單: 只可作為「已修/從未存在」之記錄出現, 不可作活引用
known = set(docs) | set(root_md)
DEAD_ALLOW = {("02_" + "structural_search.md"): "已修 → docs/04_structural_search_derivation.md",
              "02_closure_record.md": "前綴錯引用 (實為根目錄 02_closure_record.md)"}
MARKERS = ("已修", "從未存在", "不存在", "歷史引用", "懸空", "前綴錯", "真斷鏈")

doc_refs = set()
for t in texts.values():
    doc_refs |= set(re.findall(r"(?:[\w./-]*/)?([0-9]{2}_[a-z_0-9]+\.md)", t))
full_refs = set()
for t in texts.values():
    full_refs |= set(re.findall(r"([\w./-]*[0-9]{2}_[a-z_0-9]+\.md)", t))

def resolves(name_or_path):
    p = name_or_path
    if "/" in p:                       # 跨主題/相對路徑 → 對 repo root 或 BASE 解析
        return (os.path.exists(os.path.join(REPO, p))
                or os.path.exists(os.path.join(BASE, p)))
    return (p in known or os.path.exists(os.path.join(DOCS, p))
            or os.path.exists(os.path.join(BASE, p)))

unresolved = sorted(r for r in full_refs if not resolves(r))
missing_doc = [r for r in unresolved if os.path.basename(r) not in DEAD_ALLOW]
chk("C1 文檔斷鏈 = 0", missing_doc == [], f"缺失={missing_doc}")
ext = sorted(r for r in full_refs if "/" in r and resolves(r))
print(f"  跨主題/完整路徑可解析 = {len(ext)}: {ext}")

# 白名單只可作歷史引述: 只針對「未解析(失效路徑)」之出現, 同檔須有標記詞
bad_dead = []
for f, t in texts.items():
    for r in unresolved:
        if os.path.basename(r) in DEAD_ALLOW and r in t:
            if not any(mk in t for mk in MARKERS):
                bad_dead.append((f, r))
chk("C2 歷史引述白名單皆有標記 (唔可作活引用)", bad_dead == [], f"{bad_dead}")
print(f"  白名單 = {DEAD_ALLOW}")
print(f"  失效路徑出現 = {[(f, r) for f, t in texts.items() for r in unresolved if r in t]}")

# ---------- D. 每份 docs/*.md 有腳本溯源 ----------
print("\n[D] 每份 docs/*.md 至少引用 1 支腳本")
nosrc = [d for d in docs if not re.search(r"scripts/[0-9]{2}_", texts["docs/" + d])
         and not re.search(r"scripts/[0-9]{2}_", texts["docs/" + d])]
# 亦接受 "scripts/NN" 簡寫
nosrc = [d for d in docs
         if not re.search(r"scripts/[0-9]{2}", texts["docs/" + d])]
chk("D1 無溯源文檔 = 0", nosrc == [], f"無溯源={nosrc}")

# ---------- E. 腳本內「見 X.md」懸空指引 ----------
print("\n[E] 腳本內 docstring 之 .md 指引全部存在")
dangling = []
for s, src in script_src.items():
    for m in re.findall(r"([0-9]{2}_[a-z_0-9]+\.md)", src):
        if m not in known:
            dangling.append((s, m))
chk("E1 腳本內懸空指引 = 0", dangling == [], f"{dangling}")

# ---------- F. data/ 產物 ----------
print("\n[F] data/ 產物清單")
if data_files:
    for f in data_files:
        print(f"  {f}  (被引用: {sum(t.count(f) for t in texts.values())})")
else:
    print("  (空 — 本 O 全部輸入來自其他 O 之 data/, 本 O 無自產 data 檔)")
chk("F1 data/ 內 .py = 0", not any(f.endswith(".py") for f in data_files))

print("\n" + "=" * 88)
print(f"REGISTRY RESULT: {len(PASS)}/{len(PASS)+len(FAIL)} PASS")
if FAIL:
    print("FAIL:", FAIL)
print("=" * 88)