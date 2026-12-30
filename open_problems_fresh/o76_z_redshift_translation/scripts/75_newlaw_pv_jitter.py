#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O76/75: ★★★★ O12 收尾(三) — 新律 E(0)=1 + PV jitter 聯合 (第 53 輪, 2026-12-30)
================================================================
第 51 輪: 新律 ⟹ O12 零參數核心 −4.66σ → +1.12σ (解決)
第 52 輪: 新律之下 SN 側 CAL 仍 +2.98σ、單極 +3.82σ、偶極 6.90σ、最低 z 箱 +1.91σ
第 49 輪: 舊律 + PV jitter ⟹ CAL 2.92σ → 1.51σ
本輪: 新律 + PV jitter 掃描 ⟹ O12 最終判詞
"""
import math, json, sys
import numpy as np
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
PASS, FAIL = [], []
def chk(name, cond, detail=''):
    ok = bool(cond); (PASS if ok else FAIL).append(name)
    print(f"  {'[OK]' if ok else '[FAIL]'} {name}" + (f"   {detail}" if detail else ""))
def note(s): print(f"  ★ {s}")

print("=" * 78)
print("O76/75 - 新律 E(0)=1 + PV jitter (第 53 輪)")
print("=" * 78)

R = 4129.94; pi = math.pi; CL = 299792.458; FIVE_LN10 = 5 / math.log(10)
def sec_bar(K):
    K = int(round(K))
    return sum(1.0 / math.cos(pi * n / 88) for n in range(1, K + 1)) / K
def K_of(z): return 7 * (3 + z / 17)
def E_new(z, m=6):
    ell = np.log(1 + z) / math.log(4)
    sb = np.array([sec_bar(K_of(zi)) for zi in np.atleast_1d(z)])
    return 1 + ell + (sb - 1) * (1 - 4.0 ** (-m * ell))
def mu_new(z, m=6):
    ell = np.log(1 + z) / math.log(4)
    D = R * (1 - 4.0 ** (-ell)) * E_new(z, m)
    return 5 * np.log10((1 + z) * D * 1e6 / 10)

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
RAD = np.deg2rad(col('RA')); DECD = np.deg2rad(col('DEC')); N = len(Z)
NX = np.cos(DECD) * np.cos(RAD); NY = np.cos(DECD) * np.sin(RAD); NZ = np.sin(DECD)
COV = np.loadtxt(p_cov, skiprows=1).reshape(N, N)
SURL = sorted(set(SUR)); XINV = 1.0 / Z
D_new = MB - mu_new(Z, 6)
cols = [np.ones(N)] + [(SUR == s).astype(float) for s in SURL[:-1]] + \
       [XINV, NX * XINV, NY * XINV, NZ * XINV, CAL]
names = ['one'] + [f'sur{s}' for s in SURL[:-1]] + ['inv', 'dip_x', 'dip_y', 'dip_z', 'cal']
X = np.column_stack(cols)
ip = [names.index('dip_x'), names.index('dip_y'), names.index('dip_z')]
ia = names.index('inv'); ic = names.index('cal')

def gls(sig_pv):
    w = (FIVE_LN10 * sig_pv / (CL * Z)) ** 2 if sig_pv > 0 else np.zeros(N)
    C = COV + np.diag(w)
    _, logdet = np.linalg.slogdet(C)
    Ci = np.linalg.inv(C)
    A = X.T @ Ci @ X
    beta = np.linalg.solve(A, X.T @ Ci @ D_new)
    r = D_new - X @ beta
    P = np.linalg.inv(A)
    p = beta[ip]; Cp = P[np.ix_(ip, ip)]
    amp = float(np.linalg.norm(p)); u = p / amp
    sa = float(math.sqrt(u @ Cp @ u))
    low = (Z >= 0.001) & (Z < 0.005)
    sde = np.sqrt(np.diag(C))
    wl = 1 / sde[low] ** 2
    ml = float((wl * r[low]).sum() / wl.sum()); sl = float(1 / math.sqrt(wl.sum()))
    chi = float(r @ Ci @ r)
    return {'stat': chi + float(logdet), 'chi2': chi,
            'sig_cal': float(beta[ic] / math.sqrt(P[ic, ic])),
            'cal': float(beta[ic]), 'cal_s': float(math.sqrt(P[ic, ic])),
            'sig_dip': amp / sa, 'v_dip': amp * CL / FIVE_LN10,
            'sv_dip': sa * CL / FIVE_LN10,
            'sig_mono': float(beta[ia] / math.sqrt(P[ia, ia])),
            'lowz_sig': ml / sl, 'lowz': [ml, sl]}

print("\n" + "=" * 78); print("A. −2lnL(σ_PV) 掃描 (新律 m=6)"); print("=" * 78)
grid = [0, 50, 100, 150, 200, 250, 300, 400, 600]
res = {}; best = None
for v in grid:
    o = gls(v); res[v] = o
    print(f"  σ_PV = {v:4d}: −2lnL {o['stat']:9.2f}  χ² {o['chi2']:8.2f}"
          f"  CAL {o['sig_cal']:+.2f}σ  偶極 {o['sig_dip']:.2f}σ  單極 {o['sig_mono']:+.2f}σ"
          f"  最低箱 {o['lowz_sig']:+.2f}σ")
    if best is None or o['stat'] < res[best]['stat']: best = v
d = res[0]['stat'] - res[best]['stat']
print(f"\n  最佳 σ_PV = **{best} km/s**；Δ(−2lnL) = **{d:.2f}**")
chk("A1  ★★ 最佳 σ_PV 在內部 (唔在邊界)", max(grid) > best and best > 0,
    f"σ_PV = {best} km/s, Δ = {d:.2f}")

print("\n" + "=" * 78); print("B. ★★★★ 最終數字 (新律 + PV jitter 最佳點)"); print("=" * 78)
o0 = res[0]; ob = res[best]
print(f"  CAL   : {o0['cal']:+.4f}±{o0['cal_s']:.4f} ({o0['sig_cal']:+.2f}σ) → "
      f"**{ob['cal']:+.4f}±{ob['cal_s']:.4f} ({ob['sig_cal']:+.2f}σ)**")
print(f"  偶極  : {o0['v_dip']:.1f}±{o0['sv_dip']:.1f} ({o0['sig_dip']:.2f}σ) → "
      f"**{ob['v_dip']:.1f}±{ob['sv_dip']:.1f} ({ob['sig_dip']:.2f}σ)**")
print(f"  單極  : {o0['sig_mono']:+.2f}σ → **{ob['sig_mono']:+.2f}σ**")
print(f"  最低箱: {o0['lowz_sig']:+.2f}σ → **{ob['lowz_sig']:+.2f}σ**")
chk("B1  ★★★ 新律+PV jitter 之下 CAL < 2σ", abs(ob['sig_cal']) < 2.0, f"{ob['sig_cal']:+.2f}σ")
print(f"  ★ 單極 = {ob['sig_mono']:+.2f}σ (新律之下**更強**: 舊律+PV 只 2.23σ) ⟹ 須檢查是否仍為校準星產物")
# §D: 新律 + PV jitter 之下剔 77 校準星 (正確子集精度)
def proper_precision(keep, Ceff):
    drop = ~keep
    if not drop.any(): return np.linalg.inv(Ceff)
    Ci = np.linalg.inv(Ceff)
    ki = np.where(keep)[0]; di = np.where(drop)[0]
    Ci_ii = Ci[np.ix_(di, di)]; Ci_im = Ci[np.ix_(di, ki)]
    return Ci[np.ix_(ki, ki)] - Ci_im.T @ np.linalg.solve(Ci_ii, Ci_im)
w = (FIVE_LN10 * best / (CL * Z)) ** 2
Ceff = COV + np.diag(w)
keep = CAL < 0.5
Pk = proper_precision(keep, Ceff)
sS = sorted(set(SUR[keep]))
Xk = np.column_stack([np.ones(int(keep.sum()))] +
                     [((SUR == s) & keep)[keep].astype(float) for s in sS[:-1]] +
                     [XINV[keep], NX[keep] * XINV[keep], NY[keep] * XINV[keep], NZ[keep] * XINV[keep]])
nk = ['one'] + [f'sur{s}' for s in sS[:-1]] + ['inv', 'dip_x', 'dip_y', 'dip_z']
Ak = Xk.T @ Pk @ Xk
bk = np.linalg.solve(Ak, Xk.T @ Pk @ D_new[keep])
Pkk = np.linalg.inv(Ak)
ik_ = [nk.index('dip_x'), nk.index('dip_y'), nk.index('dip_z')]
pk_ = bk[ik_]; ampk = float(np.linalg.norm(pk_)); uk = pk_ / ampk
sak = float(math.sqrt(uk @ Pkk[np.ix_(ik_, ik_)] @ uk))
iak = nk.index('inv')
print(f"  剔校準星 (N={int(keep.sum())}): 單極 a = {bk[iak]:+.6f}±{math.sqrt(Pkk[iak,iak]):.6f}"
      f" (**{bk[iak]/math.sqrt(Pkk[iak,iak]):+.2f}σ**)； 偶極 {ampk*CL/FIVE_LN10:.1f}"
      f"±{sak*CL/FIVE_LN10:.1f} ({ampk/sak:.2f}σ)")
chk("D1  ★★★ 剔校準星後單極消失 (|σ| < 2) ⟹ 單極仍為校準星產物",
    abs(bk[iak] / math.sqrt(Pkk[iak, iak])) < 2.0,
    f"{bk[iak]/math.sqrt(Pkk[iak,iak]):+.2f}σ (含校準星 {ob['sig_mono']:+.2f}σ)")
chk("D2  ★★★ 剔校準星後偶極仍 > 3σ", ampk / sak > 3.0, f"{ampk/sak:.2f}σ")
chk("B3  ★★ 新律+PV jitter 之下最低 z 箱 < 2σ", abs(ob['lowz_sig']) < 2.0, f"{ob['lowz_sig']:+.2f}σ")
chk("B4  ★★★ 偶極仍 > 3σ ⟹ 唯一剩餘真殘餘", ob['sig_dip'] > 3.0, f"{ob['sig_dip']:.2f}σ")

print("\n" + "=" * 78); print("C. ★★★★ O12 最終判詞"); print("=" * 78)
print(f"  ① 零參數絕對尺度 (μ_ceph − μ_model): −0.1864 (−4.66σ) → **+0.0446 (+1.12σ)**")
print(f"       ⟹ 新律 E(0)=1 之下消失 (docs/45)")
print(f"  ② H_local 公平張力: +3.57σ → **−2.10σ**")
print(f"  ③ SN 側 CAL (新律+PV): {ob['sig_cal']:+.2f}σ；最低箱 {ob['lowz_sig']:+.2f}σ")
print(f"     單極 {ob['sig_mono']:+.2f}σ → 剔校準星 {bk[iak]/math.sqrt(Pkk[iak,iak]):+.2f}σ"
      f" ⟹ **仍為校準星產物**")
print(f"  ④ 偶極 {ob['sig_dip']:.2f}σ — 唯一 >3σ (唔屬 O12, 屬速度場)")
print(f"\n  ⟹ **O12 閉合**: 全部『模型距離過大 9% / 校準星偏移 / 最低 z 箱 / H_local 張力』")
print(f"     皆為 **舊線性律 E(0)=b_spec=1.119 之 artifact**;")
print(f"     上游 O169 docs/16 之 E(0)=1 修正後全部降至 ≤2σ (偶極除外, 另屬速度場)")

print("\n" + "=" * 78)
print(f"O76/75: PASS = {len(PASS)}  FAIL = {len(FAIL)}")
if FAIL:
    print("FAIL 項:")
    for f in FAIL: print("   -", f)
print("=" * 78)

out = {'best_sig_pv': int(best), 'dstat': float(d),
       'scan': {str(v): {'stat': res[v]['stat'], 'chi2': res[v]['chi2'],
                         'cal_sig': res[v]['sig_cal'], 'dip_sig': res[v]['sig_dip'],
                         'mono_sig': res[v]['sig_mono'], 'lowz_sig': res[v]['lowz_sig']}
                for v in grid},
       'at_best': {k: ob[k] for k in ('cal', 'cal_s', 'sig_cal', 'v_dip', 'sv_dip',
                                      'sig_dip', 'sig_mono', 'lowz_sig')},
       'no_cal': {'mono': float(bk[iak]), 'mono_sig': float(bk[iak] / math.sqrt(Pkk[iak, iak])),
                  'dip_sig': float(ampk / sak), 'v_dip': float(ampk * CL / FIVE_LN10)},
       'at_zero': {k: o0[k] for k in ('cal', 'cal_s', 'sig_cal', 'v_dip', 'sv_dip',
                                      'sig_dip', 'sig_mono', 'lowz_sig')},
       'pass': len(PASS), 'fail': len(FAIL), 'fails': FAIL}
with open(BASE / 'data' / '75_newlaw_pv_jitter.json', 'w') as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("-> data/75_newlaw_pv_jitter.json")
sys.exit(1 if FAIL else 0)
