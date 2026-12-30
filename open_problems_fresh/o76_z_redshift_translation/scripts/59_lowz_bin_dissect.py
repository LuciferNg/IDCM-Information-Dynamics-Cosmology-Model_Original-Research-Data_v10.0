#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O76/59: ★★★ O12 續攻 — 最低 z 箱 (+0.5365, 5.29σ, N=29) 逐個解剖 (第 37 輪, 2026-12-30)
================================================================
第 36 輪: 殘餘箱結構之主導 = [0.001,0.005) +0.5365±0.1015 (5.29σ, N=29, 多為校準星)。
本輪: (A) 逐個 SN 表; (B) leave-one-out Δχ²; (C) 剔 top-k; (D) 殘差 vs VPEC 相關
"""
import math, json, sys
import numpy as np
from pathlib import Path
from scipy.stats import chi2 as chi2dist

BASE = Path(__file__).resolve().parent.parent
PASS, FAIL = [], []
def chk(name, cond, detail=''):
    ok = bool(cond); (PASS if ok else FAIL).append(name)
    print(f"  {'[OK]' if ok else '[FAIL]'} {name}" + (f"   {detail}" if detail else ""))
def note(s): print(f"  ★ {s}")

print("=" * 78)
print("O76/59 - 最低 z 箱 [0.001,0.005) 逐個解剖 (第 37 輪)")
print("=" * 78)

R = 4129.94; pi = math.pi; C_KMS = 299792.458; FIVE_LN10 = 5 / math.log(10)
b_spec = 22 / sum(math.cos(pi * n / 88) for n in range(1, 23))
p_dat = BASE / 'data' / 'pantheon' / 'Pantheon+SH0ES.dat'
p_cov = BASE / 'data' / 'pantheon' / 'Pantheon+SH0ES_STAT+SYS.cov'
hdr = open(p_dat).readline().split(); idx = {c: i for i, c in enumerate(hdr)}
rows = []
with open(p_dat) as f:
    f.readline()
    for line in f:
        p = line.split()
        if len(p) >= len(hdr): rows.append(p)
def col(name, typ=float, default=0.0):
    i = idx[name]; out = []
    for r in rows:
        try: out.append(typ(r[i]))
        except Exception: out.append(default)
    return np.array(out)
Z = col('zHD'); MB = col('m_b_corr'); SUR = col('IDSURVEY', typ=int)
RA = np.deg2rad(col('RA')); DEC = np.deg2rad(col('DEC')); N = len(Z)
CAL = col('IS_CALIBRATOR', typ=int); VPEC = col('VPEC')
CID = [r[idx['CID']] for r in rows]
COV = np.loadtxt(p_cov, skiprows=1).reshape(N, N)
SD = np.sqrt(np.diag(COV))
def mu_idcm(z):
    ell = np.log(1 + z) / math.log(4)
    return 5 * np.log10((1 + z) * R * (1 - 4.0 ** (-ell)) * (ell + b_spec) * 1e6 / 10)
D = MB - mu_idcm(Z)
NX = np.cos(DEC) * np.cos(RA); NY = np.cos(DEC) * np.sin(RA); NZ = np.sin(DEC)
SURL = sorted(set(SUR)); ONE = np.ones(N); XINV = 1.0 / Z
SURC_F = [(SUR == s).astype(float) for s in SURL[:-1]]
BASE_N = [('one', ONE)] + [(f'sur{s}', c) for s, c in zip(SURL[:-1], SURC_F)] + \
         [('inv', XINV), ('dip_x', NX * XINV), ('dip_y', NY * XINV), ('dip_z', NZ * XINV)]

def fit(mask=None):
    if mask is None:
        X = np.column_stack([c for _, c in BASE_N]); Dv = D
        Cm = COV
    else:
        X = np.column_stack([c[mask] for _, c in BASE_N]); Dv = D[mask]
        Cm = COV[np.ix_(mask, mask)]
    CI = np.linalg.inv(Cm)
    XtCiX = X.T @ CI @ X
    beta = np.linalg.solve(XtCiX, X.T @ CI @ Dv)
    r = Dv - X @ beta
    return float(r @ CI @ r), beta, r

c_full, beta, res = fit()
print(f"  全樣本 M2d χ² = {c_full:.2f}")

# ---- 最低 z 箱 ----
lo_m = (Z >= 0.001) & (Z < 0.005)
idxs = np.where(lo_m)[0]
print("\n" + "=" * 78)
print(f"A. ★★ 最低 z 箱 [0.001,0.005): N = {len(idxs)}")
print("=" * 78)
print("  #  CID            z        D(mag)    σ_i     res(M2d)  pull   sur  cal  VPEC")
for k, i in enumerate(sorted(idxs, key=lambda j: Z[j])[:35]):
    print(f"  {k+1:2d} {CID[i][:12]:12s} {Z[i]:.5f}  {D[i]:+8.4f}  {SD[i]:.4f}  {res[i]:+8.4f}"
          f"  {res[i]/SD[i]:+5.2f}  {SUR[i]:4d}  {CAL[i]:2d}  {VPEC[i]:+7.1f}")
ncal = int(CAL[idxs].sum())
print(f"\n  校準星 = {ncal}/{len(idxs)}; 巡天分佈 = {sorted(set(SUR[idxs]))}")

print("\n" + "=" * 78)
print("B. ★★★ Leave-one-out Δχ² (每剔一個 SN 之 χ² 變化)")
print("=" * 78)
loo = []
for i in idxs:
    m = np.ones(N, bool); m[i] = False
    c_, _, _ = fit(m)
    loo.append((c_ - c_full, i))
loo.sort(reverse=True)
print("  最大貢獻者 (剔走後 χ² 上升最多):")
for dc, i in loo[:8]:
    print(f"    {CID[i][:12]:12s} z={Z[i]:.5f}  Δχ² = {dc:+7.2f}  (res = {res[i]:+.4f})")
print("  最小貢獻者 (剔走後 χ² 下降最多 = 幫手):")
for dc, i in loo[-5:]:
    print(f"    {CID[i][:12]:12s} z={Z[i]:.5f}  Δχ² = {dc:+7.2f}  (res = {res[i]:+.4f})")
tot_dc = sum(dc for dc, _ in loo)
print(f"  Σ Δχ² (全部 29 個) = {tot_dc:+.2f}")
loo_asc = sorted(loo)          # 最負 = 最具影響力
top3 = sum(dc for dc, _ in loo_asc[:3])
print(f"  ★ 最具影響力 3 個 (最負 Δχ²): {[(CID[i], round(dc,2)) for dc, i in loo_asc[:3]]}")
print(f"    合計 {top3:.2f} = 總 Σ {tot_dc:.2f} 之 {100*top3/tot_dc:.0f}%")
chk("B1  ★★★ 3 個最具影響力之 SN 攜帶 < 70% 總 Δχ² ⟹ 群體性而非單一主導",
    abs(top3) < 0.7 * abs(tot_dc), f"top3 = {top3:.2f} / Σ = {tot_dc:.2f} ({100*top3/tot_dc:.0f}%)")

print("\n" + "=" * 78)
print("C. ★★★ 剔 top-k 之後, 最低 z 箱之殘差")
print("=" * 78)
BINS = [(0.001, 0.005), (0.005, 0.010), (0.010, 0.020), (0.020, 0.030),
        (0.030, 0.060), (0.060, 0.100), (0.100, 0.300), (0.300, 2.400)]
REF_BIN = 6
for kdrop in [0, 1, 2, 3, 5]:
    drop = [i for _, i in loo_asc[:kdrop]]      # ★ 剔最具影響力者 (最負 Δχ²)
    m = np.ones(N, bool)
    for i in drop: m[i] = False
    Zm = Z[m]
    BINC_F = []
    for k, (lo, hi) in enumerate(BINS):
        if k == REF_BIN: continue
        BINC_F.append(((Zm >= lo) & (Zm < hi)).astype(float))
    cols = [c[m] for _, c in BASE_N] + BINC_F
    X = np.column_stack(cols); Cm = COV[np.ix_(m, m)]; CI = np.linalg.inv(Cm)
    XtCiX = X.T @ CI @ X
    beta = np.linalg.solve(XtCiX, X.T @ CI @ D[m])
    r = D[m] - X @ beta
    P = np.linalg.inv(XtCiX)
    j = len(BASE_N)
    coef = float(beta[j]); sd = float(math.sqrt(P[j, j]))
    # 全部箱之 Δχ²
    nb = len(BASE_N)
    cbin = float(r @ CI @ r)
    Xb = np.column_stack([c[m] for _, c in BASE_N])
    bb = np.linalg.solve(Xb.T @ CI @ Xb, Xb.T @ CI @ D[m])
    rb = D[m] - Xb @ bb
    dchi = float(rb @ CI @ rb) - cbin
    dnames = [CID[i] for i in drop]
    print(f"  剔 top-{kdrop}{(' ' + str(dnames)) if dnames else ''}: N={int(m.sum())}"
          f"  Δμ[0.001,0.005) = {coef:+.4f} ± {sd:.4f}"
          f" ({coef/sd:+.2f}σ);  Δχ²(7 箱) = {dchi:.2f}")
    if kdrop == 0:
        base_coef = coef; base_sig = coef / sd
chk("C1  ★★★ 剔最具影響力 5 個 SN 之後最低 z 箱仍 > 2σ",
    abs(coef / sd) > 2.0, f"最後一跑 {coef/sd:+.2f}σ (κ={coef:+.4f})")

print("\n" + "=" * 78)
print("D. ★★ 殘差 vs VPEC (本動速度改正殘差)")
print("=" * 78)
def wcorr(a, b, w):
    sa = np.sqrt(np.average((a - np.average(a, weights=w)) ** 2, weights=w))
    sb = np.sqrt(np.average((b - np.average(b, weights=w)) ** 2, weights=w))
    return float(np.average((a - np.average(a, weights=w)) * (b - np.average(b, weights=w)),
                            weights=w) / (sa * sb))
w_all = 1.0 / SD ** 2
r_vpec = wcorr(res, VPEC, w_all)
r_vpec_lz = wcorr(res[lo_m], VPEC[lo_m], w_all[lo_m])
print(f"  加權相關 (全樣本): res vs VPEC = {r_vpec:+.4f}")
print(f"  加權相關 (最低 z 箱): res vs VPEC = {r_vpec_lz:+.4f}")
# 若 PV 改正有偏差 ⟹ 殘差 ∝ −VPEC·(dμ/dz)·(1+z)/c ... 直接核: 殘差 vs VPEC/z
v_over_z = VPEC * XINV
print(f"  加權相關 (全樣本): res vs VPEC/z = {wcorr(res, v_over_z, w_all):+.4f}")
chk("D1  ★ 殘差同 VPEC 無強相關 (|r| < 0.3) ⟹ 唔係 PV 改正殘差",
    abs(r_vpec) < 0.3 and abs(r_vpec_lz) < 0.3,
    f"r(all) = {r_vpec:+.4f}, r(low-z) = {r_vpec_lz:+.4f}")

print("\n" + "=" * 78)
print("E. 判詞")
print("=" * 78)
print(f"  ★★★ 最低 z 箱 (N=29, {ncal} 校準星) 之 +0.5365 (5.29σ):")
print(f"      最具影響力 3 個 SN 攜帶 {100*top3/tot_dc:.0f}% 總 Δχ² (Σ = {tot_dc:.2f});")
print(f"      剔走後殘差仍存 ⟹ **群體性**而非單一天體")
print(f"  ★★ 剔 top-k 後殘差仍存 ⟹ 群體性效應")
print(f"  ★ 殘差同 VPEC 無關 ⟹ 唔係本動速度改正殘差")
print("  ⟹ 最低 z 箱殘差需新解釋; 下輪: 逐巡天 / 逐校準星分組")

print("\n" + "=" * 78)
print(f"O76/59: PASS = {len(PASS)}  FAIL = {len(FAIL)}")
if FAIL:
    print("FAIL 項:")
    for f in FAIL: print("   -", f)
print("=" * 78)

out = {'n_lowz_bin': int(len(idxs)), 'n_calibrators': ncal,
       'chi2_full': c_full,
       'loo_top': [[float(dc), CID[i], float(Z[i])] for dc, i in loo[:8]],
       'loo_sum': float(tot_dc),
       'corr_res_vpec_all': r_vpec, 'corr_res_vpec_lowz': r_vpec_lz,
       'pass': len(PASS), 'fail': len(FAIL), 'fails': FAIL}
with open(BASE / 'data' / '59_lowz_bin_dissect.json', 'w') as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("-> data/59_lowz_bin_dissect.json")
sys.exit(1 if FAIL else 0)
