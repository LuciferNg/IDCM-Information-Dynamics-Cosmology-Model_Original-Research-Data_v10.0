#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O232 — scripts/10: R6 殘留攻堅 III — selection proxies
======================================================
問題：dlv.txt 冇 survey selection function（M_lim(z)/完備度），無法做完整 IPW。
做法：三個可重現 proxy，測試 age–z 反相關會否被選樣解釋：
  P1 z-flat 加權（每 z 箱等權）
  P2 高質量完備子樣本（logM ≥ 10.5 且 z < 6）
  P3 逐 z 箱低質量 20% 切（data-driven completeness proxy）
  P4 z<6 每箱等 N 重抽樣（500 draws；nmin=122）
判準（預先固定）：
  C1 N=2,282
  C2 z-flat weighted ρ < −0.5
  C3 high-mass N≥300 且 ρ < −0.5
  C4 20% cut N≥1500 且 ρ < −0.5
  C5 equal-N resample mean ρ < −0.5 且 sd < 0.05
  C6 所有 proxy ρ 與 baseline（−0.8045）之差 ≤ 0.15
"""
import json, os, math
import numpy as np

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(BASE, "data", "raw", "dlv.txt")
OUT = os.path.join(BASE, "data", "10_r6_selection_proxies.json")

print("=" * 80)
print("O232 / 10 — R6 殘留攻堅 III：selection proxies")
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

def wspearman(x, y, w):
    rx, ry = rank(x), rank(y)
    mx = np.sum(w * rx) / np.sum(w); my = np.sum(w * ry) / np.sum(w)
    cov = np.sum(w * (rx - mx) * (ry - my))
    return float(cov / math.sqrt(np.sum(w * (rx - mx) ** 2) * np.sum(w * (ry - my) ** 2)))

bins6 = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6)]
bins8 = bins6 + [(6, 8), (8, 12)]
base = spearman(a, z)

# P1 z-flat weights
w = np.zeros(len(z))
for lo, hi in bins8:
    s = (z >= lo) & (z < hi); n = int(s.sum())
    if n:
        w[s] = 1.0 / n
rho_p1 = wspearman(a, z, w)

# P2 high-mass z<6
s2 = (m >= 10.5) & (z < 6)
rho_p2 = spearman(a[s2], z[s2]); n2 = int(s2.sum())

# P3 20% low-mass cut per z bin
keep = np.zeros(len(z), bool)
for lo, hi in bins8:
    s = (z >= lo) & (z < hi)
    if s.sum() >= 10:
        cut = np.percentile(m[s], 20)
        keep |= s & (m >= cut)
rho_p3 = spearman(a[keep], z[keep]); n3 = int(keep.sum())

# P4 equal-N resample z<6
nmin = min(int(((z >= lo) & (z < hi)).sum()) for lo, hi in bins6)
rng = np.random.default_rng(11)
vals = []
for _ in range(500):
    idx = []
    for lo, hi in bins6:
        s = np.where((z >= lo) & (z < hi))[0]
        idx.extend(rng.choice(s, nmin, replace=False))
    idx = np.array(idx)
    vals.append(spearman(a[idx], z[idx]))
mean4 = float(np.mean(vals)); sd4 = float(np.std(vals))

print(f"N={N}  baseline rho={base:.4f}")
print(f"P1 z-flat weighted rho = {rho_p1:.4f}")
print(f"P2 high-mass logM>=10.5 z<6: N={n2}, rho={rho_p2:.4f}")
print(f"P3 20% low-mass cut: N={n3}, rho={rho_p3:.4f}")
print(f"P4 equal-N z<6 ({nmin}/bin, 500 draws): mean={mean4:.4f} sd={sd4:.4f}")

checks = []
def ck(name, cond, detail=""):
    checks.append({"name": name, "pass": bool(cond), "detail": str(detail)})
    print(("[PASS] " if cond else "[FAIL] ") + name + ("  --  " + str(detail) if detail else ""))

ck("C1 N=2,282", N == 2282, f"N={N}")
ck("C2 z-flat weighted rho < -0.5", rho_p1 < -0.5, f"rho={rho_p1:.4f}")
ck("C3 high-mass N>=300 且 rho < -0.5", n2 >= 300 and rho_p2 < -0.5, f"N={n2}, rho={rho_p2:.4f}")
ck("C4 20% cut N>=1500 且 rho < -0.5", n3 >= 1500 and rho_p3 < -0.5, f"N={n3}, rho={rho_p3:.4f}")
ck("C5 equal-N mean rho < -0.5 且 sd < 0.05", mean4 < -0.5 and sd4 < 0.05, f"mean={mean4:.4f}, sd={sd4:.4f}")
dmax = max(abs(rho_p1 - base), abs(rho_p2 - base), abs(rho_p3 - base), abs(mean4 - base))
ck("C6 所有 proxy 與 baseline 差 <= 0.15", dmax <= 0.15, f"max_diff={dmax:.4f}")

npass = sum(1 for c in checks if c["pass"]); nfail = len(checks) - npass
print("\n" + "=" * 80)
print(f"RESULT: {npass}/{len(checks)} PASS")
print("=" * 80)

out = {
    "script": "10_r6_selection_proxies.py",
    "source": "de la Vega+2025 JADES (data/raw/dlv.txt)",
    "N": N, "baseline_rho": base,
    "p1_z_flat": rho_p1,
    "p2_high_mass": {"N": n2, "rho": rho_p2},
    "p3_lowmass_cut": {"N": n3, "rho": rho_p3},
    "p4_equal_N_resample": {"nmin": nmin, "mean_rho": mean4, "sd_rho": sd4, "draws": 500},
    "checks": checks, "n_pass": npass, "n_fail": nfail, "n_total": len(checks),
}
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)
print("data/10_r6_selection_proxies.json written.")