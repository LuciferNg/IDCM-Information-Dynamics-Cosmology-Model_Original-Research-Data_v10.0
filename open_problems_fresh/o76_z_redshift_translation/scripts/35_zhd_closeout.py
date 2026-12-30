#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O76/35: zHD 收尾 + 兩個判詞自證 — 第 13 輪, 2026-12-29
================================================================
docs/08 §5 待辦:
  A. zHD 下 ΛCDM 最佳擬合之形狀殘差 → 判「形狀殘差係唔係 IDCM 特有」
  B. zHD 下 α 之 anchor / 高 z 分段
v10 內部自證 (本輪新增):
  C. O76 之「D_A」≡ comoving D_M ?  (用 DESI D_M/r_d 6 點 χ²=2.4528 復現)
  D. 「Etherington (1+z)² 失效 / 可證偽預言 D_L/D_A=(1+z)」係唔係口徑 artifact?
  E. H_eff(0): c/R (=72.59) vs 距離律自身斜率 c/(R·b) (=64.86)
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
print("O76/35 - zHD 收尾 + D_A / Etherington / H_eff 口徑自證 (第 13 輪)")
print("=" * 78)

R = 4129.94; pi = math.pi; CL = 299792.458
b_spec = 22 / sum(math.cos(pi * n / 88) for n in range(1, 23))
rd = pi * R / 88 * 420 / 421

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
ZHD = col('zHD'); ZCMB = col('zCMB'); MB = col('m_b_corr')
N = len(ZHD)
with open(p_cov) as f:
    nd = int(f.readline().strip())
COV = np.loadtxt(p_cov, skiprows=1).reshape(nd, nd)
Ci = np.linalg.inv(COV)
chk("A0  Pantheon+ 載入", N == 1701, f"N = {N}")

def D_M(z):
    ell = np.log(1 + z) / np.log(4)
    return R * (1 - 4.0 ** (-ell)) * (ell + b_spec)

def mu_idcm(z):
    return 5 * np.log10((1 + z) * D_M(z) * 1e6 / 10)

def mu_lcdm(Om, z, H0=67.4):
    zg = np.geomspace(1e-8, float(np.max(z)), 4000)
    E = np.sqrt(Om * (1 + zg) ** 3 + (1 - Om))
    cum = np.concatenate([[0.0], np.cumsum(0.5 * (1 / E[1:] + 1 / E[:-1]) * np.diff(zg))])
    dc = np.interp(z, zg, cum) * CL / H0
    return 5 * np.log10((1 + z) * dc * 1e6 / 10)

def chi2_M(mu0, mask=None):
    m = np.ones(N, bool) if mask is None else np.asarray(mask)
    ii = np.where(m)[0]
    Cm = Ci[np.ix_(ii, ii)]
    d = MB[ii] - mu0[ii]
    J = np.ones(len(ii))
    M = float((J @ (Cm @ d)) / (J @ (Cm @ J)))
    r = d - M
    return float(r @ (Cm @ r)), M

BINS = [('0.001-0.005', 0.001, 0.005), ('0.005-0.010', 0.005, 0.010),
        ('0.010-0.020', 0.010, 0.020), ('0.020-0.030', 0.020, 0.030),
        ('0.030-0.060', 0.030, 0.060), ('0.060-0.100', 0.060, 0.100),
        ('0.100-0.300', 0.100, 0.300), ('0.300-2.300', 0.300, 2.400)]

def binned(mu0, z):
    X = np.column_stack([((z >= lo) & (z < hi)).astype(float) for _, lo, hi in BINS])
    F = X.T @ (Ci @ X); Fi = np.linalg.inv(F)
    beta = Fi @ (X.T @ (Ci @ (MB - mu0)))
    r = (MB - mu0) - X @ beta
    cf = float(r @ (Ci @ r))
    J = np.ones(N); Fj = float(J @ (Ci @ J))
    M0 = float((J @ (Ci @ (MB - mu0))) / Fj)
    cc = float(((MB - mu0 - M0) @ (Ci @ (MB - mu0 - M0))))
    return beta, Fi, cf, cc

print("\n" + "=" * 78)
print("A. ★★ zHD 下 ΛCDM 最佳擬合 (Ωm=0.3610) 之形狀殘差")
print("=" * 78)
muL = mu_lcdm(0.3610, ZHD)
cbL, _ = chi2_M(muL)
betaL, FiL, cfL, ccL = binned(muL, ZHD)
dL = ccL - cfL
pL = float(chi2dist.sf(dL, 7)); zL = float(norm.isf(pL / 2))
print(f"  ΛCDM(zHD, Ωm=0.3610): χ²_free = {cfL:9.2f}   χ²_const = {ccL:9.2f}"
      f"   Δχ² = {dL:.2f}/7   p = {pL:.3e}   ≈ {zL:.2f}σ")
muI = mu_idcm(ZHD)
betaI, FiI, cfI, ccI = binned(muI, ZHD)
dI = ccI - cfI
pI = float(chi2dist.sf(dI, 7)); zI = float(norm.isf(pI / 2))
print(f"  IDCM (zHD):            χ²_free = {cfI:9.2f}   χ²_const = {ccI:9.2f}"
      f"   Δχ² = {dI:.2f}/7   p = {pI:.3e}   ≈ {zI:.2f}σ")
