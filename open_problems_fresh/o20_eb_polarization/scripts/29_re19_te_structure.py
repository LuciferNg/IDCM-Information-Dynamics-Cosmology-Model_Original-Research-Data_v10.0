#!/usr/bin/env python3
"""
O20-R: RE19 —— TE 殘差之 k-結構模型：漂移係咪「同號」漂移（offset drift）
================================================================================
背景：`24_re18_discrimination.md` 判 RE18 = 物理（±77 只係近似律），殘差 RMS 10–13；
      `20_re9_drift_diagnosis.md` 曾對 EE 得 s = +2.679 ± 1.171（斜率的雛形）。
      本支把 TE 之 11 個位置殘差以 **4 支獨立譜** 合併後，直接擬合 k-結構。

⚠️ 獨立性：ACT b20 與 ACT b50 係**同一數據**之兩種分箱 ⟹ 只取 b50（σ 較小），b20 僅作交叉核。
合併譜：ACT_DR6_b50、SPT-3G_D1、SPTpol、Planck_binned（4 支，sky patch 互異）

模型（每位置 (k, side) 之殘差 dev = 觀測 − 預言，預言 = ℓ_E ∓ 77）：
  M0 常數：            dev = a
  M1 線性漂移：        dev = a + s·(k − k̄)
  M2 側別：            dev = a + b·[hi]
  M3 線性漂移＋側別：  dev = a + s·(k − k̄) + b·[hi]
  M4 線性漂移＋側別交互：dev = a + s·(k − k̄) + b·[hi] + c·[hi]·(k − k̄)
判準（事前寫死）：
  YA M1 之 χ²/dof ≤ 3（線性漂移足以解釋殘差）
  YB M1 之 s 與 `20` 之 s_EE = +2.679 ± 1.171 相容（|z| ≤ 2）
  YC M1 之截距 a：77 與 75.43 只有一個 |z| ≤ 2（可判別）
  YD M2／M3 之側別係數不顯著（|b| ≤ 2σ_b）⟹ 係「偏移漂移」而非「分離漂移」
"""
import json
import math
import os

import numpy as np

O20_DIR = "/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh/o20_eb_polarization"
RAW = os.path.join(O20_DIR, "data", "raw")
MULTI = os.path.join(RAW, "TE_data_2026feb.dat")
B20 = os.path.join(RAW, "act_b20", "binning_20", "combined", "fg_subtracted_TE.dat")
OUT = os.path.join(O20_DIR, "data")

ELL_E = {2: 688, 3: 991, 4: 1300, 5: 1610, 6: 1924, 7: 2238}
OFF = 77.0
S_EE = 2.679
S_EE_SIG = 1.171

print("=" * 100)
print("O20-R: RE19 —— TE 殘差之 k-結構（4 支獨立譜合併）")
print("=" * 100)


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


def load_b20():
    a = []
    for line in open(B20):
        if line.startswith("#") or not line.strip():
            continue
        p = line.split()
        if len(p) >= 3:
            a.append((float(p[0]), float(p[1]), float(p[2])))
    a = np.array(a)
    return a[:, 0], a[:, 1], a[:, 2]


def dev_at(x, y, s, target):
    o = np.argsort(np.abs(x - target))
    if len(o) < 5 or abs(x[o[4]] - target) > 3.2 * float(np.median(np.diff(x))):
        return None
    idx = np.sort(o[:5])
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
    return float(lv), sig


spectra = {}
for nm, key in (("ACT_DR6_b50", "ACT_DR6_2025"), ("SPT3G_D1", "SPT-3G_D1_2025"),
                ("SPTpol", "SPTpol_2017"), ("Planck_binned", "Planck_2018 binned")):
    spectra[nm] = load_multi(key)
spectra_b20 = load_b20()

print(f"\n合併用 4 支獨立譜：{list(spectra)}（ACT b20 只作交叉核，因與 b50 同數據）")

per_spec = {}
for nm, (sx, sy, ss) in spectra.items():
    per_spec[nm] = {}
    for k in ELL_E:
        for side, pred in (("lo", ELL_E[k] - OFF), ("hi", ELL_E[k] + OFF)):
            r = dev_at(sx, sy, ss, pred)
            if r is None:
                continue
            v, sg = r
            d = (ELL_E[k] - v) if side == "lo" else (v - ELL_E[k])
            per_spec[nm][(k, side)] = (d, sg)

