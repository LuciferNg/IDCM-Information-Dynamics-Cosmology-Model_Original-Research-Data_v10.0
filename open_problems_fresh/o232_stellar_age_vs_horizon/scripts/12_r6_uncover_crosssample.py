#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O232 — scripts/12: R6 殘留攻堅 V — UNCOVER DR4 獨立 cross-sample
================================================================
樣本：UNCOVER DR4 SPS catalog（Prospector；74,020 sources；Abell 2744）
      https://jwst-uncover.github.io/DR4.html
      file id 1AE1g_5m9PYnu2LtDEAgXOgxkguImy7jv（63 MB）
選樣（與 JADES quiescent 對齊）：
      log10(ssfr100_50) < -10.5（quiescent）
      mstar_50 > 8
      0.5 < z_50 < 8（排除 Abell 2744 cluster z≈0.308）
      mwa_50 有限
判準（預先固定）：
  C1 N ≥ 100
  C2 ρ(mwa_50, z_50) < −0.5
  C3 置換 p < 1e-4
  C4 質量箱（N≥10）全部 ρ < −0.3
  C5 |ρ_UNCOVER − ρ_JADES| ≤ 0.35（一致性）
  C6 最細 z > 0.5（field sample，非 cluster core）
"""
import json, os, math, hashlib
import numpy as np
from astropy.io import fits

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(BASE, "data", "raw", "uncover_dr4_sps.fits")
OUT = os.path.join(BASE, "data", "12_r6_uncover_crosssample.json")

print("=" * 80)
print("O232 / 12 — R6 殘留攻堅 V：UNCOVER DR4 cross-sample")
print("=" * 80)

d = fits.open(RAW)[1].data
z = np.array(d["z_50"], float)
a = np.array(d["mwa_50"], float)
m = np.array(d["mstar_50"], float)
s = np.array(d["ssfr100_50"], float)
ok = np.isfinite(z) & np.isfinite(a) & np.isfinite(m) & (s > 0)
ls = np.full_like(s, np.nan)
ls[ok] = np.log10(s[ok])

sel = ok & (z > 0.5) & (z < 8.0) & (ls < -10.5) & (m > 8.0)
N = int(sel.sum())
print(f"total rows={len(z)}  selected N={N}")

def rank(x):
    o = np.argsort(x, kind="mergesort"); r = np.empty(len(x)); r[o] = np.arange(1, len(x) + 1)
    return r

def spearman(x, y):
    rx, ry = rank(x), rank(y); rx = rx - rx.mean(); ry = ry - ry.mean()
    return float((rx @ ry) / math.sqrt((rx @ rx) * (ry @ ry)))

rho = spearman(a[sel], z[sel])
rng = np.random.default_rng(17)
T = 20000
cnt = 0
for _ in range(T):
    if abs(spearman(a[sel], rng.permutation(z[sel]))) >= abs(rho):
        cnt += 1
p = cnt / T

massbins = []
for lo, hi in [(8.0, 9.0), (9.0, 10.0), (10.0, 11.5)]:
    q = sel & (m >= lo) & (m < hi)
    n = int(q.sum())
    if n >= 10:
        massbins.append({"lo": lo, "hi": hi, "N": n, "rho": spearman(a[q], z[q])})
        print(f"M[{lo},{hi}) N={n} rho={massbins[-1]['rho']:+.4f}")

JADES_RHO = -0.8045
checks = []
def ck(name, cond, detail=""):
    checks.append({"name": name, "pass": bool(cond), "detail": str(detail)})
    print(("[PASS] " if cond else "[FAIL] ") + name + ("  --  " + str(detail) if detail else ""))

ck("C1 N>=100", N >= 100, f"N={N}")
ck("C2 rho < -0.5", rho < -0.5, f"rho={rho:.4f}")
ck("C3 置換 p < 1e-4", p < 1e-4, f"p={p:.2e}")
ck("C4 質量箱全部 rho < -0.3", all(b["rho"] < -0.3 for b in massbins),
   str([round(b["rho"], 3) for b in massbins]))
ck("C5 與 JADES 差 <= 0.35", abs(rho - JADES_RHO) <= 0.35, f"diff={abs(rho-JADES_RHO):.4f}")
ck("C6 最細 z > 0.5", float(z[sel].min()) > 0.5, f"zmin={z[sel].min():.3f}")

npass = sum(1 for c in checks if c["pass"]); nfail = len(checks) - npass
print("\n" + "=" * 80)
print(f"RESULT: {npass}/{len(checks)} PASS")
print("=" * 80)

h = hashlib.sha256()
with open(RAW, "rb") as f:
    for chunk in iter(lambda: f.read(1 << 20), b""):
        h.update(chunk)

out = {
    "script": "12_r6_uncover_crosssample.py",
    "source": "UNCOVER DR4 SPS catalog (Prospector; Abell 2744)",
    "url": "https://jwst-uncover.github.io/DR4.html",
    "file_id": "1AE1g_5m9PYnu2LtDEAgXOgxkguImy7jv",
    "raw_sha256": h.hexdigest(), "raw_bytes": os.path.getsize(RAW),
    "N_total": int(len(z)), "N_selected": N,
    "selection": "log10(ssfr100_50)<-10.5, mstar_50>8, 0.5<z_50<8",
    "rho": rho, "perm_p": p, "mass_bins": massbins,
    "jades_rho": JADES_RHO,
    "checks": checks, "n_pass": npass, "n_fail": nfail, "n_total": len(checks),
}
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)
print("data/12_r6_uncover_crosssample.json written.")