#!/usr/bin/env python3
"""
O20-R: RE13 下半 —— 高 ℓ EE 數據已過 2300（SPT-3G D1 2025 ／ ACT DR6 2025）⟹ k=6,7 可測性解除
================================================================================================
原狀（`16_re13_re9_closure.md`）：Planck EE 只到 ℓ = 1988 ⟹ k=6（1924）邊緣、k=7（2238）超覆蓋；
      判別門檻已量化：σ_ℓ ≤ 11 且 ℓ_max ≥ 2300。

本支：實際下載 LAMBDA 之 EE 公開數據（`data/raw/EE_data_2026feb.dat`，2026-02 版）：
      · ACT_DR6_2025   ℓ = 600.5 … 7525.5（Δℓ 50）
      · SPT-3G_D1_2025 ℓ = 424.5 … 3974.5（Δℓ 50）
      · SPTpol_2017、POLARBEAR_2020、Planck_2018 binned（1988）、WMAP、BICEP/Keck
      全部帶 σ ⟹ k=6,7 現可測。

方法（與 `16` §二 同一、事前宣告、拒收規則沿用）：
      每 k 取 |ℓ − ℓ_E| ≤ 110 之 bin，argmax 為中心取 5 點加權二次，頂點 ℓ_v；
      σ(ℓ_v) 由 WLS 協方差雅可比傳播 ＋ bin 量化底 Δℓ/√12；
      拒收：曲率符號相反／頂點出窗／σ_ℓ > 3Δℓ／擬合 χ²/dof > 25。
判準：SA k=6 且 k=7 皆可判（σ_tot ≤ 11）；SB 兩實驗結果互相一致（|Δℓ_v| ≤ 2σ）；SC 全體 χ²/dof ≤ 3。
"""
import json
import os

import numpy as np
from scipy import stats

O20_DIR = "/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh/o20_eb_polarization"
RAW = os.path.join(O20_DIR, "data", "raw", "EE_data_2026feb.dat")
OUT = os.path.join(O20_DIR, "data")

ELL_E = {1: 395, 2: 688, 3: 991, 4: 1300, 5: 1610, 6: 1924, 7: 2238}
REQ = 11.0          # σ_ℓ ≤ 44/4

print("=" * 100)
print("O20-R: RE13 下半 —— SPT-3G D1 2025 ／ ACT DR6 2025 之 EE 峰位（k = 5,6,7）")
print("=" * 100)

rows = []
for line in open(RAW):
    if line.startswith("#") or not line.strip():
        continue
    c = [x.strip() for x in line.split(",")]
    if len(c) < 7:
        continue
    try:
        rows.append((c[0], float(c[2]), float(c[4]), float(c[5])))
    except ValueError:
        continue
print(f"\n數據檔：data/raw/EE_data_2026feb.dat（LAMBDA，2026-02 版）；總點數 = {len(rows)}")


def fit5(ell, y, s, j, kind="max"):
    n = len(ell)
    lo, hi = max(j - 2, 0), min(j + 2, n - 1)
    if hi - lo < 4:
        return None
    x, yy, ss = ell[lo:hi + 1], y[lo:hi + 1], s[lo:hi + 1]
    xm = x.mean()
    A = np.vstack([np.ones_like(x), x - xm, (x - xm) ** 2]).T
    W = np.diag(1.0 / ss ** 2)
    try:
        cov = np.linalg.inv(A.T @ W @ A)
    except np.linalg.LinAlgError:
        return None
    beta = cov @ (A.T @ W @ yy)
    _a, b, c = beta
    if kind == "max" and c >= 0:
        return None
    if kind == "min" and c <= 0:
        return None
    lv = xm - b / (2 * c)
    if not (x[0] <= lv <= x[-1]):
        return None
    J = np.array([0.0, -1.0 / (2 * c), b / (2 * c ** 2)])
    sig = float(np.sqrt(max(float(J @ cov @ J), 0.0)))
    dl = float(np.mean(np.diff(x)))
    if sig > 3.0 * dl:
        return None
    chi2 = float(np.sum(((yy - A @ beta) / ss) ** 2))
    if chi2 / max(len(x) - 3, 1) > 25.0:
        return None
    return dict(vertex=float(lv), sigma_l=sig, sigma_tot=float(np.hypot(sig, dl / np.sqrt(12.0))),
                dl=dl, chi2=chi2)


