#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O76/37: ★ Cepheid 校準星之絕對距離尺度 — 判別 H_eff 兩口徑 (第 15 輪, 2026-12-29)
================================================================
第 14 輪發現: 形狀殘差 Δχ²=110.62/7 之中 2/3 由 77 個 Cepheid 校準星貢獻
             (剔除後 Δχ²=42.70/7)。校準星自帶 CEPH_DIST (獨立距離) ⟹ **零參數**絕對檢定。
本輪: 用 77 個校準星之 CEPH_DIST 直接對比 IDCM 模型距離 (無 M、無任何自由參數),
      並由所需尺度因子 λ 反推局部 H, 判別兩口徑 c/R (72.59) vs c/(R·b) (64.86)。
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
print("O76/37 - Cepheid 校準星絕對距離尺度 (第 15 輪, zHD 正典)")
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
Z = col('zHD'); CD = col('CEPH_DIST'); ISCAL = col('IS_CALIBRATOR'); MUSH = col('MU_SH0ES')
MB = col('m_b_corr'); ERRD = col('m_b_corr_err_DIAG'); VPEC = col('VPEC')
N = len(Z)
m = ISCAL > 0.5
ncal = int(m.sum())
print(f"  校準星 = {ncal} / {N}")

def D_M(z, Rscale=1.0):
    ell = np.log(1 + z) / np.log(4)
    return Rscale * R * (1 - 4.0 ** (-ell)) * (ell + b_spec)
def mu_model(z, Rscale=1.0):
    return 5 * np.log10((1 + z) * D_M(z, Rscale) * 1e6 / 10)

print("\n" + "=" * 78)
print("A. CEPH_DIST 係距離模數 (mag) 抑或 Mpc?")
print("=" * 78)
print(f"  CEPH_DIST 範圍 = [{CD[m].min():.3f}, {CD[m].max():.3f}]  中位 {np.median(CD[m]):.3f}")
d_if_mag = 10 ** ((CD[m] - 25) / 5)
d_if_mpc = CD[m]
z_med = float(np.median(Z[m]))
d_z = CL * z_med / 73.04
print(f"  若係 mag ⟹ D = 10^((μ−25)/5) 中位 = {np.median(d_if_mag):.2f} Mpc   (cz/H0 @73.04 = {d_z:.2f})")
print(f"  若係 Mpc ⟹ 中位 = {np.median(d_if_mpc):.2f} Mpc")
dz_i = CL * Z[m] / 73.04          # 逐個 object 之 cz/H0
sc_mag = float(np.std(d_if_mag / dz_i - 1)); sc_mpc = float(np.std(d_if_mpc / dz_i - 1))
print(f"  相對散差: 當 mag {sc_mag:.4f}  vs  當 Mpc {sc_mpc:.4f}")
print(f"  corr(CEPH_DIST, MU_SH0ES) = {np.corrcoef(CD[m], MUSH[m])[0,1]:.4f}"
      f"   (CEPH_DIST − MU_SH0ES 中位 {np.median(CD[m]-MUSH[m]):+.4f} mag)")
chk("A1  ★★ CEPH_DIST 係**距離模數 (mag)**: 與 MU_SH0ES corr > 0.98 且當 mag 之散差細 5× 以上",
    np.corrcoef(CD[m], MUSH[m])[0, 1] > 0.98 and sc_mag < sc_mpc / 5,
    f"corr={np.corrcoef(CD[m], MUSH[m])[0,1]:.4f}; 散差 mag {sc_mag:.3f} vs Mpc {sc_mpc:.3f}")

print("\n" + "=" * 78)
print("B. ★★ 零參數絕對對比: μ_ceph − μ_IDCM(zHD)")
print("=" * 78)
mu_ceph = CD[m]
mu_mod = mu_model(Z[m])
dmu = mu_ceph - mu_mod
sd = ERRD[m]
w = 1.0 / sd ** 2
mean = float((w * dmu).sum() / w.sum()); err = float(1 / math.sqrt(w.sum()))
chi2c = float((w * (dmu - mean) ** 2).sum())
print(f"  N = {ncal}   ⟨μ_ceph − μ_IDCM⟩ = {mean:+.4f} ± {err:.4f} mag  ({mean/err:+.2f}σ)")
print(f"  加權 RMS = {float(math.sqrt(((w*dmu**2).sum()/w.sum()))):.4f} mag   一致性 χ² = {chi2c:.1f} / {ncal-1}")
print(f"\n  {'zHD':>8} {'μ_ceph':>9} {'μ_IDCM':>9} {'差':>9} {'σ':>7}")
o = np.argsort(Z[m])
for i in o[:5]:
    print(f"  {Z[m][i]:8.5f} {mu_ceph[i]:9.3f} {mu_mod[i]:9.3f} {dmu[i]:+9.4f} {sd[i]:7.3f}")
