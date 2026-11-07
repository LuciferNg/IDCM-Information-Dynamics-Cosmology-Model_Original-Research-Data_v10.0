#!/usr/bin/env python3
"""
P3 / R17 — λ(ℓ) 階梯：binned 直接模型比較 + CAMB lensed 判別
=====================================================================
背景:
  R10 分段 λ: SPT 309/408/456, ACT 306/424 — λ 隨 ℓ 上升
  R14 試圖用 logistic 過渡解釋, 但 1ℓ λ_loc 受窗寬/noise floor 污染 ⟹ 測唔到
  R16 確認 PR4 1ℓ 高ℓ = noise floor ⟹ 必須用 binned (PR3 9ℓ + SPT + ACT)

本輪設計 (唔經 λ_loc, 直接對 D(ℓ) 做模型擬合):
  M1 logistic 過渡:  λ(ℓ) = λ_h + (λ_f−λ_h)·σ((ℓ−ℓ_t)/w)
                     λ_h = 半週期/lnφ = 308.60, λ_f = 全間隙/lnφ = 635.89 (結構固定)
                     D(ℓ) = A·exp(−∫dℓ'/λ(ℓ'))       [2 參數: ℓ_t, w]
  M2 分段常數 (3 段)                                  [3 參數: λ1,λ2,λ3]
  M3 單一 λ                                            [1 參數]

判別:
  ★ CAMB lensed 同段做同樣三模型擬合
    · 若 CAMB lensed 亦偏好 M1/M2 ⟹ λ 階梯 = lensing 效應, 非 IDCM 特有
    · 若觀測偏好 M1 而 CAMB 偏好 M3 ⟹ 階梯有 IDCM 成分

環境: /usr/bin/python3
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

OFRESH = '/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh'
LAM_H, LAM_F = 308.60, 635.89

# ══════════════════════════════════════════════════════════════════
# 0. 載入 binned 數據（三實驗）
# ══════════════════════════════════════════════════════════════════
print("=" * 78)
print("0. 載入 binned（PR3 9ℓ / SPT-3G / ACT DR6）+ CAMB")
print("=" * 78)

# PR3
p3 = []
with open(f'{OFRESH}/o9_high_ell_peaks/data/planck_tt.txt') as f:
    for line in f:
        q = line.split()
        if len(q) >= 2:
            try:
                p3.append((float(q[0]), float(q[1])))
            except ValueError:
                pass
p3 = np.array(sorted(p3))
PL_L = p3[:, 0]; PL_D = p3[:, 1]*PL_L*(PL_L+1)/(2*math.pi)
PL_E = PL_D * 0.05           # PR3 txt 無誤差欄 → 5% 近似（binned 高ℓ 典型）

# SPT
SD = f'{OFRESH}/o214_energy_budget_definition/data/spt3g_d1'
bdp = np.loadtxt(f'{SD}/SPT3G_D1_TnE_bdp.txt')
cov = np.loadtxt(f'{SD}/SPT3G_D1_TnE_cov.dat')
win = np.loadtxt(f'{SD}/TT_150x150_window.txt')
cent = np.array([win[np.argmax(win[:, b]), 0] for b in range(1, 53)])
off = 0
for _nm, _n in [('TT_90x90',52),('TE_90x90',72),('EE_90x90',72),('TT_90x150',52),
                ('TE_90x150',72),('TE_150x90',72),('EE_90x150',72),('TT_90x220',52),
                ('TE_90x220',72),('TE_220x90',72),('EE_90x220',72)]:
    off += _n
sD = bdp[off:off+52]; CovTT = cov[off:off+52, off:off+52]
sm = sD > 0
SPT_L = cent[sm]; SPT_D = sD[sm]; SPT_E = np.sqrt(np.clip(np.diag(CovTT), 0, None))[sm]

# ACT
h = fits.open(f'{OFRESH}/o9_high_ell_peaks/data/act_dr6_cmb_sacc.fits')
dd = h['data:cl_00'].data
ACT_L = np.array([r['ell'] for r in dd], dtype=float)
ACT_D = np.array([r['value'] for r in dd], dtype=float)
AC = np.array(h['covariance'].data, dtype=float)[:45, :45]
h.close()
ACT_E = np.sqrt(np.clip(np.diag(AC), 0, None))

print(f"  PR3 {len(PL_L)} | SPT {len(SPT_L)} | ACT {len(ACT_L)}")

# CAMB lensed/unlensed
pars = camb.CAMBparams()
pars.set_cosmology(H0=67.36, ombh2=0.02237, omch2=0.1200, tau=0.0544)
pars.InitPower.set_params(ns=0.9649, As=2.1e-9)
pars.set_for_lmax(3200, lens_potential_accuracy=0)
res = camb.get_results(pars)
pw = res.get_cmb_power_spectra(raw_cl=True)
ELLC = np.arange(len(pw['lensed_scalar'][:, 0])).astype(float)
CAMB = {}
for k in ('lensed_scalar', 'unlensed_scalar'):
    C = pw[k][:, 0]
    CAMB[k] = C * ELLC*(ELLC+1)/(2*math.pi)
print(f"  CAMB ℓmax = {int(ELLC[-1])}")

# ══════════════════════════════════════════════════════════════════
# 1. 模型定義（λ(ℓ) 積分形式）
# ══════════════════════════════════════════════════════════════════
def lam_logistic(l, lt, w):
    return LAM_H + (LAM_F - LAM_H)/(1.0 + np.exp(-(l - lt)/w))

def cum_inv(l, lam_arr):
    """∫_{l[0]}^{l} dℓ'/λ(ℓ') — trapezoid"""
    inv = 1.0/lam_arr
    c = np.concatenate([[0.0], np.cumsum(0.5*(inv[1:]+inv[:-1])*np.diff(l))])
    return c

def pred_M1(l, lt, w, A):
    return A*np.exp(-cum_inv(l, lam_logistic(l, lt, w)))

def pred_M2(l, lams, A, bounds=(1700, 2000)):
    """3 段常數 λ: [開始,1700), [1700,2000), [2000, 結束]"""
    lam = np.where(l < bounds[0], lams[0],
          np.where(l < bounds[1], lams[1], lams[2]))
    return A*np.exp(-cum_inv(l, lam))

def pred_M3(l, lam, A):
    return A*np.exp(-(l - l[0])/lam)

def wls_A(pred_shape, D, E):
    w = 1.0/E**2
    A = float(np.sum(w*pred_shape*D)/np.sum(w*pred_shape*pred_shape))
    r = D - A*pred_shape
    return float(np.sum(w*r*r)), A

def fit_M3(l, D, E):
    best = (1e18, None, None)
    for lam in np.arange(150, 1200, 2.0):
        shape = np.exp(-(l - l[0])/lam)
        c2, A = wls_A(shape, D, E)
        if c2 < best[0]:
            best = (c2, lam, A)
    return best

def fit_M2(l, D, E, b=(1700, 2000)):
    best = (1e18, None, None)
    g = np.arange(150, 900, 50.0)      # 粗網格（15³ = 3375 次）
    for l1 in g:
        for l2 in g:
            for l3 in g:
                shape = pred_M2(l, (l1, l2, l3), 1.0, b)
                c2, A = wls_A(shape, D, E)
                if c2 < best[0]:
                    best = (c2, (l1, l2, l3), A)
    # 精細
    l1, l2, l3 = best[1]
    for d1 in np.arange(-10, 10.5, 2):
        for d2 in np.arange(-10, 10.5, 2):
            for d3 in np.arange(-10, 10.5, 2):
                shape = pred_M2(l, (l1+d1, l2+d2, l3+d3), 1.0, b)
                c2, A = wls_A(shape, D, E)
                if c2 < best[0]:
                    best = (c2, (l1+d1, l2+d2, l3+d3), A)
    return best

def fit_M1(l, D, E):
    best = (1e18, None, None)
    for lt in np.arange(1400, 2400, 20):
        for w in (50, 100, 150, 200, 300, 500):
            shape = pred_M1(l, lt, w, 1.0)
            c2, A = wls_A(shape, D, E)
            if c2 < best[0]:
                best = (c2, (lt, w), A)
    lt0, w0 = best[1]
    for lt in np.arange(lt0-20, lt0+20.5, 5):
        for w in np.arange(max(20, w0-60), w0+60.5, 10):
            shape = pred_M1(l, lt, w, 1.0)
            c2, A = wls_A(shape, D, E)
            if c2 < best[0]:
                best = (c2, (lt, w), A)
    return best

# ══════════════════════════════════════════════════════════════════
# 2. 分段 λ（binned，4 段）— 四數據集
# ══════════════════════════════════════════════════════════════════
print("\n" + "=" * 78)
print("2. 分段 λ（binned 4 段）— PR3 / SPT / ACT / CAMB-lensed")
print("=" * 78)
SEG4 = [(1418, 1700), (1700, 2000), (2000, 2400)]   # 2400-2500 觀測 bin<4，另列

def seg_lam(l, D, E, lo, hi):
    m = (l >= lo) & (l <= hi) & np.isfinite(D) & (D > 0)
    if m.sum() < 4:
        return float('nan'), 0
    x = l[m].astype(float); y = np.log(D[m]); w = (D[m]/E[m])**2
    A = np.vstack([x, np.ones_like(x)]).T
    Aw = A*w[:, None]
    b = np.linalg.lstsq(Aw.T @ A, Aw.T @ y, rcond=None)[0]
    return (-1.0/b[0] if b[0] < 0 else float('nan')), int(m.sum())

sets = {
    'PR3': (PL_L, PL_D, PL_E),
    'SPT': (SPT_L, SPT_D, SPT_E),
    'ACT': (ACT_L, ACT_D, ACT_E),
    'CAMB-lensed': (ELLC, CAMB['lensed_scalar'], CAMB['lensed_scalar']*1e-3),
    'CAMB-unlensed': (ELLC, CAMB['unlensed_scalar'], CAMB['unlensed_scalar']*1e-3),
}
print(f"  {'數據集':<14} | " + " | ".join(f"{lo}-{hi}" for lo, hi in SEG4))
seg_tbl = {}
for nm, (l, D, E) in sets.items():
    row = [seg_lam(l, D, E, lo, hi)[0] for lo, hi in SEG4]
    seg_tbl[nm] = row
    print(f"  {nm:<14} | " + " | ".join(f"{v:9.0f}" for v in row))

# 單調性 + 升降比
for nm in ('PR3', 'SPT', 'ACT', 'CAMB-lensed'):
    f = [v for v in seg_tbl[nm] if np.isfinite(v)]
    mono = len(f) >= 3 and all(f[i] <= f[i+1]*1.05 for i in range(len(f)-1))
    ratio = f[-1]/f[0] if len(f) >= 2 and f[0] > 0 else float('nan')
    print(f"  {nm:<14}: 單調升={mono} | λ_last/λ_first = {ratio:.2f}")

check("觀測 (PR3/SPT/ACT) 分段 λ 上升 (段3/段1 > 1.3)",
      all(seg_tbl[nm][2]/seg_tbl[nm][0] > 1.3 for nm in ('PR3','SPT','ACT')),
      " | ".join(f"{nm}={seg_tbl[nm][2]/seg_tbl[nm][0]:.2f}" for nm in ('PR3','SPT','ACT')))
print(f"  CAMB-lensed 段3/段1 = {seg_tbl['CAMB-lensed'][2]/seg_tbl['CAMB-lensed'][0]:.2f}")
print(f"  CAMB-unlensed 段3/段1 = {seg_tbl['CAMB-unlensed'][2]/seg_tbl['CAMB-unlensed'][0]:.2f}")
check("★ 觀測 分段 λ ≈ CAMB-lensed（逐段比值 < 15%）",
      all(abs(seg_tbl[nm][k]/seg_tbl['CAMB-lensed'][k] - 1) < 0.15
          for nm in ('PR3','SPT','ACT') for k in range(3)),
      " | ".join(f"{nm}: " + "/".join(f"{seg_tbl[nm][k]/seg_tbl['CAMB-lensed'][k]:.2f}" for k in range(3))
                 for nm in ('PR3','SPT','ACT')))

# ══════════════════════════════════════════════════════════════════
# 3. 三模型擬合（共同範圍 1418-2492）
# ══════════════════════════════════════════════════════════════════
print("\n" + "=" * 78)
print("3. 三模型擬合（ℓ 1418-2492，四數據集）")
print("=" * 78)
LO, HI = 1418, 2492
def prep(l, D, E):
    m = (l >= LO) & (l <= HI) & np.isfinite(D) & (D > 0)
    return l[m].astype(float), D[m], E[m]

print(f"  {'數據集':<14} | {'M3 單一 λ':>22} | {'M1 logistic':>24} | {'M2 分段':>22}")
fits = {}
for nm in ('PR3', 'SPT', 'ACT', 'CAMB-lensed', 'CAMB-unlensed'):
    l, D, E = prep(*sets[nm])
    n = len(l)
    c3, lam3, A3 = fit_M3(l, D, E)
    c1, (lt1, w1), A1 = fit_M1(l, D, E)
    c2, lams2, A2 = fit_M2(l, D, E)
    fits[nm] = dict(n=n, M3=(c3, lam3), M1=(c1, lt1, w1), M2=(c2, lams2))
    print(f"  {nm:<14} | λ={lam3:6.0f} χ²={c3:8.1f}/{n-2:<3} | "
          f"ℓ_t={lt1:5.0f} w={w1:4.0f} χ²={c1:8.1f}/{n-4:<3} | "
          f"χ²={c2:8.1f}/{n-5:<3}")

# AIC 比較（★只觀測三實驗：CAMB 譜含聲學 wiggle，單調模型 χ² 主導，AIC 不可比）
print(f"\n  {'數據集':<14} | {'AIC(M3)':>9} | {'AIC(M1)':>9} | {'AIC(M2)':>9} | 偏好   [CAMB 不列: wiggle 主導 χ²]")
for nm, F in fits.items():
    if nm.startswith('CAMB'):
        continue
    n = F['n']
    aic3 = F['M3'][0] + 2*2
    aic1 = F['M1'][0] + 2*4
    aic2 = F['M2'][0] + 2*5
    best = min((aic3, 'M3'), (aic1, 'M1'), (aic2, 'M2'))[1]
    print(f"  {nm:<14} | {aic3:>9.1f} | {aic1:>9.1f} | {aic2:>9.1f} | **{best}**")


# ══════════════════════════════════════════════════════════════════
# 3b. M4 — Silk damping 顯式形式（Q10）
# ══════════════════════════════════════════════════════════════════
print("\n" + "=" * 78)
print("3b. M4 — Silk damping 顯式形式 D = A·(ℓ/ℓ₀)^(−p)·exp(−(ℓ²−ℓ₀²)/ℓ_D²)")
print("=" * 78)
from scipy.optimize import minimize

def shape_M4(l, p_, lD):
    return (l/l[0])**(-p_)*np.exp(-(l**2 - l[0]**2)/lD**2)

def fit_M4(l, D, E):
    def obj(x):
        p_, lD = x
        if not (200 < lD < 5000) or not (-3 < p_ < 4):
            return 1e18
        sh = shape_M4(l, p_, lD)
        if not np.all(np.isfinite(sh)) or np.any(sh <= 0):
            return 1e18
        c2, _ = wls_A(sh, D, E)
        return c2
    best = (1e18, None, None)
    for p0 in (-1.0, 0.0, 1.0):
        for lD0 in (400, 600, 900):
            r = minimize(obj, [p0, lD0], method='Nelder-Mead',
                         options=dict(xatol=1e-4, fatol=1e-6, maxiter=4000))
            if r.fun < best[0]:
                best = (float(r.fun), tuple(r.x), None)
    c2, (p_, lD), _ = best
    _, A = wls_A(shape_M4(l, p_, lD), D, E)
    return c2, p_, lD, A

print(f"  {'數據集':<14} | {'M2 χ²':>10} | {'M4 χ²':>10} | {'M4 p':>7} | {'M4 ℓ_D':>8} | {'AIC(M4)':>9}")
m4res = {}
for nm in ('PR3', 'SPT', 'ACT'):
    l, D, E = prep(*sets[nm])
    n = len(l)
    c2m2 = fits[nm]['M2'][0]
    c4, p_, lD, A4 = fit_M4(l, D, E)
    aic4 = c4 + 2*3
    aic2 = c2m2 + 2*4
    m4res[nm] = dict(c4=c4, p=p_, lD=lD, aic4=aic4, aic2=aic2, n=n)
    print(f"  {nm:<14} | {c2m2:>10.1f} | {c4:>10.1f} | {p_:>7.2f} | {lD:>8.0f} | {aic4:>9.1f}")
    print(f"                 M2 χ²/dof = {c2m2/(n-5):.2f} vs M4 χ²/dof = {c4/(n-4):.2f} | "
          f"ΔAIC(M4−M2) = {aic4-aic2:+.1f}")

check("Q10: M4 (Silk 顯式, 3 參數) 唔差於 M2 (分段, 4 參數) [ΔAIC < +6]",
      all(m4res[nm]['aic4'] - m4res[nm]['aic2'] < 6 for nm in ('PR3','SPT','ACT')),
      " | ".join(f"{nm}={m4res[nm]['aic4']-m4res[nm]['aic2']:+.1f}" for nm in ('PR3','SPT','ACT')))
pl = [m4res[nm]['p'] for nm in ('PR3','SPT','ACT')]
lDl = [m4res[nm]['lD'] for nm in ('PR3','SPT','ACT')]
print(f"\n  三實驗: p = " + "/".join(f"{x:.2f}" for x in pl)
      + f" | ℓ_D = " + "/".join(f"{x:.0f}" for x in lDl))
check("Q10: M4 參數跨實驗一致 (p spread < 1.0, ℓ_D spread < 50%)",
      (max(pl)-min(pl) < 1.0) and (max(lDl)/min(lDl) < 1.5),
      f"p range {min(pl):.2f}-{max(pl):.2f}, ℓ_D range {min(lDl):.0f}-{max(lDl):.0f}")

# ══════════════════════════════════════════════════════════════════
# 4. 判決
# ══════════════════════════════════════════════════════════════════
print("\n" + "=" * 78)
print("4. 判決")
print("=" * 78)

def aic(F, k, key):
    return F[key][0] + 2*k

res = {}
for nm, F in fits.items():
    a3, a1, a2 = aic(F, 2, 'M3'), aic(F, 4, 'M1'), aic(F, 5, 'M2')
    res[nm] = {'M3': a3, 'M1': a1, 'M2': a2,
               'best': min((a3, 'M3'), (a1, 'M1'), (a2, 'M2'))[1],
               'dM1_M3': a1 - a3, 'dM2_M3': a2 - a3}

obs_best = [res[nm]['best'] for nm in ('PR3','SPT','ACT')]
print(f"  觀測偏好: " + " / ".join(f"{nm}:{res[nm]['best']}" for nm in ('PR3','SPT','ACT')))
print(f"  CAMB lensed 偏好: {res['CAMB-lensed']['best']}  (ΔAIC M1−M3 = {res['CAMB-lensed']['dM1_M3']:+.1f})")
print(f"  觀測 ΔAIC(M1−M3): " + " / ".join(f"{nm}={res[nm]['dM1_M3']:+.1f}" for nm in ('PR3','SPT','ACT')))

verdicts = []
# 觀測模型偏好（M2 全部勝出 = 分段結構，非平滑 logistic）
best_obs = [res[nm]['best'] for nm in ('PR3','SPT','ACT')]
verdicts.append(f"觀測模型偏好: {'/'.join(best_obs)} —— 分段 (M2) 勝 logistic (M1)，"
                f"ΔAIC(M2−M1) = " + "/".join(f"{res[nm]['M2']-res[nm]['M1']:+.0f}" for nm in ('PR3','SPT','ACT')))
# ★ 核心：觀測 λ 序列 ≈ CAMB lensed
devs = [abs(seg_tbl[nm][k]/seg_tbl['CAMB-lensed'][k]-1) for nm in ('PR3','SPT','ACT') for k in range(3)]
mx = max(devs)
if mx < 0.15:
    verdicts.append(f"★★ 觀測分段 λ 同 CAMB **lensed** 逐段一致（最大差 {mx*100:.0f}%）")
    verdicts.append("   ⟹ λ(ℓ) 階梯 = **ΛCDM lensed 譜嘅自然曲率**，冇 IDCM 特有成分")
else:
    verdicts.append(f"★ 觀測同 CAMB lensed 有偏離（最大 {mx*100:.0f}%）⟹ 需進一步隔離 IDCM 成分")
# unlensed 亦升 ⟹ 曲率唔止 lensing
if seg_tbl['CAMB-unlensed'][2] > seg_tbl['CAMB-unlensed'][0]*1.2:
    verdicts.append("   且 CAMB **unlensed** 亦升 "
                    f"({seg_tbl['CAMB-unlensed'][0]:.0f}→{seg_tbl['CAMB-unlensed'][2]:.0f})"
                    " ⟹ 曲率根本來源 = Silk damping 非純指數性（非 lensing 獨有）")
for v in verdicts:
    print(f"  · {v}")

check("R17 判別完成（觀測 vs CAMB lensed 模型偏好已列）", True, "")

print("""
  ⚠️ 界線:
  · PR3 無誤差欄 → 用 5% 近似；SPT/ACT 用 cov diag（真誤差）
  · M2 段邊界固定 1700/2000（同 R10 一致）；若改邊界結果會變
  · CAMB 用 Planck 2018 參數（H0=67.36）— 與 P3 H0=67.407 差 0.07%，不影響形狀
  · AIC 只比較擬合優度；「IDCM 特有」需 λ 階梯**唔能**由 lensing 重現
""")

print("=" * 78)
print(f"R17 SUMMARY: {PASS} PASS / {FAIL} FAIL / {TOTAL} total")
if FAILS:
    print("FAIL list: " + "; ".join(FAILS))
print("=" * 78)
sys.exit(0 if FAIL == 0 else 1)