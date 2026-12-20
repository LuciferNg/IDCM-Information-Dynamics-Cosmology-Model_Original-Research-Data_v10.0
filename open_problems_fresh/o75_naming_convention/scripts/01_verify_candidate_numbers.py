#!/usr/bin/env python3
"""O75 — 命名候選數字核實 (candidate-numbers verification)

本支係 O75 命名候選表所有引用數字嘅唯一產者。
全部現算 (mpmath dps=60 + sympy 精確)，唔抄任何上游數字。

產物: data/01_verify_candidate_numbers.json
log : data/log_01.txt (自寫)
"""
import json
import os
import sys
from itertools import product

import mpmath as mp
import sympy as sp

mp.mp.dps = 60

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
os.makedirs(DATA, exist_ok=True)

checks = []
lines = []


def ck(name, cond, detail=""):
    ok = bool(cond)
    checks.append({"name": name, "ok": ok, "detail": detail})
    lines.append(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" — {detail}" if detail else ""))
    return ok


def note(s):
    lines.append(s)


# ---------------------------------------------------------------- 精確結構常數
phi = (1 + sp.sqrt(5)) / 2
phi_m = 1 / phi                      # φ⁻¹ = φ−1
phi4_m1 = phi**4 - 1                 # φ⁴−1 = 3φ+1
N_d = 44
B = 4                                # L₃ = φ³−φ⁻³
L0, L5, L10 = 2, 11, 123             # Lucas
F5, F7 = 5, 13                       # Fibonacci

note("=" * 78)
note("O75 — 命名候選數字核實 (mpmath dps=60, sympy 精確)")
note("=" * 78)

# 恆等式先核
ck("φ⁴−1 = 3φ+1 (恆等式)", sp.simplify(phi4_m1 - (3 * phi + 1)) == 0,
   f"φ⁴−1 = {mp.nstr(mp.mpf(str(sp.N(phi4_m1, 50))), 20)}")
ck("φ² = φ+1", sp.simplify(phi**2 - phi - 1) == 0)
ck("φ⁻¹ = φ−1", sp.simplify(phi_m - (phi - 1)) == 0)
ck("B = φ³−φ⁻³ = 4", sp.simplify(phi**3 - phi**-3 - B) == 0)
ck("N_d = B·L₅ = 44", B * L5 == N_d, f"{B}×{L5} = {B*L5}")
ck("N_d + B² = Π₆₀ = 60", N_d + B**2 == 60, f"{N_d}+{B**2} = {N_d+B**2}")

# ---------------------------------------------------------------- 能量配分候選
# f_unprojected: O33/O34 結構值 4/(φ⁴−1)，同 61.5/Σγ⟨88⟩ 嘅關係
f_unproj_exact = sp.Rational(4, 1) / phi4_m1
f_unproj = mp.mpf(str(sp.N(f_unproj_exact, 50)))

# 61.5 = 44×123/88 = N_d·L₁₀/N⟨88⟩
w2 = sp.Rational(N_d * L10, 88)          # = 61.5
Sigma_gamma_88 = 90                      # Σγ⟨88⟩
f_unproj_90 = sp.Rational(w2) / Sigma_gamma_88

note("")
note("--- 能量配分 f_unprojected ---")
ck("61.5 = N_d·L₁₀/N⟨88⟩ = 44×123/88", w2 == sp.Rational(123, 2),
   f"w2 = {sp.nsimplify(w2)} = {float(w2)}")
note(f"  4/(φ⁴−1)        = {mp.nstr(f_unproj, 20)}")
note(f"  61.5/Σγ⟨88⟩     = {mp.nstr(mp.mpf(str(sp.N(f_unproj_90, 50))), 20)}")
dev_90_vs_phi = abs(mp.mpf(str(sp.N(f_unproj_90, 50))) - f_unproj) / f_unproj * 100
note(f"  兩者差          = {mp.nstr(dev_90_vs_phi, 8)} %  (⚠️ 唔係恆等, 兩個唔同結構路徑)")

# 文檔寫 0.683282 → 對應 4/(φ⁴−1)
ck("f_unprojected(文檔 0.683282) = 4/(φ⁴−1)",
   abs(f_unproj - mp.mpf("0.683282")) < mp.mpf("5e-7"),
   f"現算 {mp.nstr(f_unproj, 12)} vs 文檔 0.683282")
ck("4/(φ⁴−1) 同 61.5/90 差異 < 1e-4 (可接受為同一結構量嘅兩個近似)",
   dev_90_vs_phi < mp.mpf("1e-2"),
   f"dev = {mp.nstr(dev_90_vs_phi, 6)}% — 文檔必須標明用邊條式")

f_matter = 1 - f_unproj
note(f"  f_matter = 1−f_unprojected = {mp.nstr(f_matter, 20)}")
ck("f_matter(文檔 0.316718) = 1−4/(φ⁴−1)",
   abs(f_matter - mp.mpf("0.316718")) < mp.mpf("5e-7"),
   f"現算 {mp.nstr(f_matter, 12)}")

