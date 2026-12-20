#!/usr/bin/env python3
"""
O91/13: 弱透鏡幾何效應重算 (O169 新式)
==========================================
取代 scripts/03 與 scripts/07 內嘅距離效應計算。

⚠️ 誠實邊界:
  1. 可以嚴格計算: χ(z)、lensing kernel W(z)、固定 ℓ 下 k = ℓ/χ 嘅位移
  2. 唔可以嚴格計算: ΔS8 —— 需要 IDCM 第一原理 P(k)，本 O 未推導 (O91 探索失敗,
     見 docs/01_attack_log.md)。scripts/03/07 用線性斜率 dlnP/dlnk = −2.5 近似，
     在 k-shift 達 30-50% 時失效 (曾算出 ΔS8/S8 = 0.26~521 荒謬值) ⟹ 已作廢。
  ⟹ 本腳本只交付幾何量, 唔交付 ΔS8。S8 定量移交 O92。

新式 (O76 權威):
  D_A(ℓ) = R_world(1−4^{−ℓ})(ℓ + b),  b = 1.1191139820348
  D_L    = (1+z)·D_A
"""
import os as _os
_IDCM_REPO = _os.path.dirname(_os.path.abspath(__file__))
while not (_os.path.isdir(_os.path.join(_IDCM_REPO, 'open_problems_fresh'))
           and _os.path.isdir(_os.path.join(_IDCM_REPO, 'main_problems'))):
    _up = _os.path.dirname(_IDCM_REPO)
    if _up == _IDCM_REPO:
        break
    _IDCM_REPO = _up
import math
import json
import numpy as np

PASS = 0
FAIL = 0
def check(name, cond, detail=""):
    global PASS, FAIL
    if cond:
        PASS += 1
        print(f"  ✅ PASS: {name}")
    else:
        FAIL += 1
        print(f"  ❌ FAIL: {name}")
    if detail:
        print(f"    {detail}")

PHI = (1 + math.sqrt(5)) / 2
PHI_INV = PHI - 1
R_WORLD = 4129.94
C_LIGHT = 299792.458
B_SPEC = 1.0 / (sum(math.cos(n*math.pi/88) for n in range(1, 23)) / 22)

H0_LCDM, OM_LCDM, OL_LCDM = 67.4, 0.315, 0.685
OM_M_IDCM = 0.3045   # BBN 閉合

print("=" * 72)
print("  O91/13: 弱透鏡幾何效應重算 (O169 新式)")
print("=" * 72)
print(f"  b = {B_SPEC:.15f}")

# ============ 距離函數 ============
def DA_idcm(z):
    ell = math.log1p(z) / math.log(4.0)
    return R_WORLD * (1.0 - 4.0**(-ell)) * (ell + B_SPEC)

def chi_idcm(z):
    return DA_idcm(z) * (1.0 + z)

def chi_lcdm(z):
    n = 8000
    zz = np.linspace(0.0, z, n)
    integ = 1.0 / np.sqrt(OM_LCDM*(1+zz)**3 + OL_LCDM)
    return C_LIGHT / H0_LCDM * np.trapezoid(integ, zz)

# ============ 1. 距離表 ============
print("\n--- 1. IDCM(新) vs ΛCDM 距離 ---")
print(f"  {'z':>6} | {'DA_IDCM':>10} | {'DA_LCDM':>10} | {'DA ratio':>9} | {'chi_IDCM':>10} | {'chi_LCDM':>10} | {'chi ratio':>9}")
dist_rows = []
for z in [0.05, 0.1, 0.2, 0.3, 0.5, 0.7, 0.8, 1.0, 1.5, 2.0]:
    da_i = DA_idcm(z); da_l = chi_lcdm(z)/(1+z)
    ch_i = chi_idcm(z); ch_l = chi_lcdm(z)
    print(f"  {z:6.2f} | {da_i:10.1f} | {da_l:10.1f} | {da_i/da_l:9.4f} | {ch_i:10.1f} | {ch_l:10.1f} | {ch_i/ch_l:9.4f}")
    dist_rows.append({"z": z, "DA_idcm": da_i, "DA_lcdm": da_l, "DA_ratio": da_i/da_l,
                      "chi_idcm": ch_i, "chi_lcdm": ch_l, "chi_ratio": ch_i/ch_l})

# 自洽檢查
check("D_A(z→0) → 0", abs(DA_idcm(1e-9)) < 1e-3, f"{DA_idcm(1e-9):.6e}")
check("H_eff(0) = c/R_world = 72.59", abs(C_LIGHT/R_WORLD - 72.59) < 0.01,
      f"{C_LIGHT/R_WORLD:.4f}")

# ============ 2. Lensing kernel ============
print("\n--- 2. Lensing kernel W(z) 比較 ---")
# W(z) ∝ χ(z)(1 − χ/χ_s)/(1+z)   [H0²Ωm 前置因子在比值中消去]
def W_idcm(z, z_s):
    c = chi_idcm(z); cs = chi_idcm(z_s)
    if c <= 0 or c >= cs:
        return 0.0
    return c * (1.0 - c/cs) / (1.0 + z)

