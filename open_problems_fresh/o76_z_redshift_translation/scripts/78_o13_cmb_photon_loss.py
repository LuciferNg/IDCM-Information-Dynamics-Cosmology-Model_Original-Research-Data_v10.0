#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O76/78: ★★★★ O13 攻堅(三) — b=1 之兩條路: 光子數稀釋 vs 到達率時間膨脹; CMB 黑體譜判死前者 (第 56 輪, 2026-12-31)
================================================================
通量鏈 (docs/25 §一):  F = L/(4π D_A²) · (1+z)^{-1} [光子能量] · (1+z)^{-b} [到達率]
第 54 輪: 純在途紅移 (b=0, 到達率唔稀釋) 被 Pantheon+ 否證 **14.0σ** ⟹ 必須 b = 1。
b = 1 只有兩條路:
  路 A — **光子數稀釋**: 每個光子行進中存活率 f(z) = (1+z)^{-1} (光子被介質吸收/消失)
  路 B — **到達率時間膨脹**: 光子數守恆, 但到達率被 (1+z)^{-1} 拉慢 (需非靜態晶格)
★ 本輪: 路 A 產生 CMB 化學勢 μ-distortion ⟹ 用 COBE/FIRAS 上限判死。
  A. 兩路之通量鏈代數
  B. 路 A ⟹ μ = ln(1/f) ; z_rec=1089.9 ⟹ f = 1/1090.9 ⟹ μ = 6.995
  C. FIRAS |μ| < 9e-5 ⟹ 排除倍數
  D. 對 b 之定量上限: 光子數稀釋對 b 之貢獻 < 4e-5 ⟹ b=1 必須 100% 由路 B
  E. 判詞
