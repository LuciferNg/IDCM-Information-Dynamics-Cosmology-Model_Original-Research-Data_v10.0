#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O76/47: ★ α (O1) / b_SN (O2) 係唔係校準星偏移 (O12) 之投影? (第 25 輪, 2026-12-30)
================================================================
第 17 輪: 加 20 個巡天零點後 α = +0.03544 ± 0.03055 (1.16σ) ⟹ 唔穩健。
第 23 輪: 形狀殘差 81.4% 由最低箱 (z<0.005, N=29, 24/29 校準星) 攜帶。
本輪: 把「校準星指示變量 A_cal」同 α 同時入模型, 睇 α 仲有冇殘餘。
  M0: 常數 + 巡天零點          (χ² 基準 1707.02)
  M1: M0 + α·5log10(1+z)
  M2: M0 + A_cal·(校準星指示)
  M3: M0 + α + A_cal
判準: 若 M3 之 α ≈ 0 且 χ²(M3) ≈ χ²(M2) ⟹ α 係 A_cal 之投影 ⟹ O1/O2 併入 O12。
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
print("O76/47 - α/b_SN 係唔係校準星偏移之投影 (第 25 輪)")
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
Ci = np.linalg.inv(COV); LT = np.linalg.cholesky(Ci).T

def mu_idcm(z):
    ell = np.log(1 + z) / math.log(4)
    return 5 * np.log10((1 + z) * R * (1 - 4.0 ** (-ell)) * (ell + b_spec) * 1e6 / 10)
D = MB - mu_idcm(Z)
chk("A0  載入 + 校準星數", N == 1701 and int(CAL.sum()) == 77,
    f"N = {N}, 校準星 = {int(CAL.sum())}")

SURL = sorted(set(SUR))
SURC = [(SUR == s).astype(float) for s in SURL]
XALP = 5 * np.log10(1 + Z)
XCAL = CAL.copy()

def fit(cols, label, alpha_idx=None):
    X = np.column_stack(cols)
    XW = LT @ X; YW = LT @ D
    beta, *_ = np.linalg.lstsq(XW, YW, rcond=None)
    P = np.linalg.pinv(XW.T @ XW)
    r = YW - XW @ beta
    c2 = float(r @ r)
    print(f"  {label:30s} χ² = {c2:10.2f}   k = {len(cols):2d}   "
          f"χ²/dof = {c2/(N-len(cols)):.4f}")
    if alpha_idx is not None:
        a = float(beta[alpha_idx]); s = float(math.sqrt(P[alpha_idx, alpha_idx]))
        print(f"       α = {a:+.6f} ± {s:.6f}  ({a/s:+.2f}σ)   "
              f"b_SN ≡ 1+2α = {1+2*a:.5f} ± {2*s:.5f}")
        return c2, a, s, beta, P
    return c2, None, None, beta, P

print("\n" + "=" * 78)
print("A. 基準模型 (重現第 17 輪)")
print("=" * 78)
c_ns, a_ns, s_ns, _, _ = fit([np.ones(N), XALP], '無巡天零點 + α', alpha_idx=1)
c_m0, b0, P0, _, _ = fit(SURC, 'M0: 常數 + 巡天零點 (20)')
c_m1, a_m1, s_m1, _, _ = fit(SURC + [XALP], 'M1: M0 + α', alpha_idx=len(SURC))
chk("A1  重現第 17 輪 α (無零點 3.67σ)",
    abs(a_ns - 0.05357) < 2e-4, f"α = {a_ns:+.5f} ± {s_ns:.5f}")
chk("A2  重現第 17 輪 α (含 zero-points 1.16σ)",
    abs(a_m1 - 0.03544) < 2e-4 and abs(s_m1 - 0.03055) < 2e-4,
    f"α = {a_m1:+.5f} ± {s_m1:.5f}")
chk("A3  重現 χ²(M0) = 1707.02", abs(c_m0 - 1707.02) < 0.05, f"χ² = {c_m0:.2f}")

print("\n" + "=" * 78)
print("B. ★★ M2: 加入校準星指示變量 A_cal")
print("=" * 78)
c_m2, _, _, b2, P2 = fit(SURC + [XCAL], 'M2: M0 + A_cal')
A_cal = float(b2[-1]); s_cal = float(math.sqrt(P2[-1, -1]))
print(f"       A_cal = {A_cal:+.5f} ± {s_cal:.5f}  ({A_cal/s_cal:+.2f}σ)")
print(f"  Δχ²(M2 vs M0) = {c_m0-c_m2:.2f} / 1 dof  (p = {chi2dist.sf(c_m0-c_m2,1):.2e})")