print(f"\n  {'箱':14s} {'IDCM Δ':>10} {'ΛCDM Δ':>10} {'σ':>8}")
for k, (L2, lo, hi) in enumerate(BINS):
    if k == 6: continue
    d1 = float(betaI[k] - betaI[6])
    d2 = float(betaL[k] - betaL[6])
    sd = float(math.sqrt(FiI[k, k] + FiI[6, 6] - 2 * FiI[k, 6]))
    print(f"  {L2:14s} {d1:+10.4f} {d2:+10.4f} {sd:8.4f}")
ratio = dL / dI
print(f"\n  ★ Δχ² 比 (ΛCDM / IDCM) = {ratio:.2f}")
chk("A1  ★★ zHD 下 ΛCDM 亦有同量級形狀殘差 (比 > 0.7) ⟹ 唔係 IDCM 特有",
    ratio > 0.7, f"ΛCDM {dL:.2f} vs IDCM {dI:.2f} (比 {ratio:.2f})")
chk("A2  ★ χ²_free 比較: 兩模型相差 < 20 (形狀殘差唔提供判別力)",
    abs(cfI - cfL) < 20, f"IDCM {cfI:.2f} vs ΛCDM {cfL:.2f} (差 {cfI-cfL:+.2f})")

print("\n" + "=" * 78)
print("B. ★ zHD 下 α 分段 (anchor vs 高 z)")
print("=" * 78)
def alpha_gls(z, mask=None):
    m = np.ones(N, bool) if mask is None else np.asarray(mask)
    ii = np.where(m)[0]
    Cm = Ci[np.ix_(ii, ii)]
    mu = mu_idcm(z)[ii]
    XT = 5 * np.log10(1 + z[ii])
    X = np.column_stack([XT, np.ones(len(ii))])
    d = MB[ii] - mu
    F = X.T @ (Cm @ X); Fi = np.linalg.inv(F)
    beta = Fi @ (X.T @ (Cm @ d))
    return float(beta[0]), float(math.sqrt(Fi[0, 0]))
segs = [('全樣本', np.ones(N, bool)), ('zHD >= 0.1', ZHD >= 0.1), ('zHD < 0.1', ZHD < 0.1)]
res = {}
for lab, mk in segs:
    a, s = alpha_gls(ZHD, mk)
    res[lab] = (a, s)
    print(f"  {lab:12s} N={int(mk.sum()):4d}  α = {a:+.4f} ± {s:.4f}  ({a/s:+.2f}σ)"
          f"   b_SN = {1+2*a:.4f}")
ah, sh = res['zHD >= 0.1']; al, sl = res['zHD < 0.1']
da = ah - al; sda = math.sqrt(sh ** 2 + sl ** 2)
print(f"\n  ★ 兩段差: Δα = {da:+.4f} ± {sda:.4f}  ⟹ {da/sda:+.2f}σ")
chk("B1  ★ zHD 下剔 anchor 後 α 偏好仍在 (≥2σ)", ah / sh >= 2.0, f"{ah/sh:+.2f}σ")
chk("B2  ★ zHD 下 anchor 單獨 σ > 0.05 (低 z 無能力定 α)", sl > 0.05, f"σ_lo = {sl:.4f}")
print(f"  anchor 段單獨: α = {al:+.4f} ± {sl:.4f} ({al/sl:+.2f}σ)")

print("\n" + "=" * 78)
print("C. ★ O76 之「D_A」≡ comoving D_M ? (DESI D_M/r_d ×6)")
print("=" * 78)
TR = [('LRG1', 0.510, 13.588, 0.167), ('LRG2', 0.706, 17.351, 0.177),
      ('LRG3+ELG', 0.934, 21.576, 0.152), ('ELG2', 1.321, 27.601, 0.318),
      ('QSO', 1.484, 30.512, 0.760), ('Lya', 2.330, 38.988, 0.531)]
print(f"  rd = πR/88 × 420/421 = {rd:.6f} Mpc   (R/r_d = (88/π)(421/420) = {(88/pi)*(420/421):.6f})")
c2 = 0.0
for nm, z, dm, em in TR:
    pred = D_M(np.array([z]))[0] / rd
    c2 += ((pred - dm) / em) ** 2
    print(f"    {nm:10s} z={z:5.3f}  模型 D_M/r_d = {pred:8.4f}   DESI = {dm:7.3f} ± {em:.3f}"
          f"   ({(pred-dm)/em:+.2f}σ)")
print(f"  χ² = {c2:.4f} / 5 dof")
chk("C1  ★★ DESI χ²(D_M×6) = 2.4528 可復現 ⟹ O76 之『D_A(ℓ)』係 **comoving D_M**",
    abs(c2 - 2.4528) < 5e-3, f"χ² = {c2:.4f}")
note("★ DESI 報嘅係 D_M/r_d（comoving）；O76 用同一個函數叫佢做 D_A ⟹ 名不符實。")

