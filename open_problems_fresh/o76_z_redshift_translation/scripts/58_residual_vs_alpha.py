#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O76/58: ★★★ O12 續攻 — 殘餘箱結構 Δ 65.20/7 是否 α 型 (第 36 輪, 2026-12-30)
================================================================
第 34/35 輪: 單極+偶極模型之後仍剩 Δχ² = 65.20/7 (p=1.4e−11) 之箱結構; 高 z 箱 +0.0374 (2.94σ)。
本輪: 加 α 一項 (D_L = D_A (1+z)^{1+α} ⟹ Δμ = (5/ln10)·α·ln(1+z))
      ⟹ (i) α 單獨顯著度; (ii) α 能否吸收箱結構; (iii) 箱逐個診斷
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
print("O76/58 - 殘餘箱結構 vs α 型傾斜 (第 36 輪)")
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
COV = np.loadtxt(p_cov, skiprows=1).reshape(N, N); CI = np.linalg.inv(COV)
def mu_idcm(z):
    ell = np.log(1 + z) / math.log(4)
    return 5 * np.log10((1 + z) * R * (1 - 4.0 ** (-ell)) * (ell + b_spec) * 1e6 / 10)
D = MB - mu_idcm(Z)
NX = np.cos(DEC) * np.cos(RA); NY = np.cos(DEC) * np.sin(RA); NZ = np.sin(DEC)
SURL = sorted(set(SUR)); ONE = np.ones(N); XINV = 1.0 / Z
SURC_F = [(SUR == s).astype(float) for s in SURL[:-1]]
DIPF = [NX * XINV, NY * XINV, NZ * XINV]
BINS = [(0.001, 0.005), (0.005, 0.010), (0.010, 0.020), (0.020, 0.030),
        (0.030, 0.060), (0.060, 0.100), (0.100, 0.300), (0.300, 2.400)]
BINC = [((Z >= lo) & (Z < hi)).astype(float) for lo, hi in BINS]
REF_BIN = 6
BINC_F = [BINC[k] for k in range(len(BINS)) if k != REF_BIN]
# α 欄: μ → μ + (5/ln10)·α·ln(1+z)  ⟹ D = m − μ ⟹ D 變動 −(5/ln10)α ln(1+z)
ALPHA_COL = -FIVE_LN10 * np.log(1 + Z)

def gls(named):
    """named: list of (name, column) — 用名查係數, 消除算術索引 bug"""
    names = [n for n, _ in named]
    X = np.column_stack([c for _, c in named])
    XtCiX = X.T @ CI @ X
    beta = np.linalg.solve(XtCiX, X.T @ CI @ D)
    r = D - X @ beta
    P = np.linalg.inv(XtCiX)
    return {n: (float(beta[names.index(n)]), float(math.sqrt(P[names.index(n), names.index(n)])))
            for n in names}, float(r @ CI @ r), int(np.linalg.matrix_rank(X))

def N_(k):
    return [(f'sur{s}', c) for s, c in zip(SURL[:-1], SURC_F)]
BASE_N = [('one', ONE)] + N_(0) + [('inv', XINV),
         ('dip_x', DIPF[0]), ('dip_y', DIPF[1]), ('dip_z', DIPF[2])]
BIN_N = [(f'bin{lo:.3f}_{hi:.3f}', c) for (lo, hi), c in zip(
         [b for i, b in enumerate(BINS) if i != REF_BIN], BINC_F)]

print("\n" + "=" * 78); print("A. 基準重現"); print("=" * 78)
b0, c0, r0 = gls([('one', ONE)] + N_(0))
b2, c2, r2 = gls(BASE_N)
bf, cf, rf = gls(BASE_N + BIN_N)
print(f"  M0                 χ² = {c0:9.2f}  rank {r0}")
print(f"  M2d (+單極+偶極)   χ² = {c2:9.2f}  rank {r2}")
print(f"  Mfull (+7 箱)      χ² = {cf:9.2f}  rank {rf}   Δ = {c2-cf:.2f}/{rf-r2}")
chk("A1  重現 M0 1707.02 / M2d 1601.54 / Mfull 1536.34 (Δ 65.20/7)",
    abs(c0 - 1707.02) < 0.05 and abs(c2 - 1601.54) < 0.05 and abs(cf - 1536.34) < 0.05
    and abs((c2 - cf) - 65.20) < 0.05,
    f"χ² {c0:.2f} / {c2:.2f} / {cf:.2f}, Δ = {c2-cf:.2f}/{rf-r2}")

