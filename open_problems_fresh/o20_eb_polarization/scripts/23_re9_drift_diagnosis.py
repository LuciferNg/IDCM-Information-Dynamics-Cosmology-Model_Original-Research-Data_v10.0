#!/usr/bin/env python3
"""
O20-R: RE9 k 漂移之診斷 —— 相位問題？抑或**間距不匹配累積**？
==============================================================
現況（CR21 修正後）：
  · ±77 lattice 對 CAMB TE 全部極值之相位精度 δ̄ = 6.93（9.0% 格寬）⟹ 相位 OK
  · 但 TE pair 中心 dev 對 k 有系統漂移：ρ = +0.786，p = 0.036（三實作一致）
  · 漂移斜率 ≈ +2.38 / k

本支假設（事前宣告）：漂移 = **間距不匹配累積** ——
  晶格點間距均值 153.62（= 相鄰 ℓ_E±77 之平均）vs CAMB TE 極值實際間距 b_TE。
  若 b_TE > b_lat，則每步累積 (b_TE − b_lat)，pair 中心（2 極值/k）每 k 累積 2(b_TE − b_lat)。

檢定（事前寫死）：
  SA  由 CAMB TE 極值（d = D_ℓ，CR20 後直接）線性擬合得 b_TE ± σ
  SB  由 CAMB EE 峰線性擬合得 b_EE ± σ；另報 ℓ_A/2 = 150.86
  SC  實測漂移斜率 s ± σ（pair 中心 dev vs k 之 OLS）
  SD  候選預言：P1 = 2(b_TE − b_lat)；P2 = 2(b_EE/2 − b_lat)；P3 = (b_EE − 308)
  SE  判：|P − s| ≤ 1σ ⟹ 該候選解釋漂移
  SF  對照：如果漂移係相位（非間距）問題，s 應 ≈ 0 ⟹ 一併報
"""
import json
import math
import os

import numpy as np
from scipy import stats

O20_DIR = "/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh/o20_eb_polarization"
OUT = os.path.join(O20_DIR, "data")

ELL_E = np.array([395, 688, 991, 1300, 1610, 1924, 2238], float)
HALF = 44.0
OFF = 77.0

print("=" * 96)
print("O20-R: RE9 k 漂移診斷 —— 間距不匹配 vs 相位")
print("=" * 96)

import camb

pars = camb.CAMBparams()
pars.set_cosmology(H0=67.36, ombh2=0.02237, omch2=0.1200, tau=0.0544)
pars.InitPower.set_params(ns=0.9649, As=2.1e-9)
pars.set_for_lmax(2500)
res = camb.get_results(pars)
ELL_A = math.pi / (float(res.get_derived_params()["thetastar"]) / 100.0)
cl = res.get_cmb_power_spectra(pars, CMB_unit="muK")["total"]     # 已係 D_ℓ（CR20）
ell = np.arange(cl.shape[0], dtype=float)
d_te, d_ee = cl[:, 3], cl[:, 1]

ext_all = [int(ell[i]) for i in range(50, 2400)
           if (d_te[i] - d_te[i - 1]) * (d_te[i + 1] - d_te[i]) < 0]
LAT = np.sort(np.concatenate([ELL_E - OFF, ELL_E + OFF]))
SP_EXT = float(np.median(np.diff(ext_all)))
ext = np.array([x for x in ext_all if LAT.min() - SP_EXT / 2 <= x <= LAT.max() + SP_EXT / 2], float)
print(f"\n  CAMB TE 極值（計分區內）= {len(ext)} 個：{[int(x) for x in ext]}")

# ── SA：TE 極值間距 ──
j = np.arange(len(ext), dtype=float)
sa = stats.linregress(j, ext)
print("\n" + "-" * 96)
print("SA. TE 極值之線性擬合（ℓ = a + b·j）")
print("-" * 96)
print(f"  b_TE = {sa.slope:.3f} ± {sa.stderr:.3f}；截距 a = {sa.intercept:.1f}")
print(f"  對照：晶格平均間距 b_lat = {float(np.mean(np.diff(LAT))):.3f}；"
      f"ℓ_A/2 = {ELL_A / 2:.3f}；canon 半格 154")
print(f"  ⟹ b_TE − b_lat = {sa.slope - float(np.mean(np.diff(LAT))):+.3f}"
      f"（{(sa.slope - float(np.mean(np.diff(LAT)))) / sa.stderr:+.1f}σ）")

# ── SB：EE 峰間距 ──
pkE = [i for i in range(200, 2400) if d_ee[i] > d_ee[i - 1] and d_ee[i] > d_ee[i + 1]]
L_E = np.array([float(ell[i]) for i in pkE], float)
sb = stats.linregress(np.arange(len(L_E), dtype=float), L_E)
print("\n" + "-" * 96)
print("SB. CAMB EE 峰之線性擬合")
print("-" * 96)
print(f"  EE 峰 = {[round(x, 1) for x in L_E]}")
print(f"  b_EE = {sb.slope:.3f} ± {sb.stderr:.3f}；canon 步 = 308")
print(f"  ⟹ b_EE − 308 = {sb.slope - 308:+.3f}（{(sb.slope - 308) / NUM if False else ''}）".replace("（）", ""))
print(f"  ⟹ b_EE/2 − b_lat = {sb.slope / 2 - float(np.mean(np.diff(LAT))):+.3f}")

