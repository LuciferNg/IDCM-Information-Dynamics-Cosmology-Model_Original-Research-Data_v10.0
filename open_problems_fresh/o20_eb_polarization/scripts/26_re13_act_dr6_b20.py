#!/usr/bin/env python3
"""
O20-R: RE13 收尾 —— ACT DR6 (binning_20) 之 EE 峰位：k = 5,6,7 可判性解除
==========================================================================
前況（`25_re13_highell.py`）：ℓ 覆蓋已過 2300（SPT-3G D1 → 3974、ACT binning_50 → 7525），
      但 Δℓ = 50 ⟹ 量化底 14.4 ⟹ σ_ℓ ≈ 14.5 > 11 ⟹ 仍不可判。
本支：改用 ACT DR6 **binning_20**（Δℓ = 20，combined fg-subtracted EE，157 bins，ℓ = 593…8319）
      ⟹ 量化底 20/√12 = 5.8 ⟹ σ_ℓ 有望 ≤ 11。

方法（沿用 `16` §二／`25`，事前宣告）：
      每 k 取最近 5 個 bin，加權二次擬合，頂點 ℓ_v；σ = 雅可比傳播 ⊕ Δℓ/√12；
      拒收：曲率符號、頂點出窗、σ_ℓ > 3Δℓ、χ²/dof > 25。
判準：
  VA 至少 k=5,6,7 全部成功擬合
  VB 三者 σ_tot ≤ 11（可判）
  VC 全體 χ²/dof ≤ 3（與 canon 相容）
  VD 可排除「移一格（±44）」之替代（|dev| + 4σ < 44 for 至少 k=6,7）
"""
import json
import os

import numpy as np
from scipy import stats

O20_DIR = "/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh/o20_eb_polarization"
RAW = os.path.join(O20_DIR, "data", "raw", "act_b20", "binning_20", "combined", "fg_subtracted_EE.dat")
OUT = os.path.join(O20_DIR, "data")

ELL_E = {1: 395, 2: 688, 3: 991, 4: 1300, 5: 1610, 6: 1924, 7: 2238}
REQ = 11.0
CELL = 44.0

print("=" * 100)
print("O20-R: RE13 收尾 —— ACT DR6 binning_20 combined EE（Δℓ = 20）")
print("=" * 100)

dat = []
for line in open(RAW):
    if line.startswith("#") or not line.strip():
        continue
    p = line.split()
    if len(p) >= 3:
        dat.append((float(p[0]), float(p[1]), float(p[2])))
ell = np.array([d[0] for d in dat])
y = np.array([d[1] for d in dat])
s = np.array([d[2] for d in dat])
dl_med = float(np.median(np.diff(ell)))
print(f"\n  ACT DR6 binning_20 EE：n = {len(ell)}，ℓ = {ell.min():.0f} … {ell.max():.0f}，"
      f"Δℓ 中位 = {dl_med:.1f}，量化底 = {dl_med / np.sqrt(12):.2f}")


def fit5(x, yy, ss, j, kind="max"):
    n = len(x)
    lo, hi = max(j - 2, 0), min(j + 2, n - 1)
    if hi - lo < 4:
        return None
    X, Y, S = x[lo:hi + 1], yy[lo:hi + 1], ss[lo:hi + 1]
    xm = X.mean()
    A = np.vstack([np.ones_like(X), X - xm, (X - xm) ** 2]).T
    W = np.diag(1.0 / S ** 2)
    try:
        cov = np.linalg.inv(A.T @ W @ A)
    except np.linalg.LinAlgError:
        return None
    beta = cov @ (A.T @ W @ Y)
    _a, b, c = beta
    if kind == "max" and c >= 0:
        return None
    if kind == "min" and c <= 0:
        return None
    lv = xm - b / (2 * c)
    if not (X[0] <= lv <= X[-1]):
        return None
    J = np.array([0.0, -1.0 / (2 * c), b / (2 * c ** 2)])
    sig = float(np.sqrt(max(float(J @ cov @ J), 0.0)))
    dl = float(np.mean(np.diff(X)))
    chi2 = float(np.sum(((Y - A @ beta) / S) ** 2))
    if chi2 / max(len(X) - 3, 1) > 25.0:
        return None
    if sig > 3.0 * dl:
        return None
    return dict(vertex=float(lv), sigma_l=sig, sigma_q=dl / np.sqrt(12.0),
                sigma_tot=float(np.hypot(sig, dl / np.sqrt(12.0))), chi2=chi2)