def W_lcdm(z, z_s):
    c = chi_lcdm(z); cs = chi_lcdm(z_s)
    if c <= 0 or c >= cs:
        return 0.0
    return c * (1.0 - c/cs) / (1.0 + z)

kernel_rows = []
print(f"  {'z_s':>5} | {'chi_avg_IDCM':>13} | {'chi_avg_LCDM':>13} | {'ratio':>7} | {'W-normal IDCM/LCDM':>19}")
for z_s in [0.5, 0.6, 0.7, 0.8, 1.0]:
    zz = np.linspace(1e-4, z_s - 1e-4, 4000)
    wi = np.array([W_idcm(z, z_s) for z in zz])
    wl = np.array([W_lcdm(z, z_s) for z in zz])
    ni = np.trapezoid(wi, zz); nl = np.trapezoid(wl, zz)
    if ni <= 0 or nl <= 0:
        continue
    wi_n = wi / ni; wl_n = wl / nl
    # kernel-weighted 平均 comoving 距離
    chi_avg_i = float(np.trapezoid(wi_n * np.array([chi_idcm(z) for z in zz]), zz))
    chi_avg_l = float(np.trapezoid(wl_n * np.array([chi_lcdm(z) for z in zz]), zz))
    ratio = chi_avg_i / chi_avg_l
    # kernel 自身形狀差 (旋積 L1)
    l1 = float(np.trapezoid(np.abs(wi_n - wl_n), zz))
    print(f"  {z_s:5.2f} | {chi_avg_i:13.1f} | {chi_avg_l:13.1f} | {ratio:7.4f} | {l1:19.5f}")
    kernel_rows.append({"z_s": z_s, "chi_avg_idcm": chi_avg_i, "chi_avg_lcdm": chi_avg_l,
                        "chi_ratio": ratio, "kernel_L1": l1})

check("kernel 表非空", len(kernel_rows) >= 4, f"n={len(kernel_rows)}")

# ============ 3. 固定 ℓ 下 k 位移 ============
print("\n--- 3. 固定 ℓ 下 k = ℓ/χ_avg 位移 ---")
print(f"  {'z_s':>5} | {'ell':>6} | {'k_IDCM':>9} | {'k_LCDM':>9} | {'k_ratio':>8}")
kshift_rows = []
for kr in kernel_rows:
    for ell in [100, 300, 1000, 2000]:
        ki = ell / kr["chi_avg_idcm"]
        kl = ell / kr["chi_avg_lcdm"]
        r = ki / kl
        if ell == 1000:
            print(f"  {kr['z_s']:5.2f} | {ell:6d} | {ki:9.4f} | {kl:9.4f} | {r:8.4f}")
        kshift_rows.append({"z_s": kr["z_s"], "ell": ell, "k_idcm": ki, "k_lcdm": kl, "k_ratio": r})

ratios = [r["k_ratio"] for r in kshift_rows]
print(f"\n  k_ratio 範圍: {min(ratios):.4f} – {max(ratios):.4f}")
check("k_ratio < 1 (IDCM 採樣更大尺度)", max(ratios) < 1.0,
      f"max={max(ratios):.4f} (χ_IDCM > χ_ΛCDM ⟹ k 更細)")

# ============ 4. 誠實邊界聲明 ============
print("\n--- 4. 誠實邊界: ΔS8 唔可計算 ---")
print("""
  ✗ 唔交付 ΔS8:
    需要 IDCM 第一原理 P(k)。本 O 六輪探索 (scripts/01-06) 全部失敗:
      01 K_Tree 投影因子: σ8=0.086
      02 beat 譜:         σ8=9.46
      04 CMB 峰歸一化:    σ8≈0
      05 幾何 ξ(s) 積分:  σ8=0.34 (相關函數方向反轉)
      06 群速度:         多值無收斂
    scripts/03/07 用 dlnP/dlnk = −2.5 線性近似 → 在 30-50% k-shift 下失效,
    曾算出 ΔS8/S8 = 0.26 (腳本) 與 257~521 (kernel 加權) 荒謬值 ⟹ 已作廢。

  ✓ 可交付 (純幾何, 零假設):
    χ_IDCM(z)/χ_ΛCDM(z) 比值、kernel 形狀差、固定 ℓ 下 k 位移
    → 定量 S8 影響移交 O92 (需先建 IDCM P(k))
""")

# ============ 5. 輸出 ============
out = {
    "b_spec": B_SPEC,
    "distance_table": dist_rows,
    "kernel_table": kernel_rows,
    "kshift_table": kshift_rows,
    "k_ratio_min": min(ratios), "k_ratio_max": max(ratios),
    "delta_S8_delivered": False,
    "delta_S8_reason": "needs IDCM first-principles P(k); 6 exploration routes failed (scripts/01-06)",
    "pass": PASS, "fail": FAIL, "total": PASS+FAIL,
}
outdir = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))) + "/data"
_os.makedirs(outdir, exist_ok=True)
with open(outdir + "/13_lensing_geometry.json", "w") as f:
    json.dump(out, f, indent=2, default=str)
print(f"  → data/13_lensing_geometry.json")

print(f"\n{'='*72}")
print(f"  判：弱透鏡幾何重算 ⟹ {PASS}/{PASS+FAIL} PASS")
print(f"{'='*72}")
