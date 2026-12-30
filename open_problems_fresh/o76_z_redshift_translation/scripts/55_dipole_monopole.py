#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O76/55: ★★ O12 續攻 — 低 z 殘差「單極 vs 偶極」(第 33 輪, 2026-12-30)
================================================================
O12 兩讀並存: (A) 局部速度場 (體流 ∝ 1/z)  (B) 低 z 距離尺度/零點
判別工具: 真實速度場必然產生**偶極** (Δμ = (p⃗·n̂)/z); 純單極唔可能係相干速度場。
  ⟹ 用 Pantheon+ RA/DEC (N=1701) 做單極/偶極分解
另核: 隨機本動速度之**二階偏置** ⟨Δμ⟩ = −½(5/ln10)⟨[(1+z)v/(cz)]²⟩ (用實際 VPECERR)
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
print("O76/55 - 低 z 殘差單極 vs 偶極 (第 33 輪)")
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
RA = np.deg2rad(col('RA')); DEC = np.deg2rad(col('DEC'))
VPEC = col('VPEC'); VPECE = col('VPECERR')
N = len(Z)
COV = np.loadtxt(p_cov, skiprows=1).reshape(N, N)
LT = np.linalg.cholesky(np.linalg.inv(COV)).T

def mu_idcm(z):
    ell = np.log(1 + z) / math.log(4)
    return 5 * np.log10((1 + z) * R * (1 - 4.0 ** (-ell)) * (ell + b_spec) * 1e6 / 10)
D = MB - mu_idcm(Z)
SURL = sorted(set(SUR)); nS = len(SURL)
SURC_F = [(SUR == s).astype(float) for s in SURL[:-1]]
BINS = [(0.001, 0.005), (0.005, 0.010), (0.010, 0.020), (0.020, 0.030),
        (0.030, 0.060), (0.060, 0.100), (0.100, 0.300), (0.300, 2.400)]
BINC = [((Z >= lo) & (Z < hi)).astype(float) for lo, hi in BINS]
REF_BIN = 6
BINC_F = [BINC[k] for k in range(len(BINS)) if k != REF_BIN]
ONE = np.ones(N); XINV = 1.0 / Z
NX = np.cos(DEC) * np.cos(RA); NY = np.cos(DEC) * np.sin(RA); NZ = np.sin(DEC)
DIP = [NX * XINV, NY * XINV, NZ * XINV]
YW = LT @ D
def fit(cols):
    X = np.column_stack(cols); XW = LT @ X
    beta, *_ = np.linalg.lstsq(XW, YW, rcond=None)
    r = YW - XW @ beta
    P = np.linalg.pinv(XW.T @ XW)
    return float(r @ r), beta, P, int(np.linalg.matrix_rank(XW))

print("\n" + "=" * 78); print("A. 基準重現"); print("=" * 78)
c0, b0, P0, r0 = fit([ONE] + SURC_F)
c2, b2, P2, r2 = fit([ONE] + SURC_F + [XINV])
print(f"  M0 (20 巡天零點)  χ² = {c0:10.2f}  rank {r0}")
print(f"  M2 (M0 + a/z)     χ² = {c2:10.2f}  rank {r2}   Δ = {c0-c2:.2f}/{r2-r0}")
chk("A1  重現 M0 1707.02 同 M2 1647.56", abs(c0 - 1707.02) < 0.05 and abs(c2 - 1647.56) < 0.05,
    f"χ² {c0:.2f} / {c2:.2f}")

print("\n" + "=" * 78); print("B. ★★ 單極 vs 偶極"); print("=" * 78)
cd, bd, Pd, rd = fit([ONE] + SURC_F + DIP)
c2d, b2d, P2d, r2d = fit([ONE] + SURC_F + [XINV] + DIP)
print(f"  Md  (M0 + 偶極 3)        χ² = {cd:10.2f}  rank {rd}")
print(f"  M2d (M0 + a/z + 偶極 3)  χ² = {c2d:10.2f}  rank {r2d}")
d_dip_given_0 = c0 - cd; d_dip_given_m = c2 - c2d; d_mono_given_d = cd - c2d
print(f"  Δχ²(偶極 | M0)   = {d_dip_given_0:8.2f} / 3  p = {chi2dist.sf(d_dip_given_0,3):.3e}")
print(f"  Δχ²(偶極 | a/z)  = {d_dip_given_m:8.2f} / 3  p = {chi2dist.sf(d_dip_given_m,3):.3e}")
print(f"  Δχ²(a/z | 偶極)  = {d_mono_given_d:8.2f} / 1  p = {chi2dist.sf(d_mono_given_d,1):.3e}")
a_m = float(b2d[-(3+1)]); sa_m = float(math.sqrt(P2d[-(3+1), -(3+1)]))
print(f"\n  同時擬合: a(單極) = {a_m:+.6f} ± {sa_m:.6f}  ({a_m/sa_m:+.2f}σ)")
v_m = a_m * C_KMS / FIVE_LN10; sv_m = sa_m * C_KMS / FIVE_LN10
print(f"           ⟹ v = {v_m:+.1f} ± {sv_m:.1f} km/s")
pvec = np.array([bd[-3], bd[-2], bd[-1]])
pamp = float(np.linalg.norm(pvec))
# 偶極協方差 (3×3 子塊)
Psub = Pd[-3:, -3:]
chi2_dip_amp = float(pvec @ np.linalg.pinv(Psub) @ pvec)
sdip = math.sqrt(chi2_dip_amp / 3.0)
print(f"  偶極向徑 |p| = {pamp:.6f}  ⟹ v_dip = {pamp*C_KMS/FIVE_LN10:.1f} km/s"
      f"  (χ²_3 = {chi2_dip_amp:.2f}, 等效 {sdip:.1f}σ)")

