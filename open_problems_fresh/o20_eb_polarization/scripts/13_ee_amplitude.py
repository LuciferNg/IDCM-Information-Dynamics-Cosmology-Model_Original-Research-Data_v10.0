#!/usr/bin/env python3
"""
O20-M: EE 峰幅度 A_EE(k) 之結構（RE4）
=======================================
問題：峰位已閉合（ℓ_E(k)，零殘差），幅度 A_EE(k) 有無同級結構？

判據設計（防凑數）：
  AV1  幅度序列單調衰減（阻尼尾）
  AV2  若幅度係純阻尼包絡 ⟹ ln A vs ℓ² 應為直線（R² 判）
  AV3  由 AV2 直線斜率抽出阻尼尺度 ℓ_d，檢查是否落於 IDCM 常數（44·L_n、ℓ_sync 整數倍）
  AV4  A(k)/A(1) 之逐點殘差：結構式 vs 純包絡，邊個解釋得更好

誠實條款：若幅度只由 A_s、τ 與標準轉移函數決定（IDCM 在 GR 極限繼承同一轉移函數），
則**唔應該**期望新結構式；本支容許結論為「no-go：幅度非 IDCM 專屬量」。
禁 φ 冪擬合（SOUL 禁區）。
"""
import json
import os

import numpy as np
from scipy.signal import find_peaks

O20_DIR = "/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh/o20_eb_polarization"
OUT_DIR = os.path.join(O20_DIR, "data")

Nd, L4, STEP_EE = 44, 7, 308
ELL_E = np.array([395, 688, 991, 1300, 1610, 1924, 2238])

print("=" * 88)
print("O20-M: EE 峰幅度 A_EE(k)（RE4）")
print("=" * 88)

import camb
pars = camb.CAMBparams()
pars.set_cosmology(H0=67.36, ombh2=0.02237, omch2=0.1200, tau=0.0544)
pars.InitPower.set_params(ns=0.9649, As=2.1e-9)
pars.set_for_lmax(2500)
results = camb.get_results(pars)
raw = results.get_cmb_power_spectra(raw_cl=True)
lmax = 2500
ell = np.arange(lmax + 1)
ee_dl = raw['unlensed_scalar'][:lmax + 1, 1] * ell * (ell + 1) / (2 * np.pi) * 1e12

# ══════════════════════════════════════════════
print("\n" + "-" * 88)
print("1. 逐峰幅度（峰位取 canon，幅度 = 該 ℓ 之 raw EE D_ℓ，μK²）")
print("-" * 88)
A = np.array([ee_dl[l] for l in ELL_E])
print(f"{'k':>3} {'ℓ_E':>6} {'A_EE (μK²)':>14} {'A(k)/A(1)':>11} {'ln A':>9}")
print("-" * 88)
for k, (l, a) in enumerate(zip(ELL_E, A), 1):
    print(f"{k:>3} {l:>6} {a:>14.6f} {a / A[0]:>11.5f} {np.log(a):>9.4f}")

# ══════════════════════════════════════════════
print("\n" + "-" * 88)
print("2. AV2: 純阻尼包絡檢定 —— ln A = a + b·ℓ²")
print("-" * 88)
x2 = ELL_E.astype(float) ** 2
y = np.log(A)
coef = np.polyfit(x2, y, 1)
yhat = np.polyval(coef, x2)
ss_res = float(np.sum((y - yhat) ** 2))
ss_tot = float(np.sum((y - y.mean()) ** 2))
r2 = 1 - ss_res / ss_tot
slope = float(coef[0])
ell_d = float(np.sqrt(-1 / (2 * slope)))     # A ∝ exp(−(ℓ/ℓ_d)²/2)
print(f"斜率 b = {slope:.6e}  (ℓ² 單位)")
print(f"⟹ 阻尼尺度 ℓ_d = √(−1/(2b)) = {ell_d:.2f}")
print(f"R² = {r2:.6f} ；殘差 RMS(ln) = {np.sqrt(ss_res / len(A)):.4f}")
print("\n逐點：")
for k, l in enumerate(ELL_E, 1):
    print(f"   k={k}  ℓ={l:>5}  實測 ln A = {np.log(ee_dl[l]):>8.4f}   "
          f"包絡預 = {np.polyval(coef, l**2):>8.4f}   dev = {np.log(ee_dl[l]) - np.polyval(coef, l**2):>+7.4f}")

# ══════════════════════════════════════════════
print("\n" + "-" * 88)
print("3. AV3: ℓ_d 之 IDCM 常數對照（零參數候選，非擬合）")
print("-" * 88)
F = [0, 1, 1, 2, 3, 5, 8, 13, 21, 34, 55, 89]
L = [2, 1, 3, 4, 7, 11, 18, 29, 47, 76]
cands = {}
for n in range(2, 10):
    cands[f"44·F_{n}"] = Nd * F[n]
    cands[f"44·L_{n}"] = Nd * L[n]
for n in range(1, 8):
    cands[f"44·L₄·{n}"] = STEP_EE * n
cands["44²/4"] = Nd**2 / 4
cands["44·√(L₄·F₈)"] = Nd * np.sqrt(L4 * F[8])
cands["308·φ"] = STEP_EE * (1 + 5**0.5) / 2
best = sorted(((abs(v - ell_d), k, v) for k, v in cands.items()))[:6]
print(f"ℓ_d(實測) = {ell_d:.2f}")
for d, k, v in best:
    print(f"   {k:<14} = {v:>9.3f}   |Δ| = {d:>7.3f}  ({100 * d / ell_d:>5.2f}%)")

