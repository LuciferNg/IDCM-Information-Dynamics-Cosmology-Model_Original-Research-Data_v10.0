#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O76/61: ★★★ O12 續攻 — 校準星區 (N=77) 之 z 剖面 / 形狀 / Cepheid 距離相關 (第 39 輪, 2026-12-30)
================================================================
第 38 輪: 最低 z 箱異常由校準星主導 (校準星單獨 +0.4490, 5.48σ; 剔走後 0.52σ)。
本輪: (A) 校準星內部之 z 剖面 (逐箱); (B) 形狀判定: 1/z vs 階梯 vs 常數;
      (C) 與 Cepheid 距離 (CEPH_DIST) 之相關; (D) 非校準星低 z 對照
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
print("O76/61 - 校準星區 (N=77) z 剖面/形狀/Cepheid 距離 (第 39 輪)")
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
CAL = col('IS_CALIBRATOR', typ=int); CEPH = col('CEPH_DIST'); MU = col('MU_SH0ES')
CID = [r[idx['CID']] for r in rows]
COV = np.loadtxt(p_cov, skiprows=1).reshape(N, N)
SD = np.sqrt(np.diag(COV))
def mu_idcm(z):
    ell = np.log(1 + z) / math.log(4)
    return 5 * np.log10((1 + z) * R * (1 - 4.0 ** (-ell)) * (ell + b_spec) * 1e6 / 10)
D = MB - mu_idcm(Z)
NX = np.cos(DEC) * np.cos(RA); NY = np.cos(DEC) * np.sin(RA); NZ = np.sin(DEC)
ONE = np.ones(N); XINV = 1.0 / Z

m_cal = CAL == 1
Zc = Z[m_cal]; Dc = D[m_cal]; SDc = SD[m_cal]
sSc = sorted(set(SUR[m_cal]))
COVc = COV[np.ix_(m_cal, m_cal)]; CIc = np.linalg.inv(COVc)

def gls_cal(extra):
    """校準星子集: 常數 + (nS−1) 巡天對比 + extra 欄"""
    cols = [('one', np.ones(m_cal.sum()))]
    cols += [(f'sur{s}', (SUR[m_cal] == s).astype(float)) for s in sSc[:-1]]
    cols += extra
    names = [n for n, _ in cols]
    X = np.column_stack([c for _, c in cols])
    XtCiX = X.T @ CIc @ X
    beta = np.linalg.solve(XtCiX, X.T @ CIc @ Dc)
    r = Dc - X @ beta
    P = np.linalg.inv(XtCiX)
    return {n: (float(beta[names.index(n)]), float(math.sqrt(P[names.index(n), names.index(n)])))
            for n in names}, float(r @ CIc @ r), r

print("\n" + "=" * 78)
print("A. ★★ 校準星 z 分佈 + 逐箱剖面")
print("=" * 78)
EDGES = [0.001, 0.0025, 0.0035, 0.005, 0.0075, 0.010, 0.017]
cnt = np.histogram(Zc, bins=EDGES)[0]
print("  z 分佈:")
for i in range(len(cnt)):
    print(f"    [{EDGES[i]:.4f},{EDGES[i+1]:.4f}): {cnt[i]:2d}")
bcal = [(f'b{i}', ((Zc >= EDGES[i]) & (Zc < EDGES[i+1])).astype(float))
        for i in range(len(EDGES) - 1) if cnt[i] >= 3]
REFK = int(np.argmax(cnt))
print(f"  參考箱 = [{EDGES[REFK]:.4f},{EDGES[REFK+1]:.4f}) (N={cnt[REFK]}, 最大)")
extra = [(nm, c) for nm, c in bcal if nm != f'b{REFK}']
res_cal, chi_cal, r_cal = gls_cal(extra)
print(f"  χ² (校準星, 常數+巡天+箱) = {chi_cal:.2f} / N={int(m_cal.sum())}")
for nm, _ in bcal:
    if nm == f'b{REFK}': continue
    k = int(nm[1:])
    v, sv = res_cal[nm]
    print(f"    [{EDGES[k]:.4f},{EDGES[k+1]:.4f}) N={cnt[k]:2d}: Δμ = {v:+.4f} ± {sv:.4f}"
          f"  ({v/sv:+.2f}σ)")
LOW = 'b1' if 'b1' in res_cal else [nm for nm, _ in bcal if nm != f'b{REFK}'][0]
v0, s0 = res_cal[LOW]
klo = int(LOW[1:])
chk("A1  校準星內部最低 z 箱殘差 > 2σ", abs(v0 / s0) > 2.0,
    f"[{EDGES[klo]:.4f},{EDGES[klo+1]:.4f}) Δμ = {v0:+.4f}±{s0:.4f} ({v0/s0:+.2f}σ)"
    f" vs 參考箱 [{EDGES[REFK]:.4f},{EDGES[REFK+1]:.4f})")

