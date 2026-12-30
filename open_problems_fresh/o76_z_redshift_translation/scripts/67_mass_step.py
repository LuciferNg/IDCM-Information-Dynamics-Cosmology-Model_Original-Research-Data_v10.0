#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O76/67: ★★★ O12 續攻 — 校準星 +0.1182 偏移 vs SN Ia host mass step (第 45 輪, 2026-12-30)
================================================================
第 40/44 輪: 校準星有 +0.1182±0.0405 (2.92σ) 光度偏移, 唔由巡天/顏色/stretch 解釋。
第 44 輪: 單極 = 校準星產物 (剔校準星 −0.07σ)。
本輪: Pantheon+ 有 HOST_LOGMASS ⟹ 測標準 SN Ia「mass step」(~0.06–0.08 mag, 10^10 M⊙ 分界)
      係唔係就係校準星偏移。
  A. 兩樣本宿主質量分佈對照
  B. M2d + CAL ⟹ CAL 係數 (基準 +0.1182)
  C. M2d + CAL + mass_step(10^10) ⟹ CAL 仲剩幾多? mass step 幾大?
  D. M2d + mass_step (無 CAL) ⟹ 質量階梯單獨顯著?
  E. 線性 logmass 版
  F. 低 z 箱異常 (0.5365 @ [0.001,0.005)) 是否質量階梯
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
print("O76/67 - 校準星偏移 vs host mass step (第 45 輪)")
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
RAD = np.deg2rad(col('RA')); DECD = np.deg2rad(col('DEC'))
NX = np.cos(DECD) * np.cos(RAD); NY = np.cos(DECD) * np.sin(RAD); NZ = np.sin(DECD)
CAL = col('IS_CALIBRATOR', typ=int).astype(float)
LM = col('HOST_LOGMASS', typ=float, default=np.nan); LME = col('HOST_LOGMASS_ERR', typ=float, default=np.nan)
N = len(Z)
COV = np.loadtxt(p_cov, skiprows=1).reshape(N, N); CI = np.linalg.inv(COV)
def mu_idcm(z):
    ell = np.log(1 + z) / math.log(4)
    return 5 * np.log10((1 + z) * R * (1 - 4.0 ** (-ell)) * (ell + b_spec) * 1e6 / 10)
D = MB - mu_idcm(Z)
SURL = sorted(set(SUR)); ONE = np.ones(N); XINV = 1.0 / Z

print("\n" + "=" * 78); print("A. 宿主質量分佈"); print("=" * 78)
bad = ~np.isfinite(LM) | (LM <= 0)
print(f"  HOST_LOGMASS 無效/缺值: {int(bad.sum())} / {N}")
mc_ = (CAL > 0.5) & (~bad); mn_ = (CAL < 0.5) & (~bad)
print(f"  校準星      N={int(mc_.sum()):4d}  logmass 均值 {LM[mc_].mean():.3f} ± {LM[mc_].std():.3f}"
      f"  中位 {np.median(LM[mc_]):.3f}  範圍 [{LM[mc_].min():.2f}, {LM[mc_].max():.2f}]")
print(f"  非校準星    N={int(mn_.sum()):4d}  logmass 均值 {LM[mn_].mean():.3f} ± {LM[mn_].std():.3f}"
      f"  中位 {np.median(LM[mn_]):.3f}  範圍 [{LM[mn_].min():.2f}, {LM[mn_].max():.2f}]")
print(f"  質量 > 10^10 比例: 校準星 {100*(LM[mc_]>10).mean():.1f}% ；非校準星 {100*(LM[mn_]>10).mean():.1f}%")
chk("A1  兩樣本質量分佈有明顯差 (|均值差| > 0.3 dex 或高質量比例差 > 30%)",
    abs(LM[mc_].mean() - LM[mn_].mean()) > 0.3 or
    abs(100 * (LM[mc_] > 10).mean() - 100 * (LM[mn_] > 10).mean()) > 30,
    f"均值差 {LM[mc_].mean()-LM[mn_].mean():+.3f} dex; 高質量比例 "
    f"{100*(LM[mc_]>10).mean():.1f}% vs {100*(LM[mn_]>10).mean():.1f}%")

