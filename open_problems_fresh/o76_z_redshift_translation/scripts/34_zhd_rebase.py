#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O76/34: ★★ zHD 正典重基 (rebase) — 第 12 輪, 2026-12-29
================================================================
第 11 輪發現: Pantheon+ 之 zHD ≡ zCMB − VPEC/c (corr 1.00000000),
             而 O76 歷來全部 Pantheon+ 數字用 zCMB (未改正) ⟹ convention 錯。
本輪: 用 **zHD (Pantheon+ Hubble-diagram 標準紅移)** 重算 O76 全部頭條數字,
      並與 zCMB 舊值並列 (append-only 更正, 舊值保留)。
"""
import math, json, sys
import numpy as np
from pathlib import Path
from scipy.stats import chi2 as chi2dist, norm

BASE = Path(__file__).resolve().parent.parent
PASS, FAIL = [], []
def chk(name, cond, detail=''):
    ok = bool(cond)
    (PASS if ok else FAIL).append(name)
    print(f"  {'[OK]' if ok else '[FAIL]'} {name}" + (f"   {detail}" if detail else ''))
def note(s): print(f"  ★ {s}")

print("=" * 78)
print("O76/34 - zHD 正典重基 (第 12 輪)")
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
ZCMB = col('zCMB'); ZHD = col('zHD'); VPEC = col('VPEC')
MB = col('m_b_corr'); SURV = col('IDSURVEY', str, '?'); ERRD = col('m_b_corr_err_DIAG')
N = len(ZCMB)
with open(p_cov) as f:
    nd = int(f.readline().strip())
COV = np.loadtxt(p_cov, skiprows=1).reshape(nd, nd)
Ci = np.linalg.inv(COV)
chk("A0  Pantheon+ 載入", N == 1701, f"N = {N}")

print("\n" + "=" * 78)
print("A. ★ 確認 zHD ≡ zCMB − VPEC/c")
print("=" * 78)
d = ZHD - (ZCMB - VPEC / CL)
print(f"  RMS(zHD − (zCMB − VPEC/c)) = {np.sqrt((d**2).mean()):.3e}   max|差| = {np.abs(d).max():.3e}")
print(f"  RMS(zHD − (zCMB + VPEC/c)) = {np.sqrt(((ZHD-(ZCMB+VPEC/CL))**2).mean()):.3e}")
chk("A1  ★★ zHD ≡ zCMB − VPEC/c (RMS < 1e−4, 比相反符號細 10× 以上)",
    np.sqrt((d ** 2).mean()) < 1e-4, f"RMS = {np.sqrt((d**2).mean()):.3e}")

def mu_idcm(z):
    ell = np.log(1 + z) / np.log(4)
    DA = R * (1 - 4.0 ** (-ell)) * (ell + b_spec)
    return 5 * np.log10((1 + z) * DA * 1e6 / 10)

def mu_lcdm(Om, z, H0=67.4):
    zg = np.geomspace(1e-8, float(z.max()), 4000)
    E = np.sqrt(Om * (1 + zg) ** 3 + (1 - Om))
    cum = np.concatenate([[0.0], np.cumsum(0.5 * (1 / E[1:] + 1 / E[:-1]) * np.diff(zg))])
    dc = np.interp(z, zg, cum) * CL / H0
    return 5 * np.log10((1 + z) * dc * 1e6 / 10)

def chi2_M(mu0, mask=None):
    m = np.ones(N, bool) if mask is None else np.asarray(mask)
    ii = np.where(m)[0]
    Cm = Ci[np.ix_(ii, ii)]
    dd = MB[ii] - mu0[ii]
    J = np.ones(len(ii))
    M = float((J @ (Cm @ dd)) / (J @ (Cm @ J)))
    r = dd - M
    return float(r @ (Cm @ r)), M

def lcdm_best(z, mask=None):
    best = None
    for Om in np.arange(0.10, 0.90 + 1e-9, 0.01):
        c, _ = chi2_M(mu_lcdm(Om, z), mask)
        if best is None or c < best[0]: best = (c, float(Om))
    Om0 = best[1]
    for Om in np.arange(Om0 - 0.012, Om0 + 0.0121, 0.0005):
        c, _ = chi2_M(mu_lcdm(Om, z), mask)
        if c < best[0]: best = (c, float(Om))
    return best

print("\n" + "=" * 78)
print("B. ★★ O10 (兩個 baseline) — zHD vs zCMB")
print("=" * 78)
tab = {}
for lab, z in [('zCMB (舊, convention 錯)', ZCMB), ('zHD (正典)', ZHD)]:
    ci, Mi = chi2_M(mu_idcm(z))
    cb, Om = lcdm_best(z)
    cp, _ = chi2_M(mu_lcdm(0.315, z))
    tab[lab] = (ci, cb, cp, Om)
    print(f"  {lab:24s} IDCM {ci:9.3f} | ΛCDM best {cb:9.3f} (Ωm={Om:.4f}) | ΛCDM Planck {cp:9.3f}")
    print(f"  {'':24s} Δ(best−IDCM) = {cb-ci:+9.4f}   Δ(Planck−IDCM) = {cp-ci:+9.4f}")
i0, b0, p0, _ = tab['zCMB (舊, convention 錯)']
iH, bH, pH, OmH = tab['zHD (正典)']
lnN = math.log(N)
print(f"\n  ★ 轉基影響: IDCM {i0:.2f} → {iH:.2f} (Δχ² = {iH-i0:+.2f})")
print(f"    ΛCDM best {b0:.2f} → {bH:.2f} (Δχ² = {bH-b0:+.2f});  Ωm 由 0.3810 → {OmH:.4f}")
print(f"    ΛCDM Planck {p0:.2f} → {pH:.2f} (Δχ² = {pH-p0:+.2f})")
print(f"    Δ(best−IDCM): {b0-i0:+.4f} → {bH-iH:+.4f}")
print(f"    Δ(Planck−IDCM): {p0-i0:+.4f} → {pH-iH:+.4f}")
chk("B1  ★★ zHD 下 ΛCDM 最佳擬合勝 IDCM (Δ < 0, 幅度 > 5)",
    (bH - iH) < -5, f"Δ = {bH-iH:+.4f} (ΛCDM 勝 {abs(bH-iH):.2f})")
chk("B2  ★★ zHD 下 ΛCDM【Planck 固定】亦勝 IDCM (Δ < 0) ⟹ 「IDCM 勝 Planck 12.2」撤回",
    (pH - iH) < 0, f"Δ = {pH-iH:+.4f} (舊 zCMB: {p0-i0:+.4f})")
# AIC/BIC (k: IDCM 1, ΛCDM best 2 (Ωm,M); H0 與 M 簡併)
for lab, ci, cb in [('zCMB', i0, b0), ('zHD', iH, bH)]:
    dA = (cb + 2 * 2) - (ci + 2 * 1)
    dB = (cb + 2 * lnN) - (ci + 1 * lnN)
    print(f"  {lab}: AIC/BIC (k_IDCM=1, k_ΛCDM=2)  ΔAIC = {dA:+8.3f}   ΔBIC = {dB:+8.3f}")
    if lab == 'zHD': dA_H, dB_H = dA, dB
chk("B3  ★ zHD 下 IDCM 之參數經濟性**消失** (ΔAIC < 0, ΔBIC < 0)",
    dA_H < 0 and dB_H < 0, f"ΔAIC={dA_H:+.3f} ΔBIC={dB_H:+.3f}")

print("\n" + "=" * 78)
print("C. ★ O10 ② — anchor bin 剔除 (zHD 下重驗)")
print("=" * 78)
mhi = ZHD >= 0.1
print(f"  zHD < 0.1 (anchor): {int((~mhi).sum())} ({100*(~mhi).sum()/N:.1f}%)   zHD >= 0.1: {int(mhi.sum())}")
for lab, z in [('zCMB', ZCMB), ('zHD', ZHD)]:
    mk = z >= 0.1
    ci, _ = chi2_M(mu_idcm(z), mk)
    cb, Om = lcdm_best(z, mk)
    cp, _ = chi2_M(mu_lcdm(0.315, z), mk)
    print(f"  {lab:5s} z≥0.1: IDCM {ci:8.3f} | best {cb:8.3f} (Ωm={Om:.4f}) | Planck {cp:8.3f}"
          f"   Δ_planck={cp-ci:+8.4f}  Δ_best={cb-ci:+8.4f}")
    if lab == 'zCMB': hi0 = (ci, cb, cp)
    else: hiH = (ci, cb, cp)
chk("C1  ★★ zHD 下 **冇反轉**: ΛCDM-Planck 全樣本 (Δ<0) 同剔 anchor (Δ<0) 都贏 ⟹ 「anchor 反轉」本身係 zCMB convention 產物",
    (pH - iH) < 0 and (hiH[2] - hiH[0]) < 0,
    f"全樣本 Δ_planck = {pH-iH:+.4f}; 剔 anchor Δ_planck = {hiH[2]-hiH[0]:+.4f}   "
    f"[zCMB: {p0-i0:+.4f} → {hi0[2]-hi0[0]:+.4f} = 反轉]")

print("\n" + "=" * 78)
print("D. O1 / O2 — α 擬合 (zHD)")
print("=" * 78)
def alpha_gls(z, mask=None):
    m = np.ones(N, bool) if mask is None else np.asarray(mask)
    ii = np.where(m)[0]
    Cm = Ci[np.ix_(ii, ii)]
    mu = mu_idcm(z)[ii]
    XT = 5 * np.log10(1 + z[ii])
    X = np.column_stack([XT, np.ones(len(ii))])
    dd = MB[ii] - mu
    F = X.T @ (Cm @ X); Fi = np.linalg.inv(F)
    beta = Fi @ (X.T @ (Cm @ dd))
    r = dd - X @ beta
    return float(beta[0]), float(math.sqrt(Fi[0, 0])), float(r @ (Cm @ r))

for lab, z in [('zCMB', ZCMB), ('zHD', ZHD)]:
    a, s, c = alpha_gls(z)
    ah, sh, _ = alpha_gls(z, z >= 0.1)
    print(f"  {lab:5s} 全樣本 α = {a:+.4f} ± {s:.4f} ({a/s:+.2f}σ)  b_SN = {1+2*a:.4f}"
          f"   |  z≥0.1 α = {ah:+.4f} ± {sh:.4f} ({ah/sh:+.2f}σ)")
aH, sH, _ = alpha_gls(ZHD)
chk("D1  ★ zHD 下 α 偏好仍在 (≥ 2σ)", abs(aH / sH) >= 2.0, f"{aH:+.4f} ± {sH:.4f} ({aH/sH:+.2f}σ)")
print(f"  b_SN(zHD) = {1+2*aH:.4f} ± {2*sH:.4f}  vs  DES b = 1.003 ± 0.011")
t_desc = abs((1 + 2 * aH) - 1.003) / math.sqrt((2 * sH) ** 2 + 0.011 ** 2)
print(f"  O2 張力 = {t_desc:.2f}σ   (zCMB 版 2.42σ)")
chk("D2  O2 張力在 zHD 下 ≥ 2σ", t_desc >= 2.0, f"{t_desc:.2f}σ")

print("\n" + "=" * 78)
print("E. O4 / O11 — 分箱形狀 (zHD)")
print("=" * 78)
BINS = [('0.001-0.005', 0.001, 0.005), ('0.005-0.010', 0.005, 0.010),
        ('0.010-0.020', 0.010, 0.020), ('0.020-0.030', 0.020, 0.030),
        ('0.030-0.060', 0.030, 0.060), ('0.060-0.100', 0.060, 0.100),
        ('0.100-0.300', 0.100, 0.300), ('0.300-2.300', 0.300, 2.400)]
shape = {}
for lab, z in [('zCMB', ZCMB), ('zHD', ZHD)]:
    mu = mu_idcm(z)
    X = np.column_stack([((z >= lo) & (z < hi)).astype(float) for _, lo, hi in BINS])
    F = X.T @ (Ci @ X); Fi = np.linalg.inv(F)
    beta = Fi @ (X.T @ (Ci @ (MB - mu)))
    r = (MB - mu) - X @ beta
    cf = float(r @ (Ci @ r))
    J = np.ones(N); Fj = float(J @ (Ci @ J))
    M0 = float((J @ (Ci @ (MB - mu))) / Fj)
    cc = float(((MB - mu - M0) @ (Ci @ (MB - mu - M0))))
    dchi = cc - cf
    p_ = float(chi2dist.sf(dchi, 7)); zz_ = float(norm.isf(p_ / 2))
    shape[lab] = (dchi, p_, zz_, cf, cc)
    print(f"  {lab:5s}: χ²_free={cf:9.2f}  χ²_const={cc:9.2f}  Δχ²={dchi:6.2f}/7  p={p_:.3e}  {zz_:.2f}σ")
    for k, (L2, lo, hi2) in enumerate(BINS):
        if k == 6: continue
        dd = float(beta[k] - beta[6])
        sd = float(math.sqrt(Fi[k, k] + Fi[6, 6] - 2 * Fi[k, 6]))
        print(f"      {L2:14s} {dd:+9.4f} ± {sd:.4f}  ({dd/sd:+6.2f}σ)")
chk("E1  ★ zHD 下形狀殘差仍在 (Δχ² > 30)",
    shape['zHD'][0] > 30, f"Δχ² = {shape['zHD'][0]:.2f} ({shape['zHD'][2]:.2f}σ)")

print("\n" + "=" * 78)
print(f"O76/34 zHD 重基: PASS = {len(PASS)}  FAIL = {len(FAIL)}")
if FAIL:
    print("FAIL 項:")
    for f in FAIL: print("   -", f)
print("=" * 78)

out = {'zHD_identity_rms': float(np.sqrt((d ** 2).mean())),
       'zCMB': {'idcm': i0, 'lcdm_best': b0, 'lcdm_planck': p0},
       'zHD': {'idcm': iH, 'lcdm_best': bH, 'lcdm_planck': pH, 'Om_best': OmH},
       'delta_best': {'zCMB': b0 - i0, 'zHD': bH - iH},
       'delta_planck': {'zCMB': p0 - i0, 'zHD': pH - iH},
       'aic_bic_zHD': {'dAIC': dA_H, 'dBIC': dB_H},
       'anchor_removed': {'zCMB': list(hi0), 'zHD': list(hiH)},
       'alpha_zHD': {'alpha': aH, 'sigma': sH, 'b_sn': 1 + 2 * aH, 'tension_des': t_desc},
       'shape': {k: list(v) for k, v in shape.items()},
       'pass': len(PASS), 'fail': len(FAIL), 'fails': FAIL}
with open(BASE / 'data' / '34_zhd_rebase.json', 'w') as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("-> data/34_zhd_rebase.json")
sys.exit(1 if FAIL else 0)
