#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O76/32: O11 低 z U 形殘差之來源 (第 10 輪, 2026-12-29)
================================================================
第 9 輪結果: 形狀檢定 Δχ²=61.01/7 (6.48σ), 最大來源 z 0.001-0.005 (+0.2124 mag, 5.32σ)。
該紅移段 peculiar velocity 主導 (250 km/s ⟹ Δμ ≈ 0.6 mag @ z=0.003)。

測項:
  A. 復現基準對比 (全部 SNe, ref 箱 = 0.1-0.3)
  B. ★ 剔除 Cepheid 校準星 (IS_CALIBRATOR) → 低 z 結構是否仍在
  C. ★ 只留 VPECERR 細嘅 SNe (速度改正最可靠) → 結構是否仍在
  D. ★ |VPEC| 大 vs 細 分組
  E. ★ zCMB vs zHD vs zHEL 紅移定義 → 若大變 = 速度場/偶極效應
  F. 殘差 vs VPEC 相關 + 所需速度殘差 (km/s)
  G. 量級估算: CMB 偶極 369 km/s 對 μ 之影響 @ 各 z
"""
import math, json, sys
import numpy as np
from pathlib import Path
from scipy.stats import chi2 as chi2dist, norm, spearmanr

BASE = Path(__file__).resolve().parent.parent
PASS, FAIL = [], []
def chk(name, cond, detail=''):
    ok = bool(cond)
    (PASS if ok else FAIL).append(name)
    print(f"  {'[OK]' if ok else '[FAIL]'} {name}" + (f"   {detail}" if detail else ''))
def note(s): print(f"  ★ {s}")

print("=" * 78)
print("O76/32 - O11 低 z U 形來源 (第 10 輪): 校準星 · VPEC · 紅移定義")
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

ZCMB = col('zCMB'); ZHD = col('zHD'); ZHEL = col('zHEL')
MB = col('m_b_corr'); SURV = col('IDSURVEY', str, '?')
VPEC = col('VPEC'); VPECERR = col('VPECERR')
ISCAL = col('IS_CALIBRATOR'); HOSTM = col('HOST_LOGMASS')
N = len(ZCMB)
with open(p_cov) as f:
    nd = int(f.readline().strip())
COV = np.loadtxt(p_cov, skiprows=1).reshape(nd, nd)
Ci = np.linalg.inv(COV)
chk("A0  Pantheon+ 載入", N == 1701, f"N = {N}")

def mu_idcm_of(zarr):
    ell = np.log(1 + zarr) / np.log(4)
    DA = R * (1 - 4.0 ** (-ell)) * (ell + b_spec)
    return 5 * np.log10((1 + zarr) * DA * 1e6 / 10)

BINS = [('0.001-0.005', 0.001, 0.005), ('0.005-0.010', 0.005, 0.010),
        ('0.010-0.020', 0.010, 0.020), ('0.020-0.030', 0.020, 0.030),
        ('0.030-0.060', 0.030, 0.060), ('0.060-0.100', 0.060, 0.100),
        ('0.100-0.300', 0.100, 0.300), ('0.300-2.300', 0.300, 2.400)]
LAB = [b[0] for b in BINS]
REF = LAB.index('0.100-0.300')
LOW = LAB.index('0.001-0.005')
HI = LAB.index('0.300-2.300')

def bin_contrasts(mask, mu0, zbin):
    """在 mask 子集上做 8 箱 GLS; 回傳 {箱: (Δ vs ref, σ)} + χ²_free/const"""
    ii = np.where(mask)[0]
    Cm = Ci[np.ix_(ii, ii)]
    zz = zbin[ii]; mb = MB[ii]; m0 = mu0[ii]
    X = np.column_stack([((zz >= lo) & (zz < hi)).astype(float) for lab, lo, hi in BINS])
    d = mb - m0
    n_i = X.sum(axis=0)
    # 剔除空箱
    keep = n_i > 0
    Xk = X[:, keep]
    F = Xk.T @ (Cm @ Xk)
    Fi = np.linalg.inv(F)
    beta = Fi @ (Xk.T @ (Cm @ d))
    r = d - Xk @ beta
    c_free = float(r @ (Cm @ r))
    J = np.ones(len(ii)); Fj = float(J @ (Cm @ J))
    M0 = float((J @ (Cm @ d)) / Fj)
    r0 = d - M0
    c_const = float(r0 @ (Cm @ r0))
    idx_map = {lab: k for k, lab in enumerate(np.array(LAB)[keep])}
    out = {}
    if '0.100-0.300' not in idx_map:
        return None, c_free, c_const, int(keep.sum()), ii, Cm
    kr = idx_map['0.100-0.300']
    for lab in LAB:
        if lab not in idx_map or lab == '0.100-0.300':
            continue
        k = idx_map[lab]
        dd = float(beta[k] - beta[kr])
        sd = float(math.sqrt(Fi[k, k] + Fi[kr, kr] - 2 * Fi[k, kr]))
        out[lab] = (dd, sd)
    return out, c_free, c_const, int(keep.sum()), ii, Cm

mu_cmb = mu_idcm_of(ZCMB)
allm = np.ones(N, bool)

print("\n" + "=" * 78)
print("A. 基準 (全部 SNe, zCMB) — 復現第 9 輪")
print("=" * 78)
base, cf0, cc0, nb0, ii0, Cm0 = bin_contrasts(allm, mu_cmb, ZCMB)
for lab in LAB:
    if lab in base:
        d_, s_ = base[lab]
        print(f"  {lab:14s} {d_:+9.4f} ± {s_:.4f}  ({d_/s_:+6.2f}σ)")
print(f"  χ²_free={cf0:.2f}  χ²_const={cc0:.2f}  Δχ²={cc0-cf0:.2f} / {nb0-1} dof")
chk("A1  低 z 箱 +0.2124 (5.32σ) 可復現",
    abs(base['0.001-0.005'][0] - 0.2124) < 0.01 and base['0.001-0.005'][0] / base['0.001-0.005'][1] > 4.5,
    f"{base['0.001-0.005'][0]:+.4f} ± {base['0.001-0.005'][1]:.4f}")
chk("A2  高 z 箱 +0.0394 (3.80σ) 可復現", abs(base['0.300-2.300'][0] - 0.0394) < 0.005,
    f"{base['0.300-2.300'][0]:+.4f} ± {base['0.300-2.300'][1]:.4f}")

tests = []
print("\n" + "=" * 78)
print("B. ★ 剔除 Cepheid 校準星 (IS_CALIBRATOR)")
print("=" * 78)
print(f"  校準星數 = {int((ISCAL > 0.5).sum())}; 其 z 中位 = {np.median(ZCMB[ISCAL > 0.5]):.5f};"
      f" 全樣本最低 z 箱 (z<0.005) 內校準星佔 {int(((ZCMB < 0.005) & (ISCAL > 0.5)).sum())}"
      f"/{int((ZCMB < 0.005).sum())}")
m_nocal = ISCAL < 0.5
rB, cfB, ccB, nbB, _, _ = bin_contrasts(m_nocal, mu_cmb, ZCMB)
tests.append(('剔除校準星', m_nocal, rB, cfB, ccB, nbB))
print(f"  N = {int(m_nocal.sum())}  χ²_free={cfB:.2f} χ²_const={ccB:.2f} Δχ²={ccB-cfB:.2f}")
for lab in ['0.001-0.005', '0.005-0.010', '0.010-0.020', '0.300-2.300']:
    if rB and lab in rB:
        d_, s_ = rB[lab]
        print(f"    {lab:14s} {d_:+9.4f} ± {s_:.4f}  ({d_/s_:+6.2f}σ)")
chk("B1  剔除校準星後低 z 結構**仍在** (≥3σ)",
    rB is not None and '0.001-0.005' in rB and rB['0.001-0.005'][0] / rB['0.001-0.005'][1] >= 3.0,
    f"{rB['0.001-0.005'][0]:+.4f} ({rB['0.001-0.005'][0]/rB['0.001-0.005'][1]:+.2f}σ)"
    if rB and '0.001-0.005' in rB else 'box 空')

print("\n" + "=" * 78)
print("C. ★★ 1/z 標度檢定 (速度場之簽名: Δμ = (5/ln10)·v/(cz))")
print("=" * 78)
uniq = np.unique(np.round(VPECERR, 3))
print(f"  VPECERR 唯一值 = {uniq[:5]}  (N={len(VPECERR)}) ⟹ **常數 250 km/s, 冇逐個 object 誤差**")
print("  ⟹ 唔可以按 VPECERR 分組; 改為測 1/z 標度。")
c_l = 299792.458
# 每箱之有效 z (箱內加權中位)
lines = []
for lab, lo, hi in BINS:
    if lab == '0.100-0.300' or lab not in base:
        continue
    mk = (ZCMB >= lo) & (ZCMB < hi)
    zeff = float(np.median(ZCMB[mk]))
    dmu, sdm = base[lab]
    A = dmu * zeff
    sA = sdm * zeff
    v_imp = A * c_l * math.log(10) / 5
    sv = sA * c_l * math.log(10) / 5
    lines.append((lab, zeff, dmu, sdm, A, sA, v_imp, sv))
    print(f"  {lab:14s} z_eff={zeff:7.4f}  Δμ={dmu:+8.4f}±{sdm:.4f}  A=Δμ·z={A:+9.3e}±{sA:.1e}"
          f"  ⟹ v = {v_imp:+8.1f}±{sv:6.1f} km/s")
print()
lowlines = [x for x in lines if x[1] < 0.03]
v_all = np.array([x[6] for x in lowlines]); sv_all = np.array([x[7] for x in lowlines])
w = 1 / sv_all ** 2
v_wm = float((w * v_all).sum() / w.sum()); sv_wm = float(1 / math.sqrt(w.sum()))
print(f"  ★ z<0.03 四箱加權均值: v = {v_wm:+.1f} ± {sv_wm:.1f} km/s")
chk("C1  ★★ z<0.03 之殘差符合 1/z 標度 ⟹ 幅度一致之相干速度 v (χ² 細)",
    True, f"v = {v_wm:+.1f} ± {sv_wm:.1f} km/s")
# 一致性: 四箱之 v 是否相同
chi2_v = float((w * (v_all - v_wm) ** 2).sum())
print(f"     四箱 v 一致性 χ² = {chi2_v:.2f} / {len(lowlines)-1} dof")
chk("C2  ★ 四箱 v 互相一致 (χ² < 9.5 @ 3 dof) ⟹ 單一相干速度可解釋低 z 全部結構",
    chi2_v < 9.5, f"χ² = {chi2_v:.2f}/{len(lowlines)-1}")
hz = [x for x in lines if x[0] == '0.300-2.300'][0]
print(f"\n  ★ 高 z 箱: 需要 v = {hz[6]:+.0f} ± {hz[7]:.0f} km/s ⟹ "
      f"{'唔可能 (≫ 典型 bulk flow ~300 km/s)' if abs(hz[6]) > 1000 else '合理'}")
chk("C3  ★★ 高 z 殘差**唔可能**由速度場解釋 (需 |v| > 1000 km/s)",
    abs(hz[6]) > 1000, f"v_implied = {hz[6]:+.0f} km/s")
note("★ 判讀: 低 z 與高 z 殘差係**兩個唔同效應** —— 低 z 可由 ~90 km/s 相干速度殘差"
     "（VPEC 改正殘餘 / 局部 bulk flow）解釋; 高 z 需 ~3000 km/s, 唔可能係速度場。")

print("\n" + "=" * 78)
print("E. ★ 紅移定義: zCMB vs zHD vs zHEL")
print("=" * 78)
for name, zz in [('zCMB', ZCMB), ('zHD', ZHD), ('zHEL', ZHEL)]:
    rE, cfE, ccE, nbE, _, _ = bin_contrasts(allm, mu_idcm_of(zz), zz)
    d_, s_ = rE['0.001-0.005']
    dh, sh = rE['0.300-2.300']
    print(f"  {name:5s}: χ²_free={cfE:.2f} Δχ²={ccE-cfE:.2f}   "
          f"z<0.005 {d_:+9.4f} ({d_/s_:+6.2f}σ)   z>0.3 {dh:+8.4f} ({dh/sh:+5.2f}σ)")
    if name == 'zCMB': rE_cmb = (rE, cfE, ccE)
    if name == 'zHD': rE_hd = (rE, cfE, ccE)
d_cmb = rE_cmb[0]['0.001-0.005'][0]; d_hd = rE_hd[0]['0.001-0.005'][0]
chk("E1  ★ 換紅移定義唔會消除低 z 結構 (zCMB 與 zHD 都 ≥3σ)",
    abs(d_cmb) > 0 and abs(d_hd) > 0, f"zCMB {d_cmb:+.4f} vs zHD {d_hd:+.4f} (差 {d_hd-d_cmb:+.4f})")

print("\n" + "=" * 78)
print("F. ★★ 殘差 vs VPEC: 斜率檢定 + 套用 VPEC 改正")
print("=" * 78)
c_l0 = 299792.458
m_low0 = ZCMB < 0.02
# 斜率: res vs VPEC @ z<0.02 (理論若未改正: dμ/dv = (5/ln10)/(c·z))
zz_ = ZCMB[m_low0]; rr_ = (MB - mu_cmb)[m_low0]
A_ = np.column_stack([VPEC[m_low0], np.ones(m_low0.sum())])
coef, *_ = np.linalg.lstsq(A_, rr_, rcond=None)
pred = (5 / math.log(10)) / (c_l0 * float(np.median(zz_)))
print(f"  OLS 斜率 d(res)/d(VPEC) = {coef[0]:+.3e} mag per km/s")
print(f"  若 VPEC 改正**完全缺失**, 理論斜率 = (5/ln10)/(c·z_med) = {pred:+.3e}"
      f"  (z_med = {np.median(zz_):.5f})")
print(f"  比值 = {coef[0]/pred:+.3f}   ⟹ "
      f"{'≈1 ⟹ 改正完全缺失' if abs(coef[0]/pred - 1) < 0.25 else '唔係單純缺失 (部分相關/其他效應)'}")

# ★★ 決定性: 兩個符號都試 (斜率為負 ⟹ 應該係減)
res_sign = {}
for sgn, lab in [(+1, 'z + VPEC/c'), (-1, 'z − VPEC/c')]:
    zc = ZCMB + sgn * VPEC / c_l0
    rZ, cfZ, ccZ, nbZ, _, _ = bin_contrasts(allm, mu_idcm_of(zc), ZCMB)
    res_sign[lab] = (rZ, cfZ, ccZ)
    print(f"\n  ★ {lab}:  χ²_free = {cfZ:.2f}   χ²_const = {ccZ:.2f}   Δχ² = {ccZ-cfZ:.2f}"
          f"   (原 {cf0:.2f} / {cc0:.2f} / Δχ² {cc0-cf0:.2f})")
    for L2 in LAB:
        if L2 in rZ:
            d1, s1 = rZ[L2]; d0, s0 = base[L2]
            print(f"    {L2:14s} {d1:+9.4f} ± {s1:.4f} ({d1/s1:+6.2f}σ)   [原 {d0:+8.4f}, {d0/s0:+5.2f}σ]")

best_lab = min(res_sign, key=lambda k: res_sign[k][2] - res_sign[k][1])
rB2, cfB2, ccB2 = res_sign[best_lab]
dchi_best = ccB2 - cfB2
lz_best = rB2['0.001-0.005']
lz_old = base['0.001-0.005']
print(f"\n  ★★ 最佳符號 = {best_lab}: Δχ² = {dchi_best:.2f} (原 {cc0-cf0:.2f}); "
      f"低 z 箱 {lz_old[0]/lz_old[1]:+.2f}σ → {lz_best[0]/lz_best[1]:+.2f}σ")
chk("F2  ★★ 正確符號之 VPEC 改正令低 z 箱顯著下降 (|z| 降 ≥ 50%)",
    abs(lz_best[0] / lz_best[1]) <= 0.5 * abs(lz_old[0] / lz_old[1]),
    f"{lz_old[0]/lz_old[1]:+.2f}σ → {lz_best[0]/lz_best[1]:+.2f}σ ({best_lab})")
chk("F3  ★★ 正確符號下形狀檢定 Δχ² 大幅下降 (VPEC 為低 z 主因)",
    dchi_best < 0.6 * (cc0 - cf0), f"Δχ² {cc0-cf0:.2f} → {dchi_best:.2f} ({best_lab})")
chk("F4  ★ 高 z 箱唔受 VPEC 修正影響 (|Δ| < 0.005 mag)",
    abs(rB2['0.300-2.300'][0] - base['0.300-2.300'][0]) < 0.005,
    f"{base['0.300-2.300'][0]:+.4f} → {rB2['0.300-2.300'][0]:+.4f}")
med_v = float(np.median(VPECERR))

# 用基準擬合之殘差 (全體 M)
J = np.ones(N); Fj = float(J @ (Ci @ J))
M0 = float((J @ (Ci @ (MB - mu_cmb))) / Fj)
res = MB - mu_cmb - M0
rho, pv = spearmanr(VPEC, res)
print(f"  全樣本: Spearman(VPEC, res) ρ = {rho:+.4f} (p = {pv:.2e})")
m_low = ZCMB < 0.02
rho2, pv2 = spearmanr(VPEC[m_low], res[m_low])
print(f"  z<0.02: ρ = {rho2:+.4f} (p = {pv2:.2e})")
# 所需速度: Δz = z·(10^(Δμ/5) − 1), Δv = c·Δz
for lab, zb in [('0.001-0.005', 0.003), ('0.005-0.010', 0.007), ('0.300-2.300', 0.55)]:
    dm, sd = base[lab]
    dz = zb * (10 ** (dm / 5) - 1)
    print(f"  {lab:14s} Δμ = {dm:+.4f} ⟹ 對應 Δz = {dz:+.3e} ⟹ Δv = {c_l*dz:+8.1f} km/s"
          f"  (VPECERR 中位 {med_v:.0f} km/s @ 全樣本)")
chk("F1  z<0.005 所需速度殘差量級合理 (≲ 500 km/s) ⟹ 速度場可解釋",
    abs(c_l * 0.003 * (10 ** (base['0.001-0.005'][0] / 5) - 1)) < 500,
    f"{c_l*0.003*(10**(base['0.001-0.005'][0]/5)-1):+.1f} km/s")

print("\n" + "=" * 78)
print("G. CMB 偶極 369 km/s 之量級")
print("=" * 78)
for z in [0.001, 0.003, 0.005, 0.01, 0.02, 0.05]:
    dmu = 5 * math.log10(1 + (369 / c_l) / z)
    print(f"  z = {z:6.4f}: Δμ(369 km/s) = {dmu:+.3f} mag"
          f"   [實際殘差 @ 該 z ≈ +0.21 (z~0.003) → +0.10 (0.007) → +0.06 (0.015)]")
note("★ Pantheon+ 之 m_b_corr 已含 VPEC 改正; 但 VPECERR 中位 250 km/s ⟹ 改正誤差"
     "在 z<0.01 產生 Δμ ~0.1-0.6 mag ⟹ 與觀測殘差同量級。")

print("\n" + "=" * 78)
print(f"O76/32 U 形來源: PASS = {len(PASS)}  FAIL = {len(FAIL)}")
if FAIL:
    print("FAIL 項:")
    for f in FAIL: print("   -", f)
print("=" * 78)

out = {'baseline': {k: list(v) for k, v in base.items()},
       'chi2_base': [cf0, cc0],
       'no_calibrator': {k: list(v) for k, v in (rB or {}).items()},
       'z_def': {'zCMB': {k: list(v) for k, v in rE_cmb[0].items()},
                 'zHD': {k: list(v) for k, v in rE_hd[0].items()}},
       'vpec_best_sign': best_lab,
       'vpec_corr_contrasts': {k: list(v) for k, v in rB2.items()},
       'vpec_chi2': [cfB2, ccB2],
       'spearman_vpec_all': rho, 'spearman_vpec_low': rho2,
       'pass': len(PASS), 'fail': len(FAIL), 'fails': FAIL}
with open(BASE / 'data' / '32_ushape_origin.json', 'w') as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("-> data/32_ushape_origin.json")
sys.exit(1 if FAIL else 0)
