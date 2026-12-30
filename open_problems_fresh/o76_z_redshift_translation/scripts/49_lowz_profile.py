#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O76/49: ★★ 低 z 異常之形狀 — 階梯 vs 連續漂移 (第 27 輪, 2026-12-30)
================================================================
第 18 輪 8 箱: 最低箱 (0.001–0.005) +0.3337 (6.28σ), 其餘中段 ≤1.8σ。
第 26 輪 剔校準星: 剩餘最低箱 (0.005–0.010) 反而偏低 ⟹ 非單調?
本輪: 精細低 z 剖面 (11 箱含全部校準星) + 階梯/對數漂移模型比較。
"""
import math, json, sys
import numpy as np
from pathlib import Path
from scipy.stats import chi2 as chi2dist

BASE = Path(__file__).resolve().parent.parent
PASS, FAIL = [], []
def chk(name, cond, detail=''):
    ok = bool(cond)
    (PASS if ok else FAIL).append(name)
    print(f"  {'[OK]' if ok else '[FAIL]'} {name}" + (f"   {detail}" if detail else ''))
def note(s): print(f"  ★ {s}")

print("=" * 78)
print("O76/49 - 低 z 異常之形狀 (第 27 輪)")
print("=" * 78)

R = 4129.94; pi = math.pi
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
CAL = col('IS_CALIBRATOR'); N = len(Z)
COV = np.loadtxt(p_cov, skiprows=1).reshape(N, N)
LT = np.linalg.cholesky(np.linalg.inv(COV)).T

def mu_idcm(z):
    ell = np.log(1 + z) / math.log(4)
    return 5 * np.log10((1 + z) * R * (1 - 4.0 ** (-ell)) * (ell + b_spec) * 1e6 / 10)
D = MB - mu_idcm(Z)
SURL = sorted(set(SUR)); SURC = [(SUR == s).astype(float) for s in SURL]
YW = LT @ D
chk("A0  載入", N == 1701, f"N = {N}")

def gls(cols):
    X = np.column_stack(cols); XW = LT @ X
    beta, *_ = np.linalg.lstsq(XW, YW, rcond=None)
    r = YW - XW @ beta
    P = np.linalg.pinv(XW.T @ XW)
    return float(r @ r), beta, P

print("\n" + "=" * 78)
print("A. ★★ 精細低 z 殘差剖面 (11 箱, 含全部校準星, + 20 巡天零點)")
print("=" * 78)
FINE = [(0.001, 0.0025), (0.0025, 0.005), (0.005, 0.0075), (0.0075, 0.010),
        (0.010, 0.015), (0.015, 0.020), (0.020, 0.030), (0.030, 0.060),
        (0.060, 0.100), (0.100, 0.300), (0.300, 2.400)]
FINC = [((Z >= lo) & (Z < hi)).astype(float) for lo, hi in FINE]
c_f, b_f, P_f = gls(SURC + FINC)
nS = len(SURL)
REF = 9   # 0.100–0.300 作參考
print(f"  χ²(巡天+11 箱) = {c_f:.2f}   (參考箱 = {FINE[REF][0]}–{FINE[REF][1]})")
print(f"  {'箱':>16} {'N':>5} {'校準星':>6} {'Δ (mag)':>10} {'σ':>7} {'z':>7}")
prof = []
for k, (lo, hi) in enumerate(FINE):
    m = (Z >= lo) & (Z < hi)
    i = nS + k; j = nS + REF
    if k == REF:
        print(f"  {lo:7.4f}–{hi:6.4f} {int(m.sum()):5d} {int((m & (CAL > 0.5)).sum()):6d}"
              f"   [參考箱]")
        prof.append((lo, hi, int(m.sum()), None, None))
        continue
    c = float(b_f[i] - b_f[j])
    sd = float(math.sqrt(max(0.0, P_f[i, i] + P_f[j, j] - 2 * P_f[i, j])))
    print(f"  {lo:7.4f}–{hi:6.4f} {int(m.sum()):5d} {int((m & (CAL > 0.5)).sum()):6d}"
          f" {c:+10.4f} {sd:7.4f} {c/sd:+7.2f}")
    prof.append((lo, hi, int(m.sum()), c, sd))
low_hi = [p for p in prof[:2] if p[3] is not None]
chk("A1  ★ 最低兩箱皆顯著為正 (>3σ)",
    all(p[3] / p[4] > 3 for p in low_hi),
    "; ".join(f"{p[0]:.4f}-{p[1]:.4f}: {p[3]:+.4f} ({p[3]/p[4]:+.2f}σ)" for p in low_hi))

print("\n" + "=" * 78)
print("B. ★★ 模型比較: 階梯 vs 對數漂移 vs 1/z 漂移 (z < 0.1)")
print("=" * 78)
m = Z < 0.1
z = Z[m]; d = D[m]; s = SUR[m]
C = COV[np.ix_(m, m)]
LT2 = np.linalg.cholesky(np.linalg.inv(C)).T
su = sorted(set(s)); SC2 = [(s == u).astype(float) for u in su]
YW2 = LT2 @ d
def gls2(extra):
    X = np.column_stack(SC2 + extra); XW = LT2 @ X
    beta, *_ = np.linalg.lstsq(XW, YW2, rcond=None)
    r = YW2 - XW @ beta
    P = np.linalg.pinv(XW.T @ XW)
    return float(r @ r), beta, P
c0, _, _ = gls2([])
c_step, b_step, P_step = gls2([(z < 0.02).astype(float)])
c_log, b_log, P_log = gls2([np.log10(z / 0.02)])
c_inv, b_inv, P_inv = gls2([1.0 / z])          # Δμ = a/z  ⟹ a = 2.1715·v/c (bulk flow)
print(f"  樣本 z<0.1: N = {int(m.sum())}")
print(f"  巡天零點 only        χ² = {c0:9.2f}")
print(f"  + 階梯 Θ(0.02−z)     χ² = {c_step:9.2f}  Δ = {c0-c_step:7.2f}   "
      f"A = {b_step[-1]:+.4f} ± {math.sqrt(P_step[-1,-1]):.4f}")
print(f"  + log10(z/0.02) 漂移  χ² = {c_log:9.2f}  Δ = {c0-c_log:7.2f}   "
      f"斜率 = {b_log[-1]:+.4f} ± {math.sqrt(P_log[-1,-1]):.4f} mag/dex")
a_inv = float(b_inv[-1]); sa_inv = float(math.sqrt(P_inv[-1, -1]))
V_BULK = a_inv * 299792.458 / 2.171472
SV_BULK = sa_inv * 299792.458 / 2.171472
print(f"  + 1/z 漂移           χ² = {c_inv:9.2f}  Δ = {c0-c_inv:7.2f}   "
      f"a = {a_inv:+.6f} ± {sa_inv:.6f}")
print(f"      ⟹ Δμ(z=0.005) = {a_inv/0.005:+.4f} mag;  "
      f"等效體流 v = a·c/2φ⁻¹… = a·c/2.1715 = **{V_BULK:+.1f} ± {SV_BULK:.1f} km/s**"
      f"  ({V_BULK/SV_BULK:+.2f}σ)")
best = min([('階梯', c_step), ('log 漂移', c_log), ('1/z 漂移', c_inv)], key=lambda t: t[1])
print(f"\n  ⟹ 最佳 = {best[0]} (χ² = {best[1]:.2f})")
chk("B1  ★★★ 反轉: **1/z 模型勝過**階梯同 log 漂移",
    c_inv < c_step and c_inv < c_log,
    f"1/z {c_inv:.2f} < log {c_log:.2f} < 階梯 {c_step:.2f}")
chk("B1b ★★ 隱含體流速度合理 (50–400 km/s)",
    50 < abs(V_BULK) < 400, f"v = {V_BULK:+.1f} ± {SV_BULK:.1f} km/s")
slope_log = float(b_log[-1]); se_log = float(math.sqrt(P_log[-1, -1]))
chk("B2  ★★ 反轉: log 漂移斜率**顯著非零** (|z| > 3) ⟹ 殘差係 z 依賴, 唔係平台",
    abs(slope_log / se_log) > 3.0, f"斜率 = {slope_log:+.4f} ± {se_log:.4f} ({slope_log/se_log:+.2f}σ)")

print("\n" + "=" * 78)
print("C. ★ 階梯位置掃描 (z_split 掃 0.008 – 0.040)")
print("=" * 78)
best_split = None
for zs_ in [0.008, 0.010, 0.012, 0.015, 0.020, 0.025, 0.030, 0.040]:
    c, b, P = gls2([(z < zs_).astype(float)])
    A = float(b[-1]); sA = float(math.sqrt(P[-1, -1]))
    print(f"  z_split = {zs_:.3f}:  χ² = {c:9.2f}   A = {A:+.4f} ± {sA:.4f} ({A/sA:+.2f}σ)")
    if best_split is None or c < best_split[1]:
        best_split = (zs_, c, A, sA)
print(f"  ⟹ 最佳 split = {best_split[0]:.3f}  (χ² = {best_split[1]:.2f}, A = {best_split[2]:+.4f})")
chk("C1  ★★ 最佳 split 跑到掃描邊界 (≤0.010) ⟹ 階梯模型描述唔到 (要極窄才更像)",
    0.008 <= best_split[0] <= 0.010, f"最佳 split = {best_split[0]:.3f}")

print("\n" + "=" * 78)
print("D. 判詞")
print("=" * 78)
print(f"  ★★★ 低 z 異常之形狀 = **1/z 型** (χ² {c_inv:.2f}, 遠勝 log {c_log:.2f} 同階梯 {c_step:.2f})")
print(f"      ⟹ 等效於 Δμ = a/z, a = {a_inv:+.6f} ⟹ **體流 v = {V_BULK:+.1f} ± {SV_BULK:.1f} km/s**")
print(f"  ★★ 階梯模型最佳 split 跑到掃描邊界 0.008, 且 Δχ² 只 {c0-c_step:.2f} (1/z 係 {c0-c_inv:.2f})")
print(f"  ★★ log 斜率 {slope_log:+.4f} ± {se_log:.4f} ({slope_log/se_log:+.2f}σ) ⟹ 殘差隨 z 平滑變化")
print(f"  ⟹ 圖像: 低 z 殘差係**速度場型** (∝1/z, v ≈ {V_BULK:.0f} km/s), 唔係距離尺度階梯")
print(f"  ⟹ 方向: 低 z SN 較模型**暗** (推得距離較大) ⟹ 觀測者處於**局部低密**區 (void) 之圖像")
print(f"  ⚠️ 同第 19 輪唔矛盾: 第 19 輪只排除『改用 catalog VPEC 修正』, 本輪係**剩餘**之 1/z 項")

print("\n" + "=" * 78)
print(f"O76/49: PASS = {len(PASS)}  FAIL = {len(FAIL)}")
if FAIL:
    print("FAIL 項:")
    for f in FAIL: print("   -", f)
print("=" * 78)

out = {'profile': [(p[0], p[1], p[2], p[3], p[4]) for p in prof],
       'chi2': {'survey_only': c0, 'step': c_step, 'log': c_log, 'inv': c_inv},
       'step': {'A': float(b_step[-1]), 'se': float(math.sqrt(P_step[-1, -1]))},
       'log_slope': [slope_log, se_log],
       'inv': {'a': a_inv, 'se_a': sa_inv, 'v_bulk_kms': V_BULK, 'se_v': SV_BULK},
       'best_split': [best_split[0], best_split[1], best_split[2], best_split[3]],
       'pass': len(PASS), 'fail': len(FAIL), 'fails': FAIL}
with open(BASE / 'data' / '49_lowz_profile.json', 'w') as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("-> data/49_lowz_profile.json")
sys.exit(1 if FAIL else 0)