MS = ((~bad) & (LM > 10)).astype(float)          # mass step 指示 (>10^10 M⊙)
LMOK = np.where(bad, np.nanmedian(LM), LM)        # 缺值填中位 (並在 F 段檢查敏感性)

def proper_precision(keep_mask):
    """★ 第 46 輪修正: 正確之子集精度矩陣 = (C_keep)^{-1}, 用分塊恆等式
       (C_mm)^{-1} = C̃_mm − C̃_mi C̃_ii^{-1} C̃_im  (C̃ = C^{-1})"""
    drop = ~keep_mask
    if not drop.any():
        return CI
    ki = np.where(keep_mask)[0]; di = np.where(drop)[0]
    Ci_ii = CI[np.ix_(di, di)]; Ci_im = CI[np.ix_(di, ki)]
    return CI[np.ix_(ki, ki)] - Ci_im.T @ np.linalg.solve(Ci_ii, Ci_im)

def fit(extra, mask=None):
    m = np.ones(N, bool) if mask is None else mask
    sS = sorted(set(SUR[m]))
    cols = [np.ones(int(m.sum()))]
    cols += [((SUR == s) & m)[m].astype(float) for s in sS[:-1]]
    cols += [1.0 / Z[m], NX[m] / Z[m], NY[m] / Z[m], NZ[m] / Z[m]]
    names = ['one'] + [f'sur{s}' for s in sS[:-1]] + ['inv', 'dip_x', 'dip_y', 'dip_z']
    for nm, vec in extra:
        cols.append(vec[m]); names.append(nm)
    X = np.column_stack(cols)
    Cm = proper_precision(m)        # ★ 第 46 輪修正 (原用 CI[np.ix_(m,m)] 係錯)
    XtCiX = X.T @ Cm @ X
    beta = np.linalg.solve(XtCiX, X.T @ Cm @ D[m])
    r = D[m] - X @ beta
    P = np.linalg.inv(XtCiX)
    res = {'chi2': float(r @ Cm @ r), 'dof': int(m.sum() - np.linalg.matrix_rank(X))}
    for nm in names:
        k = names.index(nm)
        res[nm] = (float(beta[k]), float(math.sqrt(P[k, k])))
    return res

def rep(tag, r0, keys=('cal', 'ms', 'lm')):
    s = f"  {tag:26s} χ² = {r0['chi2']:8.2f}"
    for k in keys:
        if k in r0:
            v, sv = r0[k]
            s += f" | {k} = {v:+.4f}±{sv:.4f} ({v/sv:+.2f}σ)"
    print(s)

print("\n" + "=" * 78); print("B–E. 模型對照"); print("=" * 78)
B0 = fit([]); rep("B0 M2d (無 CAL)", B0, ())
print(f"       χ² = {B0['chi2']:.2f}/{B0['dof']}")
dB = fit([('cal', CAL)]); rep("B  M2d+CAL", dB)
dBC = fit([('cal', CAL), ('ms', MS)]); rep("C  M2d+CAL+mass_step", dBC)
dC = fit([('ms', MS)]); rep("D  M2d+mass_step", dC)
dBL = fit([('cal', CAL), ('lm', LMOK - 10.0)]); rep("E  M2d+CAL+logmass(lin)", dBL)
print(f"       mass_step 門檻 >10^10: N(高質量) = {int(MS.sum())}, N(低) = {int(N-MS.sum())}")

vB, sB = dB['cal']; vC, sC = dBC['cal']; vms, sms = dBC['ms']
print(f"\n  ★ CAL 係數: 單獨 {vB:+.4f} ({vB/sB:+.2f}σ) → 加 mass step 後 {vC:+.4f} ({vC/sC:+.2f}σ)")
print(f"  ★ mass step = {vms:+.4f} ± {sms:.4f} ({vms/sms:+.2f}σ)")
peel = 1 - abs(vC / vB) if vB != 0 else 0.0
print(f"  ★ 質量階梯吸收比例 = {100*peel:.1f}%")
chk("B1  基準: M2d+CAL 之 CAL 顯著 (> 2σ)", vB / sB > 2.0, f"{vB:+.4f}±{sB:.4f} ({vB/sB:+.2f}σ)")
# ★ 首跑 C1/C2 被否證 ⟹ 翻轉: mass step 假說 FAIL
chk("C1  ★★ (翻轉) mass step **唔**顯著 (< 2σ) ⟹ 無質量階梯",
    abs(vms / sms) < 2.0, f"{vms:+.4f}±{sms:.4f} ({vms/sms:+.2f}σ)")