"""
import math, json, sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
PASS, FAIL = [], []
def chk(name, cond, detail=''):
    ok = bool(cond); (PASS if ok else FAIL).append(name)
    print(f"  {'[OK]' if ok else '[FAIL]'} {name}" + (f"   {detail}" if detail else ""))
def note(s): print(f"  ★ {s}")

print("=" * 78)
print("O76/78 - O13: CMB 黑體譜判死『光子數稀釋』路線 (第 56 輪)")
print("=" * 78)

# ---- 常數 ----
Z_REC = 1089.9            # Planck 2018 last scattering redshift
MU_FIRAS = 9.0e-5         # COBE/FIRAS 95% CL 上限 (Fixsen et al. 1996)
Y_FIRAS = 1.5e-5
T_CMB = 2.7255            # K (Fixsen 2009)
N_GAMMA = 410.7           # /cm^3 (Fixsen 2009: 410.7 ± 0.4)
B_DES, B_DES_S = 1.003, 0.0112   # DES 5-yr 時間膨脹
B_OWN, B_OWN_S = 0.9131, 0.0990  # O76 高 z 子樣本 (第 55 輪)

print("\n" + "=" * 78); print("A. 兩路之通量鏈代數"); print("=" * 78)
print("  F = L/(4π D_A²) · (1+z)^{-1} · (1+z)^{-b}")
print("  路 A (光子數稀釋): (1+z)^{-b} 由**量子數**減少提供 ⟹ 光子數 N_γ ∝ (1+z)^{-b}")
print("  路 B (時間膨脹)  : (1+z)^{-b} 由**到達率**拉慢提供 ⟹ N_γ 守恆, 但每秒到達數 ∝ (1+z)^{-b}")
print("  ⟹ 兩路在 Hubble 圖**完全簡併** (同一 α = (b−1)/2) — 只有 CMB 譜可以分。")

print("\n" + "=" * 78); print("B. ★★★ 路 A ⟹ CMB μ-distortion"); print("=" * 78)
f_rec = 1.0 / (1.0 + Z_REC)
mu = math.log(1.0 / f_rec)
print(f"  z_rec = {Z_REC} ⟹ 光子存活率 f = (1+z_rec)^(-1) = **{f_rec:.6e}**")
print(f"  ⟹ 觀測 CMB 譜 = 黑體 × f ⟹ Bose-Einstein, μ = ln(1/f) = ln(1+z_rec) = **{mu:.4f}**")
print(f"  （光子數密度 N_γ = 410.7/cm³ ⟹ 若 f = {f_rec:.2e}, 需 N_γ(原) = {N_GAMMA*(1+Z_REC):.4g}/cm³）")
chk("B1  ★★★★ 路 A 預言 μ = ln(1+z_rec) ≈ 7.00", abs(mu - math.log(1 + Z_REC)) < 1e-12 and mu > 6.9,
    f"μ = {mu:.4f}")

print("\n" + "=" * 78); print("C. ★★★★ COBE/FIRAS 上限 ⟹ 排除倍數"); print("=" * 78)
sigma_mu = MU_FIRAS / 1.96
ratio = mu / MU_FIRAS
print(f"  FIRAS (Fixsen+1996): |μ| < **{MU_FIRAS:.1e}** (95% CL), |y| < {Y_FIRAS:.1e}")
print(f"  ⟹ 路 A 預言 {mu:.3f} vs 上限 {MU_FIRAS:.1e} ⟹ 超出 **{ratio:.3g} 倍** "
      f"(≈ {mu/sigma_mu:.3g}σ)")
chk("C1  ★★★★ 路 A 被 FIRAS 排除 > 1e4 倍", ratio > 1e4, f"超出 {ratio:.3g} 倍")
# 等效: 上限對存活率之約束
f_min = math.exp(-MU_FIRAS)
print(f"  ⟹ 光子存活率下限: f > exp(−{MU_FIRAS:.1e}) = **{f_min:.8f}** (即容許損失 < {100*(1-f_min):.4f}%)")

print("\n" + "=" * 78); print("D. ★★★ 對 b 之定量上限 ⟹ b=1 必須全由路 B"); print("=" * 78)
b_loss_max = -math.log(f_min) / math.log(1 + Z_REC)
print(f"  由 f > {f_min:.8f} 於 z_rec = {Z_REC}:")
print(f"    路 A 能貢獻之 |b_損失| < ln(1/f)/ln(1+z_rec) = **{b_loss_max:.3e}**")
print(f"  ⟹ **b = 1 之 99.996% 必須來自路 B (到達率時間膨脹)**")
chk("D1  ★★★ 光子數稀釋對 b 之貢獻 < 1e-4", b_loss_max < 1e-4, f"{b_loss_max:.3e}")
# 亦可由 T_CMB 之精確性反推: T 比例 (1+z) 已由 CO 線等多項確認
print(f"  註: CMB 溫度律 T ∝ (1+z) 已多項確認 (CO 線 z≈2.3 等) ⟹ 能量稀釋 (1+z)^{{-1}} 精確")
print(f"      ⟹ 額外稀釋**只可能**在量子數或到達率, 而量子數已被 μ 上限封死")

print("\n" + "=" * 78); print("E. ★★★★ 判詞"); print("=" * 78)
print(f"  ① 第 54 輪: 純在途紅移 (b=0) 被 Pantheon+ 否證 **14.0σ** ⟹ IDCM 需 b = 1")
print(f"  ② 第 56 輪 (本輪): b=1 之**光子數稀釋路線被 CMB 黑體譜判死** ——")
print(f"     路 A 預言 μ = ln(1+z_rec) = {mu:.3f} vs FIRAS |μ| < {MU_FIRAS:.1e} ⟹ 超出 **{ratio:.3g} 倍**")
print(f"     ⟹ b=1 之貢獻 < {b_loss_max:.2e} ⟹ **必須 100% 來自到達率時間膨脹 (路 B)**")
print(f"  ③ ⟹ **O13 之缺口收窄為單一路線**: IDCM 必須有『到達率 ∝ (1+z)^{{-1}}』之**時間**機制 (光子數守恆)")
print(f"     而**靜態晶格在途紅移定理** (第 32 輪) 給 b = 0 ⟹")
print(f"     兩者直接衝突 ⟹ **O13 升級為硬矛盾**:")
print(f"       (i)  晶格靜態 ⟹ b = 0 ⟹ 14.0σ 排除;")
print(f"       (ii) 光子數稀釋 ⟹ μ ≈ {mu:.1f} ⟹ FIRAS 排除 {ratio:.2g} 倍;")
print(f"       (iii) ⟹ 只餘: 晶格之**時間演化** (尺度階隨時間變) 或到達率機制未識別。")
print(f"  ④ 對外部文獻: DES b = {B_DES}±{B_DES_S} (+{abs(B_DES-1)/B_DES_S:.2f}σ 距 1); ")
print(f"     本 O 高 z b = {B_OWN}±{B_OWN_S} ({(B_OWN-1)/B_OWN_S:+.2f}σ) ⟹ 兩者皆與 b=1 相容。")

print("\n" + "=" * 78)
print(f"O76/78: PASS = {len(PASS)}  FAIL = {len(FAIL)}")
if FAIL:
    print("FAIL 項:")
    for f in FAIL: print("   -", f)
print("=" * 78)

out = {'z_rec': Z_REC, 'f_rec': f_rec, 'mu_pred': mu, 'mu_firas': MU_FIRAS,
       'ratio_over_bound': ratio, 'sigma_equiv': mu / sigma_mu,
       'f_min': f_min, 'b_loss_max': b_loss_max,
       'b_des': B_DES, 'b_des_s': B_DES_S, 'b_own': B_OWN, 'b_own_s': B_OWN_S,
       'pass': len(PASS), 'fail': len(FAIL), 'fails': FAIL}
with open(BASE / 'data' / '78_o13_cmb_photon_loss.json', 'w') as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("-> data/78_o13_cmb_photon_loss.json")
sys.exit(1 if FAIL else 0)
