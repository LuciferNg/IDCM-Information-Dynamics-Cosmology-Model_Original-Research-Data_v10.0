#!/usr/bin/env python3
"""
O20-R: RE12 —— B lensing 之觀測錨：ACT DR6 binning_20 BB 之振幅＋位移模板擬合
=======================================================================================
前況（`12_bb_lensing_nogo.md`）：BB 峰位無階梯語義（🔴 closed-no-go，FWHM 378 = 8.6 ℓ_sync）；
      殘留 RE12（🟡）＝若要結構化 BB 需（i）O83 之透鏡核（ii）高 S/N B 模數據。
O83 12-30 判：A6 幾何因子 🟢（度量因子零自由 dof）；「B 半」仍 🔴。

本支（O20 側、可用本地數據）：**ACT DR6 binning_20 combined fg-subtracted BB**（157 bins，ℓ 593–8319）
  per-bin SNR 只有 1–3（BB 幅度 ~0.1 μK²、σ ~0.1–0.4）⟹ 峰位唔可能逐 bin 判
  ⟹ 改用**模板擬合**（合併 ~90 個 bin）：model = A · T(ℓ − δ)，T = CAMB 之 lensed BB（分箱一致）
  ⟹ 得 (A_lens ± σ_A, δ ± σ_δ)；同一方法對 EE 作對照（應 A ≈ 1、δ ≈ 0、σ_δ 細得多）

判準（事前寫死，範圍 ℓ ∈ [600, 2500]）：
  BA1 BB 模板擬合 χ²/dof ≤ 3（模型可描述數據）
  BA2 A_lens 與 1 相容（|A − 1| ≤ 3σ_A）
  BA3 σ_δ(BB) ≥ 44（BB 峰位唔可能判到一格以內）⟹ RE12「測不到階梯」之量化確認
  BA4 EE 對照：σ_δ(EE) ≤ 0.35 × σ_δ(BB)（同一方法在 EE 上精確得多）
"""
import json
import os

import numpy as np

O20_DIR = "/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh/o20_eb_polarization"
CB = os.path.join(O20_DIR, "data", "raw", "act_b20", "binning_20", "combined")
OUT = os.path.join(O20_DIR, "data")

print("=" * 100)
print("O20-R: RE12 —— ACT DR6 BB 模板擬合（振幅 A_lens ＋ 位移 δ）")
print("=" * 100)


def load(nm):
    a = []
    for line in open(os.path.join(CB, nm)):
        if line.startswith("#") or not line.strip():
            continue
        p = line.split()
        if len(p) >= 3:
            a.append((float(p[0]), float(p[1]), float(p[2])))
    a = np.array(a)
    return a[:, 0], a[:, 1], a[:, 2]


bx, bd, bs = load("fg_subtracted_BB.dat")
ex, ed, es = load("fg_subtracted_EE.dat")
print(f"\n  BB：n = {len(bx)}，Δℓ ≈ {np.median(np.diff(bx)):.0f}；EE：n = {len(ex)}")
print(f"  BB 最高 bin = {bd.max():.4f} @ ℓ = {bx[np.argmax(bd)]:.0f}（其 σ = {bs[np.argmax(bd)]:.4f}）")

# ── CAMB 模板（lensed BB = total BB 欄 2；EE = 欄 1）──
import camb

pars = camb.CAMBparams()
pars.set_cosmology(H0=67.36, ombh2=0.02237, omch2=0.1200, mnu=0.06, omk=0, tau=0.0544)
pars.InitPower.set_params(As=2.1e-9, ns=0.9649)
pars.set_for_lmax(2500, lens_potential_accuracy=1)
cl = camb.get_results(pars).get_cmb_power_spectra(pars, CMB_unit="muK")["total"]
TT, EE, BB, TE = cl[:, 0], cl[:, 1], cl[:, 2], cl[:, 3]

cent = ex.copy()
dstep = float(np.median(np.diff(cent)))


