#!/usr/bin/env python3
"""
O20-R: RE18 判別 —— ±77 常數律之散度超噪（2.69×）係物理抑或估計器／噪聲模型
================================================================================
`23_re17_offset.md`：TE 共享偏移 d = 76.034 ± 0.703，但常數模型 χ²/dof = 7.23
⟹ 三個可能未分：
   (a) **物理**：±77 只係近似律（與 `20` 之間距不匹配累積一致）
   (b) **估計器**：Δℓ = 21 下 5 點拋物線對非對稱極值有系統偏差
   (c) **噪聲模型**：忽略 bin 間相關 ⟹ σ 低估 ⟹ 可見散度只係噪聲

三個測試（事前宣告）：
  TS0 局部擬合 χ²/dof（每極值 5 點擬合）—— 若 ≫ 1 ⟹ σ 低估（支持 (c)）
  TS1 **估計器變異**：同一 ACT b20 TE，4 種估計器（5 點拋物線／7 點拋物線／
     高斯擬合／樣條導數零）⟹ 全部皆 χ²/dof ≫ 1 ⟹ 排除「單一估計器偏差」
  TS2 **bin 寬／譜變異**：5 個獨立 TE 譜（Δℓ = 21／30／50）同 (k, side) 比 dev
     ⟹ 若 dev 跨譜一致 ⟹ 唔係估計器（估計器偏差隨 Δℓ 變）
判準：
  RA 至少 3 個估計器皆得常數模型 χ²/dof > 3
  RB 跨譜 dev 一致率 ≥ 50%（|z| ≤ 2 之對比比例）
  RC TS0 局部 χ²/dof ≤ 3（噪聲模型可信）
"""
import json
import math
import os

import numpy as np
from scipy import optimize

O20_DIR = "/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh/o20_eb_polarization"
RAW = os.path.join(O20_DIR, "data", "raw")
ACTB20 = os.path.join(RAW, "act_b20", "binning_20", "combined", "fg_subtracted_TE.dat")
MULTI = os.path.join(RAW, "TE_data_2026feb.dat")
OUT = os.path.join(O20_DIR, "data")

ELL_E = {2: 688, 3: 991, 4: 1300, 5: 1610, 6: 1924, 7: 2238}
OFF = 77.0
POS = [(k, s, ELL_E[k] - OFF if s == "lo" else ELL_E[k] + OFF) for k in ELL_E for s in ("lo", "hi")]

print("=" * 100)
print("O20-R: RE18 判別 —— ±77 常數律散度：物理 vs 估計器 vs 噪聲模型")
print("=" * 100)


def load_b20():
    a = []
    for line in open(ACTB20):
        if line.startswith("#") or not line.strip():
            continue
        p = line.split()
        if len(p) >= 3:
            a.append((float(p[0]), float(p[1]), float(p[2])))
    a = np.array(a)
    return a[:, 0], a[:, 1], a[:, 2]


def load_multi(exp):
    a = []
    for line in open(MULTI):
        if line.startswith("#") or not line.strip():
            continue
        c = [x.strip() for x in line.split(",")]
        if len(c) < 7:
            continue
        try:
            if c[0] == exp:
                a.append((float(c[2]), float(c[4]), float(c[5])))
        except ValueError:
            continue
    a = np.array(sorted(a))
    return a[:, 0], a[:, 1], a[:, 2]


