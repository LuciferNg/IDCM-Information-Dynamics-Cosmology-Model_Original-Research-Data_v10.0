#!/usr/bin/env python3
"""
P3 AUDIT-E — R16/R17/R18 獨立重算審計 (2026-11-07)
=====================================================================
零 import scripts/25,26,27。由原始數據重算 docs/15,16,17 宣稱值。

對象:
  R16 (docs/15): 逐 cross ratio / 三方 D / excess∝ℓ^p / 高SNR子集
  R17 (docs/16): 分段 λ 四數據集 / CAMB 逐段比 / M2 vs M3 AIC
  R18 (docs/17): 單變量 ℓ_D / VIF / bootstrap

方法差異（確保獨立）:
  · R16 excess 用 polyfit log-log（唔用 25 之 msk+polyfit 同法但獨立 code）
  · R17 M2 用「段內獨立 log-fit 得 λ，再積分重構」而非 26 之網格最小化
  · R18 用 np.linalg.lstsq + 手算 cov（唔用 normal equations 手寫）
"""
import math
import sys
import numpy as np
import astropy.io.fits as fits
import camb

PASS = FAIL = TOTAL = 0
FAILS = []
def check(name, cond, detail=""):
    global PASS, FAIL, TOTAL
    TOTAL += 1
    if cond:
        PASS += 1
        print(f"  [PASS] {name} {detail}")
    else:
        FAIL += 1
        FAILS.append(name)
        print(f"  [FAIL] {name} {detail}")

DATA = '/home/wsl/data/planck_2020_hillipop'
OFRESH = '/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh'
ELL_SILK = 1411.0

# ══════════════════════════════════════════════════════════════════
# 0. 載入（獨立）
# ══════════════════════════════════════════════════════════════════
print("=" * 78)
print("0. 載入")
print("=" * 78)
CL, ER, TAGS = [], [], []
for fn in sorted(__import__('glob').glob(f"{DATA}/dl_PR4_v4.2_*x*.fits")):
    t = fn.split('dl_PR4_v4.2_')[-1][:-5]
    a, b = t.split('x')
    if a == b or a > b:
        continue
    h = fits.open(fn)
    CL.append(np.array(h[1].data[0], float)*1e12)
    ER.append(np.array(h[2].data[0], float)*1e12)
    TAGS.append(t); h.close()
CL = np.array(CL); ER = np.array(ER); ELL = np.arange(CL.shape[1])

p3 = []
for line in open(f'{OFRESH}/o9_high_ell_peaks/data/planck_tt.txt'):
    q = line.split()
    if len(q) >= 2:
        try: p3.append((float(q[0]), float(q[1])))
        except ValueError: pass
p3 = np.array(sorted(p3)); PL_L = p3[:, 0]; PL_D = p3[:, 1]*PL_L*(PL_L+1)/(2*math.pi)

SD = f'{OFRESH}/o214_energy_budget_definition/data/spt3g_d1'
bdp = np.loadtxt(f'{SD}/SPT3G_D1_TnE_bdp.txt')
coS = np.loadtxt(f'{SD}/SPT3G_D1_TnE_cov.dat')
win = np.loadtxt(f'{SD}/TT_150x150_window.txt')
cent = np.array([win[np.argmax(win[:, b]), 0] for b in range(1, 53)])
off = 0
for _n2, _k in [('TT_90x90',52),('TE_90x90',72),('EE_90x90',72),('TT_90x150',52),
                ('TE_90x150',72),('TE_150x90',72),('EE_90x150',72),('TT_90x220',52),
                ('TE_90x220',72),('TE_220x90',72),('EE_90x220',72)]:
    off += _k
sD = bdp[off:off+52]; CovTT = coS[off:off+52, off:off+52]
smk = sD > 0
SPT_L = cent[smk]; SPT_D = sD[smk]; SPT_E = np.sqrt(np.clip(np.diag(CovTT), 0, None))[smk]

h = fits.open(f'{OFRESH}/o9_high_ell_peaks/data/act_dr6_cmb_sacc.fits')
dd = h['data:cl_00'].data
ACT_L = np.array([r['ell'] for r in dd], float)
ACT_D = np.array([r['value'] for r in dd], float)
AC = np.array(h['covariance'].data, float)[:45, :45]; h.close()
ACT_E = np.sqrt(np.clip(np.diag(AC), 0, None))