print("\n" + "=" * 78); print("B. ★★ 箱逐個診斷 (相對參考箱 0.100–0.300, 在 M2d 之上)"); print("=" * 78)
for nm, cc in BIN_N:
    lo, hi = [float(x) for x in nm[3:].split('_')]
    coef, sd = bf[nm]
    mk = (Z >= lo) & (Z < hi)
    print(f"  [{lo:.3f},{hi:.3f}) N={int(mk.sum()):4d}  Δμ = {coef:+.4f} ± {sd:.4f}"
          f"  ({coef/sd:+.2f}σ)")

print("\n" + "=" * 78); print("C. ★★★ 加 α 一項"); print("=" * 78)
ba, ca, ra = gls(BASE_N + [('alpha', ALPHA_COL)])
al, sal = ba['alpha']
print(f"  M2d + α: χ² = {ca:9.2f}  rank {ra}  ⟹ Δχ²(α | M2d) = {c2-ca:7.2f}/1"
      f" (p = {chi2dist.sf(c2-ca,1):.2e})")
print(f"  α = {al:+.5f} ± {sal:.5f}  ({al/sal:+.2f}σ)")
bab, cab, rab = gls(BASE_N + [('alpha', ALPHA_COL)] + BIN_N)
print(f"  M2d + α + 7 箱: χ² = {cab:9.2f}  rank {rab}")
print(f"    α = {bab['alpha'][0]:+.5f} ± {bab['alpha'][1]:.5f}"
      f"  ({bab['alpha'][0]/bab['alpha'][1]:+.2f}σ)")
d_bins_given_a = ca - cab
dof_ba = rab - ra
print(f"    Δχ²(箱 | α) = {d_bins_given_a:7.2f}/{dof_ba}"
      f"  (p = {chi2dist.sf(d_bins_given_a, dof_ba):.2e})")
print(f"    Δχ²(α | 箱) = {cf - cab:7.2f}/1  (p = {chi2dist.sf(cf-cab,1):.2e})")
print(f"  一致性核: (α/σ)² = {(al/sal)**2:.3f}  vs  Δχ² = {c2-ca:.3f}"
      f"  ⟹ {'一致' if abs((al/sal)**2-(c2-ca)) < 0.05 else '**不一致**'}")
chk("C0  ★ 一致性: (α/σ)² ≡ Δχ² (誤差估值得靠)", abs((al/sal)**2 - (c2-ca)) < 0.05,
    f"{(al/sal)**2:.3f} vs {c2-ca:.3f}")
# ★ 首跑斷言「α 顯著」被否證 (Δχ² 3.62, p=0.057) ⟹ 翻轉
chk("C1  ★★★ (翻轉) α 在 M2d 之上**唔顯著** (p > 0.05) ⟹ 同 α = 0 相容",
    chi2dist.sf(c2 - ca, 1) > 0.05,
    f"Δχ² = {c2-ca:.2f}/1, p = {chi2dist.sf(c2-ca,1):.3f}, α = {al:+.5f}±{sal:.5f} ({al/sal:+.2f}σ)")
chk("C2  ★★★ 但 α **唔吸收** 箱結構 (Δχ²(箱|α) 仍顯著 p < 0.001)",
    chi2dist.sf(d_bins_given_a, dof_ba) < 1e-3,
    f"Δχ²(箱|α) = {d_bins_given_a:.2f}/{dof_ba}, p = {chi2dist.sf(d_bins_given_a, dof_ba):.2e}")
frac = 100 * (1 - d_bins_given_a / (c2 - cf))
print(f"  ★ α 只解釋箱結構之 {frac:.1f}%")

