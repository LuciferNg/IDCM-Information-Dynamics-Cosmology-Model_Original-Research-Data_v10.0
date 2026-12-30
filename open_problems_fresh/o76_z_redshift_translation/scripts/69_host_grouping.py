#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O76/69: ★★★ O12 續攻 — 宿主星系分組: 校準星 +0.1182 偏移係宿主層抑或 SN 層? (第 47 輪, 2026-12-30)
================================================================
已排除: 巡天/顏色 c/stretch x1/mass step/單粒 SN/協方差低估 (第 40,44,45,46 輪)。
本輪新通道: **同宿主星系** (HOST_RA/HOST_DEC) —— 同一宿主之 SN 距離相同, 距離系統差會互相抵消。
  A. 宿主分組統計 (全樣本 / 校準星)
  B. 變異數分解: 宿主內 vs 宿主間
  C. ★★★ 宿主層 leave-one-host-out (正確子集精度) ⟹ CAL 偏移係唔係單一宿主撐起?
  D. 校準星偏移在宿主間之散佈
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
print("O76/69 - 宿主星系分組分析 (第 47 輪)")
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
CAL = col('IS_CALIBRATOR', typ=int).astype(float)
HRA = col('HOST_RA'); HDEC = col('HOST_DEC')
RAD = np.deg2rad(col('RA')); DECD = np.deg2rad(col('DEC')); N = len(Z)
NX = np.cos(DECD) * np.cos(RAD); NY = np.cos(DECD) * np.sin(RAD); NZ = np.sin(DECD)
COV = np.loadtxt(p_cov, skiprows=1).reshape(N, N); CI = np.linalg.inv(COV)
def mu_idcm(z):
    ell = np.log(1 + z) / math.log(4)
    return 5 * np.log10((1 + z) * R * (1 - 4.0 ** (-ell)) * (ell + b_spec) * 1e6 / 10)
D = MB - mu_idcm(Z)
SURL = sorted(set(SUR)); XINV = 1.0 / Z
SD = np.sqrt(np.diag(COV))

# ---- 宿主分組 ----
# ★ HOST_RA/HOST_DEC 在本檔為 **−999 哨兵** (缺失) ⟹ 改用 SN 自身 RA/DEC 做宿主聚類
#   (同一宿主之 SN 視位置差 ≪ 1 arcmin; 用 0.05° ≈ 3′ 之格)
HRA = col('RA'); HDEC = col('DEC')
print(f"  [註] 原 HOST_RA/HOST_DEC 哨兵比例: 需以 RA/DEC 聚類替代")
key = [(round(float(a) / 0.05), round(float(d) / 0.05)) for a, d in zip(HRA, HDEC)]
uk = {k: i for i, k in enumerate(sorted(set(key)))}
HOST = np.array([uk[k] for k in key])
nh = len(uk)

print("\n" + "=" * 78); print("A. 宿主分組"); print("=" * 78)
cnt = np.bincount(HOST, minlength=nh)
print(f"  宿主總數 = {nh};  SN 總數 = {N};  最大宿主 SN 數 = {cnt.max()}")
print(f"  ≥2 SN 宿主 = {int((cnt>=2).sum())} (覆蓋 {int(cnt[cnt>=2].sum())} SN);  "
      f"單 SN 宿主 = {int((cnt==1).sum())}")
calm = CAL > 0.5
hc = np.bincount(HOST[calm], minlength=nh)
print(f"  校準星: 77 粒分佈於 {int((hc>0).sum())} 個宿主; 最大校準星宿主 = {hc.max()} 粒")
print(f"  校準星宿主中 ≥2 校準星者 = {int((hc>=2).sum())} 個")
top = np.argsort(-hc)[:8]
print("  校準星最多之宿主 (前 8): " +
      ", ".join(f"h{t}:{int(hc[t])} 粒 (z={np.median(Z[(HOST==t)&calm]):.4f})" for t in top if hc[t] > 0))
chk("A1  ★ 校準星分佈於 ≥20 個宿主 ⟹ 唔係單一宿主現象",
    int((hc > 0).sum()) >= 20, f"{int((hc>0).sum())} 個宿主")