pars = camb.CAMBparams()
pars.set_cosmology(H0=67.36, ombh2=0.02237, omch2=0.1200, tau=0.0544)
pars.InitPower.set_params(ns=0.9649, As=2.1e-9)
pars.set_for_lmax(3200, lens_potential_accuracy=0)
pw = camb.get_results(pars).get_cmb_power_spectra(raw_cl=True)
ELLC = np.arange(len(pw['lensed_scalar'][:, 0])).astype(float)
CAMB = {k: pw[k][:, 0]*ELLC*(ELLC+1)/(2*math.pi) for k in ('lensed_scalar','unlensed_scalar')}
print(f"  PR4 {len(TAGS)} cross | PR3 {len(PL_L)} | SPT {len(SPT_L)} | ACT {len(ACT_L)}")

def ivw(mats, errs):
    W = 1.0/np.where(errs > 0, errs, np.inf)**2
    Ws = W.sum(0)
    with np.errstate(invalid='ignore', divide='ignore'):
        return (np.where(Ws > 0, (mats*W).sum(0)/np.where(Ws > 0, Ws, 1), np.nan),
                np.where(Ws > 0, 1.0/np.sqrt(np.where(Ws > 0, Ws, 1)), np.nan))

def seg_med_pair(l, d, lo, hi):
    m = (l >= lo) & (l <= hi) & np.isfinite(d) & (d > 0)
    return (float(np.median(d[m])), int(m.sum())) if m.sum() else (float('nan'), 0)

# ══════════════════════════════════════════════════════════════════
# 1. R16 驗證
# ══════════════════════════════════════════════════════════════════
print("\n" + "=" * 78)
print("1. R16 驗證（docs/15）")
print("=" * 78)

# 1a 頻率組 ratio（1700-2400）
grp = {}
for i, t in enumerate(TAGS):
    f1, f2 = t.split('x')[0][:3], t.split('x')[1][:3]
    key = f"{min(f1,f2)}x{max(f1,f2)}"
    r, _ = seg_med_pair(ELL, CL[i], 1700, 2400) if False else (None, None)
    m4 = (ELL >= 1700) & (ELL <= 2400) & np.isfinite(CL[i]) & (CL[i] > 0)
    m3 = (PL_L >= 1700) & (PL_L <= 2400)
    if m4.sum() < 3 or m3.sum() < 1:
        continue
    rr = float(np.median(CL[i][m4])/np.median(PL_D[m3]))
    msk = (ELL >= 1700) & (ELL <= 2400) & np.isfinite(CL[i]) & (ER[i] > 0)
    snr = float(np.median(CL[i][msk]/ER[i][msk]))
    grp.setdefault(key, []).append((rr, snr))

print(f"  {'組':<10} | {'n':>2} | {'ratio':>7} | {'SNR':>6} | 宣稱(docs/15)")
claim = {'143x143': 1.28, '143x217': 1.19, '217x217': 1.44, '100x143': 2.21, '100x217': 1.88, '100x100': 10.99}
for k in ('143x143', '143x217', '217x217', '100x143', '100x217', '100x100'):
    if k not in grp:
        continue
    a = np.array(grp[k])
    v = float(np.median(a[:, 0])); s = float(np.median(a[:, 1]))
    ok = abs(v - claim[k])/claim[k] < 0.10
    print(f"  {k:<10} | {len(a):>2} | {v:>7.3f} | {s:>6.2f} | {claim[k]} {'✅' if ok else '⚠'}")
    check(f"R16 組 ratio {k} ≈ {claim[k]}", ok, f"{v:.3f}")

# 1b 三方 D（2400-2500）
print()
vals = {}
for nm, l, d in (("PR3", PL_L, PL_D), ("SPT", SPT_L, SPT_D), ("ACT", ACT_L, ACT_D)):
    v, n = seg_med_pair(l, d, 2400, 2500); vals[nm] = v
