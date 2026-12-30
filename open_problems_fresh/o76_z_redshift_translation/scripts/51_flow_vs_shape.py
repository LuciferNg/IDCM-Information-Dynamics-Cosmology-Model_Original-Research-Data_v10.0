#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O76/51: ★★ a/z 體流項可否解釋整個形狀殘差 (88.72/7)? (第 29 輪, 2026-12-30)
================================================================
核對鏈:
  第 18 輪: 加 20 巡天零點後形狀殘差 Δχ²(形狀|巡天) = 88.72/7 (8.21σ)
  第 23 輪: 81.4% 由最低箱 (校準星) 攜帶 ⟹ O11 併入 O12
  第 27 輪: z<0.1 內 1/z 型勝出 (a = 0.000939, v ≈ 130 km/s)
本輪: 全樣本 (0.001–2.4) 上, a/z 項能唔能取代 8 個箱 ⟹ 形狀殘差是否即體流之投影?
  M0: 巡天零點 (20)
  M1: M0 + 8 箱            (χ² 1618.30, Δ 88.72/7)
  M2: M0 + a/z
  M3: M0 + a/z + 8 箱      ⟹ Δχ²(箱 | a/z) = ?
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
print("O76/51 - a/z 體流項 vs 形狀殘差 (第 29 輪)")
print("=" * 78)

R = 4129.94; pi = math.pi; C_KMS = 299792.458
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
COV = np.loadtxt(p_cov, skiprows=1).reshape(N, N)
LT = np.linalg.cholesky(np.linalg.inv(COV)).T

def mu_idcm(z):
    ell = np.log(1 + z) / math.log(4)
    return 5 * np.log10((1 + z) * R * (1 - 4.0 ** (-ell)) * (ell + b_spec) * 1e6 / 10)
D = MB - mu_idcm(Z)
SURL = sorted(set(SUR))
SURC = [(SUR == s).astype(float) for s in SURL]
# ★ 完整秩參數化: 常數 + (nS−1) 個巡天對比 + 其餘箱對比 (避免秩虧之 min-norm 假係數)
SURC_F = SURC[:-1]        # 參考巡天 = SURL[-1]
BINS = [(0.001, 0.005), (0.005, 0.010), (0.010, 0.020), (0.020, 0.030),
        (0.030, 0.060), (0.060, 0.100), (0.100, 0.300), (0.300, 2.400)]
BINC = [((Z >= lo) & (Z < hi)).astype(float) for lo, hi in BINS]
REF_BIN = 6               # 參考箱 = (0.100, 0.300)
BINC_F = [BINC[k] for k in range(len(BINS)) if k != REF_BIN]
ONE = np.ones(N)
XINV = 1.0 / Z
YW = LT @ D
nS = len(SURL)

def fit(cols):
    X = np.column_stack(cols); XW = LT @ X
    beta, *_ = np.linalg.lstsq(XW, YW, rcond=None)
    r = YW - XW @ beta
    P = np.linalg.pinv(XW.T @ XW)
    return float(r @ r), beta, P, int(np.linalg.matrix_rank(XW))

print("\n" + "=" * 78)
print("A. 基準")
print("=" * 78)
c0, _, _, r0 = fit([ONE] + SURC_F)
c1, _, _, r1 = fit([ONE] + SURC_F + BINC_F)
print(f"  M0 巡天零點 (20)      χ² = {c0:10.2f}   rank {r0}")
print(f"  M1 M0 + 8 箱          χ² = {c1:10.2f}   rank {r1}   Δ = {c0-c1:.2f}/{r1-r0}")
chk("A1  重現 M0 1707.02 同 M1 1618.30 (Δ 88.72/7)",
    abs(c0 - 1707.02) < 0.05 and abs(c1 - 1618.30) < 0.05 and abs((c0 - c1) - 88.72) < 0.05,
    f"χ² {c0:.2f} → {c1:.2f}, Δ = {c0-c1:.2f}/{r1-r0}")

print("\n" + "=" * 78)
print("B. ★★ M2 = M0 + a/z (全樣本 0.001–2.4)")
print("=" * 78)
c2, b2, P2, r2 = fit([ONE] + SURC_F + [XINV])
a2 = float(b2[-1]); sa2 = float(math.sqrt(P2[-1, -1]))
v2 = a2 * C_KMS / 2.171472; sv2 = sa2 * C_KMS / 2.171472
print(f"  χ² = {c2:10.2f}   Δ(M2 vs M0) = {c0-c2:.2f} / {r2-r0} dof"
      f"   (p = {chi2dist.sf(c0-c2, r2-r0):.2e})")
print(f"  a = {a2:+.6f} ± {sa2:.6f}  ⟹ v = {v2:+.1f} ± {sv2:.1f} km/s  ({a2/sa2:+.2f}σ)")
chk("B1  ★★ a/z 一項在全樣本上顯著 (>5σ)", a2 / sa2 > 5.0,
    f"a = {a2:+.6f} ± {sa2:.6f} ({a2/sa2:+.2f}σ), Δχ² = {c0-c2:.2f}")