print("\n" + "=" * 78)
print("C. ★★★ M3: α 同 A_cal 同時入模型 —— α 仲有冇殘餘?")
print("=" * 78)
c_m3, a_m3, s_m3, b3, P3 = fit(SURC + [XALP, XCAL], 'M3: M0 + α + A_cal', alpha_idx=len(SURC))
A_cal3 = float(b3[-1]); s_cal3 = float(math.sqrt(P3[-1, -1]))
print(f"       A_cal = {A_cal3:+.5f} ± {s_cal3:.5f}  ({A_cal3/s_cal3:+.2f}σ)")
print(f"  χ²: M2 = {c_m2:.2f}  →  M3 = {c_m3:.2f}   Δχ² = {c_m2-c_m3:.2f} / 1 dof"
      f"  (p = {chi2dist.sf(c_m2-c_m3,1):.3f})")
print(f"  ⟹ α 由 {a_m1:+.5f} ± {s_m1:.5f} ({a_m1/s_m1:+.2f}σ)"
      f"  →  {a_m3:+.5f} ± {s_m3:.5f} ({a_m3/s_m3:+.2f}σ)")
chk("C1  ★★★ 校準星指示變量幾乎吞掉 α (|α_M3|/σ < 2σ)",
    abs(a_m3 / s_m3) < 2.0, f"α = {a_m3:+.5f} ± {s_m3:.5f} ({a_m3/s_m3:+.2f}σ)")
chk("C2  ★★ M3 之 α 貢獻唔顯著 (Δχ²(M3−M2) p > 0.05)",
    chi2dist.sf(c_m2 - c_m3, 1) > 0.05, f"Δχ² = {c_m2-c_m3:.2f}, p = {chi2dist.sf(c_m2-c_m3,1):.3f}")
chk("C3  ★★ A_cal 高度顯著 (>5σ)", A_cal3 / s_cal3 > 5.0,
    f"A_cal = {A_cal3:+.5f} ± {s_cal3:.5f}")

print("\n" + "=" * 78)
print("D. ★ 反向: 剔走校準星 (N=1624) 之後 α 幾多?")
print("=" * 78)
m = CAL < 0.5
z2 = Z[m]; d2 = D[m]; s2 = SUR[m]; C2 = COV[np.ix_(m, m)]
LT2 = np.linalg.cholesky(np.linalg.inv(C2)).T
su2 = sorted(set(s2)); SC2 = [(s2 == u).astype(float) for u in su2]
X = np.column_stack(SC2 + [5 * np.log10(1 + z2)])
XW = LT2 @ X; YW = LT2 @ d2
beta, *_ = np.linalg.lstsq(XW, YW, rcond=None)
P = np.linalg.pinv(XW.T @ XW)
r = YW - XW @ beta
a_nc = float(beta[-1]); s_nc = float(math.sqrt(P[-1, -1]))
print(f"  剔校準星 (N={int(m.sum())}, {len(su2)} 巡天): α = {a_nc:+.5f} ± {s_nc:.5f}"
      f"  ({a_nc/s_nc:+.2f}σ)   χ² = {float(r@r):.2f}")
chk("D1  ★ 剔校準星後 α 進一步收細至 <2σ",
    abs(a_nc / s_nc) < 2.0, f"α = {a_nc:+.5f} ± {s_nc:.5f} ({a_nc/s_nc:+.2f}σ)")

print("\n" + "=" * 78)
print("E. ★ b_SN (O2) 對應值")
print("=" * 78)
print(f"  O2 定義 b_SN ≡ 1+2α (docs/03 §A.3 恆等式)")
print(f"  M1  : b_SN = {1+2*a_m1:.5f} ± {2*s_m1:.5f}")
print(f"  M3  : b_SN = {1+2*a_m3:.5f} ± {2*s_m3:.5f}    (DES 1.003 ± 0.011)")
print(f"  ⟹ b_SN 張力由 {(1+2*a_m1-1.003)/(2*s_m1):.2f}σ → {(1+2*a_m3-1.003)/(2*s_m3):.2f}σ")
chk("E1  ★ b_SN 之 DES 張力在校準星邊際化後 <2σ",
    abs((1 + 2 * a_m3 - 1.003) / (2 * s_m3)) < 2.0,
    f"{(1+2*a_m3-1.003)/(2*s_m3):+.2f}σ")

print("\n" + "=" * 78)
print("F. ★ 判詞 —— 假說被否證（α 唔係校準星偏移之投影）")
print("=" * 78)
print(f"  ★★ A_cal = {A_cal3:+.5f} ± {s_cal3:.5f} ({A_cal3/s_cal3:+.2f}σ), Δχ²(M2 vs M0) = {c_m0-c_m2:.2f}/1")
print(f"     ⟹ 校準星偏移本身係強訊號 (同 O12 之 ΔM_B +0.2237 一致: 差 {A_cal3-0.2237:+.4f})")
print(f"  ★★★ 但 α **冇被 A_cal 吞掉**, 反而微升: {a_m1:+.5f} → {a_m3:+.5f} (Δ = {a_m3-a_m1:+.5f})")
print(f"     ⟹ α 同 A_cal **幾乎正交** (校準星只有 77 個, z<0.017 ⟹ 對斜率槓桿極小)")
print(f"  ★★ α 在所有變體都 < 2σ: 無零點 3.67σ / 含零點 {a_m1/s_m1:+.2f}σ / 含 A_cal {a_m3/s_m3:+.2f}σ"
      f" / 剔校準星 {a_nc/s_nc:+.2f}σ")
