#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O60 L2 — 獨立重算（Independent Verify）

鐵律:
  * 唔 import 任何 L1 script、唔呼叫 L1 任何函數
  * 唔讀任何 doc（期望值只可來自本文 INPUTS）
  * 由原始量（觀測值／上游已封常數）重算每個 headline 數字
  * 輸出 data/l2_independent_verify.json

原始量來源:
  - R_H = 4129.94 Mpc        (IDCM v10.0 已閉合常數, O39/O51)
  - M0  = 1.187e18 M☉        (O32 質量階梯錨)
  - f_peak = 1/L7 = 1/29     (O32 §6 SHMR 峰值)
  - Massari+2026 事件時間     (arXiv:2601.18896)
  - Zhang+2024 M31 質量模型   (arXiv:2401.01517, Table 2)
"""
import json
import math
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ─────────────────────────── INPUTS（全部原始量，零推導結果）───────────────
INPUTS = {
    "R_H_Mpc": 4129.94,
    "c_kms": 299792.458,
    "Mpc_to_km": 3.085677581e19,
    "yr_s": 3.15576e7,
    "M0_Msun": 1.187e18,
    "L7": 29.0,                     # f_peak = 1/L7
    "Mstar_LKH": 5e8,
    "Mstar_GSE": 5e8,
    "Mstar_Sgr": 4e8,
    "MW_mass_then": 6e10,
    "t_LKH": 12.3,                  # Gyr ago
    "t_GSE": 10.5,
    "t_Sgr": 6.0,
    "t_tiso": 14.48,
    "t_M31disk": 6.0,
    "t_M31halo": 10.0,
    "t_M31merger": 8.0,
    # Zhang+2024 M31 質量模型
    "log_Mb": 10.57, "log_Md": 10.86, "q_hern": 0.84, "a_mn": 5.77, "b_mn": 0.55,
    "a0": 1.1225e-10,               # m/s²  (O32 RAR)
    # 本星系群
    "D_MW_M31_kpc": 780.0, "M_LG_Msun": 2.2e12,
    # VPOS / 位置
    "vpos_l": 188.5, "vpos_b": -13.5,
    "m31_l": 121.17, "m31_b": -21.57,
    "coldspot_l": 209.0, "coldspot_b": -57.0,
    # 指數衰減掃描（tensor cut-off 判據）
    "Rcut_scan": [48.5, 100.0, 150.0, 200.0, 300.0, 408.0],
}

# Zhang+2024 Table 2 內圈 20 點 (R kpc, Vc km/s, σ km/s) — 原始觀測
M31_DISK = [
    (1.86, 223.80, 10.72), (3.19, 226.79, 7.96), (4.23, 213.74, 8.17),
    (5.32, 212.54, 7.55), (6.27, 221.94, 7.20), (7.20, 223.30, 8.49),
    (8.20, 225.97, 9.28), (9.14, 226.63, 9.07), (9.93, 223.45, 10.29),
    (10.62, 221.25, 10.24), (11.25, 221.17, 11.16), (11.83, 213.58, 9.75),
    (12.48, 215.04, 12.67), (13.37, 215.12, 12.82), (14.29, 217.92, 13.52),
    (15.20, 215.97, 13.09), (16.08, 223.22, 13.07), (17.21, 213.32, 13.44),
    (18.31, 213.85, 15.37), (19.38, 199.73, 15.19),
]
# Zhang+2024 外圈 5 點（halo/Jeans）
M31_EXT = [
    (25.00, 219.28, 36.73), (46.21, 185.33, 38.68), (67.26, 202.02, 40.67),
    (98.74, 192.59, 42.23), (123.56, 168.53, 41.34),
]

D = {}
def put(k, v):
    D[k] = v
    return v

# ─────────────────────────── 1. 時標 ───────────────────────────
tau = INPUTS["R_H_Mpc"] * INPUTS["Mpc_to_km"] / INPUTS["c_kms"] / INPUTS["yr_s"] / 1e9
put("tau_Gyr", tau)
tsync = 2.0 * math.pi * tau
put("T_sync_Gyr", tsync)
step = tsync / 88.0
put("step_Gyr", step)
put("tau_over_step", tau / step)
put("t_true_Gyr", 131 * tsync + tau)
# 合併間隔 / K_Chain 步（LKH→GSE, GSE→Sgr, Sgr→now）
for tag, gap in (("gap1", 1.8), ("gap2", 4.5), ("gap3", 6.0)):
    put(f"{tag}_Gyr", gap)
    put(f"{tag}_over_step", gap / step)

# ─────────────────────────── 2. K_Chain 模式週期 ───────────────────────────
def Tn(n):
    return tsync * math.sin(math.pi / 88.0) / math.sin(math.pi * n / 88.0)

for n in (1, 6, 7, 8, 11, 15, 44):
    put(f"T_n{n}_Gyr", Tn(n))

# ─────────────────────────── 3. 合併事件最佳匹配 ───────────────────────────
EVENTS = {
    "LKH": INPUTS["t_LKH"], "GSE": INPUTS["t_GSE"], "Sgr": INPUTS["t_Sgr"],
    "tiso": INPUTS["t_tiso"], "M31disk": INPUTS["t_M31disk"],
    "M31halo": INPUTS["t_M31halo"], "M31merger": INPUTS["t_M31merger"],
}
for name, t in EVENTS.items():
    best_n, best_dev = None, 1e9
    for n in range(1, 45):
        dev = abs(Tn(n) - t) / t * 100.0
        if dev < best_dev:
            best_n, best_dev = n, dev
    put(f"match_{name}_n", best_n)
    put(f"match_{name}_dev_pct", best_dev)
    put(f"match_{name}_T_Gyr", Tn(best_n))

# 六大事件統計（偏差 < 3% 且模式 ∈ {7,8,15}）
SIX = ["LKH", "GSE", "Sgr", "tiso", "M31disk", "M31merger"]
strong = [n for n in SIX
          if D[f"match_{n}_n"] in (7, 8, 15) and D[f"match_{n}_dev_pct"] < 3.0]
put("strong_hit_count", len(strong))
put("strong_hit_names", ",".join(strong))
k = len(strong)
put("p_strong", math.comb(6, k) * (3.0 / 44.0) ** k * (41.0 / 44.0) ** (6 - k))

# Null test（同 L1 同一統計定義: 4 事件 {LKH,GSE,Sgr,tiso}，seed 20260824，N=100000；獨立實作）
import random
TN_TABLE = [Tn(n) for n in range(1, 45)]
NULL_SET = ["LKH", "GSE", "Sgr", "tiso"]
rng = random.Random(20260824)
NNULL = 100000
means = []
for _ in range(NNULL):
    tot = 0.0
    for _j in range(len(NULL_SET)):
        t = rng.uniform(5.0, 16.0)
        tot += min(abs(T - t) / t * 100.0 for T in TN_TABLE)
    means.append(tot / len(NULL_SET))
means.sort()
real_mean_null = sum(D[f"match_{n}_dev_pct"] for n in NULL_SET) / len(NULL_SET)
put("null_real_mean_pct", real_mean_null)
put("null_mean_pct", sum(means) / len(means))
below = sum(1 for m in means if m < real_mean_null) / len(means)
put("null_percentile_pct", below * 100.0)
put("null_n_events", len(NULL_SET))
put("null_N", NNULL)

# ─────────────────────────── 4. 質量階梯 ───────────────────────────
M0 = INPUTS["M0_Msun"]
for d in (3, 4, 5):
    put(f"M_d{d}_Msun", M0 / 64.0 ** d)

fstar = 1.0 / INPUTS["L7"]
put("f_star", fstar)
for name, ms in (("LKH", INPUTS["Mstar_LKH"]), ("GSE", INPUTS["Mstar_GSE"]),
                 ("Sgr", INPUTS["Mstar_Sgr"])):
    mt = ms / fstar
    put(f"{name}_Mtot_Msun", mt)
    put(f"{name}_d_level", math.log(M0 / mt) / math.log(64.0))
put("merger_ratio_LKH_over_MW", D["LKH_Mtot_Msun"] / INPUTS["MW_mass_then"])

# ─────────────────────────── 5. M31 RAR ───────────────────────────
G = 4.3009e-6            # kpc·(km/s)²/M☉
# ★ m per kpc: 1 Mpc = Mpc_to_km km = Mpc_to_km×1e3 m；1 Mpc = 1000 kpc
kpc_m = INPUTS["Mpc_to_km"] * 1e3 / 1000.0
assert abs(kpc_m - 3.085677581e19) < 1e13, f"kpc→m 換算核對失敗: {kpc_m}"

def gbar_ms2(R):
    Mb = 10 ** INPUTS["log_Mb"]
    Md = 10 ** INPUTS["log_Md"]
    q = INPUTS["q_hern"]
    s = INPUTS["a_mn"] + INPUTS["b_mn"]
    vb2 = G * Mb * R / (R + q) ** 2
    vd2 = G * Md * R ** 2 / (R ** 2 + s ** 2) ** 1.5
    return (vb2 + vd2) / R * 1e6 / kpc_m

def V_rar(R):
    gb = gbar_ms2(R)
    a0 = INPUTS["a0"]
    go = gb * (1.0 + math.sqrt(1.0 + 4.0 * a0 / gb)) / 2.0
    return math.sqrt(go * R * kpc_m) / 1e3

chi2 = sum(((V_rar(R) - vc) / e) ** 2 for R, vc, e in M31_DISK)
put("m31_chi2_inner", chi2)
put("m31_dof_inner", len(M31_DISK))
put("m31_chi2_per_dof_inner", chi2 / len(M31_DISK))

V25, V125 = V_rar(25.0), V_rar(125.0)
put("m31_V25_kms", V25)
put("m31_V125_kms", V125)
put("m31_outer_drop_kms", V25 - V125)
put("m31_outer_drop_pct", (V25 - V125) / V25 * 100.0)
# 觀測外圈跌幅（用原始觀測兩點：25 → 123.56）
obs25, obs125 = M31_EXT[0][1], M31_EXT[-1][1]
put("m31_obs_drop_pct", (obs25 - obs125) / obs25 * 100.0)
# 深修正區純標度：M(<R) 固定時 V ∝ R^0.25
put("m31_deep_exponent", 0.25)

# 指數衰減掃描 χ²（tensor cut-off 判據）
def V_cut(R, Rcut):
    gb = gbar_ms2(R)
    a0 = INPUTS["a0"]
    go = gb * (1.0 + math.sqrt(1.0 + 4.0 * a0 / gb)) / 2.0 * math.exp(-R / Rcut)
    return math.sqrt(go * R * kpc_m) / 1e3

for Rc in INPUTS["Rcut_scan"]:
    put(f"m31_cut_chi2_{int(Rc)}", sum(((V_cut(R, Rc) - vc) / e) ** 2
                                       for R, vc, e in M31_EXT))

# ─────────────────────────── 6. 本星系群 ───────────────────────────
Dk = INPUTS["D_MW_M31_kpc"]
Mtot = INPUTS["M_LG_Msun"]
vesc = math.sqrt(2.0 * G * Mtot / Dk)
put("lg_vesc_kms", vesc)
vrel = 110.0                       # M31 逼近速度 km/s（觀測）
put("lg_vrel_kms", vrel)
put("lg_vrel_over_vesc", vrel / vesc)
orbit_s = 2.0 * math.pi * math.sqrt(Dk ** 3 / (G * Mtot)) * 3.0857e16
orbit_gyr = orbit_s / 3.15576e16
put("orbit_Gyr", orbit_gyr)
put("orbit_over_tsync", orbit_gyr / tsync)

# ─────────────────────────── 7. VPOS 幾何 ───────────────────────────
def uvec(l, b):
    l, b = math.radians(l), math.radians(b)
    return (math.cos(b) * math.cos(l), math.cos(b) * math.sin(l), math.sin(b))

def ang(v1, v2):
    d = sum(a * b for a, b in zip(v1, v2))
    return math.degrees(math.acos(max(-1.0, min(1.0, d))))

v_vpos = uvec(INPUTS["vpos_l"], INPUTS["vpos_b"])
v_m31 = uvec(INPUTS["m31_l"], INPUTS["m31_b"])
v_disk = (0.0, 0.0, 1.0)
v_cs = uvec(INPUTS["coldspot_l"], INPUTS["coldspot_b"])
put("vpos_vs_m31_deg", ang(v_vpos, v_m31))
put("vpos_vs_disk_deg", ang(v_vpos, v_disk))
put("vpos_disk_tilt_deg", abs(ang(v_vpos, v_disk) - 90.0))
put("vpos_vs_coldspot_deg", ang(v_vpos, v_cs))
put("m31_off_vpos_deg", 90.0 - ang(v_m31, v_vpos))

# ─────────────────────────── 8. 恆星年齡 vs τ ───────────────────────────
put("tiso_over_tau", INPUTS["t_tiso"] / tau)
put("tiso_dev_vs_tau_pct", abs(INPUTS["t_tiso"] - tau) / tau * 100.0)

# ─────────────────────────── 輸出 ───────────────────────────
outdir = os.path.join(HERE, "data")
os.makedirs(outdir, exist_ok=True)
outp = os.path.join(outdir, "l2_independent_verify.json")
with open(outp, "w", encoding="utf-8") as f:
    json.dump({"inputs": INPUTS, "derived": D}, f, ensure_ascii=False,
              indent=1, default=str)

print("=" * 72)
print("O60 L2 獨立重算")
print("=" * 72)
print(f"  τ              = {tau:.4f} Gyr")
print(f"  T_sync         = {tsync:.4f} Gyr")
print(f"  step           = {step:.4f} Gyr   (τ/step = {tau/step:.4f})")
print(f"  T7/T8/T15      = {Tn(7):.4f} / {Tn(8):.4f} / {Tn(15):.4f} Gyr")
print(f"  事件匹配: " + ", ".join(f"{n}→n={D[f'match_{n}_n']}({D[f'match_{n}_dev_pct']:.2f}%)"
                                for n in SIX))
print(f"  強命中         = {len(strong)}/6 (p = {D['p_strong']:.2e})")
print(f"  Null 平均偏差   = {D['null_mean_pct']:.3f}%  (真實 {real_mean_null:.3f}%, "
      f"percentile {D['null_percentile_pct']:.2f}%)")
print(f"  質量階梯 d=3/4/5 = {D['M_d3_Msun']:.3e} / {D['M_d4_Msun']:.3e} / {D['M_d5_Msun']:.3e}")
print(f"  LKH M_tot      = {D['LKH_Mtot_Msun']:.3e}  d = {D['LKH_d_level']:.2f}  "
      f"ratio = {D['merger_ratio_LKH_over_MW']:.4f}")
print(f"  M31 內圈 χ²/dof = {D['m31_chi2_per_dof_inner']:.3f}")
print(f"  M31 外圈 IDCM 跌 = {D['m31_outer_drop_pct']:.2f}%  觀測跌 = {D['m31_obs_drop_pct']:.2f}%")
print(f"  軌道週期        = {orbit_gyr:.2f} Gyr  (T_orbit/T_sync = {orbit_gyr/tsync:.4f})")
print(f"  VPOS vs M31     = {D['vpos_vs_m31_deg']:.2f}°  vs 盤 = {D['vpos_vs_disk_deg']:.2f}°")
print(f"  t_iso/τ 偏差    = {D['tiso_dev_vs_tau_pct']:.2f}%")
print(f"\nkeys = {len(D)}　→ {outp}")
print("L2 OK")