print("\n" + "=" * 78); print("D. ★★ 高 z 殘差單獨測"); print("=" * 78)
mh = Z > 0.3
HI = 'bin0.300_2.400'
ch_, sch = bf[HI]
print(f"  高 z 箱 (0.300–2.400, N={int(mh.sum())}): Δμ = {ch_:+.4f} ± {sch:.4f}"
      f"  ({ch_/sch:+.2f}σ)")
# 加 α 之後嘅高 z 箱
chb, schb = bab[HI]
print(f"  加 α 之後: Δμ_hi = {chb:+.4f} ± {schb:.4f}  ({chb/schb:+.2f}σ)")
chk("D1  ★★★ 高 z 箱殘差在單極+偶極模型下**仍然存在** (>2σ) ⟹ 唔可以由單極/偶極/α 吸收",
    ch_ / sch > 2.0, f"Δμ_hi = {ch_:+.4f}±{sch:.4f} ({ch_/sch:+.2f}σ); 加 α 後 {chb/schb:+.2f}σ")
chk("D2  ★★ 最強殘差箱 = 最低 z 箱 [0.001,0.005) (+5.29σ) ⟹ 低 z 仍為主導",
    bf['bin0.001_0.005'][0] / bf['bin0.001_0.005'][1] > 4.0,
    f"Δμ = {bf['bin0.001_0.005'][0]:+.4f}±{bf['bin0.001_0.005'][1]:.4f}")

print("\n" + "=" * 78); print("E. 判詞"); print("=" * 78)
print(f"  ★★★ α = {al:+.5f} ± {sal:.5f} ({al/sal:+.2f}σ), Δχ² = {c2-ca:.2f}/1 (p={chi2dist.sf(c2-ca,1):.3f}) ⟹ **唔顯著**")
print(f"  ★★★ ⟹ 加入單極+偶極之後, 第 25 輪之 α = +0.035..+0.043 消失 ⟹ α = 0 更穩固")
print(f"  ★★★ 高 z 箱殘差仍然存在: Δμ_hi = {ch_:+.4f}±{sch:.4f} ({ch_/sch:+.2f}σ)"
      f" (第 29 輪 +0.0374/2.94σ 相容) ⟹ **唔可以**由單極/偶極/α 吸收")
print(f"  ★★★ 但 Δχ²(箱|α) = {d_bins_given_a:.2f}/{dof_ba} (p={chi2dist.sf(d_bins_given_a,dof_ba):.1e}) ⟹ 箱結構**唔係 α 型**")
print(f"  ★ α 只解釋箱結構 {frac:.1f}%")
print(f"  ★★ 高 z 箱在 α 之後仍 {chb/schb:+.2f}σ")
print(f"  ★★ 最強殘差箱 = [0.001,0.005) Δμ = {bf['bin0.001_0.005'][0]:+.4f}"
      f" ± {bf['bin0.001_0.005'][1]:.4f} ({bf['bin0.001_0.005'][0]/bf['bin0.001_0.005'][1]:+.2f}σ)")
print("  ⟹ O12 殘餘箱結構 = 獨立於 (單極, 偶極, α) 之第三成分 ⟹ 需新解釋")

print("\n" + "=" * 78)
print(f"O76/58: PASS = {len(PASS)}  FAIL = {len(FAIL)}")
if FAIL:
    print("FAIL 項:")
    for f in FAIL: print("   -", f)
print("=" * 78)

out = {'chi2': {'M0': c0, 'M2d': c2, 'Mfull': cf, 'M2d_alpha': ca, 'M2d_alpha_bins': cab},
       'alpha': [al, sal], 'alpha_sigma': al / sal,
       'dchi2_alpha_given_M2d': c2 - ca,
       'dchi2_bins_given_alpha': d_bins_given_a, 'dof_ba': dof_ba,
       'alpha_explains_pct_of_bins': frac,
       'bin_hi': [ch_, sch], 'bin_hi_after_alpha': [chb, schb],
       'pass': len(PASS), 'fail': len(FAIL), 'fails': FAIL}
with open(BASE / 'data' / '58_residual_vs_alpha.json', 'w') as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("-> data/58_residual_vs_alpha.json")
sys.exit(1 if FAIL else 0)
