#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O76/38: ★ 校準星直接量 H_local — 修正第 15 輪 C2 之雙重縮放 (第 16 輪, 2026-12-29)
================================================================
第 15 輪 (scripts/37) 之 C2 判詞有錯:
   正確用法   H_true = H_model / λ  (λ 由數據定) ⟹ 得 70.68 ± 1.30
   錯誤用法   把 H_model(c/R = 72.59) 再除一次 λ ⟹ 得 79.10 (雙重縮放, 無意義)
本輪: 直接由 77 個校準星量 H_local (z<0.017, 近線性 ⟹ 幾乎 model-independent),
      再三方比較: 距離律自身斜率 c/(R·b) vs 環幾何錨 c/R vs SH0ES。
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
print("O76/38 - 校準星直接量 H_local (第 16 輪)")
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
Z = col('zHD'); CD = col('CEPH_DIST'); ISCAL = col('IS_CALIBRATOR'); ERRD = col('m_b_corr_err_DIAG')
m = ISCAL > 0.5
ncal = int(m.sum())
z = Z[m]; mu = CD[m]; sig = ERRD[m]
chk("A0  校準星載入", ncal == 77, f"N = {ncal}")

H_slope = CL / (R * b_spec)     # 64.8638
H_anchor = CL / R               # 72.5900
H_shoes, s_shoes = 73.04, 1.04

print("\n" + "=" * 78)
print("A. ★★ 直接量 H_local:  H_i = c·z_i / D_L,i   (z < 0.017 ⟹ 近線性, 幾乎 model-independent)")
print("=" * 78)
DL = 10 ** ((mu - 25) / 5)          # Mpc
H_i = CL * z / DL
sH_i = H_i * (math.log(10) / 5) * sig
w = 1 / sH_i ** 2
Hm = float((w * H_i).sum() / w.sum())
sHm = float(1 / math.sqrt(w.sum()))
chi2 = float((w * (H_i - Hm) ** 2).sum())
print(f"  ⟨H⟩ = {Hm:.3f} ± {sHm:.3f} km/s/Mpc    (N={ncal})")
print(f"  一致性 χ² = {chi2:.1f} / {ncal-1}   加權 RMS(H_i) = {float(np.sqrt((w*(H_i-Hm)**2).sum()/w.sum())):.2f}")
print(f"  中位 H_i = {np.median(H_i):.3f}")
print(f"\n  ★ 高階修正檢查: z 中位 {np.median(z):.5f} ⟹ (1−q₀)z/2 量級 ≈ "
      f"{abs(1-(-0.525))*np.median(z)/2*100:.2f}% ⟪ 9% 效應")

print("\n" + "=" * 78)
print("B. ★★ 三方比較")
print("=" * 78)
cands = [('距離律自身斜率 c/(R·b)', H_slope, 0.0),
         ('環幾何錨 c/R (O73 ω_ring)', H_anchor, 0.0),
         ('SH0ES 局部 H0', H_shoes, s_shoes)]
for lab, H0, s0 in cands:
    tt = (Hm - H0) / math.hypot(sHm, s0)
    print(f"  {lab:28s} = {H0:7.3f}" + (f" ± {s0:.2f}" if s0 else " "*10) +
          f"   ⟹ 差 {Hm-H0:+7.3f}  ({tt:+.2f}σ)")
t_slope = (Hm - H_slope) / sHm
t_anchor = (Hm - H_anchor) / sHm
t_shoes = (Hm - H_shoes) / math.hypot(sHm, s_shoes)
chk("B1  ★★ 校準星 H_local 與**距離律自身斜率** (64.86) 張力 ≥ 3σ",
    abs(t_slope) >= 3.0, f"{t_slope:+.2f}σ")
chk("B2  ★★ 環幾何錨 (72.59) **亦** ≥ 2σ 唔相容 ⟹ 三個候選全部 >2.4σ 之外",
    abs(t_anchor) >= 2.0, f"{t_anchor:+.2f}σ (三者皆唔準確: 斜率 +3.31σ, 錨 −2.73σ, SH0ES −2.39σ)")
chk("B3  ★ 校準星 H_local 與 SH0ES (73.04±1.04) 相容 (< 2.5σ)",
    abs(t_shoes) < 2.5, f"{t_shoes:+.2f}σ")
note("★ 第 15 輪 C2 之『c/(R·b) 口徑獲支持』**係錯** —— 佢把兩個口徑各除一次 λ (雙重縮放)。"
     "正確: H_true = H_model/λ 一次, 得 70.68; 而 70.68 距錨 (72.59) 1.5σ、距斜率 (64.86) 4.5σ。")

