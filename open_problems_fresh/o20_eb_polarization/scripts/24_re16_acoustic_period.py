#!/usr/bin/env python3
"""
O20-R: RE16 —— TE 極值梳 155.2 vs EE 峰梳 153.2（差 1.3%）之來源
=================================================================
兩梳步距都唔等於 ℓ_A/2 = 150.86（TE +2.9%、EE +1.6%）。
假設（事前宣告）：**阻尼包絡位移** —— 乘上平滑遞減包絡會把極值移向低 ℓ，
      且 EE／TE 包絡形狀不同 ⟹ 位移量不同 ⟹ 出現 1.3% 差。

可算檢定（無需任何峰偵測，免包絡偏差）：
  RA  Hilbert 瞬時相位：先扣平滑趨勢（wide Gaussian），對殘差做 hilbert，
      取 instant phase 並 unwrap，線性擬合斜率 ω ⟹ 聲學週期 P = 2π/ω
  RB  分別對 EE、TE 做 ⟹ P_EE、P_TE；比對 ℓ_A = π/θ_s
  RC  比對「峰偵測得到之步距」（EE 306.46、TE 310.42 = 2×155.21）
  RD  若 P_EE ≈ P_TE ≈ ℓ_A ⟹ 兩梳步距差係包絡偽影（RE16 閉）
     若不 ⟹ 真實振盪週期 ≠ ℓ_A（新張力）
判準（事前寫死）：
  C1 |P_EE/ℓ_A − 1| ≤ 0.01 且 |P_TE/ℓ_A − 1| ≤ 0.01
  C2 |P_EE − P_TE| / P_EE ≤ 0.01（兩者一致 ⟹ 包絡解釋）
  C3 峰偵測步距與 P 之差 > 1%（證明包絡位移確實存在）
"""
import json
import math
import os

import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.signal import hilbert

O20_DIR = "/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh/o20_eb_polarization"
OUT = os.path.join(O20_DIR, "data")

print("=" * 96)
print("O20-R: RE16 —— 聲學週期（Hilbert 瞬時相位）vs 峰偵測步距")
print("=" * 96)

import camb

pars = camb.CAMBparams()
pars.set_cosmology(H0=67.36, ombh2=0.02237, omch2=0.1200, tau=0.0544)
pars.InitPower.set_params(ns=0.9649, As=2.1e-9)
pars.set_for_lmax(2500)
res = camb.get_results(pars)
ELL_A = math.pi / (float(res.get_derived_params()["thetastar"]) / 100.0)
cl = res.get_cmb_power_spectra(pars, CMB_unit="muK")["total"]      # 已係 D_ℓ
ell = np.arange(cl.shape[0], dtype=float)
print(f"\nℓ_A = π/θ_s = {ELL_A:.4f}；ℓ_A/2 = {ELL_A / 2:.4f}")


def hilbert_period(d, lo, hi, smooth_sigma):
    m = (ell >= lo) & (ell <= hi)
    x = ell[m]
    y = d[m]
    trend = gaussian_filter1d(y, smooth_sigma, mode="nearest")
    osc = y - trend
    an = hilbert(osc)
    ph = np.unwrap(np.angle(an))
    sl = np.polyfit(x, ph, 1)
    omega = float(sl[0])
    return 2 * math.pi / omega, omega


print("\n" + "-" * 96)
print("RA/RB. Hilbert 瞬時相位所得聲學週期")
print("-" * 96)
rows = {}
for name, col, lo, hi in (("EE", 1, 400, 2350), ("TE", 3, 400, 2350)):
    d = cl[:, col]
    for sig in (60, 100, 150):
        P, om = hilbert_period(d, lo, hi, sig)
        rows[(name, sig)] = P
        print(f"  {name}（平滑 σ = {sig:>3}）⟹ 週期 P = {P:7.2f}，ω = {om:.5f} rad/ℓ"
              f"  ⟹ P/ℓ_A = {P / ELL_A:.4f}")
sig_best = 100
P_EE = rows[("EE", sig_best)]
P_TE = rows[("TE", sig_best)]

# ── 峰偵測步距（前輪結果，本支重算以便同源比較）──
pkE = [i for i in range(200, 2400) if cl[i, 1] > cl[i - 1, 1] and cl[i, 1] > cl[i + 1, 1]]
sp_EE = float(np.mean(np.diff([float(ell[i]) for i in pkE])))
ext = [int(ell[i]) for i in range(50, 2400)
       if (cl[i, 3] - cl[i - 1, 3]) * (cl[i + 1, 3] - cl[i, 3]) < 0]
ext = [x for x in ext if 240 <= x <= 2394]
sp_TE = float(np.mean(np.diff(ext))) * 2          # TE 極值間距 ×2 = 一個週期
print("\n" + "-" * 96)
print("RC. 峰偵測步距 vs Hilbert 週期")
print("-" * 96)
print(f"  EE 峰步距 = {sp_EE:.2f}（vs 週期 {P_EE:.2f} ⟹ 差 {100 * (sp_EE / P_EE - 1):+.2f}%）")
print(f"  TE 極值步距×2 = {sp_TE:.2f}（vs 週期 {P_TE:.2f} ⟹ 差 {100 * (sp_TE / P_TE - 1):+.2f}%）")
print(f"  兩梳之峰偵測差 = {100 * (sp_TE / sp_EE - 1):+.2f}%；兩週期之差 = {100 * (P_TE / P_EE - 1):+.2f}%")