# ── 每位置合併（1/σ² 加權，譜間一致度一併報）──
pos = sorted(set().union(*[set(v) for v in per_spec.values()]))
comb = []
print(f"\n  {'(k,側)':<9} {'n譜':>4} {'d_合併':>9} {'σ':>7} {'譜間 χ²/dof':>11}")
print("  " + "-" * 48)
for kk in pos:
    ds = [(per_spec[nm][kk][0], per_spec[nm][kk][1]) for nm in spectra if kk in per_spec[nm]]
    if len(ds) < 2:
        continue
    num = sum(d / s ** 2 for d, s in ds)
    den = sum(1.0 / s ** 2 for d, s in ds)
    dc = num / den
    sc = 1.0 / math.sqrt(den)
    chi2 = sum(((d - dc) / s) ** 2 for d, s in ds) / (len(ds) - 1)
    comb.append((kk[0], kk[1], dc, sc, chi2))
    print(f"  k={kk[0]}{kk[1]:<5} {len(ds):>4} {dc:>9.2f} {sc:>7.3f} {chi2:>11.2f}")

kbar = float(np.mean([c[0] for c in comb]))
print(f"\n  位置數 = {len(comb)}；k̄ = {kbar:.2f}")

# ── 譜間散度膨脹（CR30）：σ_i → σ_i × √max(1, χ²_譜間/dof) ──
print("\n" + "-" * 100)
print("CR30 —— 譜間散度膨脹（σ_stat 唔係絕對誤差）")
print("-" * 100)
_inf = [c[4] for c in comb]
print(f"  譜間 χ²/dof：{['%.2f' % x for x in _inf]}")
print(f"  中位 {float(np.median(_inf)):.2f}、均值 {float(np.mean(_inf)):.2f}、最大 {max(_inf):.2f}")
comb_inf = [(c[0], c[1], c[2], c[3] * math.sqrt(max(1.0, c[4]))) for c in comb]
print("  膨脹後 σ：", ["%.2f" % c[3] for c in comb_inf])

# ── WLS 擬合 ──
def wls(X, y, s):
    W = np.diag(1.0 / s ** 2)
    A = np.asarray(X, float)
    cov = np.linalg.inv(A.T @ W @ A)
    b = cov @ (A.T @ W @ y)
    chi2 = float(np.sum(((y - A @ b) / s) ** 2))
    dof = len(y) - A.shape[1]
    return b, cov, chi2, dof


k = np.array([c[0] for c in comb], float)
hi = np.array([1.0 if c[1] == "hi" else 0.0 for c in comb])
y = np.array([c[2] for c in comb], float)
sy = np.array([c[3] for c in comb], float)
dk = k - kbar

models = {}
models["M0_常數"] = wls(np.vstack([np.ones_like(k)]).T, y, sy)
models["M1_線性漂移"] = wls(np.vstack([np.ones_like(k), dk]).T, y, sy)
models["M2_側別"] = wls(np.vstack([np.ones_like(k), hi]).T, y, sy)
models["M3_漂移+側別"] = wls(np.vstack([np.ones_like(k), dk, hi]).T, y, sy)
models["M4_漂移+側別+交互"] = wls(np.vstack([np.ones_like(k), dk, hi, hi * dk]).T, y, sy)

print("\n" + "-" * 100)
print("模型比較（WLS；y = 殘差 dev，權 1/σ²）")
print("-" * 100)
print(f"  {'模型':<22} {'χ²':>8} {'dof':>4} {'χ²/dof':>7} {'參數'}")
for nm, (b, cov, chi2, dof) in models.items():
    print(f"  {nm:<22} {chi2:>8.2f} {dof:>4} {chi2 / dof:>7.2f} {np.round(b, 3).tolist()}")

b1, cov1, chi1, dof1 = models["M1_線性漂移"]
a1, s1 = b1[0], b1[1]
sa1, ss1 = math.sqrt(cov1[0, 0]), math.sqrt(cov1[1, 1])
print(f"\n  M1：a = {a1:.3f} ± {sa1:.3f} ；s = {s1:+.3f} ± {ss1:.3f}")
print(f"      a 對 77：z = {(a1 - 77) / sa1:+.2f}σ ；對 75.43：z = {(a1 - 75.43) / sa1:+.2f}σ")
print(f"      s 對 `20` 之 +2.679：z = {(s1 - S_EE) / math.hypot(ss1, S_EE_SIG):+.2f}σ")