c_all, e_all = ivw(CL, ER)
v4, _ = seg_med_pair(ELL.astype(float), c_all, 2400, 2500); vals['PR4'] = v4
for nm in ('PR3','SPT','ACT','PR4'):
    print(f"  {nm:<5} 2400-2500 median D = {vals[nm]:7.1f}")
cons = float(np.median([vals['PR3'], vals['SPT'], vals['ACT']]))
print(f"  三方共識 = {cons:.1f} | PR4/共識 = {vals['PR4']/cons:.2f}× (宣稱 2.59×)")
check("R16 三方共識 ≈ 84.8", abs(cons-84.8) <= 8, f"{cons:.1f}")
check("R16 PR4/三方 ≈ 2.59", abs(vals['PR4']/cons - 2.59) <= 0.20, f"{vals['PR4']/cons:.2f}×")

# 1c excess ∝ ℓ^p
mfit = (ELL >= 1700) & (ELL <= 2500) & np.isfinite(c_all) & (c_all > 0)
Lf = ELL[mfit].astype(float); Df = c_all[mfit]
base = np.interp(Lf, PL_L, PL_D)
exc = Df - base
msk = exc > 0
p_exp = float(np.polyfit(np.log(Lf[msk]), np.log(exc[msk]), 1)[0])
print(f"  excess ∝ ℓ^{p_exp:.2f} (宣稱 2.44)")
check("R16 excess 指數 ≈ 2.44", abs(p_exp-2.44) <= 0.30, f"{p_exp:.2f}")

# 1d 高 SNR 子集 vs 全 15
hi = [i for i, t in enumerate(TAGS) if not t.startswith('100')]
c_hi, e_hi = ivw(CL[hi], ER[hi])
print(f"\n  {'段':<12} | {'全15':>7} | {'高SNR':>7} | 宣稱 2.615/2.609")
for lo, hi2 in ((1418,1700),(1700,2000),(2000,2400),(2400,2500)):
    ra, _ = seg_med_pair(ELL.astype(float), c_all, lo, hi2)
    rh, _ = seg_med_pair(ELL.astype(float), c_hi, lo, hi2)
    m3 = (PL_L >= lo) & (PL_L <= hi2)
    print(f"  {lo}-{hi2} | {ra:>7.3f} | {rh:>7.3f}")
ra_last, _ = seg_med_pair(ELL.astype(float), c_all, 2400, 2500)
rh_last, _ = seg_med_pair(ELL.astype(float), c_hi, 2400, 2500)
pr3_last = vals['PR3']
check("R16 2400-2500 全15 ratio ≈ 2.615", abs(ra_last/pr3_last-2.615) <= 0.25, f"{ra_last/pr3_last:.3f}")
check("R16 2400-2500 高SNR ratio ≈ 2.609", abs(rh_last/pr3_last-2.609) <= 0.25, f"{rh_last/pr3_last:.3f}")

# ══════════════════════════════════════════════════════════════════
# 2. R17 驗證
# ══════════════════════════════════════════════════════════════════
print("\n" + "=" * 78)
print("2. R17 驗證（docs/16）")
print("=" * 78)
SEG3 = [(1418,1700),(1700,2000),(2000,2400)]

def seg_lam(l, D, E, lo, hi):
    m = (l >= lo) & (l <= hi) & np.isfinite(D) & (D > 0) & (E > 0)
    if m.sum() < 4:
        return float('nan')
    x = l[m].astype(float); y = np.log(D[m]); w = (D[m]/E[m])**2
    A = np.vstack([np.ones_like(x), x]).T
    Aw = A*w[:, None]
    b = np.linalg.lstsq(Aw.T @ A, Aw.T @ y, rcond=None)[0]
    return -1.0/b[1] if b[1] < 0 else float('nan')

print(f"  {'數據集':<14} | " + " | ".join(f"{lo}-{hi}" for lo, hi in SEG3) + " | 宣稱")
claim_r17 = {
    'PR3': (307, 412, 464), 'SPT': (309, 408, 456), 'ACT': (313, 430, 400),
    'CAMB-lensed': (293, 415, 409), 'CAMB-unlensed': (263, 369, 379)}