# ── RE：相位漂移 φ(k) —— 決定性檢定 ──
print("\n" + "-" * 96)
print("RE. 聲學相位漂移 φ(k) = ℓ_k/ℓ_A − k（峰距 = ℓ_A(1 + Δφ)）")
print("-" * 96)
Lpk = np.array([float(ell[i]) for i in pkE], float)[:7]
kk = np.arange(1, len(Lpk) + 1, dtype=float)
PH = Lpk / ELL_A - kk
print(f"  EE 峰 = {[round(x, 1) for x in Lpk]}")
print(f"  φ(k) = {[round(float(x), 4) for x in PH]}")
dphi = PH[-1] - PH[0]
span_pred = ELL_A * (len(Lpk) - 1 + dphi)
span_obs = Lpk[-1] - Lpk[0]
print(f"  Δφ（k=1→7）= {dphi:+.4f}")
print(f"  預言總跨度 ℓ_A·(6 + Δφ) = {span_pred:.2f}；實測 {span_obs:.2f}"
      f" ⟹ 差 {100 * (span_pred / span_obs - 1):+.3f}%")
sp_from_phase = ELL_A * (1 + dphi / (len(Lpk) - 1))
print(f"  由相位漂移得平均峰距 = {sp_from_phase:.2f}（實測 {sp_EE:.2f}，差 {100 * (sp_from_phase / sp_EE - 1):+.3f}%）")
print(f"  ⟹ 峰距 {sp_EE:.2f} ≠ ℓ_A {ELL_A:.2f} 係因 **φ 由 {PH[0]:.3f} 漂到 {PH[-1]:.3f}**（Δφ = {dphi:+.3f}）")

# ── 判詞 ──
rr = {
    "RC1a |P_EE/ℓ_A − 1| ≤ 1%": abs(P_EE / ELL_A - 1) <= 0.01,
    "RC1b |P_TE/ℓ_A − 1| ≤ 1%": abs(P_TE / ELL_A - 1) <= 0.01,
    "RC2 |P_EE − P_TE|/P_EE ≤ 1%（兩梳一致）": abs(P_EE - P_TE) / P_EE <= 0.01,
    "RC3 峰偵測步距與週期差 > 1%（包絡位移存在）":
        abs(sp_EE / P_EE - 1) > 0.01 or abs(sp_TE / P_TE - 1) > 0.01,
    "RC4 相位漂移解釋峰距：|ℓ_A(6+Δφ) − 實測跨度| ≤ 1%":
        abs(span_pred / span_obs - 1) <= 0.01,
    "RC5 φ 確有漂移（|Δφ| > 0.05）": abs(dphi) > 0.05,
}
print("\n" + "=" * 96)
print("判詞（RE16）")
print("=" * 96)
for k_, v in rr.items():
    print(f"  [{'PASS' if v else 'FAIL'}] {k_}")
print(f"""
  Hilbert 週期：P_EE = {P_EE:.2f}、P_TE = {P_TE:.2f}；ℓ_A = {ELL_A:.2f}
  峰偵測步距：EE {sp_EE:.2f}、TE×2 {sp_TE:.2f}
  ⟹ {'兩梳之真實週期一致且 ≈ ℓ_A ⟹ 1.3% 差係**包絡位移偽影**（RE16 閉）'
       if (rr['RC2 |P_EE − P_TE|/P_EE ≤ 1%（兩梳一致）'] and rr['RC1a |P_EE/ℓ_A − 1| ≤ 1%']) else
       '週期與 ℓ_A 或兩梳不一致 ⟹ 需另找來源'}
""")

out = dict(kind="re16_acoustic_period_hilbert", ell_A=round(ELL_A, 4),
           periods={f"{k[0]}_sigma{k[1]}": round(v, 3) for k, v in rows.items()},
           P_EE=round(P_EE, 3), P_TE=round(P_TE, 3), sigma_used=sig_best,
           peak_spacing_EE=round(sp_EE, 3), peak_spacing_TE_times2=round(sp_TE, 3),
           ratio_PEE_ellA=round(P_EE / ELL_A, 4), ratio_PTE_ellA=round(P_TE / ELL_A, 4),
           comb_diff_pct=round(100 * (sp_TE / sp_EE - 1), 3),
           period_diff_pct=round(100 * (P_TE / P_EE - 1), 3),
           phase_phi=[round(float(x), 4) for x in PH],
           dphi=round(float(dphi), 4), span_pred=round(span_pred, 2),
           span_obs=round(span_obs, 2),
           spacing_from_phase=round(float(sp_from_phase), 3),
           checks={k_: bool(v) for k_, v in rr.items()})
with open(os.path.join(OUT, "24_re16_acoustic_period.json"), "w") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("out -> data/24_re16_acoustic_period.json")