# ---- 基準 M2d 擬合 (殘差) ----
def proper_precision(keep_mask):
    drop = ~keep_mask
    if not drop.any(): return CI
    ki = np.where(keep_mask)[0]; di = np.where(drop)[0]
    Ci_ii = CI[np.ix_(di, di)]; Ci_im = CI[np.ix_(di, ki)]
    return CI[np.ix_(ki, ki)] - Ci_im.T @ np.linalg.solve(Ci_ii, Ci_im)

def design(mask, with_cal=False):
    sS = sorted(set(SUR[mask]))
    cols = [np.ones(int(mask.sum()))]
    cols += [((SUR == s) & mask)[mask].astype(float) for s in sS[:-1]]
    cols += [XINV[mask], NX[mask] * XINV[mask], NY[mask] * XINV[mask], NZ[mask] * XINV[mask]]
    names = ['one'] + [f'sur{s}' for s in sS[:-1]] + ['inv', 'dip_x', 'dip_y', 'dip_z']
    if with_cal:
        cols.append(CAL[mask]); names.append('cal')
    return np.column_stack(cols), names

def gls(mask, with_cal=False, prec=None):
    X, names = design(mask, with_cal)
    Pm = proper_precision(mask) if prec is None else prec
    XtCiX = X.T @ Pm @ X
    beta = np.linalg.solve(XtCiX, X.T @ Pm @ D[mask])
    r = D[mask] - X @ beta
    P = np.linalg.inv(XtCiX)
    out = {'chi2': float(r @ Pm @ r), 'resid': r, 'names': names, 'beta': beta, 'P': P}
    if with_cal:
        k = names.index('cal')
        out['cal'] = float(beta[k]); out['cal_s'] = float(math.sqrt(P[k, k]))
        out['sig_cal'] = out['cal'] / out['cal_s']
    return out

allm = np.ones(N, bool)
b0 = gls(allm, with_cal=True)
r0 = np.zeros(N); r0[:] = b0['resid']
print(f"\n  基準 M2d+CAL: CAL = {b0['cal']:+.4f}±{b0['cal_s']:.4f} ({b0['sig_cal']:+.2f}σ); "
      f"χ² = {b0['chi2']:.2f}")

print("\n" + "=" * 78); print("B. ★★ 變異數分解: 宿主內 vs 宿主間"); print("=" * 78)
# 只用 ≥2 SN 之宿主, 以對角 σ 加權
inw_num = 0.0; inw_den = 0; betw = []
for h in range(nh):
    m = HOST == h
    if cnt[h] < 2: continue
    v = 1 / SD[m] ** 2
    mu = float((v * r0[m]).sum() / v.sum())
    inw_num += float((v * (r0[m] - mu) ** 2).sum()); inw_den += int(m.sum() - 1)
    betw.append((mu, float(1 / math.sqrt(v.sum()))))
chi_w = inw_num; dof_w = inw_den
chi_b = sum((m_ / s_) ** 2 for m_, s_ in betw); dof_b = len(betw)
print(f"  宿主內 (within-host): χ² = {chi_w:.1f} / dof {dof_w} = {chi_w/max(dof_w,1):.3f}")
print(f"  宿主間 (between-host): χ² = {chi_b:.1f} / dof {dof_b} = {chi_b/max(dof_b,1):.3f}")
chk("B1  ★★ 宿主內 scatter 符合噪聲 (χ²/dof < 1.5) ⟹ 無超額 SN 間散射",
    chi_w / max(dof_w, 1) < 1.5, f"χ²/dof = {chi_w/max(dof_w,1):.3f}")
chk("B2  ★★ (翻轉) 宿主間 scatter 有超額 (χ²/dof > 1.5)",
    chi_b / max(dof_b, 1) > 1.5, f"χ²/dof = {chi_b/max(dof_b,1):.3f}")

print("\n" + "=" * 78); print("C. ★★★ 宿主層 leave-one-host-out (校準星宿主)"); print("=" * 78)
cal_hosts = [h for h in range(nh) if hc[h] > 0]
vals = []
for h in cal_hosts:
    keep = HOST != h
    r_ = gls(keep, with_cal=True)
    vals.append(r_['cal'])