# f_baryon = 2φ⁻¹/(5(φ⁴−1))
f_baryon_exact = 2 * phi_m / (F5 * phi4_m1)
f_baryon = mp.mpf(str(sp.N(f_baryon_exact, 50)))
note(f"  f_baryon = 2φ⁻¹/(F₅(φ⁴−1)) = {mp.nstr(f_baryon, 20)}")
ck("f_baryon(文檔 0.042229) = 2φ⁻¹/(5(φ⁴−1))",
   abs(f_baryon - mp.mpf("0.042229")) < mp.mpf("5e-7"),
   f"現算 {mp.nstr(f_baryon, 12)}")

# f_dm = (13/2)·f_baryon
f_dm = sp.Rational(F7, L0) * f_baryon_exact
f_dm_v = mp.mpf(str(sp.N(f_dm, 50)))
note(f"  f_dm = (F₇/L₀)·f_baryon = {mp.nstr(f_dm_v, 20)}")
ck("f_dm(文檔 0.274489) = (13/2)f_baryon",
   abs(f_dm_v - mp.mpf("0.274489")) < mp.mpf("5e-7"),
   f"現算 {mp.nstr(f_dm_v, 12)}")

# f_matter 自洽: f_baryon + f_dm 應等於 f_matter
ck("f_baryon + f_dm = f_matter", abs(f_baryon + f_dm_v - f_matter) < mp.mpf("1e-15"),
   f"{mp.nstr(f_baryon+f_dm_v, 15)} vs {mp.nstr(f_matter, 15)}")

# ---------------------------------------------------------------- 結構比
r_bm = f_baryon_exact / (1 - f_unproj_exact)
r_dmb = f_dm / f_baryon_exact
r_um = f_unproj_exact / (1 - f_unproj_exact)

note("")
note("--- 結構比 ---")
ck("f_baryon/f_matter = 2/15 = 2/(3F₅)", sp.simplify(r_bm - sp.Rational(2, 15)) == 0,
   f"現算 {mp.nstr(mp.mpf(str(sp.N(r_bm, 40))), 15)}")
ck("f_dm/f_baryon = 13/2 = F₇/L₀", sp.simplify(r_dmb - sp.Rational(13, 2)) == 0,
   f"現算 {mp.nstr(mp.mpf(str(sp.N(r_dmb, 40))), 15)}")
ck("f_unprojected/f_matter = 4φ/3", sp.simplify(r_um - 4 * phi / 3) == 0,
   f"現算 {mp.nstr(mp.mpf(str(sp.N(r_um, 40))), 15)}")
ck("f_unprojected/f_matter = 4φ/3 文檔值 2.157379 (舊值 2.15734 截斷錯已修正)",
   abs(mp.mpf(str(sp.N(r_um, 40))) - mp.mpf("2.157379")) < mp.mpf("5e-7"),
   f"{mp.nstr(mp.mpf(str(sp.N(r_um, 40))), 10)}")
ck("r_bm 文檔值 0.13333", abs(mp.mpf(str(sp.N(r_bm, 40))) - mp.mpf("0.13333")) < mp.mpf("5e-6"))

# ---------------------------------------------------------------- 世界環幾何
note("")
note("--- 世界環幾何 (ω_ring 家族) ---")
omega_ring = mp.mpf("72.59")          # (km/s)/Mpc — BBN 鎖定值 (O73 docs/04: 72.73, dev 0.19%)
c_kms = mp.mpf("299792.458")
Mpc_km = mp.mpf("3.085677581e19")
Gyr_s = mp.mpf("3.15576e16")

R_world_Mpc = c_kms / omega_ring * mp.mpf("1e6") / mp.mpf("1e6")  # km/s / ((km/s)/Mpc) = Mpc
# 直接: omega_ring 單位 (km/s)/Mpc ⟹ R = c/ω 以 Mpc 為單位
R_world_Mpc = c_kms / omega_ring
note(f"  R_world = c/ω_ring = {mp.nstr(R_world_Mpc, 12)} Mpc")
ck("R_world 文檔值 4129.94 Mpc", abs(R_world_Mpc - mp.mpf("4129.94")) < mp.mpf("0.05"),
   f"{mp.nstr(R_world_Mpc, 10)}")

# 角頻率: (km/s)/Mpc → s⁻¹ = 除 3.085677581e19 (km 單位 cancel)
omega_si = omega_ring / Mpc_km          # s⁻¹
T_ring_s = 2 * mp.pi / omega_si
T_ring_Gyr = T_ring_s / Gyr_s
note(f"  ω_ring = {mp.nstr(omega_si, 10)} rad/s; T_ring = {mp.nstr(T_ring_Gyr, 10)} Gyr")
ck("T_ring × ω_ring = 2π (角頻率身份)", abs(T_ring_s * omega_si - 2 * mp.pi) < mp.mpf("1e-20"))
ck("T_ring 文檔值 84.63 Gyr", abs(T_ring_Gyr - mp.mpf("84.63")) < mp.mpf("0.02"),
   f"{mp.nstr(T_ring_Gyr, 8)}")

