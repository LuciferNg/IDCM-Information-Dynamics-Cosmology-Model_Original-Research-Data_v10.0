#!/usr/bin/env python3
"""
O267 R2b / QE — CEERS 外部樣本（品質閘修正，post-hoc amendment）
================================================================
預註冊修正：docs/04_r2b_prereg_amend.md（QE1–QE4）。
修正點：0<MAGERR<0.2、22<F444W<28、5<z<9、色切照舊、c1<4 健全性；χ²/dof≤3 自洽閘。

輸出：data/07_ceers_external_amend.json
"""
import hashlib
import json
import math
from pathlib import Path

import numpy as np
from astropy.io import fits
from scipy import stats as scipy_stats

FILE = Path(__file__).resolve()
SCRIPTS = FILE.parent
ROOT = SCRIPTS.parent
STEM = FILE.stem

REPO = ROOT
while not ((REPO / "open_problems_fresh").is_dir() and (REPO / "main_problems").is_dir()):
    REPO = REPO.parent

CAT = REPO / "main_problems" / "p7_reionization" / "data" / "ceers_dr1_catalog.fits.gz"
OUT = ROOT / "data" / (STEM + ".json")

BANDS = {"m115": 1.15, "m150": 1.50, "m277": 2.775, "m444": 4.44}
COLS = {"m115": "F115W", "m150": "F150W", "m277": "F277W", "m444": "F444W"}
PAIRS = [("m115", "m150"), ("m150", "m277"), ("m277", "m444"), ("m115", "m277"), ("m150", "m444")]
TARGET = 88 / 21
CHECKS = []


def chk(tag, ok, detail):
    ok = bool(ok)
    CHECKS.append({"id": tag, "ok": ok, "detail": str(detail)})
    print(f"[{'PASS' if ok else 'FAIL'}] {tag}: {detail}")
    return ok


def A_over_Av(lam_um):
    x = 1.0 / lam_um
    if x <= 1.1:
        return 0.574 * x ** 1.61
    if 1.1 < x <= 3.3:
        y = x - 1.82
        a = (1.0 + 0.17699 * y - 0.50447 * y ** 2 - 0.02427 * y ** 3 + 0.72085 * y ** 4
             + 0.01979 * y ** 5 - 0.77530 * y ** 6 + 0.32999 * y ** 7)
        b = (1.41338 * y + 2.28305 * y ** 2 + 1.07233 * y ** 3 - 5.38434 * y ** 4
             - 0.62251 * y ** 5 + 5.30260 * y ** 6 - 2.09002 * y ** 7)
        return a + b / 3.1
    if 3.3 < x <= 8.0:
        y = x - 5.9
        Fa = -0.04473 * y ** 2 - 0.009779 * y ** 3
        Fb = 0.2130 * y ** 2 + 0.1207 * y ** 3
        a = 1.752 - 0.316 * x - 0.104 / ((x - 4.67) ** 2 + 0.341) + Fa
        b = -3.090 + 1.825 * x + 1.206 / ((x - 4.67) ** 2 + 0.341) + Fb
        return a + b / 3.1
    return 1.0


def fit_slope(x, y):
    A = np.vstack([x, np.ones_like(x)]).T
    beta, _, _, _ = np.linalg.lstsq(A, y, rcond=None)
    resid = y - A @ beta
    sxx = np.sum((x - x.mean()) ** 2)
    se = math.sqrt(np.sum(resid ** 2) / (len(x) - 2) / sxx)
    r = np.corrcoef(x, y)[0, 1]
    tstat = beta[0] / se
    p = 2 * (1 - scipy_stats.t.cdf(abs(tstat), len(x) - 2))
    return beta[0], se, r, p, len(x)


print("=" * 78)
print("O267 R2b QE — CEERS DR1 外部樣本（品質閘修正）")
print("=" * 78)
sha = hashlib.sha256(CAT.read_bytes()).hexdigest()
print("catalog sha256 =", sha)

with fits.open(CAT, memmap=True) as h:
    t = h[1].data
    mag, magerr = {}, {}
    for k in BANDS:
        c = COLS[k]
        mag[k] = np.array(t[c + "_MAG"], float)
        magerr[k] = np.array(t[c + "_MAGERR_SE"], float)
    zph = np.array(t["LP_Z_MED"], float)
    ebv = np.array(t["LP_EBV_BEST"], float)


def fin(a):
    return np.isfinite(a) & (a > -90)


good = np.ones(len(zph), bool)
for k in BANDS:
    good &= fin(mag[k]) & np.isfinite(magerr[k]) & (magerr[k] > 0) & (magerr[k] < 0.2)
good &= np.isfinite(mag["m444"]) & (mag["m444"] > 22) & (mag["m444"] < 28)
sat = good & np.isfinite(zph) & (zph > 5) & (zph < 9)
c1 = mag["m277"] - mag["m444"]
c2 = mag["m150"] - mag["m277"]
c3 = mag["m115"] - mag["m150"]
sel = sat & (c1 > 1.0) & (c2 < 1.0) & (c3 < 1.0) & (c1 < 4.0) & np.isfinite(ebv) & (ebv >= 0)
Av = np.clip(3.1 * ebv, 0.0, 3.0)
n_sel = int(sel.sum())
print(f"rows={len(zph)}  quality={int(good.sum())}  5<z<9={int(sat.sum())}  n_sel={n_sel}")
print(f"z median={np.nanmedian(zph[sel]):.2f}  Av median={np.nanmedian(Av[sel]):.2f}  m444 median={np.nanmedian(mag['m444'][sel]):.2f}")
chk("QE1", n_sel >= 15, f"n_sel = {n_sel}（≥15 門檻）")