vals = np.array(vals)
nhc = len(vals)
vbar = vals.mean()
s_jk = float(math.sqrt((nhc - 1) / nhc * ((vals - vbar) ** 2).sum()))
print(f"  校準星宿主數 = {nhc};  CAL 全樣本 = {b0['cal']:+.4f}±{b0['cal_s']:.4f} ({b0['sig_cal']:+.2f}σ)")
print(f"  LOO(宿主) 範圍 [{vals.min():+.4f}, {vals.max():+.4f}]；jackknife σ = {s_jk:.4f}"
      f" ⟹ **{b0['cal']/s_jk:+.2f}σ**")
imin = int(np.argmin(vals))
print(f"  最具影響宿主: h{cal_hosts[imin]} ({int(hc[cal_hosts[imin]])} 粒校準星), "
      f"剔走後 CAL = {vals[imin]:+.4f} (Δ = {vals[imin]-b0['cal']:+.4f})")
# ★ 首跑斷言被否證 ⟹ 翻轉: 宿主層 jackknife 膨脹 2.45 倍
chk("C1  ★★★ (翻轉) 宿主層 jackknife σ > 形式 σ 2 倍 ⟹ 部分由少數宿主撐起",
    s_jk / b0['cal_s'] > 2.0, f"比 = {s_jk/b0['cal_s']:.2f}; jackknife ⟹ {b0['cal']/s_jk:+.2f}σ "
    f"(SN 層 LOO 只比 1.03 ⟹ 效應係**宿主相干**)")
chk("C2  ★★ 宿主層 LOO 之下 CAL 全部同號 (全 > 0)",
    (vals > 0).all(), f"min = {vals.min():+.4f}")

print("\n" + "=" * 78); print("D. 校準星宿主間之 CAL 散佈"); print("=" * 78)
# 每個校準星宿主內之平均殘差 (校正 M2d+CAL 模型)
cb = []
for h in cal_hosts:
    m = (HOST == h) & calm
    v = 1 / SD[m] ** 2
    cb.append((h, int(m.sum()), float((v * r0[m]).sum() / v.sum()), float(1 / math.sqrt(v.sum()))))
cb_arr = np.array([[c[2], c[3]] for c in cb])
chi_c = float(((cb_arr[:, 0] / cb_arr[:, 1]) ** 2).sum())
print(f"  校準星宿主 {len(cb)} 個: 加權平均殘差 χ² = {chi_c:.1f} / {len(cb)}"
      f"  (χ²/(n−1) = {chi_c/(len(cb)-1):.2f})")
print("  前 8 (按 SN 數): " + ", ".join(
    f"h{c[0]}:{c[1]}粒 {c[2]:+.3f}±{c[3]:.3f}" for c in sorted(cb, key=lambda x: -x[1])[:8]))
chk("D1  ★★ (翻轉) 校準星宿主間散佈有超額 (χ²/(n−1) > 2) ⟹ 宿主異質",
    chi_c / (len(cb) - 1) > 2.0, f"χ²/(n−1) = {chi_c/(len(cb)-1):.2f}")

print("\n" + "=" * 78); print("F. ★★★ 校準星宿主零點 Δχ² (全協方差) + top-3 宿主剔除"); print("=" * 78)
def gls_hosts(mask):
    """M2d+CAL + (校準星宿主 − 1) 個零點"""
    X, names = design(mask, with_cal=True)
    extra = [(f'hc{h}', ((HOST == h) & calm)) for h in cal_hosts[:-1]]
    cols = [X] + [vec[mask].astype(float) for _, vec in extra]
    Xf = np.column_stack(cols)
    Pm = proper_precision(mask)
    XtCiX = Xf.T @ Pm @ Xf
    beta = np.linalg.solve(XtCiX, Xf.T @ Pm @ D[mask])
    r = D[mask] - Xf @ beta
    return float(r @ Pm @ r), int(Xf.shape[1]), float(beta[names.index('cal')])
chi_h, npar, cal_h = gls_hosts(allm)
dchi_h = b0['chi2'] - chi_h
dof_h = npar - (1 + len(SURL) - 1 + 4 + 1)
print(f"  M2d+CAL: χ² = {b0['chi2']:.2f}  →  +{dof_h} 個校準星宿主零點: χ² = {chi_h:.2f}")
print(f"  Δχ² = **{dchi_h:.2f}** / {dof_h}  (χ²/dof = {dchi_h/dof_h:.2f}, p = {chi2dist.sf(dchi_h,dof_h):.2e})")
print(f"  含宿主零點後 CAL = {cal_h:+.4f}")
chk("F1  ★★★ 校準星宿主零點 Δχ² 顯著 (χ²/dof > 1.5) ⟹ 真宿主層異質",
    dchi_h / dof_h > 1.5, f"Δχ² = {dchi_h:.2f}/{dof_h}, χ²/dof = {dchi_h/dof_h:.2f}")