b2, cov2, chi2_, dof2 = models["M2_側別"]
b3, cov3, chi3_, dof3 = models["M3_漂移+側別"]
sb2, sb3 = math.sqrt(cov2[1, 1]), math.sqrt(cov3[2, 2])
print(f"\n  側別係數：M2 b = {b2[1]:+.3f} ± {sb2:.3f}（{b2[1] / sb2:+.2f}σ）；"
      f"M3 b = {b3[2]:+.3f} ± {sb3:.3f}（{b3[2] / sb3:+.2f}σ）")

# ── 膨脹版模型比較 ──
sy_i = np.array([c[3] for c in comb_inf], float)
models_i = {}
models_i["M0_常數"] = wls(np.vstack([np.ones_like(k)]).T, y, sy_i)
models_i["M1_線性漂移"] = wls(np.vstack([np.ones_like(k), dk]).T, y, sy_i)
models_i["M2_側別"] = wls(np.vstack([np.ones_like(k), hi]).T, y, sy_i)
models_i["M3_漂移+側別"] = wls(np.vstack([np.ones_like(k), dk, hi]).T, y, sy_i)
models_i["M4_漂移+側別+交互"] = wls(np.vstack([np.ones_like(k), dk, hi, hi * dk]).T, y, sy_i)
print("\n" + "-" * 100)
print("膨脹版模型比較（σ × √χ²_譜間）")
print("-" * 100)
print(f"  {'模型':<22} {'χ²':>8} {'dof':>4} {'χ²/dof':>7} {'參數'}")
for nm, (b, cov, chi2, dof) in models_i.items():
    print(f"  {nm:<22} {chi2:>8.2f} {dof:>4} {chi2 / dof:>7.2f} {np.round(b, 3).tolist()}")
bi1, covi1, chii1, dofi1 = models_i["M1_線性漂移"]
ai1, si1 = bi1[0], bi1[1]
sai1, ssi1 = math.sqrt(covi1[0, 0]), math.sqrt(covi1[1, 1])
print(f"\n  膨脹 M1：a = {ai1:.3f} ± {sai1:.3f} ；s = {si1:+.3f} ± {ssi1:.3f}")
print(f"      a 對 77：z = {(ai1 - 77) / sai1:+.2f}σ ；對 75.43：z = {(ai1 - 75.43) / sai1:+.2f}σ")
bi3, covi3, _, _ = models_i["M3_漂移+側別"]
sbi3 = math.sqrt(covi3[2, 2])
print(f"      M3 側別 b = {bi3[2]:+.3f} ± {sbi3:.3f}（{bi3[2] / sbi3:+.2f}σ）")

# ── 交叉核：ACT b20 同模型 ──
b20 = {}
for kk in pos:
    r = dev_at(*spectra_b20, (ELL_E[kk[0]] - OFF) if kk[1] == "lo" else (ELL_E[kk[0]] + OFF))
    if r is None:
        continue
    v, sg = r
    b20[kk] = ((ELL_E[kk[0]] - v) if kk[1] == "lo" else (v - ELL_E[kk[0]]), sg)
if len(b20) >= 6:
    kk2 = np.array([p[0] for p in b20], float)
    hi2 = np.array([1.0 if p[1] == "hi" else 0.0 for p in b20])
    y2 = np.array([v[0] for v in b20.values()], float)
    s2 = np.array([v[1] for v in b20.values()], float)
    b2_, cov2_, chi2b, dofb = wls(np.vstack([np.ones_like(kk2), kk2 - kbar]).T, y2, s2)
    print(f"\n  交叉核（ACT b20，{len(b20)} 位置）：a = {b2_[0]:.3f} ± {math.sqrt(cov2_[0,0]):.3f}，"
          f"s = {b2_[1]:+.3f} ± {math.sqrt(cov2_[1,1]):.3f}，χ²/dof = {chi2b / dofb:.2f}")