print("  ...")
for i in o[-3:]:
    print(f"  {Z[m][i]:8.5f} {mu_ceph[i]:9.3f} {mu_mod[i]:9.3f} {dmu[i]:+9.4f} {sd[i]:7.3f}")

print("\n" + "=" * 78)
print("C. ★★ 由所需尺度因子反推局部 H — 判兩口徑")
print("=" * 78)
lam = 10 ** (mean / 5)
print(f"  尺度因子 λ ≡ R'/R = 10^(Δμ/5) = {lam:.5f}   (λ<1 ⟹ 模型距離過大 {100*(1/lam-1):.1f}%)")
print(f"  ⟹ 要 fit 校準星, R 要縮到 R' = {R*lam:.1f} Mpc (現 R = {R})")
H_slope = CL / (R * b_spec)
H_anchor = CL / R
print(f"  H = c/(R·b) = {H_slope:.4f}  ⟹ 校準星要求 R' = λR ⟹ H_implied = {H_slope/lam:.2f}")
print(f"  H = c/R     = {H_anchor:.4f}  ⟹ 校準星要求 R' = λR ⟹ H_implied = {H_anchor/lam:.2f}")
H_shoes, s_shoes = 73.04, 1.04
print(f"  SH0ES 局部 H0 = {H_shoes} ± {s_shoes}")
# 傳播: Δμ 之 σ 對 H 之影響 = ln10/5 × err
sH_rel = math.log(10) / 5 * err
for lab, H0 in [('c/(R·b)', H_slope), ('c/R', H_anchor)]:
    Himp = H0 / lam
    sH = Himp * sH_rel
    print(f"  {lab:9s}: H_implied = {Himp:.2f} ± {sH:.2f}   vs SH0ES 73.04 ⟹ {(Himp-H_shoes)/math.hypot(sH, s_shoes):+.2f}σ")
chk("C1  ★★ λ 顯著 < 1 (校準星距離短過模型 8.2% ⟹ 模型絕對尺度過大)",
    mean / err < -2.0 and lam < 1.0, f"Δμ = {mean:+.4f} ± {err:.4f} ⟹ λ = {lam:.5f}, {mean/err:+.2f}σ")
H_s = H_slope / lam; H_a = H_anchor / lam
sH_s = H_s * sH_rel; sH_a = H_a * sH_rel
z_s = (H_s - H_shoes) / math.hypot(sH_s, s_shoes)
z_a = (H_a - H_shoes) / math.hypot(sH_a, s_shoes)
print(f"\n  |z| 對 SH0ES:  c/(R·b) 口徑 {abs(z_s):.2f}σ   |   c/R 口徑 {abs(z_a):.2f}σ")
chk("C2  ★★ 校準星判別: c/(R·b) 口徑較近 SH0ES (|z| 較細) ⟹ 距離律斜率口徑獲支持",
    abs(z_s) < abs(z_a), f"c/(R·b) {z_s:+.2f}σ vs c/R {z_a:+.2f}σ")

print("\n" + "=" * 78)
print("D. 對照: 若用 c/R = 72.59 作模型嘅絕對尺度會點?")
print("=" * 78)
# 以 H=c/R 為尺度 ⟹ 等效 R' = R·b
mu_anchor = mu_model(Z[m], Rscale=b_spec)
dmu_a = mu_ceph - mu_anchor
wa = w
mn_a = float((wa * dmu_a).sum() / wa.sum()); er_a = float(1 / math.sqrt(wa.sum()))
print(f"  以 c/R 口徑 (R' = R·b = {R*b_spec:.2f}) 建模型: ⟨μ_ceph − μ⟩ = {mn_a:+.4f} ± {er_a:.4f} ({mn_a/er_a:+.2f}σ)")
chk("D1  ★ c/R 口徑模型與校準星距離 差 > 3σ (唔對)",
    abs(mn_a / er_a) > 3.0, f"{mn_a/er_a:+.2f}σ")

print("\n" + "=" * 78)
print(f"O76/37: PASS = {len(PASS)}  FAIL = {len(FAIL)}")
if FAIL:
    print("FAIL 項:")
    for f in FAIL: print("   -", f)
print("=" * 78)

out = {'n_calibrator': ncal, 'ceph_dist_median': float(np.median(CD[m])),
       'mean_dmu': mean, 'err_dmu': err, 'chi2_consistency': chi2c,
       'lambda': lam, 'H_slope_implied': H_s, 'H_anchor_implied': H_a,
       'z_vs_shoes': {'slope': z_s, 'anchor': z_a},
       'anchor_caliber_model_offset': [mn_a, er_a],
       'pass': len(PASS), 'fail': len(FAIL), 'fails': FAIL}
with open(BASE / 'data' / '37_calibrator_absolute_scale.json', 'w') as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("-> data/37_calibrator_absolute_scale.json")
sys.exit(1 if FAIL else 0)