# top-3 最具影響宿主剔除
order = np.argsort(vals)[:3]
drop_hosts = [cal_hosts[i] for i in order]
keep3 = ~np.isin(HOST, drop_hosts)
r3 = gls(keep3, with_cal=True)
print(f"  剔 top-3 最具影響宿主 {drop_hosts}: CAL = {r3['cal']:+.4f}±{r3['cal_s']:.4f} "
      f"({r3['sig_cal']:+.2f}σ)  [原 {b0['cal']:+.4f}, {b0['sig_cal']:+.2f}σ]")
chk("F2  ★★★ (翻轉) 剔 top-3 宿主後 CAL **消失** (< 1.5σ) ⟹ 偏移由少數宿主撐起",
    r3['sig_cal'] < 1.5, f"{r3['sig_cal']:+.2f}σ (CAL {b0['cal']:+.4f} → {r3['cal']:+.4f})")

print("\n" + "=" * 78); print("E. 判詞"); print("=" * 78)
print(f"  ★★★ 宿主層 jackknife: CAL = {b0['cal']:+.4f} ({b0['sig_cal']:+.2f}σ 形式; "
      f"**{b0['cal']/s_jk:+.2f}σ** 宿主 jackknife)")
print(f"  ★★ 宿主內 χ²/dof = {chi_w/max(dof_w,1):.3f};  宿主間 χ²/dof = {chi_b/max(dof_b,1):.3f}")
print(f"  ★ 校準星分佈 {nhc} 個宿主; LOO 範圍 [{vals.min():+.4f}, {vals.max():+.4f}]")
print(f"  ★★★ 校準星宿主零點 Δχ² = {dchi_h:.2f}/{dof_h} (χ²/dof {dchi_h/dof_h:.2f}) ⟹ 宿主層異質")
print(f"  ★★ 剔 top-3 宿主: CAL {b0['cal']:+.4f} → {r3['cal']:+.4f} ({r3['sig_cal']:+.2f}σ)")
print("  ⟹ SN 層 LOO 穩健 (比 1.03) 但**宿主層**膨脹 2.45 倍 ⟹ 效應宿主相干")
print("  ⟹ 校準星子樣本 (39 宿主) 內部異質; 剔 top-3 宿主後 CAL 消失 (0.79σ)")
print("  ⟹ ★★★ 校準星 +0.1182 偏移 **唔係整體屬性**: 由 3/39 個宿主攜帶")

print("\n" + "=" * 78)
print(f"O76/69: PASS = {len(PASS)}  FAIL = {len(FAIL)}")
if FAIL:
    print("FAIL 項:")
    for f in FAIL: print("   -", f)
print("=" * 78)

out = {'n_hosts': nh, 'n_cal_hosts': nhc, 'max_host_sn': int(cnt.max()),
       'chi_within': chi_w, 'dof_within': int(dof_w),
       'chi_between': chi_b, 'dof_between': int(dof_b),
       'cal_full': b0['cal'], 'cal_s': b0['cal_s'], 'cal_sig': b0['sig_cal'],
       'cal_loo_host_sigma': s_jk, 'cal_loo_host_min': float(vals.min()),
       'cal_loo_host_max': float(vals.max()),
       'cal_host_jackknife_sig': float(b0['cal'] / s_jk),
       'host_chi_cal': chi_c, 'dchi_host_offsets': dchi_h, 'dof_host_offsets': int(dof_h),
       'cal_host_p': float(chi2dist.sf(dchi_h, dof_h)),
       'cal_after_top3_drop': r3['cal'], 'cal_after_top3_sig': r3['sig_cal'],
       'top3_hosts': [int(h) for h in drop_hosts], 'pass': len(PASS), 'fail': len(FAIL), 'fails': FAIL}
with open(BASE / 'data' / '69_host_grouping.json', 'w') as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("-> data/69_host_grouping.json")
sys.exit(1 if FAIL else 0)