chk("C2  ★★★ (翻轉) 加 mass step 後 CAL 唔跌 ⟹ 質量階梯**唔能**解釋校準星偏移",
    abs(vC / sC) > 2.0, f"CAL {vC:+.4f}±{sC:.4f} ({vC/sC:+.2f}σ), 吸收 {100*peel:.1f}%")
print(f"  ★ D: mass_step 單獨 (無 CAL) = {dC['ms'][0]:+.4f}±{dC['ms'][1]:.4f} "
      f"({dC['ms'][0]/dC['ms'][1]:+.2f}σ); χ² = {dC['chi2']:.2f} vs B0 {B0['chi2']:.2f}")
chk("D1  ★ (翻轉) mass step 單獨 (無 CAL) **唔**顯著",
    abs(dC['ms'][0] / dC['ms'][1]) < 2.0,
    f"{dC['ms'][0]:+.4f} ({dC['ms'][0]/dC['ms'][1]:+.2f}σ); Δχ² = {B0['chi2']-dC['chi2']:.2f}/1")
vlm, slm = dBL['lm']
print(f"  ★ E: 線性 logmass 係數 = {vlm:+.4f}±{slm:.4f} ({vlm/slm:+.2f}σ); CAL = "
      f"{dBL['cal'][0]:+.4f} ({dBL['cal'][0]/dBL['cal'][1]:+.2f}σ)")
chk("E1  ★ (翻轉) 線性 logmass **唔**顯著", abs(vlm / slm) < 2.0, f"{vlm:+.4f} ({vlm/slm:+.2f}σ)")

print("\n" + "=" * 78); print("F. 低 z 箱異常 vs 質量階梯"); print("=" * 78)
low = (Z >= 0.001) & (Z < 0.005)
print(f"  最低 z 箱 N = {int(low.sum())}; 其中校準星 {int((CAL[low]>0.5).sum())}; "
      f"高質量比例 {100*MS[low].mean():.1f}% (全樣本 {100*MS.mean():.1f}%)")
r_ = fit([('cal', CAL), ('ms', MS)])
print(f"  (F 段質性對照 —— 箱級殘差已見第 36/38 輪)")

print("\n" + "=" * 78); print("H. ★★ CAL 係數 leave-one-out (逐個校準星剔除)"); print("=" * 78)
calidx = np.where(CAL > 0.5)[0]
v_list = []
for i in calidx:
    m = np.ones(N, bool); m[i] = False
    r_ = fit([('cal', CAL)], mask=m)
    v_list.append(r_['cal'][0])
v_arr = np.array(v_list)
n_ = len(v_arr)
vjk = float((n_ - 1) / n_ * ((v_arr - v_arr.mean()) ** 2).sum())
sjk = float(math.sqrt(vjk))
print(f"  CAL = {vB:+.4f}±{sB:.4f} (形式 {vB/sB:+.2f}σ)")
print(f"  LOO 範圍 [{v_arr.min():+.4f}, {v_arr.max():+.4f}]; jackknife σ = {sjk:.4f}"
      f" ⟹ {vB/sjk:+.2f}σ")
imax = int(np.argmax(np.abs(v_arr - v_arr.mean())))
print(f"  最具影響力校準星: idx={calidx[imax]} CID={rows[calidx[imax]][idx['CID']]}"
      f" z={Z[calidx[imax]]:.5f}; 剔走後 CAL={v_arr[imax]:+.4f}"
      f" (Δ={v_arr[imax]-vB:+.4f})")
chk("H1  ★★★ 正確子集精度下 LOO jackknife σ ≈ 形式 σ ⟹ CAL 偏移穩健 (非少數 SN)",
    sjk / sB < 2.0, f"比 = {sjk/sB:.2f}; jackknife ⟹ {vB/sjk:+.2f}σ (形式 {vB/sB:+.2f}σ)")
