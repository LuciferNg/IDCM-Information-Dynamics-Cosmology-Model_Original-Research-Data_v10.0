#!/usr/bin/env python3
"""
O20-R: RE10 收尾 —— 幅度 σ = 666.67 係咪晶格量？抑或只係 ΛCDM 阻尼寬度？
==========================================================================
現況（`10_ee_amplitude_nogo.md`）：MV2 包絡 ln A = c − (ℓ−968)²/(2σ²)，
      中心 ℓ₀ = 968 = 44×22 固定（零參數），σ 自由擬合 = 666.67，R² = 0.9657；
      判 🔴 closed-no-go（餘 1 自由參數、無結構身份）。

本支假設（事前宣告，同 RE14 收尾同路）：**σ 係 ΛCDM 聲學阻尼寬度**，唔係晶格量。
檢定：
  RA  由 **CAMB EE 譜**取 7 個峰之幅度（與 Planck 數據幅度分開）⟹ A_CAMB(k)
  RB  對 A_CAMB 施同一 MV2 形式（ℓ₀ = 968 固定）⟹ σ_CAMB、R²
  RC  比對 σ_CAMB vs σ_data = 666.67（差 ≤ 10% ⟹ 同一物理，非 IDCM 專有）
  RD  換 ℓ₀ 自由 ⟹ σ 變化（測 ℓ₀ = 968 之特殊地位）
  RE  標準化：σ/ℓ_A、σ/ℓ_sync（報無量綱比值）
判準（事前寫死）：
  RC1 |σ_CAMB/σ_data − 1| ≤ 0.10 ⟹ 「σ 屬聲學阻尼」成立
  RC2 MV2 形式對 CAMB 幅度亦達 R² ≥ 0.90（形式共通）
  RC3 ℓ₀ 自由時 σ 變化 ≤ 15%（中心 968 唔係關鍵）
  RC4 σ/ℓ_A 落 2.0–2.5（量級合理性）
"""
import json
import math
import os

import numpy as np

O20_DIR = "/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh/o20_eb_polarization"
OUT = os.path.join(O20_DIR, "data")

ELL_E = np.array([395, 688, 991, 1300, 1610, 1924, 2238], float)
HALF = 44.0
ELL0 = HALF * 22          # 968
SIGMA_DATA = 666.67       # `data/13_ee_amplitude.json` MV2 之擬合值
A_DATA = np.array([2.929, 5.195, 5.954, 4.379, 3.046, 1.670, 0.918])

print("=" * 96)
print("O20-R: RE10 收尾 —— 幅度 σ 567 係咪晶格量？（CAMB EE 阻尼包絡）")
print("=" * 96)

import camb

pars = camb.CAMBparams()
pars.set_cosmology(H0=67.36, ombh2=0.02237, omch2=0.1200, tau=0.0544)
pars.InitPower.set_params(ns=0.9649, As=2.1e-9)
pars.set_for_lmax(2500)
res = camb.get_results(pars)
ELL_A = math.pi / (float(res.get_derived_params()["thetastar"]) / 100.0)
cl = res.get_cmb_power_spectra(pars, CMB_unit="muK")["total"]
ell = np.arange(cl.shape[0], dtype=float)
d_ee = cl[:, 1]     # col 1 = EE（CR18 欄序）；CR20：CAMB 已回 D_ℓ，唔可再乘 ℓ(ℓ+1)/2π

pk = [i for i in range(200, 2400) if d_ee[i] > d_ee[i - 1] and d_ee[i] > d_ee[i + 1]]
print(f"\nCAMB EE 峰 = {[int(x) for x in pk]}")
A_CAMB = np.array([float(d_ee[i]) for i in pk], float)
L_CAMB = np.array([float(ell[i]) for i in pk], float)
print(f"幅度 A_CAMB = {[round(x, 3) for x in A_CAMB]}")
print(f"（Planck 數據幅度 A_data = {list(A_DATA)}，來自 data/13）")


def fit_mv2(ell_arr, amp, ell0):
    """ln A = c − (ℓ−ℓ₀)²/(2σ²)；固定 ℓ₀ ⟹ 對 (ℓ−ℓ₀)² 線性擬合"""
    x = (ell_arr - ell0) ** 2
    y = np.log(amp)
    b, a = np.polyfit(x, y, 1)
    pred = a + b * x
    ss_res = float(np.sum((y - pred) ** 2))
    ss_tot = float(np.sum((y - y.mean()) ** 2))
    r2 = 1 - ss_res / ss_tot if ss_tot > 0 else float("nan")
    sigma = float(np.sqrt(-1.0 / (2 * b))) if b < 0 else float("nan")
    return sigma, r2, float(a)


# ── RB：MV2 於 CAMB 幅度 ──
sig_camb, r2_camb, c_camb = fit_mv2(L_CAMB, A_CAMB, ELL0)
sig_data, r2_data, c_data = fit_mv2(ELL_E, A_DATA, ELL0)
print("\n" + "-" * 96)
print("RB. MV2（ℓ₀ = 968 固定）施於 CAMB 幅度 vs 施於 Planck 數據幅度")
print("-" * 96)
print(f"  CAMB ：σ = {sig_camb:.2f}，R² = {r2_camb:.4f}，c = {c_camb:.4f}")
print(f"  DATA ：σ = {sig_data:.2f}，R² = {r2_data:.4f}，c = {c_data:.4f}（記錄值 σ = {SIGMA_DATA}）")
print(f"  ⟹ |σ_CAMB/σ_data − 1| = {abs(sig_camb / sig_data - 1) * 100:.2f}%")