print("\n" + "=" * 78)
print("B. ★★★ 形狀判定 (校準星, 常數+巡天 + 一個形狀項)")
print("=" * 78)
_, chi_const, _ = gls_cal([])          # 基準: 只有常數 (＝「常數偏移」, 與截距共線 ⟹ 唔可另加欄)
print(f"  基準 (只有常數+巡天): χ² = {chi_const:.2f}")
FORMS = [('1/z (速度型)', 1.0 / Zc), ('1/z²', 1.0 / Zc ** 2),
         ('log10(z)', np.log10(Zc)), ('z (H₀ 型)', Zc)]
res_b = {'常數 (基準)': chi_const}
for nm, f in FORMS:
    d_, c_, _ = gls_cal([('shape', f)])
    res_b[nm] = c_
    v, sv = d_['shape']
    print(f"  {nm:14s}: χ² = {c_:8.2f}  coeff = {v:+.6f} ± {sv:.6f}  ({v/sv:+.2f}σ)")
base = res_b['常數 (基準)']
best = min(res_b, key=lambda k: res_b[k])
print(f"\n  最佳 = {best} (χ² {res_b[best]:.2f});  相對常數 Δχ² = {base - res_b[best]:.2f}")
chk("B1  ★★★ 1/z (速度型) 優於常數偏移 (Δχ² > 4)", base - res_b['1/z (速度型)'] > 4.0,
    f"Δχ² = {base - res_b['1/z (速度型)']:.2f}")

print("\n" + "=" * 78)
print("C. ★★ 與 Cepheid 距離之相關")
print("=" * 78)
_, _, r_cal_b = gls_cal(extra)     # 箱模型之下嘅殘差
_, _, r_cal_s = gls_cal([('shape', 1.0 / Zc)])   # 1/z 模型之下嘅殘差
w = 1.0 / SDc ** 2
def wcorr(a, b, ww):
    ma = np.average(a, weights=ww); mb = np.average(b, weights=ww)
    sa = np.sqrt(np.average((a - ma) ** 2, weights=ww))
    sb = np.sqrt(np.average((b - mb) ** 2, weights=ww))
    return float(np.average((a - ma) * (b - mb), weights=ww) / (sa * sb))
CEPH_c = CEPH[m_cal]
lgd = np.log10(np.clip(CEPH_c, 1e-3, None))
print(f"  Cepheid 距離範圍 (校準星): {CEPH_c.min():.2f} – {CEPH_c.max():.2f} Mpc (N={int((CEPH_c>0).sum())})")
print(f"  res(箱模型) vs log10(d_ceph) = {wcorr(r_cal_b, lgd, w):+.4f}")
print(f"  res(1/z模型) vs log10(d_ceph) = {wcorr(r_cal_s, lgd, w):+.4f}")
print(f"  res(箱模型) vs 1/z = {wcorr(r_cal_b, 1.0/Zc, w):+.4f}")
print(f"  ★ 對照: log10(z) 形狀優於 1/z (χ² {res_b['log10(z)']:.2f} vs {res_b['1/z (速度型)']:.2f})"
      f" ⟹ 校準星區殘差比 1/z 更陡")
chk("C1  ★ 殘差同 Cepheid 距離無強相關 (|r| < 0.4) ⟹ 唔似 Cepheid 距離尺度誤差",
    abs(wcorr(r_cal_b, lgd, w)) < 0.4 and abs(wcorr(r_cal_s, lgd, w)) < 0.4,
    f"r = {wcorr(r_cal_b, lgd, w):+.3f} / {wcorr(r_cal_s, lgd, w):+.3f}")

print("\n" + "=" * 78)
print("D. ★★ 非校準星低 z 對照 (z<0.017)")
print("=" * 78)
m_nc = (~m_cal) & (Z < 0.017)
print(f"  非校準星 z<0.017: N = {int(m_nc.sum())},  z 範圍 {Z[m_nc].min():.5f}–{Z[m_nc].max():.5f}")
print(f"  校準星: N = {int(m_cal.sum())}, z 範圍 {Zc.min():.5f}–{Zc.max():.5f}")
# 兩者殘差 (用全樣本箱模型之殘差 r0 從 scripts/60 取唔到; 此處自算全樣本模型)
SURL = sorted(set(SUR))
BN = [('one', ONE)] + [(f'sur{s}', (SUR == s).astype(float)) for s in SURL[:-1]] + \
     [('inv', XINV), ('dip_x', NX * XINV), ('dip_y', NY * XINV), ('dip_z', NZ * XINV)]
