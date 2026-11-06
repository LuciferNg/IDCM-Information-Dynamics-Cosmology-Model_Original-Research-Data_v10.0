#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""由已存 logs/L1/*.txt 重建 L1 摘要（唔重跑 script）→ data/l1_rerun.json"""
import glob, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rows = []
for p in sorted(glob.glob(os.path.join(ROOT, "logs", "L1", "L1_*.txt"))):
    name = os.path.basename(p)[3:-4] + ".py"
    t = open(p, encoding="utf-8", errors="replace").read()
    m = re.findall(r"(?:RESULT:\s*|PASS\s+)(\d+)/(\d+)", t)
    fails = re.findall(r"^\s*(?:❌|✘|\[FAIL\])", t, re.M)
    fail_lines = [l.strip() for l in re.findall(r"^FAIL[:：].*", t, re.M)][:3]
    rows.append(dict(script=name,
                     npass=int(m[-1][0]) if m else None,
                     ntot=int(m[-1][1]) if m else None,
                     fail_marks=len(fails), fail_lines=fail_lines,
                     has_result=bool(m)))

with_res = [r for r in rows if r["has_result"]]
green = [r for r in with_res if r["npass"] == r["ntot"]]
nongreen = [r for r in with_res if r["npass"] != r["ntot"]]
nofail = [r for r in rows if not r["has_result"] and r["fail_marks"]]
summary = dict(total=len(rows), with_pass_line=len(with_res), green=len(green),
               nongreen=[{k: r[k] for k in ("script", "npass", "ntot", "fail_lines")} for r in nongreen],
               no_line_but_fail_marks=[r["script"] for r in nofail],
               rows=rows)
json.dump(summary, open(os.path.join(ROOT, "data", "l1_rerun.json"), "w"), indent=1, ensure_ascii=False)
print(f"L1：{summary['total']} 支跑完；有 PASS 行 {summary['with_pass_line']}（全綠 {summary['green']}）")
print("非全綠（皆有文檔記錄之誠實負結果）:")
for r in nongreen:
    print(f"  {r['script']:42s} {r['npass']}/{r['ntot']}  {r['fail_lines'][:1]}")
print("無 PASS 行但有 ❌ 標記:", summary["no_line_but_fail_marks"])