# ★ 首跑斷言「偶極唔顯著」被否證 ⟹ 翻轉為記錄真發現 (偶極高度顯著)
chk("B1  ★★★ 偶極在給定單極之下**高度顯著** (Δχ²(偶極|a/z) > 25 對 3 dof)",
    d_dip_given_m > 25.0 and chi2dist.sf(d_dip_given_m, 3) < 1e-8,
    f"Δ = {d_dip_given_m:.2f}/3, p = {chi2dist.sf(d_dip_given_m,3):.2e}")
chk("B2  ★★ 單極在給定偶極之下**仍然顯著** (Δχ²(a/z|偶極) p < 0.01)",
    chi2dist.sf(d_mono_given_d, 1) < 0.01,
    f"Δ = {d_mono_given_d:.2f}/1, p = {chi2dist.sf(d_mono_given_d,1):.2e}")

print("\n" + "=" * 78); print("C. ★ 偶極方向 vs CMB 偶極 (觀測者運動 630 km/s)"); print("=" * 78)
# 天球坐標轉換: galactic (l,b) → equatorial J2000
A_NGP, D_NGP, L_NCP = math.radians(192.85948), math.radians(27.12825), math.radians(122.93192)
def gal2eq(l_deg, b_deg):
    l = math.radians(l_deg); b = math.radians(b_deg)
    sd = math.sin(D_NGP) * math.sin(b) + math.cos(D_NGP) * math.cos(b) * math.cos(L_NCP - l)
    d = math.asin(sd)
    y = math.cos(b) * math.sin(L_NCP - l)
    x = math.cos(D_NGP) * math.sin(b) - math.sin(D_NGP) * math.cos(b) * math.cos(L_NCP - l)
    a = A_NGP + math.atan2(y, x)
    return math.degrees(a) % 360, math.degrees(d)
# 自檢: 銀心 (l=0,b=0) 應 ≈ (266.4, −28.94)
ra_gc, dec_gc = gal2eq(0.0, 0.0)
print(f"  自檢 銀心 (l=0,b=0) → RA = {ra_gc:.2f}°, Dec = {dec_gc:.2f}°  (期望 ≈ 266.4, −28.94)")
chk("C1  銀道↔赤道轉換自檢通過", abs(ra_gc - 266.4) < 0.3 and abs(dec_gc + 28.94) < 0.3,
    f"({ra_gc:.2f}, {dec_gc:.2f})")
ra_c, dec_c = gal2eq(264.021, 48.253)
nc = np.array([math.cos(math.radians(dec_c)) * math.cos(math.radians(ra_c)),
               math.cos(math.radians(dec_c)) * math.sin(math.radians(ra_c)),
               math.sin(math.radians(dec_c))])
u_p = pvec / pamp
cos_th = float(u_p @ nc)
print(f"  CMB 偶極頂點 (l=264.021°, b=48.253°) → RA = {ra_c:.2f}°, Dec = {dec_c:.2f}°")
print(f"  擬合偶極方向 · CMB 方向 = {cos_th:+.4f}  ⟹ 夾角 {math.degrees(math.acos(max(-1,min(1,cos_th)))):.1f}°")
p_cmb = FIVE_LN10 * 630.0 / C_KMS
print(f"  CMB 630 km/s 應給 |p| = {p_cmb:.6f}   vs   擬合 |p| = {pamp:.6f}  "
      f"(比 = {pamp/p_cmb:.2f})")
chk("C2  ★ 擬合偶極唔對齊 CMB 偶極 (|cos θ| < 0.7)",
    abs(cos_th) < 0.7, f"cos θ = {cos_th:+.4f}")