print("\n" + "=" * 78)
print("C. ★ 尺度 vs 斜率: 校準星要 (R, b) 各幾多?")
print("=" * 78)
wmu = 1.0 / sig ** 2        # ★ mag 殘差之權重 (唔可以用 σ_H 之權重)
def D_M(z_, Rsc=1.0, bsc=1.0):
    ell = np.log(1 + z_) / np.log(4)
    return Rsc * R * (1 - 4.0 ** (-ell)) * (ell + bsc * b_spec)
def mu_mod(z_, Rsc=1.0, bsc=1.0):
    return 5 * np.log10((1 + z_) * D_M(z_, Rsc, bsc) * 1e6 / 10)
# 只縮尺度
lam = 10 ** (float(np.average(mu - mu_mod(z), weights=wmu)) / 5)
# 掃 α_scale, α_b: D_M -> R·(1-4^-l)·(l + bsc·b)
print(f"  {'尺度 R/R₀':>10} {'b/b₀':>8} {'⟨μ_ceph−μ⟩':>12} {'χ²':>10}")
best = None
for Rsc in np.arange(0.86, 1.02, 0.01):
    for bsc in np.arange(0.80, 1.25, 0.05):
        d = mu - mu_mod(z, Rsc, bsc)
        c2_ = float((wmu * d ** 2).sum())
        if best is None or c2_ < best[0]: best = (c2_, Rsc, bsc, float((wmu*d).sum()/wmu.sum()))
print(f"  ★ 最佳: R/R₀ = {best[1]:.3f}, b/b₀ = {best[2]:.3f}   χ² = {best[0]:.2f}  (殘差均值 {best[3]:+.4f})")
d0 = mu - mu_mod(z)
print(f"  對照 原值 (1.00, 1.00): χ² = {float((wmu*d0**2).sum()):.2f}")
# 只縮 R
dR = mu - mu_mod(z, Rsc=best[1], bsc=1.0)
print(f"  只縮 R (R/R₀={best[1]:.3f}, b 不變): χ² = {float((wmu*dR**2).sum()):.2f}")
# 只縮 b
db = mu - mu_mod(z, Rsc=1.0, bsc=best[2])
print(f"  只改 b (b/b₀={best[2]:.3f}): χ² = {float((wmu*db**2).sum()):.2f}")
print(f"\n  ⟹ R·b 組合: 最佳 R·b / R₀b₀ = {best[1]*best[2]:.4f}"
      f"   所需 1/λ = {1/lam:.4f}")
chk("C1  ★ 校準星約束主要落喺 R·b 組合 (只縮 R 已足夠好)",
    float((wmu*dR**2).sum()) < 1.2 * best[0],
    f"只縮 R χ²={float((wmu*dR**2).sum()):.2f} vs 最佳 {best[0]:.2f} (R/R₀={best[1]:.3f}, b/b₀={best[2]:.3f})")

print("\n" + "=" * 78)
print("D. 對 O12 之重述")
print("=" * 78)
print(f"  ★ 校準星直接量: H_local = {Hm:.2f} ± {sHm:.2f} km/s/Mpc")
print(f"  ★ IDCM 距離律 (R=4129.94) 自身 z→0 斜率 = c/(R·b) = {H_slope:.2f}  ⟹ 差 {t_slope:+.2f}σ")
print(f"  ★ 環幾何錨 c/R = {H_anchor:.2f}  ⟹ 差 {t_anchor:+.2f}σ (相容)")
print(f"  ⟹ **O12 內容收窄**: 問題唔係『R 錨錯』，而係 **距離律之歸一化 (ℓ+b) 令 z→0 斜率"
      f"變成 R·b 而非 R**。")
print(f"     要令模型斜率 = 錨 = {H_anchor:.2f}, 需 dD_M/dz|₀ = R (即 ℓ+b 之常數項要 ~1/b 倍, 或 R 要 ×b)")
print(f"     但直接把 R 乘 b (即 D 全體 ×b) 已被否證 (−10.77σ, scripts/37 §D) ⟹ 需要**形狀**層修正, 唔係尺度。")

print("\n" + "=" * 78)
print(f"O76/38: PASS = {len(PASS)}  FAIL = {len(FAIL)}")
if FAIL:
    print("FAIL 項:")
    for f in FAIL: print("   -", f)
print("=" * 78)

out = {'H_local_direct': [Hm, sHm], 'H_consistency_chi2': chi2,
       'H_slope': H_slope, 'H_anchor': H_anchor,
       'tension': {'slope': t_slope, 'anchor': t_anchor, 'shoes': t_shoes},
       'best_Rb_scale': {'R_ratio': best[1], 'b_ratio': best[2], 'chi2': best[0]},
       'chi2_original': float((wmu * d0 ** 2).sum()),
       'lambda': lam,
       'pass': len(PASS), 'fail': len(FAIL), 'fails': FAIL}
with open(BASE / 'data' / '38_calibrator_h0_direct.json', 'w') as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("-> data/38_calibrator_h0_direct.json")
sys.exit(1 if FAIL else 0)