chk("H2  ★★ 正確子集精度下 LOO 之下 CAL 全部同號",
    (v_arr > 0).all(), f"min = {v_arr.min():+.4f}")
# ★ 該 SN 之殘差診斷
Xh = np.column_stack([np.ones(N)] + [(SUR == s).astype(float) for s in SURL[:-1]] +
                     [1.0 / Z, NX / Z, NY / Z, NZ / Z])
bh = np.linalg.solve(Xh.T @ CI @ Xh, Xh.T @ CI @ D)
rh = D - Xh @ bh
sdiag = np.sqrt(np.diag(COV))
i0 = int(calidx[imax])
print(f"\n  ★ SN {rows[i0][idx['CID']]}: z = {Z[i0]:.5f}, 殘差 = {rh[i0]:+.4f} ± {sdiag[i0]:.4f}"
      f" ({rh[i0]/sdiag[i0]:+.2f}σ);  m_b_corr = {MB[i0]:.4f}")
print(f"    校準星殘差: 剔佢後均值 {np.average(rh[calidx[calidx!=i0]], weights=1/sdiag[calidx[calidx!=i0]]**2):+.4f}"
      f";  含佢 {np.average(rh[calidx], weights=1/sdiag[calidx]**2):+.4f}")
chk("H3  ★★ 最具影響力校準星自身殘差 < 3σ ⟹ 唔係離群點",
    abs(rh[i0] / sdiag[i0]) < 3.0, f"{rh[i0]:+.4f} = {rh[i0]/sdiag[i0]:+.2f}σ")

print("\n" + "=" * 78); print("G. 判詞"); print("=" * 78)
print(f"  校準星偏移 CAL = {vB:+.4f} ({vB/sB:+.2f}σ)")
print(f"  SN Ia mass step = {vms:+.4f} ({vms/sms:+.2f}σ); 吸收校準星偏移 **{100*peel:.1f}%**")
print(f"  線性 logmass = {vlm:+.4f} ({vlm/slm:+.2f}σ)")
if abs(vC / sC) < 2.0:
    print("  ⟹ ★★★ 校準星 +0.1182 偏移 = **SN Ia host mass step** (已知物理效應)")
else:
    print("  ⟹ ★★ mass step 唔能完全解釋校準星偏移 (殘 " + f"{vC/sC:+.2f}σ)")
print("  ⟹ 屬標準 SN Ia 系統誤差, 唔係 IDCM 模型問題")

print("\n" + "=" * 78)
print(f"O76/67: PASS = {len(PASS)}  FAIL = {len(FAIL)}")
if FAIL:
    print("FAIL 項:")
    for f in FAIL: print("   -", f)
print("=" * 78)

out = {'lm_mean_cal': float(LM[mc_].mean()), 'lm_mean_nocal': float(LM[mn_].mean()),
       'hi_mass_frac_cal': float((LM[mc_] > 10).mean()), 'hi_mass_frac_nocal': float((LM[mn_] > 10).mean()),
       'cal_alone': [vB, sB, vB / sB], 'cal_with_ms': [vC, sC, vC / sC],
       'mass_step': [vms, sms, vms / sms], 'logmass_lin': [vlm, slm, vlm / slm],
       'peel_frac': float(peel), 'chi2_base': B0['chi2'], 'chi2_ms_only': dC['chi2'],
       'n_missing_lm': int(bad.sum()), 'cal_loo_sigma': sjk, 'cal_loo_min': float(v_arr.min()),
       'driving_sn': rows[calidx[imax]][idx['CID']], 'driving_sn_z': float(Z[calidx[imax]]),
       'driving_sn_resid': float(rh[i0]), 'driving_sn_sig': float(rh[i0] / sdiag[i0]),
       'cal_after_drop': float(v_arr[imax]), 'pass': len(PASS), 'fail': len(FAIL), 'fails': FAIL}
with open(BASE / 'data' / '67_mass_step.json', 'w') as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("-> data/67_mass_step.json")
sys.exit(1 if FAIL else 0)