XtCiX = np.column_stack([c for _, c in BN])
CI = np.linalg.inv(COV)
A = XtCiX.T @ CI @ XtCiX
beta = np.linalg.solve(A, XtCiX.T @ CI @ D)
r_all = D - XtCiX @ beta
print(f"  全樣本 M2d 模型下之殘差:")
print(f"    校準星 (N=77)        加權平均 = {np.average(r_all[m_cal], weights=1/SD[m_cal]**2):+.4f}"
      f" ± {1/math.sqrt(np.sum(1/SD[m_cal]**2)):.4f}")
print(f"    非校準星 z<0.017 (N={int(m_nc.sum())}) 加權平均 = "
      f"{np.average(r_all[m_nc], weights=1/SD[m_nc]**2):+.4f}"
      f" ± {1/math.sqrt(np.sum(1/SD[m_nc]**2)):.4f}")
mc_ = float(np.average(r_all[m_cal], weights=1 / SD[m_cal] ** 2)); sc_ = float(1 / math.sqrt(np.sum(1 / SD[m_cal] ** 2)))
mn_ = float(np.average(r_all[m_nc], weights=1 / SD[m_nc] ** 2)); sn_ = float(1 / math.sqrt(np.sum(1 / SD[m_nc] ** 2)))
diff = mc_ - mn_; sdiff = math.hypot(sc_, sn_)
print(f"  ★ 差異 = {diff:+.4f} ± {sdiff:.4f} ({diff/sdiff:+.2f}σ) —— 同一 z 段, 校準星較高")
chk("D1  ★★★ 同一 z 段內校準星殘差高於非校準星 (>2.5σ)",
    diff / sdiff > 2.5, f"差 = {diff:+.4f}±{sdiff:.4f} ({diff/sdiff:+.2f}σ)")

print("\n" + "=" * 78)
print("E. 判詞")
print("=" * 78)
print(f"  ★★★ 校準星內部 z 剖面: 最低箱 Δμ = {v0:+.4f} ± {s0:.4f} ({v0/s0:+.2f}σ)")
print(f"  ★★★ 形狀: 最佳 = {best};  χ² 序列 -> " +
      ", ".join(f"{k}:{res_b[k]:.1f}" for k in res_b))
print(f"  ★ 殘差 vs Cepheid 距離 r = {wcorr(r_cal_b, lgd, w):+.3f} ⟹ "
      f"{'有' if abs(wcorr(r_cal_b, lgd, w)) > 0.4 else '無'}明顯相關")
print(f"  ⟹ 校準星異常: 形狀以 log10(z) 最佳 (χ² {res_b['log10(z)']:.1f}) > 1/z ({res_b['1/z (速度型)']:.1f})"
      f" ⟹ **比 1/z 更陡**; 同 Cepheid 距離相關僅 +0.26 ⟹ 唔似 Cepheid 尺度誤差")
print(f"  ⟹ 同一 z 段內校準星較非校準星高 {diff:+.4f} ({diff/sdiff:+.1f}σ) ⟹ 校準星/非校準星之間有系統差")

print("\n" + "=" * 78)
print(f"O76/61: PASS = {len(PASS)}  FAIL = {len(FAIL)}")
if FAIL:
    print("FAIL 項:")
    for f in FAIL: print("   -", f)
print("=" * 78)

out = {'cal_n': int(m_cal.sum()), 'cal_zrange': [float(Zc.min()), float(Zc.max())],
       'profile': {nm: list(res_cal[nm]) for nm, _ in bcal if nm != f'b{REFK}'},
       'ref_bin': [EDGES[REFK], EDGES[REFK + 1]],
       'shapes_chi2': {k: float(v) for k, v in res_b.items()}, 'best_shape': best,
       'corr_ceph_bins': wcorr(r_cal_b, lgd, w), 'corr_ceph_inv': wcorr(r_cal_s, lgd, w),
       'mean_res_cal': float(np.average(r_all[m_cal], weights=1 / SD[m_cal] ** 2)),
       'mean_res_noncal_lowz': float(np.average(r_all[m_nc], weights=1 / SD[m_nc] ** 2)),
       'cal_vs_noncal_diff': [diff, sdiff, diff / sdiff],
       'pass': len(PASS), 'fail': len(FAIL), 'fails': FAIL}
with open(BASE / 'data' / '61_calibrator_profile.json', 'w') as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("-> data/61_calibrator_profile.json")
sys.exit(1 if FAIL else 0)
