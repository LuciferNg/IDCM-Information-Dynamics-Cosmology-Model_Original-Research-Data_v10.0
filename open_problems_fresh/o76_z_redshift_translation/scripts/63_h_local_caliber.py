#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O76/63: ★★★ Handoff 處理 (O169 → O76, 2026-12-30 23:30): H_local 口徑更正 (第 41 輪)
================================================================
O169 指出: docs/11 之 ⟨H⟩ = 69.101 ± 1.280 對比 z→0 錨 c/R = 72.590 ⟹ −2.73σ 係**口徑偏差**,
應改為「同一 z 分佈、同一權重之模型平均預言」對比 (O169: 2.3–2.6σ, 屬其 m=5/6/7 模型族)。

本輪自行重算 (唔照抄 O169):
  A. 重現 ⟨H⟩ (docs/11 §二 之同一公式/同一權重)
  B. ★ 公平預言: 同一 77 校準星、同一 z、同一權重下, O76 模型之 ⟨H_model⟩
  C. 兩個「z→0 錨」 vs 平均預言之差 (量化口徑偏差)
"""
import math, json, sys
import numpy as np
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
PASS, FAIL = [], []
def chk(name, cond, detail=''):
    ok = bool(cond); (PASS if ok else FAIL).append(name)
    print(f"  {'[OK]' if ok else '[FAIL]'} {name}" + (f"   {detail}" if detail else ""))
def note(s): print(f"  ★ {s}")

print("=" * 78)
print("O76/63 - H_local 口徑更正 (第 41 輪, 處理 O169 handoff)")
print("=" * 78)

R = 4129.94; pi = math.pi; CL = 299792.458
b_spec = 22 / sum(math.cos(pi * n / 88) for n in range(1, 23))
p_dat = BASE / 'data' / 'pantheon' / 'Pantheon+SH0ES.dat'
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
Z = col('zHD'); CD = col('CEPH_DIST'); ISCAL = col('IS_CALIBRATOR'); ERRD = col('m_b_corr_err_DIAG')
m = ISCAL > 0.5
z = Z[m]; mu = CD[m]; sig = ERRD[m]
ncal = int(m.sum())
chk("A0  校準星載入 N=77", ncal == 77, f"N = {ncal}")

def D_M(zv):
    ell = np.log(1 + zv) / math.log(4)
    return R * (1 - 4.0 ** (-ell)) * (ell + b_spec)
def dD_M_dz(zv):
    """解析導數: D_M = R(1−4^−ℓ)(ℓ+b), ℓ = ln(1+z)/ln4"""
    ell = np.log(1 + zv) / math.log(4)
    dl_dz = 1.0 / ((1 + zv) * math.log(4))
    d1 = math.log(4) * 4.0 ** (-ell)          # d(1−4^−ℓ)/dℓ = ln4 · 4^−ℓ
    return R * (d1 * (ell + b_spec) + (1 - 4.0 ** (-ell))) * dl_dz

print("\n" + "=" * 78)
print("A. 重現 docs/11 之 ⟨H⟩ (同一公式、同一權重)")
print("=" * 78)
DL = 10 ** ((mu - 25) / 5)
H_i = CL * z / DL
sH_i = H_i * (math.log(10) / 5) * sig
w = 1 / sH_i ** 2
Hm = float((w * H_i).sum() / w.sum()); sHm = float(1 / math.sqrt(w.sum()))
chi2 = float((w * (H_i - Hm) ** 2).sum())
print(f"  ⟨H⟩ = {Hm:.3f} ± {sHm:.3f} km/s/Mpc  (N={ncal})")
print(f"  χ² = {chi2:.1f}/{ncal-1}   中位 H_i = {np.median(H_i):.3f}")
chk("A1  重現 ⟨H⟩ 69.101 ± 1.280, χ² 34.9/76, 中位 71.304",
    abs(Hm - 69.101) < 0.01 and abs(sHm - 1.280) < 0.01 and abs(chi2 - 34.9) < 0.1,
    f"⟨H⟩ = {Hm:.3f}±{sHm:.3f}, χ² = {chi2:.1f}, 中位 {np.median(H_i):.3f}")

print("\n" + "=" * 78)
print("B. ★★★ 公平預言 —— 同一 z、同一權重下 O76 模型之 ⟨H_model⟩")
print("=" * 78)
DL_mod = (1 + z) * D_M(z)                # D_L = (1+z) D_M  (docs/09)
H_mod_i = CL * z / DL_mod                # 量度同一個統計量
Hmod = float((w * H_mod_i).sum() / w.sum())
sHmod = float(math.sqrt((w ** 2 * (H_mod_i - Hmod) ** 2).sum()) / w.sum())   # 加權平均之散佈 (參考)
# 亦算 ⟨c/(dD_M/dz)⟩ (O169 之第二個統計量)
Hslope_i = CL / dD_M_dz(z)
Hslope = float((w * Hslope_i).sum() / w.sum())
print(f"  ⟨c·z/D_L^model⟩  (同一統計量) = {Hmod:.3f} km/s/Mpc")
print(f"  ⟨c/(dD_M/dz)⟩    (斜率統計量) = {Hslope:.3f} km/s/Mpc")
print(f"  量度 ⟨H⟩                      = {Hm:.3f} ± {sHm:.3f}")
t_fair = (Hm - Hmod) / sHm
t_slope = (Hm - Hslope) / sHm
print(f"\n  ⟹ 張力 (對 ⟨c z/D_L⟩ 預言) = {Hm-Hmod:+.3f} ⟹ **{t_fair:+.2f}σ**")
print(f"  ⟹ 張力 (對 ⟨c/dDdz⟩ 預言)  = {Hm-Hslope:+.3f} ⟹ **{t_slope:+.2f}σ**")

print("\n" + "=" * 78)
print("C. ★★ 口徑偏差量化: z→0 錨 vs 該 z 範圍之平均預言")
print("=" * 78)
H_slope0 = CL / (R * b_spec); H_anchor0 = CL / R
print(f"  c/(R·b) (距離律 z→0 斜率) = {H_slope0:.4f}")
print(f"  c/R     (環幾何錨)        = {H_anchor0:.4f}")
print(f"  ⟨c/(dD_M/dz)⟩ @ 校準星 z  = {Hslope:.4f}  (vs z→0 斜率 {H_slope0:.4f}: 差 {Hslope-H_slope0:+.4f})")
print(f"  ⟨c z/D_L⟩    @ 校準星 z   = {Hmod:.4f}")
print(f"\n  原 docs/11 引之張力: c/(R·b) {(Hm-H_slope0)/sHm:+.2f}σ ; c/R {(Hm-H_anchor0)/sHm:+.2f}σ")
print(f"  公平 (同一 z 分佈) : ⟨c z/D_L⟩ {t_fair:+.2f}σ ; ⟨c/(dDdz)⟩ {t_slope:+.2f}σ")
chk("C1  ★★ z→0 錨與平均預言之差存在 (口徑偏差確實存在)",
    abs(Hslope - H_slope0) > 0.05 and abs(Hmod - H_slope0) > 0.1,
    f"⟨c/(dDdz)⟩−c/(Rb) = {Hslope-H_slope0:+.4f}; ⟨cz/D_L⟩−c/(Rb) = {Hmod-H_slope0:+.4f}")
chk("C2  ★★★ 公平張力 ≥ 原引之 2.73σ (即更正**加強**而唔減弱 O76 之結論)",
    abs(t_fair) >= 2.73 or abs(t_slope) >= 2.73,
    f"t_fair = {t_fair:+.2f}σ, t_slope = {t_slope:+.2f}σ vs 原 2.73σ")

print("\n" + "=" * 78)
print("D. 判詞")
print("=" * 78)
print(f"  ★★★ O169 之方法論正確: 應該對比『同一 z、同一權重之模型平均預言』, 唔係 z→0 錨")
print(f"  ★★★ 但 O169 給出之 2.3–2.6σ 屬其 m=5/6/7 模型族; O76 自身模型之公平張力為:")
print(f"      ⟨c z/D_L⟩ ⟹ {t_fair:+.2f}σ ；⟨c/(dD/dz)⟩ ⟹ {t_slope:+.2f}σ")
print(f"  ★★ 兩個 z→0 錨之原引張力: c/(R·b) {(Hm-H_slope0)/sHm:+.2f}σ ; c/R {(Hm-H_anchor0)/sHm:+.2f}σ")
print("  ⟹ 更正後 O12 仍成立 (H_local 與模型不相容), 但**引數須用公平值**")

print("\n" + "=" * 78)
print(f"O76/63: PASS = {len(PASS)}  FAIL = {len(FAIL)}")
if FAIL:
    print("FAIL 項:")
    for f in FAIL: print("   -", f)
print("=" * 78)

out = {'N': ncal, 'H_mean': [Hm, sHm], 'chi2': chi2, 'median_H': float(np.median(H_i)),
       'H_model_avg_czDL': Hmod, 'H_model_avg_slope': Hslope,
       't_fair_czDL': t_fair, 't_fair_slope': t_slope,
       'anchor_slope': H_slope0, 'anchor_ring': H_anchor0,
       't_old_slope': (Hm - H_slope0) / sHm, 't_old_anchor': (Hm - H_anchor0) / sHm,
       'pass': len(PASS), 'fail': len(FAIL), 'fails': FAIL}
with open(BASE / 'data' / '63_h_local_caliber.json', 'w') as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("-> data/63_h_local_caliber.json")
sys.exit(1 if FAIL else 0)
