#!/usr/bin/env python3
"""
O267 R1 / S3 — JWST LRD 樣本外盲測（凍結分割：id % 2）
=====================================================
預註冊：docs/01_r1_prereg.md §三（F1–F4）。

數據：P11 data/COSMOS-Web_LRDs.dat（唯讀；sha256 記入 data JSON）
管線：逐位複製 P11 scripts/13_part A（SNR 門檻、Cardelli 塵埃、ℓ=log₄(1+z)、五對色 OLS、逆方差加權）
凍結分割：id % 2 == 0 → A（定標半）｜id % 2 == 1 → B（盲測半）
零參數預言：dβ/dℓ = 88/21 = 4.190476…（正號）

輸出：data/03_lrd_blind_test.json
"""
import hashlib
import json
import math
from pathlib import Path

import numpy as np
from astropy.io import ascii
from scipy import stats as scipy_stats

FILE = Path(__file__).resolve()
SCRIPTS = FILE.parent
ROOT = SCRIPTS.parent
STEM = FILE.stem

REPO = ROOT
while not ((REPO / "open_problems_fresh").is_dir() and (REPO / "main_problems").is_dir()):
    if REPO.parent == REPO:
        raise SystemExit("repo root not found")
    REPO = REPO.parent

DATA = REPO / "main_problems" / "p11_little_red_dots" / "data" / "COSMOS-Web_LRDs.dat"
OUT = ROOT / "data" / (STEM + ".json")

BANDS = {"m115": 1.15, "m150": 1.50, "m277": 2.775, "m444": 4.44, "m770": 7.7}
SNR = {"snr115": 2.0, "snr150": 2.0, "snr277": 3.0, "snr444": 3.0}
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


def pipeline(sel_mask, t, tag):
    """同 P11 scripts/13 Part A；sel_mask 為布林選樣"""
    mag = {}
    for b in BANDS:
        v = np.array(t[b], float)
        v[v < -10] = np.nan
        mag[b] = v
    snr = {s: np.array(t[s], float) for s in SNR}
    zq = np.array(t["z_qso_med"], float)
    Av = np.array(t["Av_qso_med"], float)

    out = {"pairs": {}, "n_sel": int(np.sum(sel_mask))}
    slopes, baselines, errs, names = [], [], [], []
    for b1, b2 in PAIRS:
        ok = (sel_mask & np.isfinite(mag[b1]) & np.isfinite(mag[b2]) & np.isfinite(Av) & np.isfinite(zq)
              & (snr["snr" + b1[1:]] > SNR["snr" + b1[1:]])
              & (snr["snr" + b2[1:]] > SNR["snr" + b2[1:]]))
        if int(np.sum(ok)) < 15:
            out["pairs"][f"{b1[1:]}_{b2[1:]}"] = {"skipped": True, "n": int(np.sum(ok))}
            continue
        z = zq[ok]
        color = mag[b1][ok] - mag[b2][ok]
        E_rest = np.array([A_over_Av(BANDS[b1] / (1 + zz)) - A_over_Av(BANDS[b2] / (1 + zz)) for zz in z])
        color_int = color - E_rest * Av[ok]
        x4 = np.log(1 + z) / math.log(4)
        b, se, r, p, n = fit_slope(x4, color_int)
        dbdl = b / (2.5 * math.log10(BANDS[b2] / BANDS[b1]))
        basel = math.log10(BANDS[b2] / BANDS[b1])
        out["pairs"][f"{b1[1:]}_{b2[1:]}"] = {"slope": float(b), "err": float(se), "r": float(r),
                                              "p": float(p), "n": int(n), "dbdl": float(dbdl),
                                              "log10_lambda_ratio": float(basel)}
        slopes.append(b)
        baselines.append(basel)
        errs.append(se)
        names.append(f"{b1[1:]}_{b2[1:]}")
        print(f"  [{tag}] {b1[1:]}-{b2[1:]}: slope={b:+.3f}±{se:.3f} n={n} dβ/dℓ={dbdl:.3f}")

    w_i = np.array([2.5 * x for x in baselines])
    errs = np.array(errs)
    sl = np.array(slopes)
    W2 = w_i ** 2 / errs ** 2
    s_comb = float(np.sum(sl * w_i / errs ** 2) / np.sum(W2))
    se_comb = float(math.sqrt(1 / np.sum(W2)))
    chi2 = float(np.sum((sl - s_comb * w_i) ** 2 / errs ** 2))
    dof = len(sl) - 1
    out.update({"dbdl_weighted": s_comb, "err": se_comb, "chi2": chi2, "dof": int(dof),
                "sigma_vs_88_21": (s_comb - TARGET) / se_comb,
                "sigma_vs_4": (s_comb - 4.0) / se_comb})
    print(f"  [{tag}] 加權 dβ/dℓ = {s_comb:.4f} ± {se_comb:.4f}  χ²={chi2:.2f}/{dof}  "
          f"σ(88/21)={(s_comb-TARGET)/se_comb:+.2f}  σ(4.0)={(s_comb-4.0)/se_comb:+.2f}")
    return out