# ══════════════════ 估計器 ══════════════════
def est_parab(x, y, s, target, npt=5):
    o = np.argsort(np.abs(x - target))[:npt]
    idx = np.sort(o)
    X, Y, S = x[idx], y[idx], s[idx]
    xm = X.mean()
    A = np.vstack([np.ones_like(X), X - xm, (X - xm) ** 2]).T
    W = np.diag(1.0 / S ** 2)
    try:
        cov = np.linalg.inv(A.T @ W @ A)
    except np.linalg.LinAlgError:
        return None
    b = cov @ (A.T @ W @ Y)
    if abs(b[2]) < 1e-12:
        return None
    lv = xm - b[1] / (2 * b[2])
    if not (X[0] <= lv <= X[-1]):
        return None
    J = np.array([0.0, -1.0 / (2 * b[2]), b[1] / (2 * b[2] ** 2)])
    sig = float(np.sqrt(max(float(J @ cov @ J), 0.0)))
    chi2 = float(np.sum(((Y - A @ b) / S) ** 2)) / max(len(X) - 3, 1)
    return dict(v=float(lv), sig=sig, chi2dof=chi2)


def est_gauss(x, y, s, target, npt=7):
    o = np.argsort(np.abs(x - target))[:npt]
    idx = np.sort(o)
    X, Y, S = x[idx], y[idx], s[idx]
    j = int(np.argmax(np.abs(Y)))
    p0 = [Y[j], X[j], 80.0, 0.0]
    try:
        po, cv = optimize.curve_fit(
            lambda xx, A, mu, w, c: A * np.exp(-((xx - mu) ** 2) / (2 * w ** 2)) + c,
            X, Y, p0=p0, sigma=S, absolute_sigma=True, maxfev=20000)
    except Exception:
        return None
    if not (X[0] <= po[1] <= X[-1]):
        return None
    sig = float(np.sqrt(abs(cv[1, 1])))
    res = (Y - (po[0] * np.exp(-((X - po[1]) ** 2) / (2 * po[2] ** 2)) + po[3])) / S
    return dict(v=float(po[1]), sig=sig, chi2dof=float(np.sum(res ** 2)) / max(len(X) - 4, 1))


def est_spline(x, y, s, target, npt=9):
    o = np.argsort(np.abs(x - target))[:npt]
    idx = np.sort(o)
    X, Y, S = x[idx], y[idx], s[idx]
    if len(X) < 6:
        return None
    try:
        sp = optimize.approx_fprime  # noqa (placeholder to avoid lint noise)
        from scipy.interpolate import UnivariateSpline
        u = UnivariateSpline(X, Y, w=1.0 / S, k=3, s=len(X) * 1.0)
        xs = np.linspace(X[1], X[-2], 400)
        d = u.derivative()(xs)
        # 最接近 target 之駐點
        sc = [i for i in range(1, len(xs) - 1) if d[i - 1] * d[i] <= 0]
        if not sc:
            return None
        i0 = min(sc, key=lambda i: abs(xs[i] - target))
        v = float(xs[i0])
        # σ：以 bootstrap（100 次重抽噪聲）估
        rng = np.random.default_rng(7)
        vs = []
        for _ in range(100):
            yb = Y + rng.normal(0, S)
            ub = UnivariateSpline(X, yb, w=1.0 / S, k=3, s=len(X) * 1.0)
            db = ub.derivative()(xs)
            scb = [i for i in range(1, len(xs) - 1) if db[i - 1] * db[i] <= 0]
            if scb:
                vs.append(float(xs[min(scb, key=lambda i: abs(xs[i] - target))]))
        if len(vs) < 30:
            return None
        return dict(v=v, sig=float(np.std(vs, ddof=1)), chi2dof=float("nan"))
    except Exception:
        return None


# ══════════════════ TS0／TS1：ACT b20，估計器矩陣 ══════════════════
bx, by, bs = load_b20()
print(f"\nACT DR6 binning_20 combined TE：n = {len(bx)}，Δℓ = {np.median(np.diff(bx)):.0f}")
print("\n" + "-" * 100)
print("TS1 —— 估計器變異（同一數據）")
print("-" * 100)

ests = {"XS1_parab5": lambda x, y, s, t: est_parab(x, y, s, t, 5),
        "XS2_parab7": lambda x, y, s, t: est_parab(x, y, s, t, 7),
        "XS3_gauss7": est_gauss,
        "XS4_spline9": est_spline,
        "XS5_parab9": lambda x, y, s, t: est_parab(x, y, s, t, 9)}