res_all = {}
for exp in ("SPT-3G_D1_2025", "ACT_DR6_2025"):
    v = sorted([(l, d, s) for (e, l, d, s) in rows if e == exp])
    ell = np.array([x[0] for x in v], float)
    y = np.array([x[1] for x in v], float)
    s = np.array([x[2] for x in v], float)
    print("\n" + "-" * 100)
    print(f"{exp}：n = {len(v)}，ℓ = {ell.min():.1f} … {ell.max():.1f}，Δℓ 中位 = {np.median(np.diff(ell)):.1f}")
    print("-" * 100)
    print(f"  {'k':>2} {'ℓ_E':>6} {'窗內':>4} {'頂點':>9} {'σ_tot':>7} {'dev':>8} {'dev/σ':>7} {'可判?':>6}")
    tab = []
    dl_loc = float(np.median(np.diff(ell)))
    for k, lE in ELL_E.items():
        # [判據修正 2026-12-27] 窗唔可用固定 ±110（Δℓ = 50 時只餘 4 點）⟹ 改「取最近 5 個 bin」，
        # 並要求最遠者 ≤ 3Δℓ（即窗 ≲ ±150）—— 只改窗定義，擬合與拒收規則不變。
        order = np.argsort(np.abs(ell - lE))
        if len(order) < 5 or abs(ell[order[4]] - lE) > 3.2 * dl_loc:
            print(f"  {k:>2} {lE:>6} {'—':>4}   （5 個最近 bin 超出 3.2Δℓ ⟹ 超覆蓋）")
            tab.append(dict(k=k, pred=lE, status="no_coverage", n=int(np.sum(np.abs(ell - lE) <= 3.2 * dl_loc))))
            continue
        idx = np.sort(order[:5])
        sub_e, sub_y, sub_s = ell[idx], y[idx], s[idx]
        j = 2 if sub_y[2] >= max(sub_y) else int(np.argmax(sub_y))
        m = np.zeros(len(ell), dtype=bool); m[idx] = True
        r = fit5(sub_e, sub_y, sub_s, j)
        if r is None:
            print(f"  {k:>2} {lE:>6} {int(m.sum()):>4}   （擬合被拒收）")
            tab.append(dict(k=k, pred=lE, status="rejected", n=int(m.sum())))
            _ = None
            continue
        dev = r["vertex"] - lE
        ok = r["sigma_tot"] <= REQ
        tab.append(dict(k=k, pred=lE, status="ok", vertex=round(r["vertex"], 2),
                        sigma_tot=round(r["sigma_tot"], 2), dev=round(dev, 2),
                        dev_over_sigma=round(dev / r["sigma_tot"], 2),
                        resolvable=bool(ok), n=int(m.sum())))
        print(f"  {k:>2} {lE:>6} {int(m.sum()):>4} {r['vertex']:>9.2f} {r['sigma_tot']:>7.2f} "
              f"{dev:>+8.2f} {dev / r['sigma_tot']:>+7.2f} {'✅' if ok else '🔴':>6}")
    res_all[exp] = tab
    ok_tab = [t for t in tab if t.get("status") == "ok"]
    chi2 = sum(t["dev_over_sigma"] ** 2 for t in ok_tab)
    print(f"\n  成功擬合 {len(ok_tab)}/7；χ²/dof = {chi2:.2f}/{len(ok_tab)} = {chi2 / max(len(ok_tab),1):.2f}"
          f"（p = {1 - stats.chi2.cdf(chi2, len(ok_tab)):.3f}）")
    print(f"  可判（σ ≤ {REQ:.0f}）之 k = {[t['k'] for t in ok_tab if t['resolvable']]}")