L_ring = 2 * mp.pi * R_world_Mpc
lam_sync = L_ring / 88
note(f"  L_ring = {mp.nstr(L_ring, 12)} Mpc; λ_sync = L_ring/88 = {mp.nstr(lam_sync, 12)} Mpc")
ck("λ_sync 文檔值 294.88 Mpc", abs(lam_sync - mp.mpf("294.88")) < mp.mpf("0.02"),
   f"{mp.nstr(lam_sync, 8)}")
ck("λ_sync/R_world = π/44 (恆等)",
   abs(lam_sync / R_world_Mpc - mp.pi / 44) < mp.mpf("1e-25"),
   f"{mp.nstr(lam_sync/R_world_Mpc, 15)} vs π/44 = {mp.nstr(mp.pi/44, 15)}")

# ---------------------------------------------------------------- CMB 投影 ω_cmb
note("")
note("--- CMB 投影 ω_cmb (O73 docs/05) ---")
proj_factor = 1 - mp.pi / 44
omega_cmb = omega_ring * proj_factor
note(f"  1−π/44 = {mp.nstr(proj_factor, 15)}")
note(f"  ω_cmb = ω_ring(1−π/44) = {mp.nstr(omega_cmb, 12)} (km/s)/Mpc")
ck("ω_cmb 文檔值 67.407", abs(omega_cmb - mp.mpf("67.407")) < mp.mpf("0.005"),
   f"{mp.nstr(omega_cmb, 8)}")
ck("Planck 67.36 dev < 0.1%",
   abs(omega_cmb - mp.mpf("67.36")) / mp.mpf("67.36") * 100 < mp.mpf("0.1"),
   f"dev = {mp.nstr(abs(omega_cmb-mp.mpf('67.36'))/mp.mpf('67.36')*100, 6)}%")

# ---------------------------------------------------------------- O203 速率族 (c/45)
note("")
note("--- O203 同步速率族 (c/N_d^∂) ---")
N_d_partial = N_d + 1                    # 45 = N_d^∂
v_drift = c_kms / N_d_partial
ck("c/N_d^∂ = c/45 = 6662.05 km/s", abs(v_drift - mp.mpf("6662.05")) < mp.mpf("0.05"),
   f"{mp.nstr(v_drift, 10)} km/s")
slip_deg = 360 / N_d_partial
ck("2π/N_d^∂ = 8.0000°", abs(slip_deg - mp.mpf("8")) < mp.mpf("1e-12"),
   f"{mp.nstr(slip_deg, 10)}°")

# ---------------------------------------------------------------- 結果
n_pass = sum(1 for c in checks if c["ok"])
n_fail = len(checks) - n_pass
lines.append("")
lines.append(f"合計 {len(checks)} 檢查: PASS {n_pass} / FAIL {n_fail}")

out = {
    "pid": "O75",
    "script": "01_verify_candidate_numbers.py",
    "engine": f"mpmath {mp.__version__} dps=60 + sympy {sp.__version__}",
    "checks": checks,
    "summary": {"total": len(checks), "pass": n_pass, "fail": n_fail},
    "values": {
        "f_unprojected": mp.nstr(f_unproj, 25),
        "f_unprojected_from_90": mp.nstr(mp.mpf(str(sp.N(f_unproj_90, 50))), 25),
        "f_matter": mp.nstr(f_matter, 25),
        "f_baryon": mp.nstr(f_baryon, 25),
        "f_dm": mp.nstr(f_dm_v, 25),
        "r_bm": "2/15",
        "r_dmb": "13/2",
        "r_um": "4φ/3",
        "r_um_value": mp.nstr(mp.mpf(str(sp.N(r_um, 40))), 20),
        "omega_ring": "72.59",
        "R_world_Mpc": mp.nstr(R_world_Mpc, 15),
        "T_ring_Gyr": mp.nstr(T_ring_Gyr, 15),
        "L_ring_Mpc": mp.nstr(L_ring, 15),
        "lambda_sync_Mpc": mp.nstr(lam_sync, 15),
        "omega_cmb": mp.nstr(omega_cmb, 15),
        "proj_factor_1_minus_pi_over_44": mp.nstr(proj_factor, 20),
        "dev_phi_algebra_vs_gamma_path_percent": mp.nstr(dev_90_vs_phi, 20),
        "v_drift_kms": mp.nstr(v_drift, 12),
        "slip_deg_per_T_ring": mp.nstr(slip_deg, 12),
        "w2_61p5_check": float(w2),
    },
}
with open(os.path.join(DATA, "01_verify_candidate_numbers.json"), "w") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
with open(os.path.join(DATA, "log_01.txt"), "w") as f:
    f.write("\n".join(lines) + "\n")

print("\n".join(lines))
sys.exit(0 if n_fail == 0 else 1)