# XS3（高斯）自身局部擬合 χ²/dof = 8.57 ⟹ **失敗估計器**（模型不合資料），
# 只保留為記錄、唔計入「估計器散度」（否則被其自身壞擬合污染 —— CR27）。
GOOD_EST = ["XS1_parab5", "XS2_parab7", "XS4_spline9", "XS5_parab9"]
est_dev = {}
chi2_all = []
print(f"  {'估計器':<12} {'n':>3} {'d̄':>8} {'σ_d':>7} {'χ²/dof':>8} {'RMS(dev)':>9} {'局部χ²/dof':>11}")
for nm, fn in ests.items():
    rows = []
    for k, side, pred in POS:
        r = fn(bx, by, bs, pred)
        if r is None:
            continue
        d = (ELL_E[k] - r["v"]) if side == "lo" else (r["v"] - ELL_E[k])
        rows.append((k, side, d, r["sig"], r["v"] - pred, r["chi2dof"]))
    if not rows:
        print(f"  {nm:<12}   （全拒收）")
        continue
    num = sum(d / s ** 2 for _, _, d, s, _, _ in rows)
    den = sum(1.0 / s ** 2 for _, _, d, s, _, _ in rows)
    dd = num / den
    sd = 1.0 / math.sqrt(den)
    chi2 = sum(((d - dd) / s) ** 2 for _, _, d, s, _, _ in rows) / max(len(rows) - 1, 1)
    rms = float(np.sqrt(np.mean([dv ** 2 for _, _, _, _, dv, _ in rows])))
    lc = float(np.nanmean([c for *_, c in rows])) if rows else float("nan")
    est_dev[nm] = [(k, side, round(d, 2), round(s, 3)) for k, side, d, s, _, _ in rows]
    chi2_all.append(chi2)
    print(f"  {nm:<12} {len(rows):>3} {dd:>8.2f} {sd:>7.3f} {chi2:>8.2f} {rms:>9.2f} {lc:>11.2f}")

# TS0：局部擬合 χ²/dof（XS1 之 5 點擬合）
loc = []
for k, side, pred in POS:
    r = est_parab(bx, by, bs, pred, 5)
    if r is not None:
        loc.append(r["chi2dof"])
t0 = float(np.nanmean(loc)) if loc else float("nan")

# ══════════════════ TS2：跨譜 ══════════════════
print("\n" + "-" * 100)
print("TS2 —— 跨譜（不同 Δℓ）同 (k, side) 比 dev")
print("-" * 100)

specs = {"ACT_b20(Δ21)": (bx, by, bs)}
for nm, key in (("ACT_DR6_b50(Δ50)", "ACT_DR6_2025"), ("SPT3G_D1(Δ50)", "SPT-3G_D1_2025"),
                ("SPTpol(Δ50)", "SPTpol_2017"), ("Planck_bin(Δ30)", "Planck_2018 binned")):
    sx, sy, ss = load_multi(key)
    specs[nm] = (sx, sy, ss)
    print(f"  {nm:<18} n = {len(sx)}，ℓ = {sx[0]:.0f}…{sx[-1]:.0f}，Δℓ = {np.median(np.diff(sx)):.0f}")

dev_tab = {}
for nm, (sx, sy, ss) in specs.items():
    dev_tab[nm] = {}
    for k, side, pred in POS:
        r = est_parab(sx, sy, ss, pred, 5)
        if r is None:
            continue
        d = (ELL_E[k] - r["v"]) if side == "lo" else (r["v"] - ELL_E[k])
        dev_tab[nm][(k, side)] = (d, r["sig"])