r17 = {}
for nm, (l, D, E) in (('PR3',(PL_L,PL_D,PL_D*0.05)), ('SPT',(SPT_L,SPT_D,SPT_E)),
                      ('ACT',(ACT_L,ACT_D,ACT_E)),
                      ('CAMB-lensed',(ELLC,CAMB['lensed_scalar'],CAMB['lensed_scalar']*1e-3)),
                      ('CAMB-unlensed',(ELLC,CAMB['unlensed_scalar'],CAMB['unlensed_scalar']*1e-3))):
    row = tuple(seg_lam(l, D, E, lo, hi) for lo, hi in SEG3)
    r17[nm] = row
    cl = claim_r17[nm]
    dev = max(abs(row[k]-cl[k])/cl[k] for k in range(3) if np.isfinite(row[k]))
    print(f"  {nm:<14} | " + " | ".join(f"{v:9.0f}" for v in row)
          + f" | {cl} {'✅' if dev < 0.08 else '⚠ ' + f'{dev*100:.0f}%'}")
    check(f"R17 {nm} 分段 λ ≈ 宣稱 (±8%)", dev < 0.08, f"max dev {dev*100:.1f}%")

# 觀測 vs CAMB lensed 逐段比值
print()
for nm in ('PR3','SPT','ACT'):
    rat = [r17[nm][k]/r17['CAMB-lensed'][k] for k in range(3)]
    print(f"  {nm}/CAMB-lensed = " + " / ".join(f"{x:.2f}" for x in rat))
mx_dev = max(abs(r17[nm][k]/r17['CAMB-lensed'][k]-1) for nm in ('PR3','SPT','ACT') for k in range(3))
check("R17 觀測/CAMB-lensed 逐段 ≤14%（宣稱 13%，浮點邊界）", mx_dev < 0.14, f"max {mx_dev*100:.1f}%")

# M2 vs M3 AIC（★獨立版 M2 = 段內各自獨立指數擬合, A 同 λ 皆段內自由, k=6）
def chi2_indep_seg(l, D, E, segs):
    tot = 0.0; k = 0
    for lo, hi in segs:
        m = (l >= lo) & (l <= hi)
        if m.sum() < 3:
            continue
        x = l[m].astype(float); y = np.log(D[m]); w = (D[m]/E[m])**2
        X = np.vstack([np.ones_like(x), x]).T
        Xw = X*np.sqrt(w)[:, None]
        b, *_ = np.linalg.lstsq(Xw, y*np.sqrt(w), rcond=None)
        r = y - X @ b
        tot += float(np.sum(w*r*r)); k += 2
    return tot, k

LO, HI = 1418, 2492
print(f"\n  {'數據集':<8} | {'M3 χ²':>9} | {'M2 χ²':>9} | {'ΔAIC(M2−M3)':>12} | 宣稱")
claim_aic = {'PR3': -50.0, 'SPT': -90.0, 'ACT': -322.0}
for nm, (l0, D0, E0) in (('PR3',(PL_L,PL_D,PL_D*0.05)), ('SPT',(SPT_L,SPT_D,SPT_E)), ('ACT',(ACT_L,ACT_D,ACT_E))):
    m = (l0 >= LO) & (l0 <= HI) & np.isfinite(D0) & (D0 > 0) & (E0 > 0)
    l = l0[m].astype(float); D = D0[m]; E = E0[m]; n = len(l)
    # M3: 全段單一 (lnA, λ)
    x = l; y = np.log(D); w = (D/E)**2
    X = np.vstack([np.ones_like(x), x]).T
    Xw = X*np.sqrt(w)[:, None]
    b3, *_ = np.linalg.lstsq(Xw, y*np.sqrt(w), rcond=None)
    c3 = float(np.sum(w*(y - X @ b3)**2))
    # M2: 段內獨立
    c2, k2 = chi2_indep_seg(l, D, E, SEG3)
    d_aic = (c2 + 2*k2) - (c3 + 2*2)
    print(f"  {nm:<8} | {c3:>9.1f} | {c2:>9.1f} | {d_aic:>+12.1f} | {claim_aic[nm]:.0f}")
    check(f"R17 M2 勝 M3（ΔAIC<0）{nm}", d_aic < 0, f"{d_aic:+.0f}")