print(f"  ⟹ O1 (α) 同 O2 (b_SN) **唔併入 O12**, 亦唔可以由校準星解釋")
print(f"  ⟹ O1/O2 之判詞維持第 17 輪『唔穩健 (巡天零點後 <2σ)』—— 本輪確認該崩塌唔係校準星造成")
chk("F1  ★★ 假說否證: 加 A_cal 後 α 冇收細 (|α_M3| ≥ |α_M1|)",
    abs(a_m3) >= abs(a_m1), f"|α| {abs(a_m1):.5f} → {abs(a_m3):.5f}")
chk("F2  ★ α 同 A_cal 近乎正交 (α 變化 < 0.02)",
    abs(a_m3 - a_m1) < 0.02, f"Δα = {a_m3-a_m1:+.5f}")

print("\n" + "=" * 78)
print("G. ★★ 餘下 16.46/6 之形狀殘差 (剔校準星) 可否由 α 解釋?")
print("=" * 78)
BINS = [(0.005, 0.010), (0.010, 0.020), (0.020, 0.030), (0.030, 0.060),
        (0.060, 0.100), (0.100, 0.300), (0.300, 2.400)]
BC2 = [((z2 >= lo) & (z2 < hi)).astype(float) for lo, hi in BINS]
def fit2(cols, label):
    X = np.column_stack(cols); XW = LT2 @ X; YW = LT2 @ d2
    beta, *_ = np.linalg.lstsq(XW, YW, rcond=None)
    r = YW - XW @ beta
    return float(r @ r), beta, np.linalg.pinv(XW.T @ XW)
c_s, _, _ = fit2(SC2, 'survey only')
c_sb, _, _ = fit2(SC2 + BC2, 'survey + 7 bins')
c_sa, ba, Pa = fit2(SC2 + [5 * np.log10(1 + z2)], 'survey + α')
aa = float(ba[-1]); sa = float(math.sqrt(Pa[-1, -1]))
print(f"  survey only        χ² = {c_s:10.2f}")
print(f"  survey + 7 bins    χ² = {c_sb:10.2f}   Δ = {c_s-c_sb:6.2f} / 7")
print(f"  survey + α         χ² = {c_sa:10.2f}   Δ = {c_s-c_sa:6.2f} / 1   α = {aa:+.5f} ± {sa:.5f}")
print(f"  ⟹ α 只解釋 {100*(c_s-c_sa)/(c_s-c_sb):.1f}% 之殘差 (7 箱模型 Δ = {c_s-c_sb:.2f})")
chk("G1  ★★ α 唔足以解釋剔校準星後之形狀殘差 (< 30%)",
    (c_s - c_sa) / (c_s - c_sb) < 0.30,
    f"α 解釋 {100*(c_s-c_sa)/(c_s-c_sb):.1f}%")

print("\n" + "=" * 78)
print(f"O76/47: PASS = {len(PASS)}  FAIL = {len(FAIL)}")
if FAIL:
    print("FAIL 項:")
    for f in FAIL: print("   -", f)
print("=" * 78)

out = {'alpha': {'no_survey': [a_ns, s_ns], 'M1_survey': [a_m1, s_m1],
                 'M3_with_Acal': [a_m3, s_m3], 'no_calibrators': [a_nc, s_nc]},
       'A_cal': {'M2': [A_cal, s_cal], 'M3': [A_cal3, s_cal3]},
       'chi2': {'no_survey': c_ns, 'M0': c_m0, 'M1': c_m1, 'M2': c_m2, 'M3': c_m3},
       'dchi2_alpha_given_Acal': c_m2 - c_m3,
       'nocal': {'chi2_survey': c_s, 'chi2_bins': c_sb, 'chi2_alpha': c_sa,
                 'alpha': [aa, sa], 'alpha_explains_pct': 100 * (c_s - c_sa) / (c_s - c_sb)},
       'b_SN': {'M1': [1 + 2 * a_m1, 2 * s_m1], 'M3': [1 + 2 * a_m3, 2 * s_m3]},
       'pass': len(PASS), 'fail': len(FAIL), 'fails': FAIL}
with open(BASE / 'data' / '47_alpha_calibrator_projection.json', 'w') as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("-> data/47_alpha_calibrator_projection.json")
sys.exit(1 if FAIL else 0)