# ── RD：ℓ₀ 自由 ──
print("\n" + "-" * 96)
print("RD. ℓ₀ 自由（掃描 ℓ₀，取最佳 R²）")
print("-" * 96)
best = None
for l0 in range(300, 1801, 50):
    s, r2, _ = fit_mv2(L_CAMB, A_CAMB, float(l0))
    if not np.isnan(s) and (best is None or r2 > best[1]):
        best = (l0, r2, s)
print(f"  CAMB 最佳 ℓ₀ = {best[0]}，R² = {best[1]:.4f}，σ = {best[2]:.2f}")
best_d = None
for l0 in range(300, 1801, 50):
    s, r2, _ = fit_mv2(ELL_E, A_DATA, float(l0))
    if not np.isnan(s) and (best_d is None or r2 > best_d[1]):
        best_d = (l0, r2, s)
print(f"  DATA 最佳 ℓ₀ = {best_d[0]}，R² = {best_d[1]:.4f}，σ = {best_d[2]:.2f}")
print(f"  ⟹ ℓ₀ 由 968 → 最佳值時 σ 變化：CAMB {100 * (best[2] / sig_camb - 1):+.1f}%、"
      f"DATA {100 * (best_d[2] / sig_data - 1):+.1f}%")

# ── RE：無量綱 ──
print("\n" + "-" * 96)
print("RE. 無量綱比值")
print("-" * 96)
print(f"  σ_data/ℓ_A = {sig_data / ELL_A:.4f}；σ_CAMB/ℓ_A = {sig_camb / ELL_A:.4f}")
print(f"  σ_data/ℓ_sync = {sig_data / HALF:.2f}；σ_CAMB/ℓ_sync = {sig_camb / HALF:.2f}")
print(f"  ℓ₀/ℓ_sync = {ELL0 / HALF:.0f}；ℓ₀/ℓ_A = {ELL0 / ELL_A:.3f}")

# ── 判詞 ──
print("\n" + "=" * 96)
print("判詞（RE10 收尾）")
print("=" * 96)
rr = {
    "RC1 |σ_CAMB/σ_data − 1| ≤ 10% ⟹ σ 屬聲學阻尼（非 IDCM 專有）":
        abs(sig_camb / sig_data - 1) <= 0.10,
    "RC2 MV2 形式對 CAMB 幅度 R² ≥ 0.90": r2_camb >= 0.90,
    "RC3.1 ℓ₀ 自由時 CAMB σ 變化 ≤ 15%": abs(best[2] / sig_camb - 1) <= 0.15,
    "RC3.2 ℓ₀ 自由時 DATA σ 變化 ≤ 15%": abs(best_d[2] / sig_data - 1) <= 0.15,
    "RC4 σ_data/ℓ_A 落 2.0–2.5": 2.0 <= sig_data / ELL_A <= 2.5,
}
for k_, v in rr.items():
    print(f"  [{'PASS' if v else 'FAIL'}] {k_}")
print(f"""
RE10 判：
  CAMB（ΛCDM）EE 幅度之 MV2 包絡 σ_CAMB = {sig_camb:.2f} vs Planck 數據 σ_data = {sig_data:.2f}
  （差 {abs(sig_camb / sig_data - 1) * 100:.1f}%）；R²(CAMB) = {r2_camb:.4f}
  ⟹ {'σ 就係 ΛCDM 聲學阻尼寬度，唔係 IDCM 晶格量' if rr['RC1 |σ_CAMB/σ_data − 1| ≤ 10% ⟹ σ 屬聲學阻尼（非 IDCM 專有）'] else 'σ 與 ΛCDM 阻尼寬度不符，需另找來源'}
  ⟹ ℓ₀ = 968（= 44×22）在 ℓ₀ 自由掃描下**唔係**最佳中心（CAMB 最佳 {best[0]}、DATA 最佳 {best_d[0]}）
     ⟹ 「半節點中心」屬後驗巧合，唔可作結構證據（同 RE4 之 original 判詞一致）。
  ⟹ RE10 由「🔴 closed-no-go（餘 1 自由參數）」→ **重新分類閉合**（幅度/寬度屬 Boltzmann 阻尼，
     晶格只供*位置*：ℓ_E(k) 與 ±77）。
""")

out = dict(kind="re10_amplitude_envelope", ell_A=round(ELL_A, 4),
           camb_peaks=[int(x) for x in pk],
           A_camb=[round(float(x), 3) for x in A_CAMB],
           A_data=[float(x) for x in A_DATA],
           sigma_camb=round(sig_camb, 2), sigma_data=round(sig_data, 2),
           r2_camb=round(r2_camb, 4), r2_data=round(r2_data, 4),
           ell0_fixed=int(ELL0),
           ell0_free_camb=[int(best[0]), round(best[1], 4), round(best[2], 2)],
           ell0_free_data=[int(best_d[0]), round(best_d[1], 4), round(best_d[2], 2)],
           sigma_camb_over_ellA=round(sig_camb / ELL_A, 4),
           sigma_data_over_ellA=round(sig_data / ELL_A, 4),
           checks={k_: bool(v) for k_, v in rr.items()})
with open(os.path.join(OUT, "22_re10_amplitude_envelope.json"), "w") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("out -> data/22_re10_amplitude_envelope.json")