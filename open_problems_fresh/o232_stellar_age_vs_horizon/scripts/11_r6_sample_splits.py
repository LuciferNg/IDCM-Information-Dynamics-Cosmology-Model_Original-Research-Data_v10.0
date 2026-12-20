#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O232 — scripts/11: R6 殘留攻堅 IV — 獨立選樣切分
================================================
目的：用 survey 內部兩個獨立維度切分，測試 age–z 反相關是否由單一選樣通道造成：
  S1 z_type = phot（photometric redshifts）
  S2 z_type = spec（spectroscopic redshifts）
  S3 field = gds（GOODS-S）
  S4 field = gdn（GOODS-N）
判準（預先固定）：
  C1 N=2,282
  C2 phot N≥1000 且 ρ < −0.5 且 p < 1e-4
  C3 spec N≥300 且 ρ < −0.5 且 p < 1e-4
  C4 GDS N≥1000 且 ρ < −0.5 且 p < 1e-4
  C5 GDN N≥1000 且 ρ < −0.5 且 p < 1e-4
  C6 四切分 ρ 與 baseline 最大差 ≤ 0.10
"""
import json, os, math
import numpy as np

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(BASE, "data", "raw", "dlv.txt")
OUT = os.path.join(BASE, "data", "11_r6_sample_splits.json")

print("=" * 80)
print("O232 / 11 — R6 殘留攻堅 IV：獨立選樣切分")
print("=" * 80)

z = []; a = []; typ = []; fld = []
with open(RAW) as f:
    f.readline()
    for line in f:
        q = line.split()
        if len(q) < 20:
            continue
        try:
            z.append(float(q[4])); a.append(float(q[14])); typ.append(q[5]); fld.append(q[1])
        except ValueError:
            pass
z = np.array(z); a = np.array(a); typ = np.array(typ); fld = np.array(fld)
N = len(z)

def rank(x):
    o = np.argsort(x, kind="mergesort"); r = np.empty(len(x)); r[o] = np.arange(1, len(x) + 1)
    return r

def spearman(x, y):
    rx, ry = rank(x), rank(y); rx = rx - rx.mean(); ry = ry - ry.mean()
    return float((rx @ ry) / math.sqrt((rx @ rx) * (ry @ ry)))

rng = np.random.default_rng(13)
T = 20000

def perm_p(x, y, rho):
    c = 0
    for _ in range(T):
        if abs(spearman(x, rng.permutation(y))) >= abs(rho):
            c += 1
    return c / T

def summarize(mask):
    n = int(mask.sum())
    r = spearman(a[mask], z[mask])
    p = perm_p(a[mask], z[mask], r)
    return {"N": n, "rho": r, "perm_p": p,
            "z_min": float(z[mask].min()), "z_max": float(z[mask].max())}

base = spearman(a, z)
groups = {
    "phot": summarize(typ == "phot"),
    "spec": summarize(typ == "spec"),
    "gds": summarize(fld == "gds"),
    "gdn": summarize(fld == "gdn"),
}
print(f"N={N}  baseline rho={base:.4f}")
for k, v in groups.items():
    print(f"{k:5s} N={v['N']:4d} z=[{v['z_min']:.2f},{v['z_max']:.2f}] rho={v['rho']:+.4f} p={v['perm_p']:.1e}")

checks = []
def ck(name, cond, detail=""):
    checks.append({"name": name, "pass": bool(cond), "detail": str(detail)})
    print(("[PASS] " if cond else "[FAIL] ") + name + ("  --  " + str(detail) if detail else ""))

ck("C1 N=2,282", N == 2282, f"N={N}")
for key, label, nmin in [("phot", "C2 phot", 1000), ("spec", "C3 spec", 300),
                         ("gds", "C4 GDS", 1000), ("gdn", "C5 GDN", 1000)]:
    v = groups[key]
    ck(f"{label} N>={nmin} 且 rho<-0.5 且 p<1e-4",
       v["N"] >= nmin and v["rho"] < -0.5 and v["perm_p"] < 1e-4,
       f"N={v['N']}, rho={v['rho']:.4f}, p={v['perm_p']:.1e}")
dmax = max(abs(v["rho"] - base) for v in groups.values())
ck("C6 四切分與 baseline 最大差 <= 0.10", dmax <= 0.10, f"max_diff={dmax:.4f}")

npass = sum(1 for c in checks if c["pass"]); nfail = len(checks) - npass
print("\n" + "=" * 80)
print(f"RESULT: {npass}/{len(checks)} PASS")
print("=" * 80)

out = {"script": "11_r6_sample_splits.py",
       "source": "de la Vega+2025 JADES (data/raw/dlv.txt)",
       "N": N, "baseline_rho": base, "splits": groups,
       "checks": checks, "n_pass": npass, "n_fail": nfail, "n_total": len(checks)}
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)
print("data/11_r6_sample_splits.json written.")