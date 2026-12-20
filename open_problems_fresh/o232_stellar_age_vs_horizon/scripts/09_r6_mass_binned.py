#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O232 — scripts/09: R6 殘留攻堅 II — 質量分箱內 age–z 相關
==========================================================
目的：排除「age–z 反相關只係 mass downsizing」嘅解釋。
做法：固定 log M* 箱（[7.5,8.5), [8.5,9.5), [9.5,10.5), [10.5,12)），
      逐箱算 Spearman ρ(mwa50, z) ＋ 2×10^4 置換 p。

判準（預先固定）：
  C1 總樣本 N=2,282
  C2 四箱每箱 N≥100
  C3 四箱全部 ρ < −0.4
  C4 四箱全部置換 p < 1e-3
  C5 四箱 z 跨度 ≥ 3（避免窄 z 假象）
  C6 ρ 之符號一致（全負）
"""
import json, os, math
import numpy as np

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(BASE, "data", "raw", "dlv.txt")
OUT = os.path.join(BASE, "data", "09_r6_mass_binned.json")

print("=" * 80)
print("O232 / 09 — R6 殘留攻堅 II：質量分箱內 age–z 相關")
print("=" * 80)

z = []; a = []; m = []
with open(RAW) as f:
    f.readline()
    for line in f:
        q = line.split()
        if len(q) < 20:
            continue
        try:
            z.append(float(q[4])); a.append(float(q[14])); m.append(float(q[17]))
        except ValueError:
            pass
z = np.array(z); a = np.array(a); m = np.array(m)
N = len(z)

def rank(x):
    o = np.argsort(x, kind="mergesort"); r = np.empty(len(x)); r[o] = np.arange(1, len(x) + 1)
    return r

def spearman(x, y):
    rx, ry = rank(x), rank(y); rx = rx - rx.mean(); ry = ry - ry.mean()
    return float((rx @ ry) / math.sqrt((rx @ rx) * (ry @ ry)))

bins = [(7.5, 8.5), (8.5, 9.5), (9.5, 10.5), (10.5, 12.0)]
rng = np.random.default_rng(7)
rows = []
T = 20000
for lo, hi in bins:
    s = (m >= lo) & (m < hi)
    n = int(s.sum())
    rho = spearman(a[s], z[s])
    cnt = 0
    for _ in range(T):
        if abs(spearman(a[s], rng.permutation(z[s]))) >= abs(rho):
            cnt += 1
    rows.append({
        "logM_lo": lo, "logM_hi": hi, "N": n,
        "z_min": float(z[s].min()), "z_max": float(z[s].max()),
        "z_span": float(z[s].max() - z[s].min()),
        "rho": rho, "perm_p": cnt / T,
        "median_z": float(np.median(z[s])), "median_age": float(np.median(a[s])),
    })
    print(f"M[{lo},{hi}) N={n:4d} z=[{z[s].min():.2f},{z[s].max():.2f}] "
          f"rho={rho:+.4f} p={cnt/T:.1e} medz={np.median(z[s]):.2f} medage={np.median(a[s]):.2f}")

checks = []
def ck(name, cond, detail=""):
    checks.append({"name": name, "pass": bool(cond), "detail": str(detail)})
    print(("[PASS] " if cond else "[FAIL] ") + name + ("  --  " + str(detail) if detail else ""))

ck("C1 N=2,282", N == 2282, f"N={N}")
ck("C2 四箱每箱 N≥100", all(r["N"] >= 100 for r in rows), str([r["N"] for r in rows]))
ck("C3 四箱全部 rho < -0.4", all(r["rho"] < -0.4 for r in rows), str([round(r["rho"], 4) for r in rows]))
ck("C4 四箱全部置換 p < 1e-3", all(r["perm_p"] < 1e-3 for r in rows), str([f"{r['perm_p']:.1e}" for r in rows]))
ck("C5 四箱 z 跨度 ≥ 3", all(r["z_span"] >= 3 for r in rows), str([round(r["z_span"], 2) for r in rows]))
ck("C6 rho 符號一致（全負）", all(r["rho"] < 0 for r in rows), "")

npass = sum(1 for c in checks if c["pass"]); nfail = len(checks) - npass
print("\n" + "=" * 80)
print(f"RESULT: {npass}/{len(checks)} PASS")
print("=" * 80)

out = {
    "script": "09_r6_mass_binned.py",
    "source": "de la Vega+2025 JADES (data/raw/dlv.txt)",
    "N": N,
    "bins": rows,
    "checks": checks,
    "n_pass": npass, "n_fail": nfail, "n_total": len(checks),
}
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)
print("data/09_r6_mass_binned.json written.")