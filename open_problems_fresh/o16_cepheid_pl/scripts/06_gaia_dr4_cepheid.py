#!/usr/bin/env python3
"""
O16 × Gaia DR4 — Cepheid PL 幾何校準 (v2, Wesenheit)
=====================================================
資料: data/gaia_dr4_cepheid_sample.csv
      (gaiadr4.vari_cepheid ⨝ gaiadr4.gaia_source; type='DCEP';
       parallax_over_error>5; 含 int_average_g/bp/rp + metallicity)
      取樣日 2026-12-05 (DR4 開放 2026-12-02)

方法:
  M_G  = G + 5log10(ϖ) - 10 - A_G          (直接, 受消光污染)
  W_G  = G - R·(BP-RP)                      (Wesenheit, 消光無關)
  斜率以「星等斜率 −α」表示: α = -dM/dlogP

檢驗 O16 預註冊預言 (02_derivation.md §6.3, 2026-08-20):
  P1  α_V = φ²+ε = 2.7725        (V-band 基準)
  P6  第一泛音斜率 = φ²+ε+κ = 2.8350
  P7  金屬丰度係數 = φ⁻¹·ε = 0.0955 mag/dex
  固有斜率 α_intrinsic = φ²+κ(φ⁵-φ⁻⁵) = 3.3055 (Wesenheit 應趨近此值)

⚠️ 誠實標記: 新量度, 非預註冊 band; MW 樣本受 Malmquist bias +
   Gaia 視差零點影響, 零點不可直接比; 斜率作定性/半定量判別。
"""
import csv
import math

import numpy as np
from scipy import stats

CSV = "data/gaia_dr4_cepheid_sample.csv"
phi = (1 + 5 ** 0.5) / 2
phi_inv = 1 / phi
eps = phi_inv / 4
kappa = 1 / 16
A_V = phi ** 2 + eps
A_I = phi ** 2 + kappa * 7
A_INT = phi ** 2 + kappa * (phi ** 5 - phi ** -5)
P6 = phi ** 2 + eps + kappa
P7 = phi_inv * eps


def load():
    out = []
    for r in csv.DictReader(open(CSV, encoding="utf-8")):
        try:
            f = float(r["fund_freq1"])
            g = float(r["int_average_g"])
            bp = float(r["int_average_bp"])
            rp = float(r["int_average_rp"])
            px = float(r["parallax"])
        except (ValueError, KeyError, TypeError):
            continue
        if f <= 0 or px <= 0 or not all(map(math.isfinite, (g, bp, rp))):
            continue
        P = 1.0 / f
        if not (1.0 <= P <= 100.0):
            continue
        feh = None
        if r.get("metallicity"):
            try:
                feh = float(r["metallicity"])
            except ValueError:
                feh = None
        out.append(dict(P=P, logP=math.log10(P), G=g, BP=bp, RP=rp, px=px,
                        feh=feh, mode=r["mode_best_classification"] or "",
                        colour=bp - rp))
    return out


def fit(x, y, clip=3.0, iters=6):
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    keep = np.ones(len(x), bool)
    for _ in range(iters):
        if keep.sum() < 12:
            break
        r = stats.linregress(x[keep], y[keep])
        resid = y - (r.slope * x + r.intercept)
        sd = resid[keep].std()
        nk = np.abs(resid) < clip * sd
        if nk.sum() == keep.sum():
            keep = nk
            break
        keep = nk
    r = stats.linregress(x[keep], y[keep])
    return r, keep


def wesenheit(rows, R):
    """W_G = G - R(BP-RP);  M_W = W + 5log10(px) - 10"""
    return np.array([r["G"] - R * r["colour"] + 5 * math.log10(r["px"]) - 10 for r in rows])


print("=" * 78)
print("O16 × Gaia DR4 — Cepheid PL (Wesenheit) 檢驗")
print("=" * 78)

rows = load()
fund = [r for r in rows if "FUNDAMENTAL" in r["mode"]]
ov = [r for r in rows if "FIRST_OVERTONE" in r["mode"]]
print(f"樣本: {len(rows)} DCEP (1≤P≤100 d) | 基本 {len(fund)} | 一次泛音 {len(ov)}")

# ---------- [1] 直接 M_G (受消光) vs Wesenheit ----------
print("\n[1] 直接 M_G 斜率 (受消光污染, 作對照)")
lg = np.array([r["logP"] for r in fund])
mg = np.array([r["G"] + 5 * math.log10(r["px"]) - 10 for r in fund])
r_mg, k = fit(lg, mg)
print(f"  α_obs(G) = {-r_mg.slope:.3f} ± {r_mg.stderr:.3f}, N_keep={k.sum()}, "
      f"RMS={np.std(mg[k]-r_mg.slope*lg[k]-r_mg.intercept):.2f} mag")

print("\n[2] Gaia-band Wesenheit W_G = G - R(BP-RP), R 掃描")
for R in (1.89, 2.00, 2.20):
    mw = wesenheit(fund, R)
    rw, kw = fit(lg, mw)
    rms = np.std(mw[kw] - rw.slope * lg[kw] - rw.intercept)
    print(f"  R={R:.2f}: α_W = {-rw.slope:.3f} ± {rw.stderr:.3f}, "
          f"RMS={rms:.2f} mag, N={kw.sum()}")

