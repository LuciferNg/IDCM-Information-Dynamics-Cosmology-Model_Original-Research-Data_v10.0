#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O76/44: ★ ΛCDM 在巡天自由度下之形狀殘差 — 形狀殘差係唔係 IDCM 特有? (第 22 輪, 2026-12-30)
================================================================
第 18 輪: IDCM 加 20 個巡天零點後形狀仍 Δχ²=88.72/7 (8.21σ)。
第 13 輪: 無巡天零點時 ΛCDM 99.53/7 vs IDCM 110.62/7 ⟹ 「唔可判別」。
本輪: 把**同一個巡天零點處理**套落 ΛCDM 最佳擬合 ⟹ 比較 Δχ²(形狀|巡天)。
"""
import math, json, sys
import numpy as np
from pathlib import Path
from scipy.stats import chi2 as chi2dist
from scipy.integrate import quad

BASE = Path(__file__).resolve().parent.parent
PASS, FAIL = [], []
def chk(name, cond, detail=''):
    ok = bool(cond)
    (PASS if ok else FAIL).append(name)
    print(f"  {'[OK]' if ok else '[FAIL]'} {name}" + (f"   {detail}" if detail else ''))
def note(s): print(f"  ★ {s}")

print("=" * 78)
print("O76/44 - ΛCDM 形狀殘差 (含巡天零點) vs IDCM (第 22 輪)")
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
Z = col('zHD'); MB = col('m_b_corr'); SUR = col('IDSURVEY', typ=int)
N = len(Z)
nd = int(open(p_cov).readline().strip())
Ci = np.linalg.inv(np.loadtxt(p_cov, skiprows=1).reshape(nd, nd))
LT = np.linalg.cholesky(Ci).T
chk("A0  Pantheon+ (zHD) + SYS 協方差", N == 1701 and nd == 1701, f"N = {N}")

BINS = [('0.001-0.005', 0.001, 0.005), ('0.005-0.010', 0.005, 0.010),
        ('0.010-0.020', 0.010, 0.020), ('0.020-0.030', 0.020, 0.030),
        ('0.030-0.060', 0.030, 0.060), ('0.060-0.100', 0.060, 0.100),
        ('0.100-0.300', 0.100, 0.300), ('0.300-2.400', 0.300, 2.400)]
BINC = [((Z >= lo) & (Z < hi)).astype(float) for _, lo, hi in BINS]
SURL = sorted(set(SUR)); SURC = [(SUR == s).astype(float) for s in SURL]

# ---- 預先白化各設計矩陣 (X 與 Ωm 無關 ⟹ Fisher 只算一次) ----
def prep(cols):
    X = np.column_stack(cols); XW = LT @ X
    G = XW.T @ XW
    return XW, np.linalg.pinv(G), float(np.linalg.matrix_rank(XW))

MODELS = {
    'const':        prep([np.ones(N)]),
    'bins':         prep(BINC),
    'survey':       prep(SURC),
    'survey+bins':  prep(SURC + BINC),
}

def chi2_models(d):
    """對固定 d = m − μ 算四個模型之 χ² (白化 OLS)"""
    YW = LT @ d
    out = {}
    for k, (XW, P, rank) in MODELS.items():
        beta = P @ (XW.T @ YW)
        r = YW - XW @ beta
        out[k] = float(r @ r)
    return out

# ---- ΛCDM 距離模數 ----
def mu_lcdm(Om):
    zp = np.unique(np.sort(Z))
    # 累積積分表
    tab = {}
    prev, acc = 0.0, 0.0
    for z in zp:
        v, _ = quad(lambda x: 1.0 / math.sqrt(Om * (1 + x) ** 3 + (1 - Om)), prev, z)
        acc += v; prev = z
        tab[float(z)] = acc
    DC = np.array([tab[float(z)] for z in Z]) * (CL / 70.0)      # Mpc (H0 吸收於 M)
    return 5 * np.log10((1 + Z) * DC * 1e6 / 10)

print("\n" + "=" * 78)
print("A. ΛCDM 掃 Ωm (H0 與 M 簡併 ⟹ H0 固定 70, 尺度由常數吸收)")
print("=" * 78)
OMS = np.arange(0.20, 0.5601, 0.01)
scan = []
for Om in OMS:
    c = chi2_models(MB - mu_lcdm(float(Om)))
    scan.append((float(Om), c))
best_const = min(scan, key=lambda t: t[1]['const'])
Om0 = best_const[0]
print(f"  const 模型最佳 Ωm = {Om0:.3f}   χ² = {best_const[1]['const']:.2f}")
chk("A1  ΛCDM 最佳擬合重現 (Ωm ≈ 0.36, χ² ≈ 1752.5)",
    abs(Om0 - 0.36) < 0.02 and abs(best_const[1]['const'] - 1752.5) < 4.0,
    f"Ωm = {Om0:.3f}, χ²_const = {best_const[1]['const']:.2f}")

print("\n" + "=" * 78)
print("B. 各模型之最佳 Ωm 與 χ²")
print("=" * 78)
best = {}
for k in MODELS:
    b = min(scan, key=lambda t: t[1][k])
    best[k] = b
    print(f"  {k:14s}: Ωm* = {b[0]:.2f}   χ²* = {b[1][k]:10.2f}")
cB = best['bins'][1]
cS = best['survey'][1]
cSB = best['survey+bins'][1]
print(f"\n  (於同一 Ωm={best['survey+bins'][0]:.2f} 下比較)")
OmX = best['survey+bins'][0]
c_at = dict(zip(OMS, [t[1] for t in scan]))[OmX]
print(f"  ΛCDM @ Ωm={OmX:.2f}: const {c_at['const']:.2f} | bins {c_at['bins']:.2f} | "
      f"survey {c_at['survey']:.2f} | survey+bins {c_at['survey+bins']:.2f}")
dchi_l = c_at['survey'] - c_at['survey+bins']
print(f"  ★★ Δχ²(形狀 | 已含巡天零點) ΛCDM = {dchi_l:.2f} "
      f"(dof ≈ 7, p = {chi2dist.sf(dchi_l, 7):.3e})")
IDCM = {'const': 1763.06, 'bins': 1652.44, 'survey': 1707.02, 'survey+bins': 1618.30}
dchi_i = IDCM['survey'] - IDCM['survey+bins']
print(f"  ★★ 同量 IDCM = {dchi_i:.2f} (dof 7, p = {chi2dist.sf(dchi_i, 7):.3e})")
print(f"  ⟹ 比 {dchi_l/dchi_i:.3f}")

chk("B1  ★★ ΛCDM 加巡天零點後形狀殘差仍顯著 (p < 1e−3) ⟹ **唔係 IDCM 特有**",
    chi2dist.sf(dchi_l, 7) < 1e-3, f"Δχ² = {dchi_l:.2f}/7, p = {chi2dist.sf(dchi_l,7):.2e}")
chk("B2  ★ 兩者同量級 (比值 0.7–1.4) ⟹ 形狀殘差對模型判別零作用",
    0.7 <= dchi_l / dchi_i <= 1.4, f"ΛCDM/IDCM = {dchi_l/dchi_i:.3f}")

print("\n" + "=" * 78)
print("C. 巡天零點有否改變 Ωm?")
print("=" * 78)
dOm = best['survey+bins'][0] - Om0
print(f"  無零點 Ωm = {Om0:.3f} → 含巡天零點 Ωm = {best['survey+bins'][0]:.3f}  (Δ = {dOm:+.3f})")
chk("C1  ★★ 巡天零點**會**移動 Ωm (|Δ| ≥ 0.05) ⟹ 巡天零點同宇宙學參數有簡併",
    abs(dOm) >= 0.05, f"ΔΩm = {dOm:+.3f} (0.360 → {best['survey+bins'][0]:.3f})")
note("★ 含零點之 Ωm* = 0.430 只係『零點吸收咗形狀』之產物, 唔可當宇宙學量度; 報告 ΛCDM 形狀時要用同一個 Ωm")
note("★ 亦因如此, B 段之比較必須在**同一 Ωm** 下做 (已做: Ωm=0.43 之 ΛCDM const 1765.00 / bins 1656.16)")

print("\n" + "=" * 78)
print("D. ★ 最高 z 箱之殘差 (ΛCDM vs IDCM, 含巡天零點)")
print("=" * 78)
def highz_contrast(mu_fn, Om=None, lbl=''):
    d = MB - (mu_fn(Om) if Om is not None else mu_fn())
    YW = LT @ d
    XW, P, _ = MODELS['survey+bins']
    beta = P @ (XW.T @ YW)
    nS = len(SURL)
    i, j = nS + 7, nS + 6
    dd = float(beta[i] - beta[j])
    ss = float(math.sqrt(max(0.0, P[i, i] + P[j, j] - 2 * P[i, j])))
    print(f"  {lbl:22s}: 高 z (0.3-2.4) Δ = {dd:+.4f} ± {ss:.4f}  ({dd/ss:+.2f}σ)")
    return dd, ss
dd_l, ss_l = highz_contrast(mu_lcdm, OmX, f'ΛCDM (Ωm={OmX:.2f})')
dd_i, ss_i = highz_contrast(lambda: 5 * np.log10((1 + Z) * R * (1 - 4.0 ** (-np.log(1 + Z) / math.log(4)))
                                                 * (np.log(1 + Z) / math.log(4) + b_spec) * 1e6 / 10), None, 'IDCM')
chk("D1  ★ 高 z 殘差兩模型皆有 (同號且同量級)",
    dd_l > 0 and dd_i > 0 and 0.5 <= dd_l / dd_i <= 2.0,
    f"ΛCDM {dd_l:+.4f} vs IDCM {dd_i:+.4f}  (比 {dd_l/dd_i:.2f})")

print("\n" + "=" * 78)
print(f"O76/44: PASS = {len(PASS)}  FAIL = {len(FAIL)}")
if FAIL:
    print("FAIL 項:")
    for f in FAIL: print("   -", f)
print("=" * 78)

out = {'omega_m': {'const': Om0, 'bins': best['bins'][0], 'survey': best['survey'][0],
                   'survey_bins': OmX},
       'chi2_at_common_Om': c_at, 'chi2_best': {k: best[k][1][k] for k in MODELS},
       'dchi_shape_given_survey': {'LCDM': dchi_l, 'IDCM': dchi_i, 'ratio': dchi_l / dchi_i},
       'highz_contrast': {'LCDM': [dd_l, ss_l], 'IDCM': [dd_i, ss_i]},
       'pass': len(PASS), 'fail': len(FAIL), 'fails': FAIL}
with open(BASE / 'data' / '44_lcdm_survey_freedom.json', 'w') as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("-> data/44_lcdm_survey_freedom.json")
sys.exit(1 if FAIL else 0)