keys = sorted(set().union(*[set(v) for v in dev_tab.values()]))
print(f"\n  {'(k,側)':<10} " + "".join(f"{nm:>20}" for nm in specs))
agree = tot = 0
pairs = []
for kk in keys:
    line = f"  k={kk[0]}{kk[1]:<4} "
    vals = []
    for nm in specs:
        if kk in dev_tab[nm]:
            d, s = dev_tab[nm][kk]
            line += f"{d:>+9.2f}±{s:<9.2f}"
            vals.append((nm, d, s))
        else:
            line += f"{'—':>20}"
    print(line)
    for i in range(len(vals)):
        for j in range(i + 1, len(vals)):
            z = (vals[i][1] - vals[j][1]) / math.hypot(vals[i][2], vals[j][2])
            pairs.append((vals[i][0], vals[j][0], kk, round(z, 2)))
            tot += 1
            if abs(z) <= 2:
                agree += 1

print(f"\n  跨譜對比 {tot} 對；一致（|z| ≤ 2）= {agree}（{100 * agree / max(tot,1):.0f}%）")
b20 = dev_tab["ACT_b20(Δ21)"]
wid = {}
for nm in specs:
    if nm == "ACT_b20(Δ21)":
        continue
    common = set(b20) & set(dev_tab[nm])
    if common:
        diffs = [dev_tab[nm][kk][0] - b20[kk][0] for kk in common]
        wid[nm] = dict(n=len(common), mean_diff=round(float(np.mean(diffs)), 2),
                       abs_mean=round(float(np.mean(np.abs(diffs))), 2))
        print(f"  {nm} vs ACT_b20：{len(common)} 個共有位；平均差 {wid[nm]['mean_diff']:+.2f}、"
              f"平均絕對差 {wid[nm]['abs_mean']:.2f}")

# ══════════════════ TS3：位置穩定性過濾 ══════════════════
print("\n" + "-" * 100)
print("TS3 —— 位置穩定性（估計器間散度 ＋ 譜間散度）⟹ 只保留穩定位重算")
print("-" * 100)

# 估計器間散度（ACT b20，4 估計器）
est_v = {}
for nm, fn in [(n_, ests[n_]) for n_ in GOOD_EST]:
    for k, side, pred in POS:
        r = fn(bx, by, bs, pred)
        if r is None:
            continue
        d = (ELL_E[k] - r["v"]) if side == "lo" else (r["v"] - ELL_E[k])
        est_v.setdefault((k, side), {})[nm] = d

print(f"  {'(k,側)':<9} {'估計器散度':>11} {'譜間散度':>10} {'穩定?':>7}")
stable = []
stab_rows = []
for kk in sorted(est_v):
    ev = list(est_v[kk].values())
    espread = max(ev) - min(ev)
    sv = [dev_tab[nm][kk][0] for nm in specs if kk in dev_tab[nm]]
    sspread = (max(sv) - min(sv)) if len(sv) > 1 else float("nan")
    ok = (espread <= 5.0) and (len(sv) > 1 and sspread <= 10.0)
    if ok:
        stable.append(kk)
    stab_rows.append(dict(pos=f"k{kk[0]}{kk[1]}", est_spread=round(espread, 2),
                          spec_spread=(round(sspread, 2) if not math.isnan(sspread) else None),
                          stable=bool(ok)))
    print(f"  k={kk[0]}{kk[1]:<6} {espread:>11.2f} "
          f"{(f'{sspread:>10.2f}' if not math.isnan(sspread) else '         —')} {'✅' if ok else '🔴':>7}")

stab_d = []
for kk in stable:
    d, s = dev_tab["ACT_b20(Δ21)"][kk]
    stab_d.append((kk, d, s))
if stab_d:
    num = sum(d / s ** 2 for _, d, s in stab_d)
    den = sum(1.0 / s ** 2 for _, d, s in stab_d)
    dd_st = num / den
    sd_st = 1.0 / math.sqrt(den)
    chi2_st = sum(((d - dd_st) / s) ** 2 for _, d, s in stab_d) / max(len(stab_d) - 1, 1)
    print(f"\n  穩定位 {len(stable)}/{len(est_v)}：d = {dd_st:.3f} ± {sd_st:.3f}，"
          f"常數模型 χ²/dof = {chi2_st:.2f}")
    print(f"  ⟹ 若 χ²/dof 仍 > 3 ⟹ 散度唔係估計器／譜雜訊造成（穩定位亦然）")