print(f"\n  {'k':>2} {'ℓ_E':>6} {'頂點':>9} {'σ_ℓ':>7} {'σ_quant':>8} {'σ_tot':>7} {'dev':>8} {'dev/σ':>7} {'可判?':>6}")
print("  " + "-" * 84)
tab = []
for k, lE in ELL_E.items():
    order = np.argsort(np.abs(ell - lE))
    if len(order) < 5 or abs(ell[order[4]] - lE) > 3.2 * dl_med:
        print(f"  {k:>2} {lE:>6}   （超覆蓋）")
        tab.append(dict(k=k, pred=lE, status="no_coverage"))
        continue
    idx = np.sort(order[:5])
    r = fit5(ell[idx], y[idx], s[idx], 2)
    if r is None:
        print(f"  {k:>2} {lE:>6}   （擬合拒收）")
        tab.append(dict(k=k, pred=lE, status="rejected"))
        continue
    dev = r["vertex"] - lE
    ok = r["sigma_tot"] <= REQ
    tab.append(dict(k=k, pred=lE, status="ok", vertex=round(r["vertex"], 2),
                    sigma_l=round(r["sigma_l"], 2), sigma_q=round(r["sigma_q"], 2),
                    sigma_tot=round(r["sigma_tot"], 2), dev=round(dev, 2),
                    dev_over_sigma=round(dev / r["sigma_tot"], 2), resolvable=bool(ok)))
    print(f"  {k:>2} {lE:>6} {r['vertex']:>9.2f} {r['sigma_l']:>7.2f} {r['sigma_q']:>8.2f} "
          f"{r['sigma_tot']:>7.2f} {dev:>+8.2f} {dev / r['sigma_tot']:>+7.2f} {'✅' if ok else '🔴':>6}")

ok = {t["k"]: t for t in tab if t.get("status") == "ok"}
chi2 = sum(t["dev_over_sigma"] ** 2 for t in ok.values())
print(f"\n  成功擬合 {len(ok)}/7；χ²/dof = {chi2:.2f}/{len(ok)} = {chi2 / max(len(ok),1):.2f}"
      f"（p = {1 - stats.chi2.cdf(chi2, len(ok)):.3f}）")
print(f"  可判（σ_tot ≤ {REQ:.0f}）之 k = {[k for k, t in ok.items() if t['resolvable']]}")

# ── 判別力：可否排除移一格（±44）之替代 ──
print("\n" + "-" * 100)
print("判別力 —— 每峰可否排除替代位置（±44 = 一格、±22 = 半格）")
print("-" * 100)
print(f"  {'k':>2} {'σ_tot':>7} {'|dev|':>7} {'+44 之顯著度':>14} {'+22 之顯著度':>14}")
disc = {}
for k, t in ok.items():
    z44 = (CELL - abs(t["dev"])) / t["sigma_tot"]
    z22 = (CELL / 2 - abs(t["dev"])) / t["sigma_tot"]
    disc[k] = dict(z_44=round(z44, 2), z_22=round(z22, 2))
    print(f"  {k:>2} {t['sigma_tot']:>7.2f} {abs(t['dev']):>7.2f} {z44:>13.1f}σ {z22:>13.1f}σ")

# ── 判詞 ──
rr = {
    "VA k=5,6,7 全部成功擬合": all(k in ok for k in (5, 6, 7)),
    "VB k=5,6,7 皆可判（σ_tot ≤ 11）": all(ok.get(k, {}).get("resolvable") for k in (5, 6, 7)),
    "VC 全體 χ²/dof ≤ 3": chi2 / max(len(ok), 1) <= 3.0,
    "VD k=6,7 可排除移一格替代（z44 > 4）":
        all(disc.get(k, {}).get("z_44", 0) > 4 for k in (6, 7)),
}
print("\n" + "=" * 100)
print("判詞（RE13 收尾）")
print("=" * 100)
for k_, v in rr.items():
    print(f"  [{'PASS' if v else 'FAIL'}] {k_}")
k6, k7 = ok.get(6, {}), ok.get(7, {})
print(f"""
  ACT DR6 binning_20（Δℓ 20）：k=6 頂點 {k6.get('vertex')}（σ {k6.get('sigma_tot')}，dev {k6.get('dev')} = {k6.get('dev_over_sigma')}σ）
                              k=7 頂點 {k7.get('vertex')}（σ {k7.get('sigma_tot')}，dev {k7.get('dev')} = {k7.get('dev_over_sigma')}σ）
  可判之 k = {[k for k, t in ok.items() if t['resolvable']]}
  ⟹ {'k=5,6,7 全部可判且與 canon 相容' if rr['VB k=5,6,7 皆可判（σ_tot ≤ 11）'] and rr['VC 全體 χ²/dof ≤ 3'] else '仍有 k 不可判'}
  ⟹ 與 ℓ_A/4 = 75.43 之判別（需 σ_ℓ ≲ 1.5）：σ_tot 最小 = {min(t['sigma_tot'] for t in ok.values()) if ok else None} ⟹ 仍不足
""")

out = dict(kind="re13_act_dr6_binning20", raw_file="data/raw/act_b20/binning_20/combined/fg_subtracted_EE.dat",
           source="ACT DR6.02 spectra_and_cov binning_20 (LAMBDA, 2025-03-18)",
           n_bins=int(len(ell)), ell_range=[float(ell.min()), float(ell.max())],
           bin_width=dl_med, quant_floor=round(dl_med / np.sqrt(12), 2),
           results=tab, chi2=round(chi2, 3), chi2_over_dof=round(chi2 / max(len(ok), 1), 3),
           resolvable_ks=[k for k, t in ok.items() if t["resolvable"]],
           discrimination=disc, checks={k_: bool(v) for k_, v in rr.items()})
with open(os.path.join(OUT, "26_re13_act_dr6_b20.json"), "w") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("out -> data/26_re13_act_dr6_b20.json")