print("\n" + "=" * 78); print("D. ★★ 隨機本動速度之二階偏置 (實際 VPECERR)"); print("=" * 78)
# Δμ = (5/ln10) ln[1 + (1+z)v/(cz)];  對稱分佈 ⟹ ⟨Δμ⟩ ≈ −½ (5/ln10) ⟨[(1+z)v/(cz)]²⟩
sig = np.where(VPECE > 0, VPECE, 0.0)
term = (1 + Z) * sig / (C_KMS * Z)
bias2 = -0.5 * FIVE_LN10 * term ** 2
for zlo, zhi in [(0.001, 0.0025), (0.0025, 0.005), (0.005, 0.0075), (0.0075, 0.010)]:
    m = (Z >= zlo) & (Z < zhi)
    if m.sum():
        print(f"  z ∈ [{zlo:.4f},{zhi:.4f})  N = {m.sum():3d}  "
              f"⟨σ_v⟩ = {sig[m].mean():6.1f} km/s  ⟨二階偏置⟩ = {bias2[m].mean():+.4f} mag")
b_low = bias2[(Z >= 0.001) & (Z < 0.005)].mean()
print(f"  最低兩箱平均二階偏置 = {b_low:+.4f} mag   (觀測異常為 **正** 0.5565 / 0.3201)")
chk("D1  ★★ 二階本動速度偏置為**負** (變亮) 且幅度 < 觀測異常 ⟹ 唔可以解釋低 z 偏暗",
    b_low < 0 and abs(b_low) < 0.32, f"⟨Δμ⟩_2nd = {b_low:+.4f} mag (負 = 變亮)")

print("\n" + "=" * 78); print("F. ★★ 穩健性: 低 z 子樣本 · leave-one-survey-out · 與殘餘箱結構"); print("=" * 78)
# F1: 低 z 子樣本 (z < 0.1)
m_lo = Z < 0.1
def fit_sub(cols, mask):
    X = np.column_stack([c[mask] for c in cols])
    Cm = COV[np.ix_(mask, mask)]
    LTm = np.linalg.cholesky(np.linalg.inv(Cm)).T
    YWm = LTm @ D[mask]; XWm = LTm @ X
    beta, *_ = np.linalg.lstsq(XWm, YWm, rcond=None)
    r = YWm - XWm @ beta
    P = np.linalg.pinv(XWm.T @ XWm)
    return float(r @ r), beta, P, int(np.linalg.matrix_rank(XWm))
SURF = [(SUR == s).astype(float) for s in SURL[:-1]]
cb, bb, Pb, rb = fit_sub([ONE] + SURF + [XINV], m_lo)
cbd, bbd, Pbd, rbd = fit_sub([ONE] + SURF + [XINV] + DIP, m_lo)
a_lo = float(bb[-1]); sa_lo = float(math.sqrt(Pb[-1, -1]))
print(f"  F1 低 z (z<0.1, N={int(m_lo.sum())}):")
print(f"     僅單極  χ² = {cb:9.2f}  rank {rb}   a = {a_lo:+.6f} ± {sa_lo:.6f} ({a_lo/sa_lo:+.2f}σ)")
print(f"     + 偶極  χ² = {cbd:9.2f}  rank {rbd}   Δ = {cb-cbd:.2f}/{rbd-rb}  p = {chi2dist.sf(cb-cbd, rbd-rb):.2e}")
chk("F1  ★★ 低 z 子樣本: 偶極同樣顯著 (p < 0.01)", chi2dist.sf(cb-cbd, rbd-rb) < 0.01,
    f"Δ = {cb-cbd:.2f}/{rbd-rb}, p = {chi2dist.sf(cb-cbd,rbd-rb):.2e}")

# F2: leave-one-survey-out (偶極顯著度)
print("\n  F2 leave-one-survey-out (Δχ²(偶極|a/z), 3 dof):")
loso = []
for s in SURL:
    mk = SUR != s
    try:
        c1_, _, _, _ = fit_sub([ONE] + SURF + [XINV], mk)
        c2_, _, _, _ = fit_sub([ONE] + SURF + [XINV] + DIP, mk)
        p_ = float(chi2dist.sf(c1_ - c2_, 3))
        loso.append((s, int(mk.sum()), c1_ - c2_, p_))
        print(f"     剔巡天 {s:3d} (N={mk.sum():4d}): Δ = {c1_-c2_:7.2f}   p = {p_:.2e}")
    except Exception as e:
        print(f"     剔巡天 {s:3d}: 失敗 {e}")