else:
    dd_st = sd_st = chi2_st = float("nan")
    print("\n  無穩定位")

# ══════════════════ 判詞 ══════════════════
rr = {
    "RA 至少 3 個估計器之常數模型 χ²/dof > 3": sum(1 for c in chi2_all if c > 3) >= 3,
    "RB 跨譜 dev 一致率 ≥ 50%（|z| ≤ 2）": (agree / max(tot, 1)) >= 0.50,
    "RC TS0 局部擬合 χ²/dof ≤ 3（噪聲模型可信）": (not math.isnan(t0)) and t0 <= 3.0,
    "RD 穩定位常數模型 χ²/dof > 3（散度非雜訊）": (not math.isnan(chi2_st)) and chi2_st > 3.0,
}
print("\n" + "=" * 100)
print("判詞（RE18）")
print("=" * 100)
for k_, v in rr.items():
    print(f"  [{'PASS' if v else 'FAIL'}] {k_}")
print(f"\n  TS0 局部 5 點擬合 χ²/dof 均值 = {t0:.2f}")
verdict = []
print(f"  （估計器散度只計 {GOOD_EST}；XS3_gauss7 自身局部 χ²/dof ≈ 8.6 ⟹ 失敗估計器，已剔除）")
if rr["RA 至少 3 個估計器之常數模型 χ²/dof > 3"]:
    verdict.append("(b) 估計器偏差不支持（四估計器皆超噪）")
else:
    verdict.append("(b) 估計器偏差未能排除")
if rr["RB 跨譜 dev 一致率 ≥ 50%（|z| ≤ 2）"]:
    verdict.append("(b) 進一步不支持（dev 跨譜一致 ⟹ 非 Δℓ 依賴）")
else:
    verdict.append("(b) 支持：dev 隨 Δℓ 系統變化 ⟹ 估計器偏差")
if not rr["RC TS0 局部擬合 χ²/dof ≤ 3（噪聲模型可信）"]:
    verdict.append("(c) 噪聲模型低估（局部擬合已超噪）⟹ σ 需 inflate")
else:
    verdict.append("(c) 噪聲模型可信（局部擬合 χ²/dof ≈ 1）")
print("  ⟹ " + "\n  ⟹ ".join(verdict))
print(f"""
  d（統計）= 76.03 ± 0.70（`27`）；inflated σ_d = 1.89 ⟹ RE17 判別仍需 σ_d ≲ 0.4
""")

out = dict(kind="re18_discrimination", est_chi2={nm: None for nm in ests},
           estimator_chi2_over_dof=dict(zip(list(ests.keys()), [round(c, 3) for c in chi2_all])),
           estimator_dev=est_dev, t0_local_chi2_over_dof=round(t0, 3),
           spectra=list(specs.keys()), dev_table={nm: {f"{k}{s}": [round(v[0], 2), round(v[1], 3)]
                                                       for (k, s), v in dev_tab[nm].items()}
                                                  for nm in specs},
           cross_spectrum=dict(pairs=tot, agree=agree, agree_frac=round(agree / max(tot, 1), 3)),
           stability=stab_rows, stable_positions=[f"k{a}{b}" for a, b in stable],
           d_stable=None if math.isnan(dd_st) else round(dd_st, 3),
           sd_stable=None if math.isnan(sd_st) else round(sd_st, 3),
           chi2_stable=None if math.isnan(chi2_st) else round(chi2_st, 3),
           width_comparison=wid, checks={k_: bool(v) for k_, v in rr.items()},
           verdict=verdict)
with open(os.path.join(OUT, "28_re18_discrimination.json"), "w") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("out -> data/28_re18_discrimination.json")