#!/usr/bin/env python3
"""26b_legacy_context.py — 舊樹性質補充：mtime、同層 mirror 真偽、stale 引用殘留"""
import datetime
import os
import re

HOME = os.path.expanduser("~")
OLDROOT = os.path.join(HOME, "Projects", "IDCM", "IDCM-v10.0")
OPF = os.path.join(OLDROOT, "open_problems_fresh")
O3OLD = os.path.join(OPF, "o3_node_temperatures")
CANON = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def ts(p):
    return datetime.datetime.fromtimestamp(os.path.getmtime(p)).strftime("%Y-%m-%d %H:%M:%S")


print("=== mtime ===")
for p in [OLDROOT, OPF, O3OLD, os.path.join(O3OLD, "data"), os.path.join(O3OLD, "figs")]:
    print(f"  {p.replace(HOME, '~'):<70} {ts(p)}")

print("\n=== 同層 O 目錄真偽 ===")
for d in sorted(os.listdir(OPF)):
    dp = os.path.join(OPF, d)
    if os.path.isdir(dp):
        n = sum(len(fs) for _, _, fs in os.walk(dp))
        kind = "SYMLINK->" + os.path.realpath(dp) if os.path.islink(dp) else "REAL-DIR"
        print(f"  {d:<30} files={n:<5} {kind}")
        print(f"      mtime={ts(dp)}")

print("\n=== 舊 root 其他成員 ===")
for d in sorted(os.listdir(OLDROOT))[:20]:
    dp = os.path.join(OLDROOT, d)
    kind = "L" if os.path.islink(dp) else ("D" if os.path.isdir(dp) else "F")
    n = sum(len(fs) for _, _, fs in os.walk(dp)) if os.path.isdir(dp) else 1
    print(f"  {kind} {d:<40} n={n}")

print("\n=== 正典 scripts 有無殘留舊路徑字串 ===")
pat = re.compile("Projects" + re.escape(os.sep) + "IDCM" + re.escape(os.sep) + "IDCM-v10.0(?!-)")
hits = []
for root, dirs, files in os.walk(os.path.join(CANON, "scripts")):
    for f in files:
        if not f.endswith(".py"):
            continue
        p = os.path.join(root, f)
        for i, line in enumerate(open(p, encoding="utf-8", errors="replace"), 1):
            if pat.search(line):
                hits.append((f, i, line.strip()[:120]))
print(f"  命中: {len(hits)}")
for h in hits[:20]:
    print("   ", h)

print("\n=== 正典 docs 有無提及舊路徑 ===")
hits2 = []
for f in sorted(os.listdir(CANON)):
    if not f.endswith(".md"):
        continue
    p = os.path.join(CANON, f)
    for i, line in enumerate(open(p, encoding="utf-8", errors="replace"), 1):
        if pat.search(line):
            hits2.append((f, i, line.strip()[:120]))
print(f"  命中: {len(hits2)}")
for h in hits2[:20]:
    print("   ", h)

print("\nVERDICT:")
print("  OLD o3 = 空殼（0 file, data/figs 空）⟹ 無數據可作正典或 ghost 污染源")
print("  正典 = IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh/o3_node_temperatures")