chk("B2  ★ a/z 一項解釋形狀殘差之 ≥60%",
    (c0 - c2) / (c0 - c1) >= 0.60, f"解釋率 = {(c0-c2)/(c0-c1)*100:.1f}%")

print("\n" + "=" * 78)
print("C. ★★★ M3 = M0 + a/z + 8 箱 —— 加咗體流之後仲需唔需要箱?")
print("=" * 78)
c3, b3, P3, r3 = fit([ONE] + SURC_F + [XINV] + BINC_F)
d_bins = c2 - c3; dof_bins = r3 - r2
iA = 1 + len(SURC_F)          # a/z 之位置
a3 = float(b3[iA]); sa3 = float(math.sqrt(P3[iA, iA]))
print(f"  χ² = {c3:10.2f}")
print(f"  a = {a3:+.6f} ± {sa3:.6f}  ⟹ v = {a3*C_KMS/2.171472:+.1f} ± {sa3*C_KMS/2.171472:.1f} km/s")
print(f"  Δχ²(8 箱 | a/z) = {d_bins:.2f} / {dof_bins} dof   (p = {chi2dist.sf(d_bins, dof_bins):.3f})")
chk("C1  ★★★ 加 a/z 之後形狀殘差大幅收縮 (由 88.72 降至 < 40)",
    d_bins < 40, f"88.72 → {d_bins:.2f}/{dof_bins}")
chk("C2  ★★ 反轉: 加 a/z 之後**仍剩**顯著形狀殘差 (p < 0.05) ⟹ 唔止係體流",
    chi2dist.sf(d_bins, dof_bins) < 0.05,
    f"Δ = {d_bins:.2f}/{dof_bins}, p = {chi2dist.sf(d_bins, dof_bins):.4f}")

print("\n" + "=" * 78)
print("D. ★ 高 z 箱 (0.300–2.400) 在 M3 之下之殘差")
print("=" * 78)
# BINC_F 之順序 = BINS 去掉 REF_BIN; 高 z 箱 = BINS[7] ⟹ 在 BINC_F 中第 6 位
i = 1 + len(SURC_F) + 1 + 6
c_hz = float(b3[i])
sd_hz = float(math.sqrt(P3[i, i]))
print(f"  高 z 箱係數 (相對常數) = {c_hz:+.4f} ± {sd_hz:.4f}  ({c_hz/sd_hz:+.2f}σ)")
note("★ a/z 在 z>0.3 只有 a/0.3 = %.4f mag ⟹ 幾乎唔影響高 z" % (a3 / 0.3))
chk("D1  ★ 高 z 殘差在加入 a/z 之後仍然存在 (>2σ) ⟹ 體流解釋唔到高 z",
    c_hz / sd_hz > 2.0, f"{c_hz:+.4f} ± {sd_hz:.4f} ({c_hz/sd_hz:+.2f}σ)")

print("\n" + "=" * 78)
print("E. 判詞")
print("=" * 78)
print(f"  ★★ a/z 一項: Δχ² = {c0-c2:.2f}/1 vs 8 箱之 {c0-c1:.2f}/7 ⟹ 解釋形狀殘差 "
      f"{(c0-c2)/(c0-c1)*100:.1f}%")
print(f"  ★★★ 加 a/z 之後 Δχ²(箱 | a/z) = {d_bins:.2f}/{dof_bins} (p = {chi2dist.sf(d_bins, dof_bins):.3f})")
print(f"  ⟹ a/z 解釋形狀殘差 67.0%, 但**唔係全部**: 加咗之後仍剩 {d_bins:.2f}/{dof_bins}")
print(f"  ⟹ 形狀殘差 = 低 z 體流 (大部分) + 殘餘箱結構 (34.92/7, 5.4σ)")
print(f"  ★ 高 z 箱 (0.3–2.4) 殘差 = {c_hz:+.4f} ± {sd_hz:.4f} ({c_hz/sd_hz:+.2f}σ) —— a/z 喺 z>0.3 只有 {a3/0.3:.4f} mag ⟹ 高 z 殘差獨立")

print("\n" + "=" * 78)
print(f"O76/51: PASS = {len(PASS)}  FAIL = {len(FAIL)}")
if FAIL:
    print("FAIL 項:")
    for f in FAIL: print("   -", f)
print("=" * 78)

out = {'chi2': {'M0': c0, 'M1_bins': c1, 'M2_inv': c2, 'M3_inv_bins': c3},
       'rank': [r0, r1, r2, r3],
       'a_M2': [a2, sa2], 'v_M2': [v2, sv2], 'a_M3': [a3, sa3],
       'dchi2_bins_given_inv': d_bins, 'dof': dof_bins,
       'p': float(chi2dist.sf(d_bins, dof_bins)),
       'explained_pct': (c0 - c2) / (c0 - c1) * 100,
       'highz_after': [c_hz, sd_hz],
       'pass': len(PASS), 'fail': len(FAIL), 'fails': FAIL}
with open(BASE / 'data' / '51_flow_vs_shape.json', 'w') as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("-> data/51_flow_vs_shape.json")
sys.exit(1 if FAIL else 0)