def bin_curve(curve):
    o = np.full(len(cent), np.nan)
    lo = np.floor(cent - dstep / 2.0 + 0.5).astype(int)
    hi = np.floor(cent + dstep / 2.0).astype(int)
    for i, (a, b) in enumerate(zip(lo, hi)):
        a, b = max(a, 2), min(b, len(curve) - 1)
        if b > a:
            o[i] = curve[a:b + 1].mean()
    return o


T_BB = bin_curve(BB)
T_EE = bin_curve(EE)
print(f"  CAMB 模板（分箱後）：BB max = {np.nanmax(T_BB):.4f} @ ℓ = {cent[np.nanargmax(T_BB)]:.0f}"
      f"；EE max = {np.nanmax(T_EE):.2f} @ ℓ = {cent[np.nanargmax(T_EE)]:.0f}")

LO, HI = 600.0, 2500.0


def fit_template(x, y, s, T, lo=LO, hi=HI):
    m = (x >= lo) & (x <= hi) & np.isfinite(T)
    X, Y, S, TT_ = x[m], y[m], s[m], T[m]
    grid = np.arange(len(x))
    best = None
    for d in np.arange(-120, 120.5, 0.5):
        Ts = np.interp(x - d, x, T)
        Ts = Ts[m]
        if not np.all(np.isfinite(Ts)):
            continue
        w = 1.0 / S ** 2
        den = float(np.sum(w * Ts * Ts))
        if den <= 0:
            continue
        A = float(np.sum(w * Ts * Y) / den)
        chi2 = float(np.sum(w * (Y - A * Ts) ** 2))
        if best is None or chi2 < best[0]:
            best = (chi2, d, A, Ts, X, Y, S)
    chi2, d, A, Ts, X, Y, S = best
    # σ_A（固定 δ）與 σ_δ（固定 A）
    w = 1.0 / S ** 2
    sigA = float(1.0 / np.sqrt(np.sum(w * Ts * Ts)))
    dTs = np.gradient(np.interp(X - d, x, T), X)
    den_d = float(np.sum(w * (A * dTs) ** 2))
    sigd = float(1.0 / np.sqrt(den_d)) if den_d > 0 else float("inf")
    dof = len(X) - 2
    return dict(A=A, sigA=sigA, delta=float(d), sigdelta=sigd,
                chi2=chi2, dof=dof, chi2dof=chi2 / max(dof, 1), n=len(X))


r_bb = fit_template(bx, bd, bs, T_BB)
r_ee = fit_template(ex, ed, es, T_EE)
print("\n" + "-" * 100)
print("模板擬合（ℓ ∈ [600, 2500]；model = A · T(ℓ − δ)）")
print("-" * 100)
print(f"  {'譜':<5} {'n':>4} {'A':>10} {'σ_A':>9} {'δ (ℓ)':>9} {'σ_δ':>9} {'χ²/dof':>8}")
for nm, r in (("BB", r_bb), ("EE", r_ee)):
    print(f"  {nm:<5} {r['n']:>4} {r['A']:>10.4f} {r['sigA']:>9.4f} {r['delta']:>+9.1f} "
          f"{r['sigdelta']:>9.1f} {r['chi2dof']:>8.2f}")

zA = (r_bb["A"] - 1.0) / r_bb["sigA"]
print(f"\n  BB：A_lens = {r_bb['A']:.4f} ± {r_bb['sigA']:.4f} ⟹ z(vs 1) = {zA:+.2f}σ")
print(f"  BB：δ = {r_bb['delta']:+.1f} ± {r_bb['sigdelta']:.1f} ℓ ⟹ 相對一格 (44)："
      f"σ_δ ÷ 44 = {r_bb['sigdelta'] / 44:.2f}")
print(f"  EE 對照：δ = {r_ee['delta']:+.1f} ± {r_ee['sigdelta']:.1f} ℓ ⟹ σ_δ(EE)/σ_δ(BB) = "
      f"{r_ee['sigdelta'] / r_bb['sigdelta']:.3f}")

