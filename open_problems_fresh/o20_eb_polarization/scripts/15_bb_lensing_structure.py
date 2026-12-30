#!/usr/bin/env python3
"""
O20-Q: B lensing 峰結構（RE3）
===============================
問題：lensed BB 峰 887 / 1145 有無結構公式？
舊說（本 O 早期）：887 = 44×20 + L₄ = 44×20+7、1145 = 44×26 + 1。

事前判據（防凑數）：
  BB1 峰嘅穩健性：多個平滑尺度下峰位是否穩定（σ = 3..12）
  BB2 峰寬：量 FWHM；若 FWHM ≫ 44（階梯步長）⟹ 峰位本身唔係銳利量，任何「+r」公式無意義
  BB3 同義反覆檢定：任何整數 ℓ 都有**唯一**分解 ℓ = 44n + r（0 ≤ r < 44）
      ⟹ 「ℓ = 44n + r」恆真、零資訊（要 r 有獨立預測才有內容）
  BB4 敏感度：改宇宙學參數（omch2 ±5%、tau ±20%、ombh2 ±5%）重算 BB 峰
      ⟹ 峰位移動若 ≫ 44 ⟹ 峰位唔係結構量
  BB5 候選族命中密度：把「中點 ─ ℓ_E 對中點」「ℓ_E ± 77」「ℓ_E ± 154」等族逐個對 2 個觀測峰
      報命中數 ÷ 族大小；密度高 ⟹ 命中係族之通用行為（§3e）

物理前設：純量擾動下 unlensed BB ≈ 0 ⟹ 所有 BB 皆為**透鏡生成**（二階卷積），
         唔屬 primary 階梯 ⟹ 結構期望應低於 EE。
"""
import json
import os

import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.signal import find_peaks

O20_DIR = "/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh/o20_eb_polarization"
OUT_DIR = os.path.join(O20_DIR, "data")

Nd, L4 = 44, 7
ELL_E = np.array([395, 688, 991, 1300, 1610, 1924, 2238])
BB_OBS = np.array([887.0, 1145.0])

print("=" * 92)
print("O20-Q: B lensing 峰結構（RE3）")
print("=" * 92)

import camb


def spectra(H0=67.36, ombh2=0.02237, omch2=0.1200, tau=0.0544, lmax=2500):
    p = camb.CAMBparams()
    p.set_cosmology(H0=H0, ombh2=ombh2, omch2=omch2, tau=tau)
    p.InitPower.set_params(ns=0.9649, As=2.1e-9)
    p.set_for_lmax(lmax)
    r = camb.get_results(p)
    ln = r.get_cmb_power_spectra(spectra=['total'], CMB_unit='muK')['total'][:lmax + 1, 2]
    rw = r.get_cmb_power_spectra(raw_cl=True)['unlensed_scalar'][:lmax + 1, 2]
    ell = np.arange(lmax + 1)
    rw_dl = rw * ell * (ell + 1) / (2 * np.pi) * 1e12
    return ell, ln, rw_dl


ell, bb_lens, bb_raw = spectra()

print(f"\nunlensed BB: max|D| = {np.abs(bb_raw[50:]).max():.3e} μK²  "
      f"⟹ {'純量下恆零（BB 全由透鏡生成）' if np.abs(bb_raw[50:]).max() < 1e-3 else '非零'}")
print(f"lensed  BB: max = {bb_lens[50:2000].max():.3f} μK²")

# ══════════════════════════════════════════════
# 1. BB1 峰穩健性
# ══════════════════════════════════════════════
print("\n" + "-" * 92)
print("1. BB1：多平滑尺度之 BB 峰（穩健性）")
print("-" * 92)
pk_sets = {}
for sg in (3, 5, 8, 10, 12, 15):
    sm = gaussian_filter1d(bb_lens, sigma=sg)
    p, _ = find_peaks(sm[50:], distance=40, height=0.01)
    pk_sets[sg] = [int(x) for x in (p + 50)]
    print(f"   σ={sg:>2}: {pk_sets[sg]}")
stable = set()
for cand in (set.intersection(*[set(v) for v in pk_sets.values()]) or
             set.union(*[set(v) for v in pk_sets.values()])):
    if all(any(abs(cand - x) <= 5 for x in v) for v in pk_sets.values()):
        stable.add(cand)