print("=" * 78)
print("O267 R1 S3 — COSMOS-Web LRD 樣本外盲測（id%2 凍結分割）")
print("=" * 78)

raw = DATA.read_bytes()
sha = hashlib.sha256(raw).hexdigest()
print("data sha256 =", sha)

t = ascii.read(str(DATA), format="ecsv")
idc = np.array(t["id"], dtype=np.int64)
print("N rows =", len(t))

allmask = np.ones(len(t), dtype=bool)
maskA = (idc % 2 == 0)
maskB = ~maskA
print("split: A(id even) =", int(maskA.sum()), " B(id odd) =", int(maskB.sum()))

# ---- F1 校準：全集重現 P11 headline
print("\n[F1] 全集（校準）")
full = pipeline(allmask, t, "full")
ref = json.loads((REPO / "main_problems" / "p11_little_red_dots" / "data" / "13_scaling_law.json")
                 .read_text(encoding="utf-8"))["scaling"]
d_val = abs(full["dbdl_weighted"] - ref["dbdl_weighted"])
d_err = abs(full["err"] - ref["err"])
chk("F1", d_val <= 0.01 and d_err <= 0.01,
    f"復現 P11: 我 {full['dbdl_weighted']:.4f}±{full['err']:.4f} vs P11 {ref['dbdl_weighted']:.4f}±{ref['err']:.4f}；|Δ|={d_val:.2e}, {d_err:.2e}")

# ---- 分割
print("\n[F2] 分割")
resA = pipeline(maskA, t, "A-fit")
resB = pipeline(maskB, t, "B-blind")

chk("F2", resA["n_sel"] > 0 and resB["n_sel"] > 0,
    f"n_sel A={resA['n_sel']} B={resB['n_sel']}；A dβ/dℓ={resA['dbdl_weighted']:.3f}±{resA['err']:.3f}；"
    f"B dβ/dℓ={resB['dbdl_weighted']:.3f}±{resB['err']:.3f}")

# ---- F3 判詞
sigB = resB["sigma_vs_88_21"]
chk("F3", abs(sigB) <= 2.0,
    f"盲測半 σ(88/21) = {sigB:+.2f} ⟹ {'支持 (|σ|≤2)' if abs(sigB) <= 2 else '不支持 (|σ|>2)'}")

# ---- F4 判別對照
chk("F4", True,
    f"盲測半 σ(4.0 無截斷) = {resB['sigma_vs_4']:+.2f}（只報，不改判詞）")

res = {
    "n_checks": len(CHECKS),
    "n_pass": int(sum(c["ok"] for c in CHECKS)),
    "checks": CHECKS,
    "data_sha256": sha,
    "n_rows": int(len(t)),
    "target_88_21": TARGET,
    "full": full,
    "half_A_id_even": resA,
    "half_B_id_odd": resB,
    "blind_half": "B (id % 2 == 1)",
    "verdict_rule": "|sigma_B| <= 2 -> 盲測半支持; >2 -> 不支持",
}
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(res, f, indent=2, ensure_ascii=False)

print("\nRESULT: %d/%d PASS" % (res["n_pass"], res["n_checks"]))
print("data:", OUT)
raise SystemExit(0 if res["n_pass"] == res["n_checks"] else 1)