# 穩健性：另一範圍
r_bb2 = fit_template(bx, bd, bs, T_BB, 600.0, 2000.0)
print(f"\n  穩健性（ℓ ∈ [600,2000]）：A = {r_bb2['A']:.4f} ± {r_bb2['sigA']:.4f}；"
      f"δ = {r_bb2['delta']:+.1f} ± {r_bb2['sigdelta']:.1f}；χ²/dof = {r_bb2['chi2dof']:.2f}")

rr = {
    "BA1 BB χ²/dof ≤ 3": r_bb["chi2dof"] <= 3.0,
    "BA2 A_lens 與 1 相容（|z| ≤ 3）": abs(zA) <= 3.0,
    "BA3 σ_δ(BB) ≥ 44（峰位判唔到一格以內）": r_bb["sigdelta"] >= 44.0,
    "BA4 σ_δ(EE) ≤ 0.35 × σ_δ(BB)": r_ee["sigdelta"] <= 0.35 * r_bb["sigdelta"],
}
print("\n" + "=" * 100)
print("判詞（RE12 觀測錨）")
print("=" * 100)
for k_, v in rr.items():
    print(f"  [{'PASS' if v else 'FAIL'}] {k_}")
print(f"""
  ⟹ 觀測錨（ACT DR6 binning_20 BB，ℓ 600–2500）：
     A_lens = {r_bb['A']:.4f} ± {r_bb['sigA']:.4f}（vs ΛCDM 預言 A = 1：{zA:+.2f}σ）
     BB 隆起之 ℓ-位移 σ_δ = {r_bb['sigdelta']:.0f} ℓ ⟹ **遠大於一格 44**（{r_bb['sigdelta'] / 44:.1f}×）
  ⟹ RE12 之量化結論：以現有 B 模數據，BB 峰位**唔可能**判到 44-格以內
     （同一方法在 EE 上 σ_δ = {r_ee['sigdelta']:.1f} ⟹ 差 {r_bb['sigdelta'] / r_ee['sigdelta']:.0f}×）
  ⟹ 因此 BB **唔可以**作為階梯之判別器（與 `12` 之 🔴 no-go 一致，並由觀測數據（非只 CAMB 理論）確認）
  ⟹ RE12 剩下唯一可結構化部分：**透鏡核本身**（lensing kernel / C_ℓ^{{φφ}}）—— 屬 O83 域；
     O20 側可交付者已交付：觀測錨（A_lens、σ_δ）＋ 判別力上界
""")

out = dict(kind="re12_bb_template_fit", data="ACT DR6 binning_20 combined fg-subtracted BB/EE",
           fit_range=[LO, HI], bin_width=dstep,
           camb_template=dict(H0=67.36, ombh2=0.02237, omch2=0.12, tau=0.0544, ns=0.9649,
                              As=2.1e-9, lmax=2500),
           BB=dict(A=round(r_bb["A"], 5), sigA=round(r_bb["sigA"], 5),
                   z_vs_1=round(zA, 3), delta=round(r_bb["delta"], 2),
                   sigdelta=round(r_bb["sigdelta"], 2),
                   chi2=round(r_bb["chi2"], 3), dof=r_bb["dof"],
                   chi2dof=round(r_bb["chi2dof"], 3), n=r_bb["n"],
                   sigdelta_over_cell=round(r_bb["sigdelta"] / 44.0, 3)),
           EE=dict(A=round(r_ee["A"], 5), sigA=round(r_ee["sigA"], 5),
                   delta=round(r_ee["delta"], 2), sigdelta=round(r_ee["sigdelta"], 2),
                   chi2dof=round(r_ee["chi2dof"], 3), n=r_ee["n"]),
           robustness_600_2000=dict(A=round(r_bb2["A"], 5), sigA=round(r_bb2["sigA"], 5),
                                    delta=round(r_bb2["delta"], 2),
                                    sigdelta=round(r_bb2["sigdelta"], 2),
                                    chi2dof=round(r_bb2["chi2dof"], 3)),
           checks={k_: bool(v) for k_, v in rr.items()})
with open(os.path.join(OUT, "34_re12_bb_template_fit.json"), "w") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("out -> data/34_re12_bb_template_fit.json")