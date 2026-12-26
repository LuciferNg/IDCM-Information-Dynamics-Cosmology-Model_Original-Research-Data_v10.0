#!/usr/bin/env python3
"""O19 殘留攻堅 — 環境探針 + canon 數值載入"""
import sys, json, os
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
print("python", sys.version.split()[0])
for m in ['numpy', 'healpy', 'mpmath', 'scipy']:
    try:
        mod = __import__(m)
        print(f"  {m} {getattr(mod, '__version__', '?')}")
    except Exception:
        print(f"  {m} MISSING")

print("\n--- data/cl_feathered.json ---")
d = json.load(open(os.path.join(BASE, "data/cl_feathered.json")))
for k, v in d.items():
    if isinstance(v, list):
        print(f"  {k}: len={len(v)} head={v[:4]}")
    else:
        print(f"  {k}: {v}")

n = [l.split() for l in open(os.path.join(BASE, "data/a5_nodes.txt")) if l.strip() and not l.startswith("#")]
print(f"\n--- a5_nodes: {len(n)} rows, first={n[0]} ---")