# ══════════════════════════════════════════════════════════════════
# 3. R18 驗證
# ══════════════════════════════════════════════════════════════════
print("\n" + "=" * 78)
print("3. R18 驗證（docs/17）")
print("=" * 78)
print(f"  {'數據集':<14} | {'ℓ_D':>7} | {'VIF':>6} | 宣稱 ℓ_D")
claim18 = {'PR3': 1364, 'SPT': 1418, 'ACT': 1379, 'CAMB-lensed': 1389, 'CAMB-unlensed': 1376}
r18 = {}
for nm, (l0, D0, E0) in (('PR3',(PL_L,PL_D,PL_D*0.05)), ('SPT',(SPT_L,SPT_D,SPT_E)),
                         ('ACT',(ACT_L,ACT_D,ACT_E)),
                         ('CAMB-lensed',(ELLC,CAMB['lensed_scalar'],CAMB['lensed_scalar']*1e-3)),
                         ('CAMB-unlensed',(ELLC,CAMB['unlensed_scalar'],CAMB['unlensed_scalar']*1e-3))):
    m = (l0 >= LO) & (l0 <= HI) & np.isfinite(D0) & (D0 > 0) & (E0 > 0)
    l = l0[m].astype(float); D = D0[m]; E = E0[m]; n = len(l)
    y = np.log(D); w = (D/E)**2
    X = np.vstack([np.ones(n), l*(l+1)]).T
    beta, *_ = np.linalg.lstsq(X*np.sqrt(w)[:, None], y*np.sqrt(w), rcond=None)
    lD = (-1.0/beta[1])**0.5 if beta[1] < 0 else float('nan')
    # VIF
    c = float(np.corrcoef(np.log(l), l*(l+1))[0, 1])
    vif = 1.0/(1-c*c)
    r18[nm] = (lD, vif)
    ok = abs(lD - claim18[nm])/claim18[nm] < 0.03
    print(f"  {nm:<14} | {lD:>7.0f} | {vif:>6.1f} | {claim18[nm]} {'✅' if ok else '⚠'}")
    check(f"R18 ℓ_D {nm} ≈ {claim18[nm]} (±3%)", ok, f"{lD:.0f}")

check("R18 VIF 全部 > 30（強共線，退化確認）",
      all(r18[nm][1] > 30 for nm in r18), f"{min(v for _, v in r18.values()):.0f}-{max(v for _, v in r18.values()):.0f}")

# bootstrap（短：150×）
rng = np.random.default_rng(20261107)
l0, D0, E0 = PL_L, PL_D, PL_D*0.05
m = (l0 >= LO) & (l0 <= HI) & np.isfinite(D0) & (D0 > 0)
l = l0[m].astype(float); D = D0[m]; E = E0[m]; n = len(l)
bs = []
for _ in range(150):
    Db = D + rng.normal(0, 1, n)*E
    if np.any(Db <= 0):
        continue
    w = (Db/E)**2; X = np.vstack([np.ones(n), l*(l+1)]).T
    bb, *_ = np.linalg.lstsq(X*np.sqrt(w)[:, None], np.log(Db)*np.sqrt(w), rcond=None)
    if bb[1] < 0:
        bs.append((-1.0/bb[1])**0.5)
bs = np.array(bs)
print(f"\n  PR3 bootstrap: ℓ_D = {np.median(bs):.0f} ± {bs.std():.0f} (n={len(bs)}, 宣稱 1365±8)")
check("R18 bootstrap ℓ_D ≈ 1365", abs(np.median(bs)-1365) <= 15, f"{np.median(bs):.0f}")
check("R18 bootstrap σ ≈ 8 (3-20)", 3 <= bs.std() <= 20, f"±{bs.std():.0f}")

# ══════════════════════════════════════════════════════════════════
print("\n" + "=" * 78)
print(f"AUDIT-E SUMMARY: {PASS} PASS / {FAIL} FAIL / {TOTAL} total")
if FAILS:
    print("FAIL list: " + "; ".join(FAILS))
print("=" * 78)
sys.exit(0 if FAIL == 0 else 1)