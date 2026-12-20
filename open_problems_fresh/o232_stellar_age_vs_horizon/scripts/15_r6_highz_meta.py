#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O232 — scripts/15: R6 高 z 收口 — UNCOVER 分層 + Fisher meta-analysis
=====================================================================
問題：UNCOVER 0.5<z<8 的 ρ=−0.896 係低 z 延伸抑或 3<z<6 都強？
做法：
  1. UNCOVER 分層：0.5<z<3、3<z<6、0.5<z<8（同一 0.2/t_U、m>8 判據）。
  2. 高 z（3<z<6）只有 JADES 44 與 CEERS 22 有統計力；做 Fisher z meta-analysis。
判準：
  C1 UNCOVER 0.5<z<3 N=130 且 ρ<−0.7（低 z 強負）
  C2 UNCOVER 3<z<6 N<20（無統計力）
  C3 pooled 高 z ρ ∈ (−0.5,−0.2)
  C4 pooled p < 0.01
  C5 異質性 Q p > 0.05（同質）
  C6 |pooled − JADES44| ≤ 0.05
  C7 UNCOVER 低 z 與高 z ρ 差 > 0.5（記錄低 z 起源）
"""
import json, os, math
import numpy as np
from astropy.io import fits
from astropy.cosmology import FlatLambdaCDM
from scipy.stats import norm, chi2

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UNC = os.path.join(BASE, "data", "raw", "uncover_dr4_sps.fits")
OUT = os.path.join(BASE, "data", "15_r6_highz_meta.json")

print("=" * 80)
print("O232 / 15 — R6 高 z 收口：UNCOVER 分層 + Fisher meta")
print("=" * 80)

def rank(x):
    o = np.argsort(x, kind="mergesort"); r = np.empty(len(x)); r[o] = np.arange(1, len(x) + 1)
    return r

def spearman(x, y):
    rx, ry = rank(x), rank(y); rx = rx - rx.mean(); ry = ry - ry.mean()
    return float((rx @ ry) / math.sqrt((rx @ rx) * (ry @ ry)))

cos = FlatLambdaCDM(H0=67.4, Om0=0.315)
d = fits.open(UNC)[1].data
z = np.array(d["z_50"], float); a = np.array(d["mwa_50"], float)
m = np.array(d["mstar_50"], float); s = np.array(d["ssfr100_50"], float)
ok = np.isfinite(z) & np.isfinite(a) & np.isfinite(m) & (s > 0)
t = np.full_like(z, np.nan); t[ok] = cos.age(z[ok]).to_value("Gyr")
crit = np.log10(0.2 / (t * 1e9))
ls = np.log10(np.where(ok, s, 1))

def sub(lo, hi):
    sel = ok & (z > lo) & (z < hi) & (m > 8) & (ls <= crit)
    return int(sel.sum()), spearman(a[sel], z[sel]) if sel.sum() > 3 else float("nan")

N_low, rho_low = sub(0.5, 3.0)
N_high, rho_high = sub(3.0, 6.0)
N_all, rho_all = sub(0.5, 8.0)
print(f"UNCOVER 0.5<z<3: N={N_low} rho={rho_low:+.4f}")
print(f"UNCOVER 3<z<6:   N={N_high} rho={rho_high:+.4f}")
print(f"UNCOVER 0.5<z<8: N={N_all} rho={rho_all:+.4f}")

# Fisher meta from canonical JSONs
j = json.load(open(os.path.join(BASE, "data", "13_quiescent_redefinition.json")))
c = json.load(open(os.path.join(BASE, "data", "14_ceers_crosssample.json")))
fields = [("JADES44", j["N_quiescent"], j["rho_quiescent"]),
          ("CEERS22", c["CEERS"]["N_quiescent"], c["CEERS"]["rho"])]
zs = [math.atanh(r) for _, _, r in fields]
ws = [n - 3 for _, n, _ in fields]
zb = sum(w * x for w, x in zip(ws, zs)) / sum(ws)
se = 1 / math.sqrt(sum(ws))
Z = zb / se
p_pool = 2 * (1 - norm.cdf(abs(Z)))
rho_pool = math.tanh(zb)
Q = sum(w * (x - zb) ** 2 for w, x in zip(ws, zs))
p_Q = 1 - chi2.cdf(Q, len(fields) - 1)
print(f"fields={[(n, N, r) for n, N, r in fields]}")
print(f"pooled rho={rho_pool:+.4f} Z={Z:.3f} p={p_pool:.5f} Q={Q:.4f} p_Q={p_Q:.3f}")

checks = []
def ck(name, cond, detail=""):
    checks.append({"name": name, "pass": bool(cond), "detail": str(detail)})
    print(("[PASS] " if cond else "[FAIL] ") + name + ("  --  " + str(detail) if detail else ""))

ck("C1 UNCOVER 0.5<z<3 N=130 且 rho<-0.7", N_low == 130 and rho_low < -0.7, f"N={N_low}, rho={rho_low:.4f}")
ck("C2 UNCOVER 3<z<6 N<20（無統計力）", N_high < 20, f"N={N_high}, rho={rho_high:+.4f}")
ck("C3 pooled 高 z rho in (-0.5,-0.2)", -0.5 < rho_pool < -0.2, f"rho={rho_pool:.4f}")
ck("C4 pooled p < 0.01", p_pool < 0.01, f"p={p_pool:.5f}")
ck("C5 異質性 Q p > 0.05", p_Q > 0.05, f"Q={Q:.4f}, p={p_Q:.3f}")
ck("C6 |pooled - JADES44| <= 0.05", abs(rho_pool - j["rho_quiescent"]) <= 0.05,
   f"diff={abs(rho_pool-j['rho_quiescent']):.4f}")
ck("C7 UNCOVER 低 z 與高 z rho 差 > 0.5", abs(rho_low - rho_high) > 0.5,
   f"diff={abs(rho_low-rho_high):.4f}")

npass = sum(1 for c in checks if c["pass"]); nfail = len(checks) - npass
print("\n" + "=" * 80)
print(f"RESULT: {npass}/{len(checks)} PASS")
print("=" * 80)

out = {
    "script": "15_r6_highz_meta.py",
    "uncover": {"low_z": {"range": [0.5, 3.0], "N": N_low, "rho": rho_low},
                 "high_z": {"range": [3.0, 6.0], "N": N_high, "rho": rho_high},
                 "all": {"range": [0.5, 8.0], "N": N_all, "rho": rho_all}},
    "highz_fields": [{"name": n, "N": N, "rho": r} for n, N, r in fields],
    "pooled": {"rho": rho_pool, "Z": Z, "p": p_pool,
                "Q": Q, "Q_df": len(fields) - 1, "Q_p": p_Q},
    "checks": checks, "n_pass": npass, "n_fail": nfail, "n_total": len(checks),
}
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)
print("data/15_r6_highz_meta.json written.")