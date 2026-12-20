#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O232 — scripts/14: 三項後續（CEERS cross-sample + UNCOVER magnification metadata）
================================================================================
① Magnification：UNCOVER SPS README 明言 lensing demagnification「on-the-fly」；
   catalog 內有 mu_num_50。本支驗證該欄存在且質量已是 intrinsic（不再除 mu）。
② M_lim(z)：JADES 選樣係六波段 29 AB mag cut（paper §II.3）；catalog 冇官方
   M_lim(z) 表；44 粒已是最終 quiescent 選樣。文檔記錄，不另造模型。
③ 第三 field：CEERS W24 Bagpipes catalog（Zenodo 13166668；10,323 rows；
   z>3；mass_weighted_age_50）。用同一 0.2/t_U quiescent 判據，3<z<6。
判準：
  C1 CEERS 10,323 rows
  C2 CEERS quiescent N≥20
  C3 CEERS ρ ∈ (−0.5, 0)
  C4 CEERS 置換 p > 0.01（非決定性）
  C5 |ρ_CEERS − ρ_JADES44| ≤ 0.2
  C6 CEERS 質量箱（N≥5）全部 <0
  C7 UNCOVER mu_num_50 有效率 ≥90% 且中位 >1（magnification 已內建）
"""
import json, os, math
import numpy as np
import pandas as pd
from astropy.io import fits
from astropy.cosmology import FlatLambdaCDM

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CEERS = os.path.join(BASE, "data", "raw", "ceers_bagpipes.cat")
UNC = os.path.join(BASE, "data", "raw", "uncover_dr4_sps.fits")
OUT = os.path.join(BASE, "data", "14_ceers_crosssample.json")

print("=" * 80)
print("O232 / 14 — CEERS cross-sample + UNCOVER magnification metadata")
print("=" * 80)

cos = FlatLambdaCDM(H0=67.4, Om0=0.315)

def rank(x):
    o = np.argsort(x, kind="mergesort"); r = np.empty(len(x)); r[o] = np.arange(1, len(x) + 1)
    return r

def spearman(x, y):
    rx, ry = rank(x), rank(y); rx = rx - rx.mean(); ry = ry - ry.mean()
    return float((rx @ ry) / math.sqrt((rx @ rx) * (ry @ ry)))

# ---- CEERS ----
df = pd.read_csv(CEERS, sep=r"\s+", engine="python")
z = pd.to_numeric(df["z_phot_eazy"], errors="coerce").values
a = pd.to_numeric(df["mass_weighted_age_50"], errors="coerce").values
m = pd.to_numeric(df["stellar_mass_50"], errors="coerce").values
s = pd.to_numeric(df["ssfr_50"], errors="coerce").values
ok = np.isfinite(z) & np.isfinite(a) & np.isfinite(m) & np.isfinite(s)
t = np.full_like(z, np.nan); t[ok] = cos.age(z[ok]).to_value("Gyr")
crit = np.log10(0.2 / (t * 1e9))
sel = ok & (z >= 3) & (z < 6) & (m > 8) & (s <= crit)
N = int(sel.sum())
rho = spearman(a[sel], z[sel])
rng = np.random.default_rng(31); T = 20000; c = 0
for _ in range(T):
    if abs(spearman(a[sel], rng.permutation(z[sel]))) >= abs(rho):
        c += 1
p = c / T
massbins = []
for lo, hi in [(8, 9.5), (9.5, 10.5), (10.5, 12)]:
    q = sel & (m >= lo) & (m < hi)
    if q.sum() >= 5:
        massbins.append({"lo": lo, "hi": hi, "N": int(q.sum()), "rho": spearman(a[q], z[q])})
print(f"CEERS rows={len(df)}  quiescent 3<z<6 N={N}  rho={rho:+.4f}  p={p:.4f}")
print(f"mass bins={massbins}")

# ---- UNCOVER magnification metadata ----
d = fits.open(UNC)[1].data
mu = np.array(d["mu_num_50"], float)
mu_ok = np.isfinite(mu) & (mu > 0)
mu_frac = float(mu_ok.mean()); mu_med = float(np.median(mu[mu_ok]))
print(f"UNCOVER mu_num_50 valid={mu_frac:.3f} median={mu_med:.3f}")

# ---- UNCOVER correct criterion (record) ----
zu = np.array(d["z_50"], float); au = np.array(d["mwa_50"], float)
mu_m = np.array(d["mstar_50"], float); su = np.array(d["ssfr100_50"], float)
oku = np.isfinite(zu) & np.isfinite(au) & np.isfinite(mu_m) & (su > 0)
tu = np.full_like(zu, np.nan); tu[oku] = cos.age(zu[oku]).to_value("Gyr")
critu = np.log10(0.2 / (tu * 1e9))
selu = oku & (zu > 0.5) & (zu < 8) & (mu_m > 8) & (np.log10(np.where(oku, su, 1)) <= critu)
rho_u = spearman(au[selu], zu[selu])
print(f"UNCOVER correct criterion N={int(selu.sum())} rho={rho_u:+.4f}")

JADES44_RHO = -0.3363
checks = []
def ck(name, cond, detail=""):
    checks.append({"name": name, "pass": bool(cond), "detail": str(detail)})
    print(("[PASS] " if cond else "[FAIL] ") + name + ("  --  " + str(detail) if detail else ""))

ck("C1 CEERS 10,323 rows", len(df) == 10323, f"{len(df)}")
ck("C2 CEERS quiescent N>=20", N >= 20, f"N={N}")
ck("C3 CEERS rho in (-0.5,0)", -0.5 < rho < 0, f"rho={rho:.4f}")
ck("C4 CEERS p > 0.01", p > 0.01, f"p={p:.4f}")
ck("C5 |rho_CEERS - rho_JADES44| <= 0.2", abs(rho - JADES44_RHO) <= 0.2, f"diff={abs(rho-JADES44_RHO):.4f}")
ck("C6 CEERS 質量箱全部 <0", all(b["rho"] < 0 for b in massbins), str([round(b["rho"], 3) for b in massbins]))
ck("C7 UNCOVER mu_num_50 有效>=90% 且中位>1", mu_frac >= 0.9 and mu_med > 1.0,
   f"frac={mu_frac:.3f}, med={mu_med:.3f}")

npass = sum(1 for c in checks if c["pass"]); nfail = len(checks) - npass
print("\n" + "=" * 80)
print(f"RESULT: {npass}/{len(checks)} PASS")
print("=" * 80)

out = {
    "script": "14_ceers_crosssample.py",
    "CEERS": {"file": "data/raw/ceers_bagpipes.cat", "rows": int(len(df)),
              "N_quiescent": N, "rho": rho, "perm_p": p, "mass_bins": massbins},
    "JADES44_rho": JADES44_RHO,
    "UNCOVER": {"mu_num_50_valid_frac": mu_frac, "mu_num_50_median": mu_med,
                "N_correct_criterion": int(selu.sum()), "rho_correct_criterion": rho_u},
    "notes": {
        "magnification": "UNCOVER SPS applies lensing demagnification on-the-fly (README); mu_num_50 is in-catalog; masses are intrinsic.",
        "M_lim": "JADES selection uses 29 AB mag in six bands (paper II.3); no separate M_lim(z) table in the catalog; 44 is the final quiescent sample.",
    },
    "checks": checks, "n_pass": npass, "n_fail": nfail, "n_total": len(checks),
}
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)
print("data/14_ceers_crosssample.json written.")