stable_idx = sorted(stable)
print(f"\n容差 ±5 下全部 σ 皆出現者（穩健峰）: {stable_idx}")
print(f"  （嚴格整數交集 = {sorted(set.intersection(*[set(v) for v in pk_sets.values()])) or '空（因 1144/1145 隨 σ 移 1）'}）")

# ══════════════════════════════════════════════
# 2. BB2 峰寬（FWHM）
# ══════════════════════════════════════════════
print("\n" + "-" * 92)
print("2. BB2：FWHM（半高全寬）—— 峰位幾銳？")
print("-" * 92)
sm = gaussian_filter1d(bb_lens, sigma=5)
fwhm_rows = []
fmean = float("nan")
for p0 in stable_idx:
    win = 260
    lo, hi = max(0, p0 - win), min(len(ell) - 1, p0 + win)
    seg = sm[lo:hi + 1]
    x = ell[lo:hi + 1]
    ipk = int(np.argmax(seg))
    peak_val = float(seg[ipk])
    base = float(seg.min())
    half = base + 0.5 * (peak_val - base)
    L = ipk
    while L > 0 and seg[L] > half:
        L -= 1
    R = ipk
    while R < len(seg) - 1 and seg[R] > half:
        R += 1
    fw = float(x[R] - x[L])
    fwhm_rows.append(dict(peak=int(p0), fwhm=round(fw, 1), peak_dl=round(peak_val, 4),
                          baseline=round(base, 4)))
    print(f"   峰 ℓ≈{p0:>4}: D_max = {peak_val:.3f} μK², 基線 {base:.3f}, FWHM = {fw:.0f} "
          f"({fw / Nd:.2f} × 44)")

if fwhm_rows:
    fmean = float(np.mean([r["fwhm"] for r in fwhm_rows]))
    print(f"\n平均 FWHM = {fmean:.0f} = {fmean / Nd:.2f} × ℓ_sync ⟹ "
          f"{'峰位鈍（≫44）⟹ 無法定義階梯位置' if fmean > Nd else '峰夠銳'}")

# ══════════════════════════════════════════════
# 3. BB3 同義反覆檢定
# ══════════════════════════════════════════════
print("\n" + "-" * 92)
print("3. BB3：ℓ = 44n + r 之資訊量（同義反覆檢定）")
print("-" * 92)
for l in BB_OBS:
    n, r = divmod(int(l), Nd)
    print(f"   ℓ = {int(l):>4} ⟹ n = {n}, r = {r}。"
          f"但任何整數都有唯一 (n, r) 分解 ⟹ 此式恆真、零資訊")
