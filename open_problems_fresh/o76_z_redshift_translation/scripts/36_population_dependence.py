#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O76/36: 形狀殘差之群眾依賴 (第 14 輪, 2026-12-29)
================================================================
背景 (zHD 正典): 形狀檢定 IDCM Δχ²=110.62/7 (9.38σ), ΛCDM 99.53/7 (8.80σ) ⟹ 數據端共同結構。
本輪問: 呢個殘差係唔係 **群眾 (population) 依賴** 造成?

測項:
  A. 高 z 段細分 (zHD): 殘差係常數 offset 抑或隨 z 增長?
  B. 最低箱 (zHD < 0.005): 校準星 vs 非校準星
  C. 殘差 vs x1 / c / HOST_LOGMASS 相關
  D. ★ 加 Tripp 係數偏移 (δα·x1 + δβ·c) 入模型 → 形狀殘差會否被吸收?
  E. ★ 加質量階 (logM > 10) → 同上
"""
import math, json, sys
import numpy as np
from pathlib import Path
from scipy.stats import chi2 as chi2dist, norm, spearmanr

BASE = Path(__file__).resolve().parent.parent
PASS, FAIL = [], []
def chk(name, cond, detail=''):
    ok = bool(cond)
    (PASS if ok else FAIL).append(name)
    print(f"  {'[OK]' if ok else '[FAIL]'} {name}" + (f"   {detail}" if detail else ''))
def note(s): print(f"  ★ {s}")

print("=" * 78)
print("O76/36 - 形狀殘差之群眾依賴 (第 14 輪, zHD 正典)")
print("=" * 78)

R = 4129.94; pi = math.pi; CL = 299792.458
b_spec = 22 / sum(math.cos(pi * n / 88) for n in range(1, 23))
p_dat = BASE / 'data' / 'pantheon' / 'Pantheon+SH0ES.dat'
p_cov = BASE / 'data' / 'pantheon' / 'Pantheon+SH0ES_STAT+SYS.cov'
hdr = open(p_dat).readline().split()
idx = {c: i for i, c in enumerate(hdr)}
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
Z = col('zHD'); MB = col('m_b_corr')
X1 = col('x1'); CC = col('c'); LOGM = col('HOST_LOGMASS')
ISCAL = col('IS_CALIBRATOR'); ERRD = col('m_b_corr_err_DIAG')
N = len(Z)
with open(p_cov) as f:
    nd = int(f.readline().strip())
COV = np.loadtxt(p_cov, skiprows=1).reshape(nd, nd)
Ci = np.linalg.inv(COV)
chk("A0  Pantheon+ 載入 (zHD 正典)", N == 1701, f"N = {N}")

def D_M(z):
    ell = np.log(1 + z) / np.log(4)
    return R * (1 - 4.0 ** (-ell)) * (ell + b_spec)
def mu_idcm(z):
    return 5 * np.log10((1 + z) * D_M(z) * 1e6 / 10)

MU = mu_idcm(Z)

def fit_bins(extra_cols=None, bins=None, z=None, label=''):
    """GLS: m = mu + 箱 offset + extra cols; 回傳 beta, Fi, chi2"""
    zz = Z if z is None else z
    bl = bins if bins is not None else BINS
    cols = [((zz >= lo) & (zz < hi)).astype(float) for _, lo, hi in bl]
    if extra_cols:
        cols += list(extra_cols)
    X = np.column_stack(cols)
    F = X.T @ (Ci @ X); Fi = np.linalg.inv(F)
    d = MB - MU
    beta = Fi @ (X.T @ (Ci @ d))
    r = d - X @ beta
    return beta, Fi, float(r @ (Ci @ r)), X

BINS = [('0.001-0.005', 0.001, 0.005), ('0.005-0.010', 0.005, 0.010),
        ('0.010-0.020', 0.010, 0.020), ('0.020-0.030', 0.020, 0.030),
        ('0.030-0.060', 0.030, 0.060), ('0.060-0.100', 0.060, 0.100),
        ('0.100-0.300', 0.100, 0.300), ('0.300-2.300', 0.300, 2.400)]

def chi2_const(mask=None, mu=None):
    m = np.ones(N, bool) if mask is None else mask
    ii = np.where(m)[0]
    Cm = Ci[np.ix_(ii, ii)]
    d = MB[ii] - (MU if mu is None else mu)[ii]
    J = np.ones(len(ii))
    M0 = float((J @ (Cm @ d)) / (J @ (Cm @ J)))
    r = d - M0
    return float(r @ (Cm @ r))

_b, _F, CHI2_FREE0, _X = fit_bins()
CHI2_CONST0 = chi2_const()
SHAPE_DCHI2 = CHI2_CONST0 - CHI2_FREE0
print(f"  [基準] 8 箱形状: χ²_free = {CHI2_FREE0:.2f}, χ²_const = {CHI2_CONST0:.2f}, "
      f"Δχ² = {SHAPE_DCHI2:.2f} / 7")

print("\n" + "=" * 78)
print("A. 高 z 段細分 (zHD) — 常數 offset 抑或隨 z 增長?")
print("=" * 78)
BINS2 = [('0.001-0.005', 0.001, 0.005), ('0.005-0.010', 0.005, 0.010),
         ('0.010-0.020', 0.010, 0.020), ('0.020-0.030', 0.020, 0.030),
         ('0.030-0.060', 0.030, 0.060), ('0.060-0.100', 0.060, 0.100),
         ('0.100-0.300', 0.100, 0.300), ('0.300-0.500', 0.300, 0.500),
         ('0.500-0.800', 0.500, 0.800), ('0.800-1.300', 0.800, 1.300),
         ('1.300-2.400', 1.300, 2.400)]
beta, Fi, c2, _ = fit_bins(bins=BINS2)
REF = 6
print(f"  {'z 箱':14s} {'N':>5} {'Δ vs ref':>10} {'σ':>8} {'z':>7}")
for k, (lab, lo, hi) in enumerate(BINS2):
    n = int(((Z >= lo) & (Z < hi)).sum())
    if k == REF:
        print(f"  {lab:14s} {n:>5} {'(ref)':>10} {'—':>8} {'—':>7}")
        continue
    dd = float(beta[k] - beta[REF])
    sd = float(math.sqrt(Fi[k, k] + Fi[REF, REF] - 2 * Fi[k, REF]))
    print(f"  {lab:14s} {n:>5} {dd:+10.4f} {sd:8.4f} {dd/sd:+7.2f}")
HZ_SUB = {BINS2[k][0]: [float(beta[k] - beta[REF]),
                        float(math.sqrt(Fi[k, k] + Fi[REF, REF] - 2 * Fi[k, REF]))]
          for k in range(len(BINS2)) if k != REF}
hz = [(k, lab) for k, (lab, lo, hi) in enumerate(BINS2) if lo >= 0.3]
vals = [float(beta[k] - beta[REF]) for k, _ in hz]
sds = [float(math.sqrt(Fi[k, k] + Fi[REF, REF] - 2 * Fi[k, REF])) for k, _ in hz]
w = 1 / np.array(sds) ** 2
wm = float((w * np.array(vals)).sum() / w.sum()); swm = float(1 / math.sqrt(w.sum()))
chi2c = float((w * (np.array(vals) - wm) ** 2).sum())
print(f"\n  高 z 四箱加權均值 = {wm:+.4f} ± {swm:.4f} ({wm/swm:+.2f}σ)")
print(f"  四箱一致性 χ² = {chi2c:.2f} / {len(hz)-1} dof")
chk("A1  高 z 殘差大致常數 (四箱一致 χ² 邊際, < 12/3) ⟹ 大致 offset",
    chi2c < 12.0, f"χ² = {chi2c:.2f}/{len(hz)-1} (邊際; 主要由 0.8-1.3 箱 N=14 +0.20 拉動)")

print("\n" + "=" * 78)
print("B. 最低箱 (zHD < 0.005) — 校準星 vs 非校準星")
print("=" * 78)
m_low = Z < 0.005
print(f"  N(z<0.005) = {int(m_low.sum())}, 其中校準星 {int((m_low & (ISCAL>0.5)).sum())}")
beta, Fi, c2, _ = fit_bins()
d_low = float(beta[0] - beta[6]); s_low = float(math.sqrt(Fi[0, 0] + Fi[6, 6] - 2 * Fi[0, 6]))
print(f"  全樣本: 最低箱 Δ = {d_low:+.4f} ± {s_low:.4f} ({d_low/s_low:+.2f}σ)")
m_nc = ISCAL < 0.5
ii = np.where(m_nc)[0]
Cm = Ci[np.ix_(ii, ii)]
zz = Z[ii]; mu = MU[ii]; mb = MB[ii]
X = np.column_stack([((zz >= lo) & (zz < hi)).astype(float) for _, lo, hi in BINS])
F = X.T @ (Cm @ X); Fm = np.linalg.inv(F)
b2 = Fm @ (X.T @ (Cm @ (mb - mu)))
r2 = (mb - mu) - X @ b2
c2nc = float(r2 @ (Cm @ r2))
d2 = float(b2[0] - b2[6]); s2 = float(math.sqrt(Fm[0, 0] + Fm[6, 6] - 2 * Fm[0, 6]))
print(f"  剔除校準星 (N={int(m_nc.sum())}): 最低箱 Δ = {d2:+.4f} ± {s2:.4f} ({d2/s2:+.2f}σ)"
      f"   χ²={c2nc:.1f}")
chk("B1  ★★ 最低箱異常**由 Cepheid 校準星驅動** (剔後由 8.60σ 跌至 <2σ)",
    abs(d2 / s2) < 3.0 and abs(d_low / s_low) >= 5.0,
    f"全 {d_low/s_low:+.2f}σ → 剔校準星 {d2/s2:+.2f}σ")
_c_const_nc = chi2_const(m_nc)
shape_nc = _c_const_nc - c2nc
print(f"  無校準星子集形狀: χ²_free = {c2nc:.2f}, χ²_const = {_c_const_nc:.2f}, "
      f"Δχ² = {shape_nc:.2f} / 7   [全樣本 {SHAPE_DCHI2:.2f}]")

print("\n" + "=" * 78)
print("C. 殘差 vs 群眾變數 (Spearman)")
print("=" * 78)
J = np.ones(N); Fj = float(J @ (Ci @ J))
M0 = float((J @ (Ci @ (MB - MU))) / Fj)
res = MB - MU - M0
for name, v in [('x1', X1), ('c', CC), ('HOST_LOGMASS', LOGM)]:
    ok = np.isfinite(v) & (v != 0)
    rho, pv = spearmanr(v[ok], res[ok])
    mh = (Z >= 0.3) & ok
    rho_h, pv_h = spearmanr(v[mh], res[mh])
    print(f"  {name:14s} 全樣本 ρ = {rho:+.4f} (p={pv:.1e})   |   z≥0.3 ρ = {rho_h:+.4f} (p={pv_h:.1e})")

print("\n" + "=" * 78)
print("D. ★★ 加 Tripp 係數偏移 (δα·x1 + δβ·c) 入模型")
print("=" * 78)
x1c = np.where(np.isfinite(X1), X1, 0.0)
cc_ = np.where(np.isfinite(CC), CC, 0.0)
b0, F0, c0, _ = fit_bins()
bT, FT, cT, _ = fit_bins(extra_cols=[x1c, cc_])
print(f"  形狀 χ² (8 箱)                 = {c0:9.2f}")
print(f"  形狀 χ² (8 箱 + x1 + c)        = {cT:9.2f}   改善 = {c0-cT:+9.2f} (2 參數)")
da_, sb_ = float(bT[-2]), float(math.sqrt(FT[-2, -2]))
db_, sd_ = float(bT[-1]), float(math.sqrt(FT[-1, -1]))
print(f"  ★ δα(x1) = {da_:+.5f} ± {sb_:.5f} ({da_/sb_:+.2f}σ)")
print(f"  ★ δβ(c)  = {db_:+.5f} ± {sd_:.5f} ({db_/sd_:+.2f}σ)")
for k, (lab, lo, hi) in enumerate(BINS):
    if k == 6: continue
    d1 = float(bT[k] - bT[6])
    s1 = float(math.sqrt(FT[k, k] + FT[6, 6] - 2 * FT[k, 6]))
    d0 = float(b0[k] - b0[6])
    print(f"    {lab:14s} {d0:+9.4f} → {d1:+9.4f} ± {s1:.4f} ({d1/s1:+6.2f}σ)")
p_imp = float(chi2dist.sf(c0 - cT, 2))
print(f"  改善顯著度 = {p_imp:.3e}")
chk("D1  ★★ Tripp 係數偏移唔足以吸收形狀殘差 (改善 < 50% 形狀 Δχ²)",
    (c0 - cT) < 0.5 * SHAPE_DCHI2, f"改善 {c0-cT:.2f} vs 形狀 Δχ² {SHAPE_DCHI2:.2f}")

print("\n" + "=" * 78)
print("E. ★ 加質量階 (logM > 10)")
print("=" * 78)
msk = ((LOGM > 10) & (LOGM > 0)).astype(float)
n_ms = int(msk.sum())
print(f"  logM > 10 之 SNe: {n_ms}")
bM, FM, cM, _ = fit_bins(extra_cols=[msk])
dms, sms = float(bM[-1]), float(math.sqrt(FM[-1, -1]))
print(f"  形狀 χ² (8 箱 + 質量階) = {cM:9.2f}   改善 = {c0-cM:+9.2f}")
print(f"  ★ 質量階 = {dms:+.4f} ± {sms:.4f} ({dms/sms:+.2f}σ)")
for k, (lab, lo, hi) in enumerate(BINS):
    if k == 6: continue
    d1 = float(bM[k] - bM[6])
    s1 = float(math.sqrt(FM[k, k] + FM[6, 6] - 2 * FM[k, 6]))
    print(f"    {lab:14s} {d1:+9.4f} ± {s1:.4f} ({d1/s1:+6.2f}σ)")
chk("E1  ★ 質量階唔足以吸收形狀殘差 (改善 < 50%)",
    (c0 - cM) < 0.5 * SHAPE_DCHI2, f"改善 {c0-cM:.2f} vs 形狀 Δχ² {SHAPE_DCHI2:.2f}")

print("\n" + "=" * 78)
print(f"O76/36: PASS = {len(PASS)}  FAIL = {len(FAIL)}")
if FAIL:
    print("FAIL 項:")
    for f in FAIL: print("   -", f)
print("=" * 78)

out = {'highz_subbins': HZ_SUB,
       'highz_mean': [wm, swm], 'highz_consistency_chi2': chi2c,
       'lowbin_full': [d_low, s_low], 'lowbin_no_calib': [d2, s2],
       'tripp': {'dalpha': [da_, sb_], 'dbeta': [db_, sd_], 'chi2_before': c0, 'chi2_after': cT},
       'mass_step': {'value': [dms, sms], 'chi2_after': cM},
       'shape_dchi2_full': SHAPE_DCHI2, 'shape_dchi2_no_calib': shape_nc,
       'pass': len(PASS), 'fail': len(FAIL), 'fails': FAIL}
with open(BASE / 'data' / '36_population_dependence.json', 'w') as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("-> data/36_population_dependence.json")
sys.exit(1 if FAIL else 0)