print("\n" + "=" * 78)
print("D. ★★ 「Etherington (1+z)² 失效 / D_L/D_A=(1+z)^1」= 口徑 artifact?")
print("=" * 78)
z = np.array([0.01, 0.05, 0.1, 0.3, 0.5, 1.0, 2.0])
DM = D_M(z)
dA = DM / (1 + z)          # 真角直徑距離
DL = (1 + z) * DM          # O76 之 D_L = (1+z)·D_A(=D_M)
print(f"  {'z':>6} {'D_M':>10} {'d_A=D_M/(1+z)':>14} {'D_L=(1+z)D_M':>13} {'D_L/d_A':>10} {'(1+z)²':>9}")
for i in range(len(z)):
    print(f"  {z[i]:6.3f} {DM[i]:10.3f} {dA[i]:14.3f} {DL[i]:13.3f} "
          f"{DL[i]/dA[i]:10.6f} {(1+z[i])**2:9.6f}")
r_ratio = DL / dA
print(f"\n  max|D_L/d_A − (1+z)²| = {np.abs(r_ratio - (1+z)**2).max():.3e}")
chk("D1  ★★ 若 D_A ≡ D_M, 則 D_L/d_A = (1+z)² **精確成立** ⟹ 「Etherington 失效」係口徑 artifact",
    np.abs(r_ratio - (1 + z) ** 2).max() < 1e-9,
    f"max 偏差 = {np.abs(r_ratio-(1+z)**2).max():.2e}")
print(f"  O76 之「D_L/D_A」= (1+z)·D_M/D_M = 1+z  (因為分母 D_A 其實係 D_M) ⟹ 1+z 係**定義**結果")
cmp_ = (DL / DM) / (1 + z)
chk("D2  ★ O76 之 D_L/D_A 恰好 = (1+z) 係恆等式 (非物理預言)",
    np.abs(cmp_ - 1).max() < 1e-12, f"max|D_L/D_M/(1+z) − 1| = {np.abs(cmp_-1).max():.2e}")

print("\n" + "=" * 78)
print("E. ★★ H_eff(0): c/R (72.59) vs 距離律自身斜率 c/(R·b)")
print("=" * 78)
h_num = (D_M(np.array([1e-7]))[0] - D_M(np.array([0.0]))[0]) / 1e-7
h_cR = CL / R
h_slope = CL / (R * b_spec)
print(f"  dD_M/dz|_(z→0) 數值 = {h_num:.6f} Mpc   (解析 R·b = {R*b_spec:.6f})")
print(f"  c/R                = {h_cR:.4f} km/s/Mpc   (O76/O73 之 ω_ring = 72.59)")
print(f"  c/(dD_M/dz) = c/(R·b) = {h_slope:.4f} km/s/Mpc")
print(f"  比值 c/R ÷ c/(R·b) = b = {h_cR/h_slope:.6f}  (b = {b_spec:.6f})")
chk("E1  ★ 距離律自身之 z→0 斜率 = c/(R·b) (唔係 c/R)",
    abs(h_num - R * b_spec) / (R * b_spec) < 1e-6, f"dD_M/dz = {h_num:.4f} vs R·b = {R*b_spec:.4f}")
chk("E2  ★★ 兩者差 b = 1.1191 倍 ⟹ H_eff(0) 兩口徑不可互換",
    abs(h_cR / h_slope - b_spec) < 1e-9, f"72.59 / 64.86 = {h_cR/h_slope:.6f} = b")
note(f"★ O76 final_result 之「H_eff(0) = c/R_world = 72.59」係**環幾何錨**（O73 鎖定）; "
     f"但距離律 D_M(ℓ) 自己嘅 z→0 斜率隱含 H0 = {h_slope:.2f}。"
     f"兩者差 b={b_spec:.4f} 倍 ⟹ 引用時必須寫明邊個口徑 (禁互換)。")

print("\n" + "=" * 78)
print(f"O76/35: PASS = {len(PASS)}  FAIL = {len(FAIL)}")
if FAIL:
    print("FAIL 項:")
    for f in FAIL: print("   -", f)
print("=" * 78)

out = {'lcdm_zHD_shape': {'chi2_free': cfL, 'chi2_const': ccL, 'dchi2': dL, 'z': zL},
       'idcm_zHD_shape': {'chi2_free': cfI, 'chi2_const': ccI, 'dchi2': dI, 'z': zI},
       'shape_ratio_lcdm_over_idcm': ratio,
       'alpha_zHD_segments': {k: list(v) for k, v in res.items()},
       'alpha_seg_diff_sigma': da / sda,
       'desi_chi2_DM': c2, 'rd': rd,
       'etherington_max_dev': float(np.abs(r_ratio - (1 + z) ** 2).max()),
       'H_eff': {'c_over_R': h_cR, 'c_over_Rb': h_slope, 'ratio': h_cR / h_slope, 'b': b_spec},
       'pass': len(PASS), 'fail': len(FAIL), 'fails': FAIL}
with open(BASE / 'data' / '35_zhd_closeout.json', 'w') as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("-> data/35_zhd_closeout.json")
sys.exit(1 if FAIL else 0)