# ── 判詞 ──
rr = {
    "YZ 譜間散度顯著（中位 χ²_譜間/dof > 2）⟹ σ_stat 非絕對誤差": float(np.median(_inf)) > 2.0,
    "YA 膨脹版 M1 之 χ²/dof ≤ 3（線性漂移解釋殘差）": chii1 / dofi1 <= 3.0,
    "YB 膨脹版 s 與 s_EE = +2.679 相容（|z| ≤ 2）":
        abs((si1 - S_EE) / math.hypot(ssi1, S_EE_SIG)) <= 2.0,
    "YC 膨脹版截距 a 可判別 77 vs 75.43（只有一個 |z| ≤ 2）":
        (abs((ai1 - 77) / sai1) <= 2) != (abs((ai1 - 75.43) / sai1) <= 2),
    "YD 膨脹版側別不顯著（M3 |b| ≤ 2σ_b）": abs(bi3[2] / sbi3) <= 2.0,
}
print("\n" + "=" * 100)
print("判詞（RE19）")
print("=" * 100)
for k_, v in rr.items():
    print(f"  [{'PASS' if v else 'FAIL'}] {k_}")
print(f"""
  M0 χ²/dof = {models['M0_常數'][2] / models['M0_常數'][3]:.2f}
  M1 χ²/dof = {chi1 / dof1:.2f}（a = {a1:.3f} ± {sa1:.3f}，s = {s1:+.3f} ± {ss1:.3f}）
  M4 χ²/dof = {models['M4_漂移+側別+交互'][2] / models['M4_漂移+側別+交互'][3]:.2f}
  ⟹ {'線性漂移足以解釋殘差 ⟹ RE19：TE 殘差 = offset drift（同號）' if rr['YA 膨脹版 M1 之 χ²/dof ≤ 3（線性漂移解釋殘差）'] else '線性漂移未能解釋 ⟹ 殘差有更高階結構'}
  ⟹ RE17（77 vs 75.43）：膨脹版截距 a 之判別 {'成立' if rr['YC 膨脹版截距 a 可判別 77 vs 75.43（只有一個 |z| ≤ 2）'] else '仍不成立'}（σ_a = {sai1:.3f}）
""")

out = dict(kind="re19_te_residual_structure",
           spectra_used=list(spectra.keys()), n_positions=len(comb),
           combined=[[c[0], c[1], round(c[2], 3), round(c[3], 3)] for c in comb],
           kbar=round(kbar, 3),
           models={nm: dict(chi2=round(v[2], 3), dof=v[3],
                            chi2_over_dof=round(v[2] / v[3], 3),
                            params=[round(float(x), 4) for x in v[0]])
                   for nm, v in models.items()},
           m1=dict(a=round(float(a1), 3), sa=round(sa1, 3),
                   s=round(float(s1), 3), ss=round(ss1, 3),
                   z77=round((a1 - 77) / sa1, 2), z_a4=round((a1 - 75.43) / sa1, 2),
                   zs_vs_see=round((s1 - S_EE) / math.hypot(ss1, S_EE_SIG), 2)),
           side_effect=dict(m2_b=round(float(b2[1]), 3), m2_sb=round(sb2, 3),
                            m3_b=round(float(b3[2]), 3), m3_sb=round(sb3, 3)),
           spectral_dispersion=[round(x, 2) for x in _inf],
           spectral_dispersion_median=round(float(np.median(_inf)), 2),
           combined_inflated=[[c[0], c[1], round(c[2], 3), round(c[3], 3)] for c in comb_inf],
           models_inflated={nm: dict(chi2=round(v[2], 3), dof=v[3],
                                     chi2_over_dof=round(v[2] / v[3], 3),
                                     params=[round(float(x), 4) for x in v[0]])
                            for nm, v in models_i.items()},
           m1_inflated=dict(a=round(float(ai1), 3), sa=round(sai1, 3),
                            s=round(float(si1), 3), ss=round(ssi1, 3),
                            z77=round((ai1 - 77) / sai1, 2),
                            z_a4=round((ai1 - 75.43) / sai1, 2)),
           checks={k_: bool(v) for k_, v in rr.items()})
with open(os.path.join(OUT, "29_re19_te_structure.json"), "w") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("out -> data/29_re19_te_structure.json")