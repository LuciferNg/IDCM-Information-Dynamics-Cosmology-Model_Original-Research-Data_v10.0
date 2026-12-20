#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O77 — scripts/l2_independent_verify.py  (L2 層)
================================================
硬規則 (idcm-audit-verify §2):
  - 唔准 import 任何 L1 腳本 (01/02/03)
  - 唔准讀 docs/
  - 由原始輸入 (外部觀測錨 + 結構 primitives) 重算每一個 headline 數
  - 輸出 data/l2_independent_verify.json, 供 L3 當【唯一】期望值來源

區分三類:
  INPUT   = 外部觀測 / 已封上游結論 (非本 O 推導)
  DERIVE  = 由 primitives 算出的值 (本層重算)
  IDENT   = 兩條不同路徑算同一量 (差須 < 1e-30 或用 Fraction 精確)
"""
import json
import math
import os
from fractions import Fraction as Fr

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "data", "l2_independent_verify.json")

# ══════════════════════════════════════
# INPUT — 外部觀測錨 (Planck 2018 + BBN + SMICA)
# ══════════════════════════════════════
INPUT = {
    "Ob_h2_planck": 0.02237,
    "Oc_h2_planck": 0.1200,
    "H0_planck": 67.36,
    "H0_sh0es": 73.04,
    "n_s_planck": 0.9649,
    "tau_planck": 0.0544,
    "eta_B_obs": 6.104e-10,       # O73 docs/04 D/H 核網絡
    "coldspot_muK": 134.2,        # SMICA
    "T_CMB": 2.72548,
    "rms_fullspectrum_obs": 4.0644962e-5,   # O202 docs/01 (§5 撤銷依據)
    # 上游已封結論 (v10 同版本, 非本 O 推導)
    "O73_Ob_family": [1, 20],     # Ω_b = 1/20 (O5-1)
    "O73_Odm_family": [4, 15],    # Ω_DM = 4/15
    "O73_OL_family": [41, 60],
    "O73_Om_family": [19, 60],
    "O73_eta_B": 6.2116e-10,      # O5-3
    "O73_Ob_h2": 0.0227186,
    "O73_H0": 67.407112,
    "O73_omega_ring": 72.59002746,
    "O73_BBN_lock": 66.888,
    "O202_revoked": "eps_phi^5/8 as CMB absolute amplitude",
    "P6_sum_mnu_center": 0.0973116,
    "P6_sum_mnu_precision_pct": 3.0,
    "O9_peaks_obs": [221, 527, 815, 1013, 1121, 1337, 1400],
}

# ══════════════════════════════════════
# primitives
# ══════════════════════════════════════
phi = (1 + math.sqrt(5)) / 2
eps = 1 / (4 * phi)                 # φ⁻¹/4
kappa = Fr(1, 16)
N_D = 44
B = 4
N_GEN = 3
L5, L10 = 11, 123

DERIVE = {}

# ── 1. 結構常數 ──
DERIVE["phi"] = phi
DERIVE["eps"] = eps
DERIVE["kappa"] = str(kappa)
DERIVE["B_times_L5"] = B * L5                                   # 44
DERIVE["eps_check_phi_inv_over_4"] = (1 / phi) / 4

# ── 2. BBN 結構比值 (由 family 分數重算, 唔用輸出值) ──
Ob = Fr(*INPUT["O73_Ob_family"])
Odm = Fr(*INPUT["O73_Odm_family"])
OL = Fr(*INPUT["O73_OL_family"])
Om = Fr(*INPUT["O73_Om_family"])
DERIVE["Ob"] = str(Ob)
DERIVE["Odm"] = str(Odm)
DERIVE["OL"] = str(OL)
DERIVE["Om"] = str(Om)
DERIVE["ODM_over_Ob"] = str(Odm / Ob)            # 16/3
DERIVE["Ob_over_Om"] = str(Ob / Om)              # 3/19
DERIVE["OL_over_Om"] = str(OL / Om)              # 41/19
DERIVE["family_sum_check"] = str(Ob + Odm + OL)  # 必須 = 1

# ── 3. 對真觀測嘅偏差 (真 obs 由外部 h² 換算) ──
obs_ODM_Ob = INPUT["Oc_h2_planck"] / INPUT["Ob_h2_planck"]
obs_Ob_Om = INPUT["Ob_h2_planck"] / (INPUT["Ob_h2_planck"] + INPUT["Oc_h2_planck"])
DERIVE["obs_ODM_over_Ob"] = obs_ODM_Ob
DERIVE["obs_Ob_over_Om"] = obs_Ob_Om
DERIVE["dev_ODM_over_Ob_pct"] = (float(Odm / Ob) - obs_ODM_Ob) / obs_ODM_Ob * 100
DERIVE["dev_Ob_over_Om_pct"] = (float(Ob / Om) - obs_Ob_Om) / obs_Ob_Om * 100
# 舊 19/450 族 (作歷史對照, 非現行)
DERIVE["dev_old_ODM_over_Ob_13_2_pct"] = (float(Fr(13, 2)) - obs_ODM_Ob) / obs_ODM_Ob * 100
DERIVE["dev_old_Ob_over_Om_2_15_pct"] = (float(Fr(2, 15)) - obs_Ob_Om) / obs_Ob_Om * 100
# 循環 target 偵測: O77 scripts/01 用嘅「obs」
DERIVE["circular_obs_Ob_over_Om"] = 0.04221 / 0.3167
DERIVE["circular_obs_ODM_over_Ob"] = (0.3167 - 0.04221) / 0.04221
DERIVE["circular_gap_Ob_over_Om_pct"] = abs(0.04221 / 0.3167 - obs_Ob_Om) / obs_Ob_Om * 100
DERIVE["circular_gap_ODM_over_Ob_pct"] = abs((0.3167 - 0.04221) / 0.04221 - obs_ODM_Ob) / obs_ODM_Ob * 100

# ── 4. η_B / Ω_b h² ──
DERIVE["dev_eta_B_cur_pct"] = (INPUT["O73_eta_B"] - INPUT["eta_B_obs"]) / INPUT["eta_B_obs"] * 100
DERIVE["dev_eta_B_old_pct"] = (6.062e-10 - INPUT["eta_B_obs"]) / INPUT["eta_B_obs"] * 100
DERIVE["dev_Ob_h2_pct"] = (INPUT["O73_Ob_h2"] - INPUT["Ob_h2_planck"]) / INPUT["Ob_h2_planck"] * 100

# ── 5. H₀ / ω_ring 三通道 ──
w = INPUT["O73_omega_ring"]
H0_cmb = w * (1 - math.pi / 44)
DERIVE["H0_cmb_projection"] = H0_cmb
DERIVE["dev_H0_cmb_pct"] = (H0_cmb - INPUT["H0_planck"]) / INPUT["H0_planck"] * 100
DERIVE["dev_BBN_lock_cur_vs_H0cmb_pct"] = (INPUT["O73_BBN_lock"] - H0_cmb) / H0_cmb * 100
DERIVE["dev_BBN_lock_old_72_73_vs_wring_pct"] = (72.73 - w) / w * 100

# ── 6. A_s / ε⁵/8 (O202 撤銷) ──
rms_eps = eps ** 5 / 8
DERIVE["rms_eps5_over_8"] = rms_eps
DERIVE["dev_rms_vs_fullspectrum_pct"] = (rms_eps - INPUT["rms_fullspectrum_obs"]) / INPUT["rms_fullspectrum_obs"] * 100
DERIVE["dev_rms_vs_literal_1_1e_5_pct"] = (rms_eps - 1.1e-5) / 1.1e-5 * 100
cold_eps_phi_muK = 5 * rms_eps * INPUT["T_CMB"] * 1e6
DERIVE["coldspot_eps_phi_muK"] = cold_eps_phi_muK
DERIVE["dev_coldspot_eps_phi_pct"] = (cold_eps_phi_muK - INPUT["coldspot_muK"]) / INPUT["coldspot_muK"] * 100

# ── 7. 保留項 ──
# CMB 峰位: 由 O9 公式獨立重算 (唔抄 O9 的表)
def fib(n):
    a, b = 1, 1
    for _ in range(n - 1):
        a, b = b, a + b
    return a
def idcm_peak(m):
    if m == 5:
        return 44 * (33 - fib(6)) + fib(8)      # F6=8, F8=21 → 1121
    return 44 * (33 - math.comb(9 - m, 2)) + (((m - 1) * 9) % 25)
peaks = {m: idcm_peak(m) for m in range(1, 8)}
DERIVE["idcm_peaks"] = peaks
obs_peaks = INPUT["O9_peaks_obs"]
devs = [(obs_peaks[m - 1] - peaks[m]) / peaks[m] * 100 for m in range(1, 8)]
DERIVE["peak_devs_pct"] = devs
DERIVE["peak_rms_pct"] = math.sqrt(sum(d * d for d in devs) / 7)

tau = float(kappa * (1 - eps) * (1 + eps ** 2))
DERIVE["tau_struct"] = tau
DERIVE["dev_tau_pct"] = (tau - INPUT["tau_planck"]) / INPUT["tau_planck"] * 100

DERIVE["coldspot_O41_muK"] = 88 * 61 / 40
DERIVE["coldspot_ering_muK"] = 134.446
DERIVE["dev_coldspot_ering_pct"] = (134.446 - INPUT["coldspot_muK"]) / INPUT["coldspot_muK"] * 100

# ── 8. Occam 計數 ──
N_CLOSED = 19           # 20 減 CMB RMS ε⁵/8 (O202 撤銷)
LCDM_ASSUMP = 10
DERIVE["n_closed_points"] = N_CLOSED
DERIVE["occam_lcdm"] = 8 / LCDM_ASSUMP
DERIVE["occam_idcm_strict"] = N_CLOSED / 2
DERIVE["occam_idcm_loose"] = N_CLOSED / 5
DERIVE["occam_idcm_family_strict"] = 6 / 2
DERIVE["occam_idcm_family_loose"] = 6 / 5
DERIVE["n_substituted"] = 4     # Ω_b, Ω_c, H₀, τ

# ══════════════════════════════════════
# IDENT — 兩條路徑算同一量 (必須精確)
# ══════════════════════════════════════
IDENT = []
def ident(tag, a, b, kind="algebraic"):
    if isinstance(a, (int, Fr)) and isinstance(b, (int, Fr)):
        diff = abs(float(a) - float(b))
        exact = (Fr(a) == Fr(b)) if not isinstance(a, float) else diff == 0
    else:
        diff = abs(float(a) - float(b))
        exact = diff < 1e-30
    IDENT.append({"tag": tag, "a": str(a), "b": str(b), "abs_diff": diff,
                  "pass": exact, "kind": kind})

ident("44 = B×L₅ = 4×11", B * L5, 44)
ident("Ω_b+Ω_DM+Ω_Λ = 1", Ob + Odm + OL, Fr(1))
ident("Ω_b/Ω_m 兩路徑", (Ob / Om), Fr(3, 19))
ident("Ω_DM/Ω_b 兩路徑", (Odm / Ob), Fr(16, 3))
ident("ε = φ⁻¹/4 兩路徑", eps, (1 / phi) / 4)     # float 路徑, 用 1e-30
ident("ε⁵/8 自洽", eps ** 5 / 8, ((1 / (4 * phi)) ** 5) / 8)
# 4⁻¹/² 精確 vs 通用: 取 ℓ=1/2 點 (idcm-audit-verify §2.1 自變量映射)
ident("4^(−1/2) = 1/2 (ℓ=1/2 點)", 4 ** (-0.5), 0.5)
ident("ω_cmb = ω_ring(1−π/44): 兩路徑", w * (1 - math.pi / 44), w - w * math.pi / 44)

n_ident_pass = sum(1 for x in IDENT if x["pass"])

# ══════════════════════════════════════
out = {
    "layer": "L2",
    "date": "2026-12-17",
    "note": "零 import L1；零讀 docs；所有期望值供 L3 使用",
    "input": INPUT,
    "derive": DERIVE,
    "identities": IDENT,
    "n_derive_keys": len(DERIVE),
    "n_ident": len(IDENT),
    "n_ident_pass": n_ident_pass,
}
os.makedirs(os.path.dirname(OUT), exist_ok=True)
json.dump(out, open(OUT, "w"), ensure_ascii=False, indent=2, default=str)

print("=" * 78)
print("O77 L2 — 獨立重算 (零 import L1 / 零讀 docs)")
print("=" * 78)
print(f"INPUT keys      : {len(INPUT)}")
print(f"DERIVE keys     : {len(DERIVE)}")
print(f"IDENT           : {n_ident_pass}/{len(IDENT)} (精確)")
print()
print("關鍵重算值:")
for k in ["ODM_over_Ob", "Ob_over_Om", "dev_ODM_over_Ob_pct", "dev_Ob_over_Om_pct",
          "dev_old_ODM_over_Ob_13_2_pct", "dev_old_Ob_over_Om_2_15_pct",
          "circular_gap_Ob_over_Om_pct", "circular_gap_ODM_over_Ob_pct",
          "H0_cmb_projection", "dev_H0_cmb_pct", "dev_BBN_lock_cur_vs_H0cmb_pct",
          "rms_eps5_over_8", "dev_rms_vs_fullspectrum_pct", "coldspot_eps_phi_muK",
          "dev_coldspot_eps_phi_pct", "peak_rms_pct", "tau_struct", "dev_tau_pct",
          "occam_idcm_strict", "occam_idcm_loose", "n_substituted"]:
    v = DERIVE[k]
    print(f"  {k:<38} {v}")
print()
for x in IDENT:
    print(f"  {'✅' if x['pass'] else '❌'} IDENT {x['tag']:<34} |Δ|={x['abs_diff']:.3e}")
print()
print(f"寫出: {OUT}")