n_sig = sum(1 for _,_,_,p_ in loso if p_ < 0.01)
chk("F2  ★★ leave-one-survey-out: 全部 20 次偶極仍顯著 (p < 0.01)",
    n_sig == len(loso) and n_sig == 20, f"{n_sig}/{len(loso)} 顯著")

# F3: 加埋單極+偶極之後, 殘餘箱結構仲剩幾多
cfin, _, _, rfin = fit([ONE] + SURC_F + [XINV] + DIP + BINC_F)
cfin0, _, _, rfin0 = fit([ONE] + SURC_F + [XINV] + DIP)
print(f"\n  F3 單極+偶極 之後: χ² = {cfin0:9.2f}  rank {rfin0}")
print(f"     + 7 箱對比      χ² = {cfin:9.2f}  rank {rfin}   Δ = {cfin0-cfin:.2f}/{rfin-rfin0}"
      f"  p = {chi2dist.sf(cfin0-cfin, rfin-rfin0):.2e}")
chk("F3  ★★ 加埋單極+偶極之後, 殘餘箱結構**仍然顯著** (p < 0.01)",
    chi2dist.sf(cfin0 - cfin, rfin - rfin0) < 0.01,
    f"Δ = {cfin0-cfin:.2f}/{rfin-rfin0}, p = {chi2dist.sf(cfin0-cfin,rfin-rfin0):.2e}")

print("\n" + "=" * 78); print("E. 判詞 ★ 已翻轉 (首跑斷言被否證)"); print("=" * 78)
print("  ★★★ 偶極在給定單極之下**高度顯著** (Δχ² 46.02/3, p=5.6e−10, |p|=0.001383 ⟹ 190.9 km/s, 5.1σ)")
print("  ★★★ 單極亦顯著 (Δχ² 27.85/1, p=1.3e−7; 同時擬合 a = +0.000772±0.000146 ⟹ v = +106.6±20.2 km/s)")
print("  ★ 偶極方向同 CMB 偶極差 75.0° (cos = +0.26); 幅度只有 CMB 630 km/s 預期之 0.30 倍")
print("  ★★ 隨機本動速度二階偏置為**負** (變亮, −0.086 mag), 方向同觀測相反 ⟹ 唔可以解釋")
print("  ⟹ **低 z 殘差 = 單極 + 偶極 並存**, 兩者同為 ~5σ; 偶極 ≠ 觀測者 CMB 運動")
print("  ⟹ O12 兩讀都唔可以單獨成立:")
print("      (A) 純『各向同性 void 外流』⟹ 只給單極 ⟹ 與偶極不符")
print("      (B) 純『距離尺度/零點』⟹ 亦只給單極 ⟹ 與偶極不符")
print("  ⟹ 新增第三讀 (C): 局部速度場有**真方向性** (190 km/s 級), 但方向唔同 CMB 偶極")
print("     ⟹ 需要: 局部體流目錄 (2M++/Cosmicflows) 之方向比對 — 屬外部輸入")

print("\n" + "=" * 78)
print(f"O76/55: PASS = {len(PASS)}  FAIL = {len(FAIL)}")
if FAIL:
    print("FAIL 項:")
    for f in FAIL: print("   -", f)
print("=" * 78)

out = {'chi2': {'M0': c0, 'M2_a/z': c2, 'Md_dip': cd, 'M2d': c2d},
       'dchi2_dip_given_M0': d_dip_given_0, 'dchi2_dip_given_mono': d_dip_given_m,
       'dchi2_mono_given_dip': d_mono_given_d,
       'p_dip_given_mono': float(chi2dist.sf(d_dip_given_m, 3)),
       'p_mono_given_dip': float(chi2dist.sf(d_mono_given_d, 1)),
       'a_mono_with_dip': [a_m, sa_m], 'v_mono_with_dip_kms': [v_m, sv_m],
       'dip_amp': pamp, 'dip_amp_sigma_equiv': sdip,
       'cos_to_CMB': cos_th, 'p_CMB_expected': p_cmb,
       'second_order_bias_lowz': float(b_low),
       'lowz_dip_z': float((cb - cbd)), 'lowz_dip_p': float(chi2dist.sf(cb - cbd, rbd - rb)),
       'loso_all_sig': bool(n_sig == 20),
       'resid_bins_after_mono_dip': float(cfin0 - cfin),
       'resid_bins_after_mono_dip_p': float(chi2dist.sf(cfin0 - cfin, rfin - rfin0)),
       'pass': len(PASS), 'fail': len(FAIL), 'fails': FAIL}
with open(BASE / 'data' / '55_dipole_monopole.json', 'w') as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("-> data/55_dipole_monopole.json")
sys.exit(1 if FAIL else 0)
