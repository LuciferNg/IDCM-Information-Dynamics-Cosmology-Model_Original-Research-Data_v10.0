#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O76/41: ★ 最低箱 / 校準星之 VPEC 敏感度 — 直接量 VPEC 改正係數 k (第 19 輪, 2026-12-29)
================================================================
第 18 輪: 形狀殘差 88.72/7 (8.21σ), 最低箱 +0.3337 (6.28σ), 24/29 係 Cepheid 校準星。
最低箱 z<0.005 而 |VPEC|/(c·z) 中位 5.9%、最大 44% ⟹ VPEC 改正可令 μ 移 0.13–0.96 mag。
本輪: 校準星有**獨立距離** (CEPH_DIST) ⟹ 直接反解所需紅移 z_req, 量出
      k ≡ (z_CMB − z_req)/(VPEC/c)   (Pantheon+ 正典用 k = 1)
"""
import math, json, sys
import numpy as np
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
PASS, FAIL = [], []
def chk(name, cond, detail=''):
    ok = bool(cond)
    (PASS if ok else FAIL).append(name)
    print(f"  {'[OK]' if ok else '[FAIL]'} {name}" + (f"   {detail}" if detail else ''))
def note(s): print(f"  ★ {s}")

print("=" * 78)
print("O76/41 - 最低箱之 VPEC 敏感度 + 量 k (第 19 輪)")
print("=" * 78)

R = 4129.94; pi = math.pi; CL = 299792.458
b_spec = 22 / sum(math.cos(pi * n / 88) for n in range(1, 23))
hdr = open(BASE / 'data' / 'pantheon' / 'Pantheon+SH0ES.dat').readline().split()
idx = {c: i for i, c in enumerate(hdr)}
rows = []
with open(BASE / 'data' / 'pantheon' / 'Pantheon+SH0ES.dat') as f:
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
ZHD = col('zHD'); ZCMB = col('zCMB'); VP = col('VPEC'); CD = col('CEPH_DIST')
ISCAL = col('IS_CALIBRATOR'); ERR = col('m_b_corr_err_DIAG')
N = len(ZHD)
cal = ISCAL > 0.5
chk("A0  校準星載入", int(cal.sum()) == 77, f"N = {int(cal.sum())}")

def D_M(z):
    ell = np.log(1 + z) / np.log(4)
    return R * (1 - 4.0 ** (-ell)) * (ell + b_spec)
def mu(z):
    return 5 * np.log10((1 + z) * D_M(z) * 1e6 / 10)
def z_from_mu(mu_t, lo=1e-5, hi=0.2):
    """反解 mu_IDCM(z) = mu_t (mu 單調 ⟹ 二分)"""
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if mu(mid) < mu_t: lo = mid
        else: hi = mid
    return 0.5 * (lo + hi)

print("\n" + "=" * 78)
print("A. 最低箱 (z<0.005) 之 VPEC 量級")
print("=" * 78)
m = ZHD < 0.005
rat = np.abs(VP[m]) / CL / ZHD[m]
print(f"  N = {int(m.sum())} (其中校準星 {int((m&cal).sum())})")
print(f"  |VPEC|/(c·zHD): 中位 {np.median(rat)*100:.1f}%  最大 {rat.max()*100:.0f}%"
      f"  ⟹ μ 位移中位 {2.17*np.median(rat):.3f} mag, 最大 {2.17*rat.max():.3f} mag")
print(f"  |zHD − zCMB| 最大 = {np.abs(ZHD-ZCMB)[m].max():.5f}"
      f"  ({100*np.abs(ZHD-ZCMB)[m].max()/np.median(ZHD[m]):.0f}% of 中位 z)")

print("\n" + "=" * 78)
print("B. ★★ 校準星: μ_ceph 對 μ_IDCM(zHD) 與 μ_IDCM(zCMB)")
print("=" * 78)
zc = ZCMB[cal]; zh = ZHD[cal]; muc = CD[cal]; sig = ERR[cal]
w = 1 / sig ** 2
for lab, zz in [('zHD (正典)', zh), ('zCMB (無 VPEC 改正)', zc)]:
    d = muc - mu(zz)
    mn = float((w * d).sum() / w.sum()); se = float(1 / math.sqrt(w.sum()))
    print(f"  {lab:20s}: ⟨μ_ceph − μ⟩ = {mn:+.4f} ± {se:.4f}  ({mn/se:+.2f}σ)")
dH = muc - mu(zh); dC = muc - mu(zc)
print(f"  兩者差 (zHD − zCMB) 均值 = {float((w*(dH-dC)).sum()/w.sum()):+.4f} mag")

print("\n" + "=" * 78)
print("C. ★★★ 直接量 VPEC 改正係數 k  (z ≡ zCMB − k·VPEC/c)")
print("=" * 78)
zreq = np.array([z_from_mu(float(x)) for x in muc])
vpc = VP[cal] / CL
k = (zc - zreq) / vpc
ok = np.abs(vpc) > 0.5 * np.median(np.abs(vpc))        # 排除 VPEC≈0 (k 無定義)
wk = w[ok]; kk = k[ok]
kbar = float((wk * kk).sum() / wk.sum()); skbar = float(1 / math.sqrt(wk.sum()))
print(f"  用 {int(ok.sum())} / {int(cal.sum())} 個校準星 (|VPEC| > 0.5 中位)")
print(f"  ★★ k̂ = {kbar:+.4f} ± {skbar:.4f}    (正典 = 1.000)")
print(f"     中位 k = {np.median(kk):+.4f}")
print(f"  ⟹ {kbar/skbar:+.2f}σ 偏離 0 ; {abs(kbar-1)/skbar:.2f}σ 偏離正典 1")
chk("C1  ★ k̂ 唔係 0 (VPEC 改正方向正確, 非反向)",
    kbar / skbar > 2.0, f"k̂ = {kbar:+.4f} ± {skbar:.4f} ({kbar/skbar:+.2f}σ vs 0)")
chk("C2  ⚠️ k̂ ≠ 1 (12σ) 但**唔可解讀為 VPEC 改正錯** —— 見 D 段簡併檢定",
    abs(kbar - 1) / skbar > 2.0, f"k̂ = {kbar:.3f} (|k̂−1| = {abs(kbar-1)/skbar:.2f}σ)")
note("★ 低 z 時 z 位移同距離位移簡併 (μ ∝ log z) ⟹ 任何整體 μ 偏移都會扮成 k 偏移")

print("\n" + "=" * 78)
print("D. ★★★ 判別: 偏移係 ∝ z (歸一化) 抑或 ∝ VPEC (VPEC 改正)?")
print("=" * 78)
# Model S: μ = μ_model + 5log10 λ   (1 參數, 尺度)
d0 = muc - mu(zh)
ws = w
lam_fit = 10 ** (float((ws * d0).sum() / ws.sum()) / 5)
rS = d0 - 5 * math.log10(lam_fit)
chi2_S = float((ws * rS ** 2).sum())
# Model K: z = zCMB − k·VPEC/c  (1 參數, k 由最小化 χ² 定)
def chi2_of_k(kk):
    zz = zc - kk * vpc
    if np.any(zz <= 0): return 1e30
    r = muc - mu(zz)
    return float((ws * r ** 2).sum())
ks = np.linspace(0.0, 4.0, 4001)
cK_grid = np.array([chi2_of_k(kk) for kk in ks])
k_best = float(ks[int(np.argmin(cK_grid))]); chi2_K = float(cK_grid.min())
chi2_null = float((ws * d0 ** 2).sum())
print(f"  χ²_null (無改正)                = {chi2_null:9.2f}")
print(f"  χ²_S   (尺度 λ={lam_fit:.4f})        = {chi2_S:9.2f}   Δ = {chi2_null-chi2_S:+8.2f}  (1 參數)")
print(f"  χ²_K   (VPEC k={k_best:.3f})         = {chi2_K:9.2f}   Δ = {chi2_null-chi2_K:+8.2f}  (1 參數)")
print(f"  ⟹ 較佳模型: {'尺度 (∝z)' if chi2_S < chi2_K else 'VPEC (∝VPEC)'}"
      f"   (Δχ² 差 = {abs(chi2_S-chi2_K):.2f} 於 77 點, 同為 1 參數)")
chk("D1  ★★★ 尺度模型 (∝z) 勝過 VPEC 模型 (∝VPEC) ⟹ 偏移**唔係** VPEC 改正造成",
    chi2_S < chi2_K, f"χ²_S = {chi2_S:.2f} vs χ²_K = {chi2_K:.2f}")
# 直接量: 所需 Δz/z 分散程度 (若為 VPEC, Δz/(VPEC/c) 應為常數)
need = (zc - zreq) / zc                    # 所需 fractional z 縮減
print(f"\n  所需 fractional 縮減 Δz/z: 中位 {np.median(need)*100:.2f}%  加權均值 "
      f"{float((ws*need).sum()/ws.sum())*100:.2f}%")
print(f"  ⟹ 尺度模型預言 Δz/z = 常數 = {1-lam_fit**1:+.4f} 量級 ({100*(1-lam_fit):.2f}%)")
kv = np.abs(vpc) / zc
print(f"  VPEC 模型預言 Δz/z ∝ |VPEC|/z ⟹ 應與 |VPEC|/z 成正比 (相關係數 "
      f"{float(np.corrcoef(need, kv)[0,1]):+.3f})")
chk("D2  ★ Δz/z 與 |VPEC|/z 無顯著相關 (|ρ| < 0.3) ⟹ 偏移唔跟 VPEC 走",
    abs(float(np.corrcoef(need, kv)[0, 1])) < 0.3,
    f"ρ = {float(np.corrcoef(need, kv)[0,1]):+.3f}")

print("\n" + "=" * 78)
print(f"O76/41: PASS = {len(PASS)}  FAIL = {len(FAIL)}")
if FAIL:
    print("FAIL 項:")
    for f in FAIL: print("   -", f)
print("=" * 78)

out = {'vpec_ratio_lowbin': {'median': float(np.median(rat)), 'max': float(rat.max())},
       'calib_mu_offset': {'zHD': float((w*dH).sum()/w.sum()), 'zCMB': float((w*dC).sum()/w.sum())},
       'k_hat': [kbar, skbar], 'k_median': float(np.median(kk)),
       'k_tension_vs_0': float(kbar / skbar), 'k_tension_vs_1': float(abs(kbar-1)/skbar),
       'model_compare': {'chi2_null': chi2_null, 'chi2_scale': chi2_S, 'chi2_vpec': chi2_K,
                         'lambda': lam_fit, 'k_best': k_best},
       'need_dz_over_z': {'median': float(np.median(need)), 'corr_with_vpec_over_z': float(np.corrcoef(need, kv)[0,1])},
       'pass': len(PASS), 'fail': len(FAIL), 'fails': FAIL}
with open(BASE / 'data' / '41_vpec_sensitivity_lowz.json', 'w') as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("-> data/41_vpec_sensitivity_lowz.json")
sys.exit(1 if FAIL else 0)