R_REF = 1.89
mw = wesenheit(fund, R_REF)
rw, kw = fit(lg, mw)
alpha_W = -rw.slope
print(f"\n  取 R={R_REF}: α_W = {alpha_W:.3f} ± {rw.stderr:.3f}")
print(f"  結構預期: α_intrinsic = {A_INT:.3f};  容許帶 [α_V, α_I] = [{A_V:.3f}, {A_I:.3f}]")
for name, ref in (("α_intrinsic", A_INT), ("α_V", A_V), ("α_I", A_I)):
    d = abs(alpha_W - ref) / ref * 100
    print(f"    vs {name} = {ref:.3f}: 偏差 {d:5.1f}%")

# ---------- [3] P6: 泛音斜率 ----------
print("\n[3] P6 檢驗 — 一次泛音")
lg_o = np.array([r["logP"] for r in ov])
mw_o = wesenheit(ov, R_REF)
r_o, k_o = fit(lg_o, mw_o)
alpha_o = -r_o.slope
print(f"  α_overtone(W) = {alpha_o:.3f} ± {r_o.stderr:.3f}, N={k_o.sum()}")
print(f"  P6 預言 = {P6:.4f} → 偏差 {abs(alpha_o-P6)/P6*100:.1f}%")
print(f"  基本 vs 泛音 Δα = {alpha_W-alpha_o:+.3f} (P6 若成立 → 差應 ≈ κ = {kappa:.4f})")

# ---------- [4] P7: 金屬丰度 ----------
print("\n[4] P7 檢驗 — 金屬丰度係數")
wf = [r for r in fund if r["feh"] is not None]
print(f"  有 [Fe/H]: N = {len(wf)}")
if len(wf) >= 40:
    lgf = np.array([r["logP"] for r in wf])
    mwf = wesenheit(wf, R_REF)
    feh = np.array([r["feh"] for r in wf])
    base, kb = fit(lgf, mwf)
    resid = mwf - (base.slope * lgf + base.intercept)
    sel = kb & (np.abs(resid) < 3 * resid[kb].std())
    rm = stats.linregress(feh[sel], resid[sel])
    sig = abs(rm.slope - P7) / rm.stderr if rm.stderr else 0
    print(f"  dW/d[Fe/H] = {rm.slope:+.4f} ± {rm.stderr:.4f} mag/dex (N={sel.sum()})")
    print(f"  P7 預言 = {P7:+.4f} → 偏差 {abs(rm.slope-P7)/P7*100:.1f}%, 顯著性 {sig:.1f}σ")
    print(f"  → {'✅ 相容 (<2σ)' if sig < 2 else '🟡 2-3σ' if sig < 3 else '❌ 否證 (>3σ)'}")
    print(f"  [Fe/H] 範圍 {feh.min():+.2f} … {feh.max():+.2f}, 中位 {np.median(feh):+.2f}")
else:
    print("  ⚠️ 樣本不足")

# ---------- [5] 穩健性檢驗 (P7 結論前必做) ----------
print("\n[5] 穩健性 — P7 金屬係數穩定性")
if len(wf) >= 40:
    lgf = np.array([r["logP"] for r in wf])
    mwf = wesenheit(wf, R_REF)
    feh = np.array([r["feh"] for r in wf])
    pxw = np.array([r["px"] for r in wf])
    base, kb = fit(lgf, mwf)
    resid = mwf - (base.slope * lgf + base.intercept)
    ok = kb & (np.abs(resid) < 3 * resid[kb].std())

    # (a) 距離分割
    med = np.median(pxw[ok])
    for label, m in (("近 (ϖ>中位)", ok & (pxw > med)), ("遠 (ϖ<中位)", ok & (pxw <= med))):
        if m.sum() > 60:
            rr = stats.linregress(feh[m], resid[m])
            print(f"  {label}: dW/d[Fe/H] = {rr.slope:+.4f} ± {rr.stderr:.4f} (N={m.sum()})")
    # (b) R 依賴
    for R in (1.89, 2.05):
        m2 = wesenheit(wf, R)
        b2, k2 = fit(lgf, m2)
        r2 = m2 - (b2.slope * lgf + b2.intercept)
        s2 = k2 & (np.abs(r2) < 3 * r2[k2].std())
        rr = stats.linregress(feh[s2], r2[s2])
        print(f"  R={R:.2f}: dW/d[Fe/H] = {rr.slope:+.4f} ± {rr.stderr:.4f} (N={s2.sum()})")
    # (c) 文獻對照
    print("  文獻 (SH0ES Riess+2022) H-band Wesenheit γ ≈ -0.17 ± 0.09 mag/dex")
    print("  → 若量度 ≈ -0.2 且穩定 ⟹ P7 (+0.0955) 屬反號否證")
else:
    print("  樣本不足")

# ---------- [6] 注意事項 ----------
print("\n[5] 系統效應聲明")
print("  • Gaia 視差零點 (DR3 ≈ -17µas) 未修正 → 距離系統偏移")
print("  • Malmquist bias: 星等極限樣本 → 斜率偏陡")
print("  • 未做消光全修正 (Wesenheit 只消色, 未消星等零點)")
print("  • 樣本為 MW 盤 Cepheid, 金屬丰度梯度大")
print("  → 本檢驗作**半定量**判別; 精確零點需 LMC/幾何錨 (O16 現行做法)")

print("\n" + "=" * 78)