# ══════════════════════════════════════════════
# ══════════════════════════════════════════════
print("\n" + "-" * 88)
print("3b. 半節點中心包絡檢定 —— ℓ₀ = 44×22 = 968 固定（零參數中心）")
print("-" * 88)
ELL0 = Nd * 22          # 968 = 半節點基線 × 44
d2 = (ELL_E - ELL0) ** 2
# ln A = c − (ℓ−ℓ₀)²/(2σ²) ；固定 ℓ₀ ⟹ 對 (d2) 做線性擬合
coef2 = np.polyfit(d2, y, 1)
yhat2 = np.polyval(coef2, d2)
r2_2 = 1 - float(np.sum((y - yhat2) ** 2)) / ss_tot
sig2 = float(np.sqrt(-1 / (2 * coef2[0]))) if coef2[0] < 0 else float("nan")
print(f"ℓ₀(固定) = {ELL0}  ⟹ σ = {sig2:.2f}")
print(f"R² = {r2_2:.6f} ；殘差 RMS(ln) = {np.sqrt(np.sum((y - yhat2)**2) / len(A)):.4f}")
print("\n逐點（固定中心）:")
for k, l in enumerate(ELL_E, 1):
    print(f"   k={k}  ℓ={l:>5}  實測 {np.log(ee_dl[l]):>8.4f}   預 {np.polyval(coef2, (l - ELL0)**2):>8.4f}"
          f"   dev {np.log(ee_dl[l]) - np.polyval(coef2, (l - ELL0)**2):>+7.4f}")

# 自由中心（3 參數）作對照上界
coef3 = np.polyfit(ELL_E.astype(float), y, 2)
yhat3 = np.polyval(coef3, ELL_E.astype(float))
r2_3 = 1 - float(np.sum((y - yhat3) ** 2)) / ss_tot
ell0_free = float(-coef3[1] / (2 * coef3[0]))
print(f"\n自由中心 2 次式（3 參數，對照上界）: ℓ₀ = {ell0_free:.1f}，R² = {r2_3:.6f}")

print("\n" + "-" * 88)
print("4. 三模型對照（自由度成本必須計入）")
print("-" * 88)
print(f"{'模型':<34} {'自由參數':>8} {'R²':>10} {'RMS(ln)':>9}")
print("-" * 88)
print(f"{'M1 純阻尼 exp(−ℓ²/2ℓ_d²)':<34} {1:>8} {r2:>10.5f} {np.sqrt(ss_res/len(A)):>9.4f}")
print(f"{'M2 半節點固定 exp(−(ℓ−968)²/2σ²)':<34} {1:>8} {r2_2:>10.5f} "
      f"{np.sqrt(np.sum((y-yhat2)**2)/len(A)):>9.4f}")
print(f"{'M3 自由中心二次式':<34} {2:>8} {r2_3:>10.5f} "
      f"{np.sqrt(np.sum((y-yhat3)**2)/len(A)):>9.4f}")

print("\n" + "-" * 88)
print("4b. 幅度極大之位置（觀測事實，非推導）")
print("-" * 88)
kmax = int(np.argmax(A)) + 1
print(f"argmax A_EE = k={kmax}（ℓ={ELL_E[kmax-1]}, n_int={ELL_E[kmax-1]//Nd}），"
      f"A_max = {A[kmax-1]:.4f} μK²")
print(f"phase φ 極小亦在 k=3（φ=23）⟹ 幅度極大與相位極小同步落於半節點 n_int=22")
print(f"註：此同步係觀測事實（後驗），未經推導；且 M1/M2 皆不足以描述幅度 ⟹ 見 §5 判詞")

# ══════════════════════════════════════════════
print("\n" + "=" * 88)
print("5. 判詞（AV 判據；雙字母內部碼）")
print("=" * 88)
av = {}
av["AV1"] = bool(np.all(np.diff(A) < 0))          # 單調衰減
av["AV2"] = bool(r2 >= 0.99)                      # 純阻尼包絡已足夠
av["AV3"] = bool(best[0][0] / ell_d <= 0.02)      # ℓ_d 撞 IDCM 常數
av["AV4"] = bool(r2_2 >= 0.99)                    # 半節點固定包絡已足夠
av["AV5"] = bool(r2_2 > r2)                       # 半節點模型勝純阻尼
for k, v in av.items():
    print(f"  [{'PASS' if v else 'FAIL'}] {k}")

STRUCT_NOTE = ("幅度極大在 k=3（ℓ=991, n_int=22=44/2）與相位極小同點 ⟹ "
               "半節點同步（後驗觀測，未推導）")

print(f"""
判：
  AV1 單調衰減        : {av['AV1']}
  AV2 純阻尼包絡 R²   : {r2:.5f} ⟹ {av['AV2']}
  AV3 ℓ_d 撞 IDCM 常數: {av['AV3']}（最佳 {best[0][1]}，偏差 {100*best[0][0]/ell_d:.2f}%）
  AV4 逐點幅度比      : {av['AV4']}
""")

out = dict(
    kind="ee_amplitude_structure",
    ell_E=[int(x) for x in ELL_E],
    A_EE_muK2=[round(float(a), 6) for a in A],
    ratio_to_first=[round(float(a / A[0]), 6) for a in A],
    envelope_fit=dict(slope=slope, ell_d=ell_d, r2=r2, rms_ln=float(np.sqrt(ss_res / len(A)))),
    ell_d_candidates=[[k, round(float(v), 4), round(float(d), 4)] for d, k, v in best],
    checks={k: bool(v) for k, v in av.items()},
)
with open(os.path.join(OUT_DIR, "13_ee_amplitude.json"), "w") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("out -> data/13_ee_amplitude.json")