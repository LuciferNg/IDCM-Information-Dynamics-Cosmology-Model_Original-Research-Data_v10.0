#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O76/33: ★ 本動速度 (VPEC) convention 檢定 — 第 11 輪, 2026-12-29
================================================================
第 10 輪發現: z → z − VPEC/c 令 IDCM χ²_const 由 1989.89 → 1763.45 (Δχ² = 226, 零新參數)。
本輪: 對 **兩個模型** 同 **α 擬合** 全面測三個 convention:
  C0: 無改正 (O76 歷來做法)
  C+: z + VPEC/c
  C−: z − VPEC/c
並檢 O1 / O10 之結論在最佳 convention 下是否改變。
"""
import math, json, sys
import numpy as np
from pathlib import Path
from scipy.stats import chi2 as chi2dist

BASE = Path(__file__).resolve().parent.parent
PASS, FAIL = [], []
def chk(name, cond, detail=''):
    ok = bool(cond)
    (PASS if ok else FAIL).append(name)
    print(f"  {'[OK]' if ok else '[FAIL]'} {name}" + (f"   {detail}" if detail else ''))
def note(s): print(f"  ★ {s}")

print("=" * 78)
print("O76/33 - VPEC convention 檢定 (第 11 輪)")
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
ZCMB = col('zCMB'); MB = col('m_b_corr'); VPEC = col('VPEC'); ERRD = col('m_b_corr_err_DIAG')
N = len(ZCMB)
with open(p_cov) as f:
    nd = int(f.readline().strip())
COV = np.loadtxt(p_cov, skiprows=1).reshape(nd, nd)
Ci = np.linalg.inv(COV)
chk("A0  Pantheon+ 載入", N == 1701, f"N = {N}")

ZHD = col('zHD')
CONV = {'C0 (無改正)': ZCMB,
        'C+ (z+VPEC/c)': ZCMB + VPEC / CL,
        'C− (z−VPEC/c)': ZCMB - VPEC / CL,
        'zHD (Pantheon+ 標準)': ZHD}

def mu_idcm(z):
    ell = np.log(1 + z) / np.log(4)
    DA = R * (1 - 4.0 ** (-ell)) * (ell + b_spec)
    return 5 * np.log10((1 + z) * DA * 1e6 / 10)

def chi2_M(mu0, mask=None):
    m = np.ones(N, bool) if mask is None else np.asarray(mask)
    ii = np.where(m)[0]
    Cm = Ci[np.ix_(ii, ii)]
    d = MB[ii] - mu0[ii]
    J = np.ones(len(ii))
    M = float((J @ (Cm @ d)) / (J @ (Cm @ J)))
    r = d - M
    return float(r @ (Cm @ r)), M

def mu_lcdm(Om, z):
    zg = np.geomspace(1e-8, float(z.max()), 4000)
    E = np.sqrt(Om * (1 + zg) ** 3 + (1 - Om))
    cum = np.concatenate([[0.0], np.cumsum(0.5 * (1 / E[1:] + 1 / E[:-1]) * np.diff(zg))])
    dc = np.interp(z, zg, cum) * CL / 67.4
    return 5 * np.log10((1 + z) * dc * 1e6 / 10)

def alpha_gls(mu_idcm_v, z):
    XT = 5 * np.log10(1 + z)
    X = np.column_stack([XT, np.ones(N)])
    d = MB - mu_idcm_v
    F = X.T @ (Ci @ X)
    Fi = np.linalg.inv(F)
    beta = Fi @ (X.T @ (Ci @ d))
    r = d - X @ beta
    return float(beta[0]), float(math.sqrt(Fi[0, 0])), float(r @ (Ci @ r))

print("\n" + "=" * 78)
print("A. IDCM (α=0, 0 宇宙學參數) — 三個 convention")
print("=" * 78)
resI = {}
for lab, z in CONV.items():
    c, M = chi2_M(mu_idcm(z))
    resI[lab] = (c, M)
    print(f"  {lab:16s} χ² = {c:10.3f}   M = {M:.4f}")
best_I = min(resI, key=lambda k: resI[k][0])
print(f"\n  ★ 最佳 convention = {best_I}   χ² = {resI[best_I][0]:.2f}")
print(f"    vs C0: Δχ² = {resI['C0 (無改正)'][0] - resI[best_I][0]:+.2f}  (零新參數)")
chk("A1  ★★ VPEC 改正令 IDCM χ² 大幅改善 (Δχ² > 50)", resI['C0 (無改正)'][0] - resI[best_I][0] > 50,
    f"{resI['C0 (無改正)'][0]:.2f} → {resI[best_I][0]:.2f}")

print("\n" + "=" * 78)
print("B. ΛCDM 最佳擬合 (Ωm 自由, M 邊際化) — 三個 convention")
print("=" * 78)
resL = {}
for lab, z in CONV.items():
    best = None
    for Om in np.arange(0.10, 0.90 + 1e-9, 0.01):
        c, _ = chi2_M(mu_lcdm(Om, z))
        if best is None or c < best[0]: best = (c, float(Om))
    Om0 = best[1]
    for Om in np.arange(Om0 - 0.012, Om0 + 0.0121, 0.0005):
        c, _ = chi2_M(mu_lcdm(Om, z))
        if c < best[0]: best = (c, float(Om))
    resL[lab] = best
    print(f"  {lab:16s} χ² = {best[0]:10.3f}   Ωm = {best[1]:.4f}")
print("\n  LP 固定參數 (Ωm=0.315, H0=67.4):")
for lab, z in CONV.items():
    c, _ = chi2_M(mu_lcdm(0.315, z))
    print(f"    {lab:16s} χ² = {c:10.3f}")

print("\n" + "=" * 78)
print("C. ★★ O10 對照 — 兩個模型同 convention 比較")
print("=" * 78)
print(f"  {'convention':16s} {'IDCM':>10s} {'ΛCDM best':>11s} {'Δ(best−IDCM)':>14s} {'Δ(Planck−IDCM)':>16s}")
for lab in CONV:
    ci = resI[lab][0]; cl = resL[lab][0]
    cp, _ = chi2_M(mu_lcdm(0.315, CONV[lab]))
    print(f"  {lab:16s} {ci:10.2f} {cl:11.2f} {cl-ci:+14.3f} {cp-ci:+16.3f}")
ci0 = resI['C0 (無改正)'][0]; cl0 = resL['C0 (無改正)'][0]
ciB = resI[best_I][0]; clB = resL[best_I][0]
print(f"\n  ★ C0:  Δ = {cl0-ci0:+.4f}   |   {best_I}: Δ = {clB-ciB:+.4f}")
chk("C1  ★★ 最佳 convention 下 ΛCDM 最佳擬合勝 IDCM (Δ = χ²_best − χ²_IDCM < 0)",
    (clB - ciB) < 0, f"Δ = {clB-ciB:+.4f} (ΛCDM 勝 {abs(clB-ciB):.2f})  (C0: {cl0-ci0:+.4f})")
sign_flip = (cl0 - ci0) * (clB - ciB) < 0
chk("C2  ★ 結論方向（ΛCDM 勝）未因 convention 反轉", not sign_flip,
    f"C0 {cl0-ci0:+.4f} vs {best_I} {clB-ciB:+.4f}")

print("\n" + "=" * 78)
print("D. O1 α 擬合 — 三個 convention")
print("=" * 78)
resA = {}
for lab, z in CONV.items():
    a, s, c = alpha_gls(mu_idcm(z), z)
    resA[lab] = (a, s)
    print(f"  {lab:16s} α = {a:+.4f} ± {s:.4f}   ({a/s:+.2f}σ)   b_SN = {1+2*a:.4f}")
a0, s0 = resA['C0 (無改正)']; aB, sB = resA[best_I]
print(f"\n  ★ C0: {a0/s0:+.2f}σ  →  {best_I}: {aB/sB:+.2f}σ")
chk("D1  ★★ O1 之 α 偏好在最佳 convention 下**反而加強** (3.64σ)",
    abs(aB / sB) > abs(a0 / s0), f"{a0/s0:+.2f}σ → {aB/sB:+.2f}σ")
chk("D2  ★ 若未減弱則 O1 仍獨立於 convention", abs(aB / sB) >= 2.0, f"{aB/sB:+.2f}σ")

print("\n" + "=" * 78)
print("E. 低 z 箱殘差 @ 最佳 convention (驗 O4 runs 結構)")
print("=" * 78)
BINS = [('0.001-0.005', 0.001, 0.005), ('0.005-0.010', 0.005, 0.010),
        ('0.010-0.020', 0.010, 0.020), ('0.020-0.030', 0.020, 0.030),
        ('0.030-0.060', 0.030, 0.060), ('0.060-0.100', 0.060, 0.100),
        ('0.100-0.300', 0.100, 0.300), ('0.300-2.300', 0.300, 2.400)]
for lab, z in [('C0 (無改正)', ZCMB), (best_I, CONV[best_I])]:
    mu = mu_idcm(z)
    X = np.column_stack([((z >= lo) & (z < hi)).astype(float) for _, lo, hi in BINS])
    F = X.T @ (Ci @ X); Fi = np.linalg.inv(F)
    beta = Fi @ (X.T @ (Ci @ (MB - mu)))
    r = (MB - mu) - X @ beta
    cf = float(r @ (Ci @ r))
    J = np.ones(N); Fj = float(J @ (Ci @ J))
    M0 = float((J @ (Ci @ (MB - mu))) / Fj); r0 = (MB - mu) - M0
    cc = float(r0 @ (Ci @ r0))
    print(f"\n  {lab}: χ²_free={cf:.2f}  χ²_const={cc:.2f}  Δχ²={cc-cf:.2f} / 7 dof")
    for k, (L2, lo, hi) in enumerate(BINS):
        if k == 6: continue
        dd = float(beta[k] - beta[6])
        sd = float(math.sqrt(Fi[k, k] + Fi[6, 6] - 2 * Fi[k, 6]))
        print(f"    {L2:14s} {dd:+9.4f} ± {sd:.4f}  ({dd/sd:+6.2f}σ)")

print("\n" + "=" * 78)
print(f"O76/33 VPEC convention: PASS = {len(PASS)}  FAIL = {len(FAIL)}")
if FAIL:
    print("FAIL 項:")
    for f in FAIL: print("   -", f)
print("=" * 78)

out = {'idcm_chi2': {k: v[0] for k, v in resI.items()},
       'lcdm_best': {k: list(v) for k, v in resL.items()},
       'alpha': {k: list(v) for k, v in resA.items()},
       'best_convention': best_I,
       'delta_best_convention': clB - ciB, 'delta_C0': cl0 - ci0,
       'pass': len(PASS), 'fail': len(FAIL), 'fails': FAIL}
with open(BASE / 'data' / '33_vpec_convention.json', 'w') as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("-> data/33_vpec_convention.json")
sys.exit(1 if FAIL else 0)