pairs_out = {}
slopes, baselines, errs = [], [], []
for b1, b2 in PAIRS:
    ok = sel & fin(mag[b1]) & fin(mag[b2]) & np.isfinite(zph)
    if int(ok.sum()) < 15:
        pairs_out[f"{b1[1:]}_{b2[1:]}"] = {"skipped": True, "n": int(ok.sum())}
        print(f"  {b1[1:]}-{b2[1:]}: 樣本不足 ({int(ok.sum())})")
        continue
    z = zph[ok]
    color = mag[b1][ok] - mag[b2][ok]
    E_rest = np.array([A_over_Av(BANDS[b1] / (1 + zz)) - A_over_Av(BANDS[b2] / (1 + zz)) for zz in z])
    color_int = color - E_rest * Av[ok]
    x4 = np.log(1 + z) / math.log(4)
    b, se, r, p, n = fit_slope(x4, color_int)
    dbdl = b / (2.5 * math.log10(BANDS[b2] / BANDS[b1]))
    basel = math.log10(BANDS[b2] / BANDS[b1])
    pairs_out[f"{b1[1:]}_{b2[1:]}"] = {"slope": float(b), "err": float(se), "r": float(r),
                                        "p": float(p), "n": int(n), "dbdl": float(dbdl),
                                        "log10_lambda_ratio": float(basel)}
    slopes.append(b); baselines.append(basel); errs.append(se)
    print(f"  {b1[1:]}-{b2[1:]}: slope={b+0.0:+.3f}±{se:.3f} n={n} dβ/dℓ={dbdl:.3f}")

if len(slopes) >= 2:
    w_i = np.array([2.5 * x for x in baselines])
    errs_a = np.array(errs)
    sl = np.array(slopes)
    W2 = w_i ** 2 / errs_a ** 2
    s_comb = float(np.sum(sl * w_i / errs_a ** 2) / np.sum(W2))
    se_comb = float(math.sqrt(1 / np.sum(W2)))
    chi2 = float(np.sum((sl - s_comb * w_i) ** 2 / errs_a ** 2))
    dof = max(len(sl) - 1, 1)
    sig88 = (s_comb - TARGET) / se_comb
    sig4 = (s_comb - 4.0) / se_comb
    chi2_dof = chi2 / dof
    print(f"  加權 dβ/dℓ = {s_comb:.4f} ± {se_comb:.4f}  χ²/dof={chi2:.2f}/{dof}  "
          f"σ(88/21)={sig88:+.2f}  σ(4.0)={sig4:+.2f}")
    chk("QE2", abs(sig88) <= 2.0,
        f"σ(88/21) = {sig88:+.2f} ⟹ {'支持 (|σ|≤2)' if abs(sig88) <= 2 else '不支持 (|σ|>2)'}")
    chk("QE3", chi2_dof <= 3.0, f"χ²/dof = {chi2_dof:.2f} ⟹ {'自洽' if chi2_dof <= 3 else '無效測試'}")
    chk("QE4", True, f"σ(4.0) = {sig4:+.2f}（只報）")
else:
    s_comb = se_comb = chi2 = chi2_dof = None
    chk("QE2", False, "可用 pair < 2")
    chk("QE3", False, "n/a")
    chk("QE4", False, "n/a")

res = {
    "n_checks": len(CHECKS), "n_pass": int(sum(c["ok"] for c in CHECKS)), "checks": CHECKS,
    "catalog_sha256": sha, "rows": int(len(zph)),
    "cuts": {"magerr": "0<err<0.2", "m444": [22, 28], "z": [5, 9], "c1": [1.0, 4.0],
             "c2_lt": 1.0, "c3_lt": 1.0, "Av": "3.1*LP_EBV_BEST clip [0,3]"},
    "n_after_quality": int(good.sum()), "n_after_z": int(sat.sum()), "n_sel": n_sel,
    "z_median": float(np.nanmedian(zph[sel])), "Av_median": float(np.nanmedian(Av[sel])),
    "m444_median": float(np.nanmedian(mag["m444"][sel])),
    "pairs": pairs_out, "target_88_21": TARGET,
    "dbdl_weighted": s_comb, "err": se_comb, "chi2": chi2, "chi2_dof": chi2_dof,
    "sigma_vs_88_21": (s_comb - TARGET) / se_comb if s_comb is not None else None,
    "sigma_vs_4": (s_comb - 4.0) / se_comb if s_comb is not None else None,
    "amendment": "post-hoc（污染診斷驅動；見 docs/04_r2b_prereg_amend.md）",
}
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(res, f, indent=2, ensure_ascii=False)

print("\nRESULT: %d/%d PASS" % (res["n_pass"], res["n_checks"]))
print("data:", OUT)
raise SystemExit(0 if res["n_pass"] == res["n_checks"] else 1)