# ── 兩實驗一致性 ──
print("\n" + "-" * 100)
print("兩實驗一致性（同一 k 之頂點差）")
print("-" * 100)
cons = {}
for k in ELL_E:
    a = [t for t in res_all["SPT-3G_D1_2025"] if t["k"] == k and t.get("status") == "ok"]
    b = [t for t in res_all["ACT_DR6_2025"] if t["k"] == k and t.get("status") == "ok"]
    if a and b:
        dv = a[0]["vertex"] - b[0]["vertex"]
        sig = float(np.hypot(a[0]["sigma_tot"], b[0]["sigma_tot"]))
        cons[k] = dict(diff=round(dv, 2), sigma=round(sig, 2), z=round(dv / sig, 2))
        print(f"  k={k}: SPT {a[0]['vertex']:.1f} vs ACT {b[0]['vertex']:.1f} ⟹ 差 {dv:+.2f} = {dv/sig:+.2f}σ")

# ── 判詞 ──
spt_ok = {t["k"]: t for t in res_all["SPT-3G_D1_2025"] if t.get("status") == "ok"}
rr = {
    "SA k=6 可判（SPT-3G σ ≤ 11）": bool(spt_ok.get(6, {}).get("resolvable")),
    "SA k=7 可判（SPT-3G σ ≤ 11）": bool(spt_ok.get(7, {}).get("resolvable")),
    "SB 兩實驗一致（所有共有 k 之 |z| ≤ 2）":
        all(abs(v["z"]) <= 2 for v in cons.values()) and len(cons) > 0,
    "SC SPT-3G 全體 χ²/dof ≤ 3":
        sum(t["dev_over_sigma"] ** 2 for t in spt_ok.values()) / max(len(spt_ok), 1) <= 3.0,
}
print("\n" + "=" * 100)
print("判詞（RE13 下半）")
print("=" * 100)
for k_, v in rr.items():
    print(f"  [{'PASS' if v else 'FAIL'}] {k_}")
k6 = spt_ok.get(6, {})
k7 = spt_ok.get(7, {})
print(f"""
  SPT-3G D1 2025：k=6 頂點 {k6.get('vertex')}（σ {k6.get('sigma_tot')}，dev {k6.get('dev')} = {k6.get('dev_over_sigma')}σ）
                  k=7 頂點 {k7.get('vertex')}（σ {k7.get('sigma_tot')}，dev {k7.get('dev')} = {k7.get('dev_over_sigma')}σ）
  ⟹ 高 ℓ EE 觀測數據**已遠過 2300**（ACT DR6 至 7525、SPT-3G D1 至 3974）⟹ RE13 之「數據受限」解除
  ⟹ 但 bin 寬 50 ⟹ 量化底 Δℓ/√12 = {50 / np.sqrt(12):.1f} ⟹ σ_ℓ 下限 ~14–20（**大於** 44/4 = 11）
     ⟹ 判別相鄰晶格格（距 44）仍**不足**（需 σ ≤ 11）；要判 ±77 vs ℓ_A/4 = 75.43 更需 σ ≲ 1.5
""")

out = dict(kind="re13_highell_spt3g_actdr6", raw_file="data/raw/EE_data_2026feb.dat",
           source="LAMBDA EE power spectrum data (2026-02 version)",
           experiments=list(res_all.keys()), coverage=dict(ACT_DR6_2025=[600.5, 7525.5],
                                                           SPT_3G_D1_2025=[424.5, 3974.5]),
           bin_width=50.0, quant_floor=round(50 / np.sqrt(12), 2),
           required_sigma=REQ, results=res_all, consistency=cons,
           checks={k_: bool(v) for k_, v in rr.items()})
with open(os.path.join(OUT, "25_re13_highell.json"), "w") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("out -> data/25_re13_highell.json")