# ── SC：實測漂移斜率 ──
pairs = []
for lE in ELL_E:
    lo = [q for q in ext if lE - 100 < q < lE]
    hi = [q for q in ext if lE < q < lE + 100]
    if lo and hi:
        pairs.append((lE, lo[-1], hi[0]))
MID = np.array([(a + b) / 2 - lE for (lE, a, b) in pairs], float)
SEP = np.array([b - a for (lE, a, b) in pairs], float)
K = np.arange(1, len(MID) + 1, dtype=float)
sc = stats.linregress(K, MID)
rho_s, p_s = stats.spearmanr(K, MID)
print("\n" + "-" * 96)
print("SC. 實測漂移（pair 中心 dev vs k）")
print("-" * 96)
print(f"  pairs = {pairs}")
print(f"  mid dev = {[round(float(x), 1) for x in MID]}；sep = {[int(x) for x in SEP]}")
print(f"  OLS 斜率 s = {sc.slope:+.3f} ± {sc.stderr:.3f}（p = {sc.pvalue:.3f}）；"
      f"Spearman ρ = {rho_s:+.3f}，p = {p_s:.3f}")
print(f"  sep 均值 = {SEP.mean():.2f} ± {SEP.std(ddof=1) / np.sqrt(len(SEP)):.2f}"
      f"（預言 154，偏 {100 * (SEP.mean() / 154 - 1):+.2f}%）")

# ── SD：候選預言 ──
b_lat = float(np.mean(np.diff(LAT)))
cands = {
    "PR1 = 2(b_TE − b_lat)": 2 * (sa.slope - b_lat),
    "PR2 = 2(b_EE/2 − b_lat)": 2 * (sb.slope / 2 - b_lat),
    "PR3 = b_EE − 308": sb.slope - 308,
    "PR4 = 0（相位解釋）": 0.0,
    "PR5 = (ℓ_A − 308)·1": ELL_A - 308,
}
print("\n" + "-" * 96)
print("SD. 候選預言 vs 實測斜率")
print("-" * 96)
s, ss = sc.slope, sc.stderr
for k_, v in cands.items():
    z = (v - s) / ss if ss > 0 else float("nan")
    print(f"  {k_:<28} = {v:+8.3f}   ⟹ (P − s)/σ_s = {z:+7.1f}  "
          f"{'✅ 相容' if abs(z) <= 1 else '🔴'}")

best = {k_: abs((v - s) / ss) for k_, v in cands.items()}
win = [k_ for k_, z in best.items() if z <= 1.0]

# ── SE/SF ──
rr = {
    "SA TE 間距 b_TE > b_lat（> 1σ）": (sa.slope - b_lat) / sa.stderr > 1.0,
    "SC 漂移斜率顯著（p < 0.05）": sc.pvalue < 0.05,
    "SE 至少一候選與實測斜率相容（≤1σ）": len(win) > 0,
    "SF 相位解釋（P4 = 0）被 1σ 排除": abs((0.0 - s) / ss) > 1.0,
}
print("\n" + "=" * 96)
print("判詞（RE9 漂移診斷）")
print("=" * 96)
for k_, v in rr.items():
    print(f"  [{'PASS' if v else 'FAIL'}] {k_}")
print(f"""
  b_TE = {sa.slope:.3f} ± {sa.stderr:.3f}；b_lat = {b_lat:.3f}；ℓ_A/2 = {ELL_A / 2:.3f}
  實測斜率 s = {s:+.3f} ± {ss:.3f}
  相容候選 = {win if win else '∅'}
  ⟹ {'漂移可由**間距不匹配**解釋：' + ', '.join(win) if win else '無候選可解釋 ⟹ 漂移來源仍未定'}
  ⟹ 相位解釋（P4 = 0）{'被排除' if abs((0.0 - s) / ss) > 1.0 else '未被排除'}
""")

out = dict(kind="re9_drift_diagnosis", ell_A=round(ELL_A, 4),
           te_extrema=[int(x) for x in ext], n_extrema=len(ext),
           b_te=round(float(sa.slope), 3), b_te_err=round(float(sa.stderr), 3),
           b_ee=round(float(sb.slope), 3), b_ee_err=round(float(sb.stderr), 3),
           b_lat=round(b_lat, 3), b_lat_half_ellA=round(ELL_A / 2, 3),
           ee_peaks=[round(float(x), 1) for x in L_E],
           pairs=pairs, mid_dev=[round(float(x), 2) for x in MID],
           sep=[int(x) for x in SEP], sep_mean=round(float(SEP.mean()), 2),
           drift_slope=round(s, 3), drift_slope_err=round(ss, 3),
           drift_p=round(float(sc.pvalue), 4), spearman=round(float(rho_s), 3),
           candidates={k_: round(float(v), 3) for k_, v in cands.items()},
           compatible=win, checks={k_: bool(v) for k_, v in rr.items()})
with open(os.path.join(OUT, "23_re9_drift_diagnosis.json"), "w") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("out -> data/23_re9_drift_diagnosis.json")