print("   ⟹ 舊式「887 = 44×20 + L₄」「1145 = 44×26 + 1」若無獨立預測 r，係除法算式，不是結構式。")
# r 有無獨立預測？檢查 r 是否落在任何「已被預測」之殘數集
predicted_residues = {"φ(k) = 22+Δ": sorted(set((ELL_E - Nd * ((ELL_E - ELL_E % Nd) // Nd)).tolist())),
                      "0 (整數階梯)": [0]}
print(f"   實測殘數 r(887) = {divmod(int(BB_OBS[0]), Nd)[1]}、r(1145) = {divmod(int(BB_OBS[1]), Nd)[1]}")
print(f"   EE 峰之殘數 r_E(k) = {[int(x) for x in (ELL_E % Nd)]}（= φ：{sorted(set(int(x) for x in (ELL_E % Nd)))}）")

# ══════════════════════════════════════════════
# 4. BB4 參數敏感度
# ══════════════════════════════════════════════
print("\n" + "-" * 92)
print("4. BB4：宇宙學敏感度（峰位移動 vs 階梯步長 44）")
print("-" * 92)
variants = {
    "fiducial": {},
    "omch2 +5%": dict(omch2=0.1200 * 1.05),
    "omch2 −5%": dict(omch2=0.1200 * 0.95),
    "ombh2 +5%": dict(ombh2=0.02237 * 1.05),
    "ombh2 −5%": dict(ombh2=0.02237 * 0.95),
    "tau +20%": dict(tau=0.0544 * 1.2),
    "tau −20%": dict(tau=0.0544 * 0.8),
}
sens = {}
print(f"{'變體':<12} {'BB 峰（σ=5）':<34} {'與 fiducial 之位移':<24}")
print("-" * 92)
ref = None
for name, kw in variants.items():
    e2, b2, _ = spectra(**kw)
    s2 = gaussian_filter1d(b2, sigma=5)
    p2, _ = find_peaks(s2[50:], distance=40, height=0.01)
    peaks = [int(x) for x in (p2 + 50)]
    sens[name] = peaks
    if ref is None:
        ref = peaks
        print(f"{name:<12} {str(peaks):<34} {'—':<24}")
    else:
        m = min(len(peaks), len(ref))
        dv = [peaks[i] - ref[i] for i in range(m)]
        print(f"{name:<12} {str(peaks):<34} {str(dv):<24}")

shifts = [abs(x) for k, v in sens.items() if k != "fiducial"
          for x in [v[i] - ref[i] for i in range(min(len(v), len(ref)))]]
print(f"\n最大 |位移| = {max(shifts) if shifts else 0} vs 階梯步長 44 ⟹ "
      f"{'位置非結構（敏感度過高）' if shifts and max(shifts) > 44 else '位置穩健'}")

# ══════════════════════════════════════════════
# 5. BB5 候選族命中密度
# ══════════════════════════════════════════════
print("\n" + "-" * 92)
print("5. BB5：候選族命中密度（對 2 個觀測峰，容差 ±10）")
print("-" * 92)
families = {
    "中點 (ℓ_E(j)+ℓ_E(j+1))/2": [float((ELL_E[j] + ELL_E[j + 1]) / 2) for j in range(6)],
    "ℓ_E(j) ± 77": [float(ELL_E[j] + s * 77) for j in range(7) for s in (-1, 1)],
    "ℓ_E(j) ± 154": [float(ELL_E[j] + s * 154) for j in range(7) for s in (-1, 1)],
    "44n + r（r 固定為 7）": [float(Nd * n + 7) for n in range(1, 69)],
    "44n（純階梯）": [float(Nd * n) for n in range(1, 69)],
}
fam_rows = []
TOL_MAIN = 5          # 主判據容差（事前寫死）
for tol in (2, 5, 10):
    print(f"\n  容差 ±{tol}{'（主判據）' if tol == TOL_MAIN else '（robustness）'}:")
    for name, cand in families.items():
        hits = sum(1 for b in BB_OBS if any(abs(b - c) <= tol for c in cand))
        den = hits / (len(cand) * len(BB_OBS))
        if tol == TOL_MAIN:
            fam_rows.append(dict(family=name, n=len(cand), hits=hits,
                                 density=round(den, 4), tol=tol))
        print(f"     {name:<28} 族大小 {len(cand):>3}  命中 {hits}/2  密度 {den:.4f}")

# ══════════════════════════════════════════════
# 6. 判詞
# ══════════════════════════════════════════════
print("\n" + "=" * 92)
print("6. 判詞（BB 判據）")
print("=" * 92)
bbchk = {}
bbchk["BB1"] = len(stable) >= 2
bbchk["BB2"] = bool(fwhm_rows and fmean <= Nd)
bbchk["BB3"] = False                      # 同義反覆 ⟹ 恆真，不可作結構證據
bbchk["BB4"] = bool(shifts and max(shifts) <= Nd)
bbchk["BB5"] = any(r["density"] < 0.01 and r["hits"] == 2 for r in fam_rows)
for k, v in bbchk.items():
    print(f"  [{'PASS' if v else 'FAIL'}] {k}")

print(f"""
判：
  BB1 峰穩健      : {len(stable)} 個穩健峰
  BB2 峰夠銳      : 平均 FWHM {fmean:.0f} = {fmean / Nd:.1f}×44 ⟹ {'鈍' if fmean > Nd else '銳'}
  BB3 44n+r 有內容: 🔴 同義反覆（任何整數唯一分解）
  BB4 位置穩健    : 最大位移 {max(shifts) if shifts else 0}
  BB5 有零密度族命中: {'有' if bbchk['BB5'] else '無'}
""")

out = dict(kind="bb_lensing_structure",
           unlensed_bb_max=float(np.abs(bb_raw[50:]).max()),
           lensed_bb_max=float(bb_lens[50:2000].max()),
           peaks_by_sigma={str(k): v for k, v in pk_sets.items()},
           stable_peaks=sorted(stable),
           fwhm=fwhm_rows,
           sensitivity=sens,
           family_density=fam_rows,
           checks={k: bool(v) for k, v in bbchk.items()})
with open(os.path.join(OUT_DIR, "15_bb_lensing_structure.json"), "w") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("out -> data/15_bb_lensing_structure.json")