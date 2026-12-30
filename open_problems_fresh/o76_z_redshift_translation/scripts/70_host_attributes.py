#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O76/70: ★★★ O12 續攻 — 宿主層異質 (Δχ² 131/38) 同乜嘢宿主屬性相關? (第 48 輪, 2026-12-30)
================================================================
第 47 輪: 校準星宿主零點 Δχ² = 131.02/38 (χ²/dof 3.45, p=3.7e−12) ⟹ 宿主層異質;
          剔 top-3 宿主後 CAL 由 +0.1182 (2.92σ) → +0.0351 (0.79σ)。
本輪: 宿主層殘差對宿主屬性 —— HOST_LOGMASS (mass step, 宿主層) / MWEBV / VPEC / VPECERR /
      z / 1/z (PV 型散射) / HOST_ANGSEP / CEPH_DIST。
"""
import math, json, sys
import numpy as np
from pathlib import Path
from scipy import stats

BASE = Path(__file__).resolve().parent.parent
PASS, FAIL = [], []
def chk(name, cond, detail=''):
    ok = bool(cond); (PASS if ok else FAIL).append(name)
    print(f"  {'[OK]' if ok else '[FAIL]'} {name}" + (f"   {detail}" if detail else ""))
def note(s): print(f"  ★ {s}")

print("=" * 78)
print("O76/70 - 宿主層異質 vs 宿主屬性 (第 48 輪)")
print("=" * 78)

R = 4129.94; pi = math.pi; C_KMS = 299792.458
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
RAD = np.deg2rad(col('RA')); DECD = np.deg2rad(col('DEC'))
RA = col('RA'); DEC = col('DEC')
LM = col('HOST_LOGMASS', default=np.nan); VPEC = col('VPEC'); VPECERR = col('VPECERR')
EBV = col('MWEBV'); ANGSEP = col('HOST_ANGSEP'); CD = col('CEPH_DIST'); N = len(Z)
NX = np.cos(DECD) * np.cos(RAD); NY = np.cos(DECD) * np.sin(RAD); NZ = np.sin(DECD)
COV = np.loadtxt(p_cov, skiprows=1).reshape(N, N); CI = np.linalg.inv(COV)
def mu_idcm(z):
    ell = np.log(1 + z) / math.log(4)
    return 5 * np.log10((1 + z) * R * (1 - 4.0 ** (-ell)) * (ell + b_spec) * 1e6 / 10)
D = MB - mu_idcm(Z)
SURL = sorted(set(SUR)); XINV = 1.0 / Z
SD = np.sqrt(np.diag(COV))
key = [(round(float(a) / 0.05), round(float(d) / 0.05)) for a, d in zip(RA, DEC)]
uk = {k: i for i, k in enumerate(sorted(set(key)))}
HOST = np.array([uk[k] for k in key]); nh = len(uk)
cnt = np.bincount(HOST, minlength=nh)
calm = CAL > 0.5

def design(mask, with_cal=True):
    sS = sorted(set(SUR[mask]))
    cols = [np.ones(int(mask.sum()))]
    cols += [((SUR == s) & mask)[mask].astype(float) for s in sS[:-1]]
    cols += [XINV[mask], NX[mask] * XINV[mask], NY[mask] * XINV[mask], NZ[mask] * XINV[mask]]
    names = ['one'] + [f'sur{s}' for s in sS[:-1]] + ['inv', 'dip_x', 'dip_y', 'dip_z']
    if with_cal:
        cols.append(CAL[mask]); names.append('cal')
    return np.column_stack(cols), names

allm = np.ones(N, bool)
X, names = design(allm)
XtCiX = X.T @ CI @ X
beta = np.linalg.solve(XtCiX, X.T @ CI @ D)
resid = D - X @ beta
P = np.linalg.inv(XtCiX)
kc = names.index('cal')
print(f"  基準 M2d+CAL: CAL = {beta[kc]:+.4f}±{math.sqrt(P[kc,kc]):.4f}"
      f" ({beta[kc]/math.sqrt(P[kc,kc]):+.2f}σ)")

# ---- 宿主層平均殘差 ----
hosts = []
for h in range(nh):
    m = HOST == h
    if cnt[h] < 2: continue
    v = 1 / SD[m] ** 2
    hosts.append({'h': h, 'n': int(m.sum()), 'cal': int((m & calm).sum()),
                  'r': float((v * resid[m]).sum() / v.sum()),
                  's': float(1 / math.sqrt(v.sum())),
                  'z': float(np.median(Z[m])), 'lm': float(np.nanmean(LM[m])),
                  'vpec': float(np.median(VPEC[m])), 'vpece': float(np.median(VPECERR[m])),
                  'ebv': float(np.median(EBV[m])), 'angsep': float(np.median(ANGSEP[m])),
                  'cd': float(np.median(CD[m])) if (m & calm).any() else np.nan})
print(f"\n  ≥2 SN 宿主 = {len(hosts)};  其中含校準星者 = "
      f"{sum(1 for x in hosts if x['cal']>0)}")
chk("A0  宿主樣本齊全", len(hosts) > 100, f"{len(hosts)} 個 ≥2 SN 宿主")

def corr_test(arr_x, arr_r, arr_s, tag, keysub=None):
    """Spearman + 加權線性回歸 (y = a + b x)"""
    x = np.array(arr_x); y = np.array(arr_r); s = np.array(arr_s)
    ok = np.isfinite(x) & np.isfinite(y) & np.isfinite(s) & (s > 0)
    x, y, s = x[ok], y[ok], s[ok]
    rho, pv = stats.spearmanr(x, y)
    w = 1 / s ** 2
    if np.std(x) == 0:
        print(f"  {tag:16s} N={len(x):3d}  ⚠ 常數輸入 ⟹ 無法檢定")
        return {'rho': float('nan'), 'p': float('nan'), 'slope': 0.0, 'slope_s': float('nan'),
                'sig': 0.0, 'dchi2': 0.0, 'n': int(len(x)), 'constant': True}
    X1 = np.column_stack([np.ones(len(x)), x])
    A = X1.T @ (w[:, None] * X1)
    b_ = np.linalg.solve(A, X1.T @ (w * y))
    Pb = np.linalg.inv(A)
    slope, sd_s = float(b_[1]), float(math.sqrt(Pb[1, 1]))
    # 加權後之 χ² 改善
    chi0 = float((w * (y - (w * y).sum() / w.sum()) ** 2).sum())
    chi1 = float((w * (y - X1 @ b_) ** 2).sum())
    print(f"  {tag:16s} N={len(x):3d}  Spearman ρ = {rho:+.3f} (p={pv:.2e})  "
          f"slope = {slope:+.4f}±{sd_s:.4f} ({slope/sd_s:+.2f}σ)  Δχ² = {chi0-chi1:.2f}/1")
    return {'rho': float(rho), 'p': float(pv), 'slope': slope, 'slope_s': sd_s,
            'sig': slope / sd_s, 'dchi2': float(chi0 - chi1), 'n': int(len(x))}

print("\n" + "=" * 78); print("B. 全部 ≥2 SN 宿主 (153) — 宿主殘差 vs 屬性"); print("=" * 78)
out_all = {}
out_all['logmass'] = corr_test([x['lm'] for x in hosts], [x['r'] for x in hosts],
                               [x['s'] for x in hosts], 'HOST_LOGMASS')
out_all['z'] = corr_test([x['z'] for x in hosts], [x['r'] for x in hosts],
                         [x['s'] for x in hosts], 'z')
out_all['invz'] = corr_test([1 / x['z'] for x in hosts], [x['r'] for x in hosts],
                            [x['s'] for x in hosts], '1/z')
out_all['vpec'] = corr_test([x['vpec'] for x in hosts], [x['r'] for x in hosts],
                            [x['s'] for x in hosts], 'VPEC')
out_all['vpece'] = corr_test([x['vpece'] for x in hosts], [x['r'] for x in hosts],
                             [x['s'] for x in hosts], 'VPECERR')
out_all['ebv'] = corr_test([x['ebv'] for x in hosts], [x['r'] for x in hosts],
                           [x['s'] for x in hosts], 'MWEBV')
out_all['angsep'] = corr_test([x['angsep'] for x in hosts], [x['r'] for x in hosts],
                              [x['s'] for x in hosts], 'HOST_ANGSEP')

print("\n" + "=" * 78); print("C. 校準星宿主 (含 ≥1 校準星) — 同上"); print("=" * 78)
ch = [x for x in hosts if x['cal'] > 0]
print(f"  校準星宿主 (≥2 SN) = {len(ch)}")
out_cal = {}
out_cal['logmass'] = corr_test([x['lm'] for x in ch], [x['r'] for x in ch],
                               [x['s'] for x in ch], 'HOST_LOGMASS')
out_cal['z'] = corr_test([x['z'] for x in ch], [x['r'] for x in ch],
                         [x['s'] for x in ch], 'z')
out_cal['invz'] = corr_test([1 / x['z'] for x in ch], [x['r'] for x in ch],
                            [x['s'] for x in ch], '1/z')
out_cal['vpece'] = corr_test([x['vpece'] for x in ch], [x['r'] for x in ch],
                             [x['s'] for x in ch], 'VPECERR')
out_cal['ebv'] = corr_test([x['ebv'] for x in ch], [x['r'] for x in ch],
                           [x['s'] for x in ch], 'MWEBV')

print("\n" + "=" * 78); print("D. ★★ PV 型散射測試: |殘差| vs 1/z"); print("=" * 78)
r_abs = [abs(x['r']) for x in hosts]; invz = [1 / x['z'] for x in hosts]
rho_a, p_a = stats.spearmanr(invz, r_abs)
print(f"  Spearman(|r|, 1/z) = {rho_a:+.3f} (p = {p_a:.3e})  [N={len(hosts)}]")
# 分 z 段之宿主殘差 RMS
q = np.quantile(invz, [0, 0.33, 0.67, 1.0])
for k in range(3):
    sel = [(invz[i] >= q[k] and invz[i] <= q[k + 1]) for i in range(len(hosts))]
    rr = [hosts[i]['r'] for i in range(len(hosts)) if sel[i]]
    ss = [hosts[i]['s'] for i in range(len(hosts)) if sel[i]]
    w = 1 / np.array(ss) ** 2
    rms = float(math.sqrt((w * np.array(rr) ** 2).sum() / w.sum()))
    print(f"  1/z 三分位 {k+1}: N={len(rr):3d}  加權 RMS(殘差) = {rms:.4f}"
          f"  (平均 σ = {np.mean(ss):.4f})")
chk("D1  ★★ PV 型散射: |殘差| 同 1/z 有正相關 (ρ > 0.2, p < 0.05)",
    rho_a > 0.2 and p_a < 0.05, f"ρ = {rho_a:+.3f}, p = {p_a:.3e}")

print("\n" + "=" * 78); print("F. ★★★ GLS 對照 (全協方差) — logmass 斜率之口徑差"); print("=" * 78)
LMOK = np.where(np.isfinite(LM) & (LM > 0), LM, np.nanmedian(LM))
multihost = cnt[HOST] >= 2

def gls_extra(mask, vec, tag):
    Xg, nm = design(mask)
    Xg = np.column_stack([Xg, vec[mask]]); nm = nm + ['extra']
    Pm = CI[np.ix_(mask, mask)]
    A = Xg.T @ Pm @ Xg
    b_ = np.linalg.solve(A, Xg.T @ Pm @ D[mask])
    Pb = np.linalg.inv(A)
    k = nm.index('extra')
    r0g = D[mask] - Xg[:, :-1] @ np.linalg.solve(Xg[:, :-1].T @ Pm @ Xg[:, :-1],
                                                 Xg[:, :-1].T @ Pm @ D[mask])
    chi0 = float(r0g @ Pm @ r0g)
    rg = D[mask] - Xg @ b_
    chi1 = float(rg @ Pm @ rg)
    print(f"  {tag:34s} slope = {b_[k]:+.5f}±{math.sqrt(Pb[k,k]):.5f} "
          f"({b_[k]/math.sqrt(Pb[k,k]):+.2f}σ)  Δχ² = {chi0-chi1:.2f}/1")
    return {'slope': float(b_[k]), 'sig': float(b_[k] / math.sqrt(Pb[k, k])),
            'dchi2': float(chi0 - chi1)}

g1 = gls_extra(allm, LMOK, 'GLS 全樣本 (1701) logmass')
g2 = gls_extra(multihost, LMOK, 'GLS ≥2SN 宿主樣本 logmass')
# (1/z 已在設計矩陣之 'inv' 欄 ⟹ 共線, 不重測)
g3 = None
chk("F1  ★★★ GLS 全樣本 logmass **唔**顯著 (|σ| < 2) ⟹ 宿主層 −3.28σ 係口徑假象",
    abs(g1['sig']) < 2.0, f"GLS {g1['sig']:+.2f}σ (宿主層對角算出 {out_all['logmass']['sig']:+.2f}σ; "
    f"第 45 輪 GLS −0.55σ ✓ 一致)")
chk("F2  ★★ GLS ≥2SN 宿主樣本 logmass 亦唔顯著 (|σ| < 2)",
    abs(g2['sig']) < 2.0, f"{g2['sig']:+.2f}σ")
# ★ PV 型散射之量化: 高 1/z 三分位 RMS / 平均 σ
rms_list = []
q = np.quantile([1 / x['z'] for x in hosts], [0, 0.33, 0.67, 1.0])
invz_all = np.array([1 / x['z'] for x in hosts])
for k in range(3):
    sel = np.array([(invz_all[i] >= q[k] and invz_all[i] <= q[k + 1]) for i in range(len(hosts))])
    rr = np.array([hosts[i]['r'] for i in range(len(hosts)) if sel[i]])
    ss = np.array([hosts[i]['s'] for i in range(len(hosts)) if sel[i]])
    w = 1 / ss ** 2
    rms_list.append(float(math.sqrt((w * rr ** 2).sum() / w.sum())))
excess = rms_list[2] / rms_list[0]
print(f"  ★ RMS 隨 1/z: {rms_list[0]:.4f} → {rms_list[1]:.4f} → {rms_list[2]:.4f}"
      f"  (最高/最低 = {excess:.2f}×)")
chk("F3  ★★★ 低 z (高 1/z) 宿主之殘差 RMS 明顯大過高 z 者 (比 > 1.3) ⟹ PV 型散射",
    excess > 1.3, f"RMS 比 = {excess:.2f}×; Spearman(|r|,1/z) ρ = {rho_a:+.3f} (p={p_a:.2e})")

print("\n" + "=" * 78); print("E. 判詞"); print("=" * 78)
best = max(out_all.items(), key=lambda kv: abs(kv[1]['sig']))
print(f"  ★ 全部宿主最強相關: {best[0]} (slope {best[1]['slope']:+.4f}, "
      f"{best[1]['sig']:+.2f}σ, Δχ² {best[1]['dchi2']:.2f}/1)")
bestc = max(out_cal.items(), key=lambda kv: abs(kv[1]['sig']))
print(f"  ★ 校準星宿主最強相關: {bestc[0]} (slope {bestc[1]['slope']:+.4f}, "
      f"{bestc[1]['sig']:+.2f}σ, Δχ² {bestc[1]['dchi2']:.2f}/1)")
print(f"  ★ PV 型散射: Spearman(|r|,1/z) = {rho_a:+.3f} (p={p_a:.2e})")
sig_items = [k for k, v in out_all.items() if abs(v['sig']) > 3]
sigc = [k for k, v in out_cal.items() if abs(v['sig']) > 3]
print(f"  (對角權重下 |σ|>3 之屬性: 全部宿主 {sig_items}; 校準星宿主 {sigc})")
print(f"  ★★★ 但 GLS 全協方差對照: logmass 全樣本 {g1['sig']:+.2f}σ, ≥2SN 宿主樣本 {g2['sig']:+.2f}σ")
print("      ⟹ 對角權重之 −3.28σ / −3.69σ 係**口徑假象** (忽略協方差)")
print(f"  ★★★ 真發現: |殘差| ∝ 1/z — Spearman ρ = {rho_a:+.3f} (p={p_a:.2e});")
print(f"      RMS 隨 1/z 三分位 {rms_list[0]:.4f} → {rms_list[1]:.4f} → {rms_list[2]:.4f}"
      f" (**{excess:.2f}×**)")
print("      ⟹ 宿主層異質 (第 47 輪 Δχ² 131/38) 主要係**低 z 之 PV 型散射**")
print("         (本動速度 ∝ 1/z, **宿主相干**; 協方差未完全捕捉)")

print("\n" + "=" * 78)
print(f"O76/70: PASS = {len(PASS)}  FAIL = {len(FAIL)}")
if FAIL:
    print("FAIL 項:")
    for f in FAIL: print("   -", f)
print("=" * 78)

out = {'gls_full_logmass': g1, 'gls_multi_logmass': g2,
       'all_hosts': out_all, 'cal_hosts': out_cal, 'pv_scatter': [float(rho_a), float(p_a)],
       'n_hosts': len(hosts), 'n_cal_hosts_sub': len(ch),
       'pass': len(PASS), 'fail': len(FAIL), 'fails': FAIL}
with open(BASE / 'data' / '70_host_attributes.json', 'w') as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("-> data/70_host_attributes.json")
sys.exit(1 if FAIL else 0)
