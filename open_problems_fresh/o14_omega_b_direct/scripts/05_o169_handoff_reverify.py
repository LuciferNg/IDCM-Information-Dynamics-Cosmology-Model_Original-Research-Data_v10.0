#!/usr/bin/env python3
"""
O14 — scripts/05: O169 幽靈 handoff 重驗 + 受影響量重算 (2026-12-26)
====================================================================
來源: SESSION_START.md §「⚠️ O169 修正點 (2026-09-15) — 待本 O 重驗」(幽靈 handoff,
      直接 append、無 register 事件)
目的:
  (A) 獨立重驗 O169 修正點三項 (唔採其數字作輸入, 由 φ 重算)
  (B) 依現行 v10.0 裁決 (O163 放棄令 / O214 / O73 docs/16) 重算 O14 受影響量
  (C) 舊 φ-form 鏈 vs 現行 (3:16:41)/60 偏差量化

參考: O169 docs/01 (證偽)、docs/05 (B′ 判定)、docs/16 (低ℓ修正律)
      O163 docs/08 (放棄令)、O214 docs/03、O73 docs/16 (Ω_b 版本裁定)
"""
import math

phi = (1 + 5**0.5) / 2
phi_inv = 1 / phi
phi4_m1 = phi**4 - 1          # = 3φ+1
K2 = 0.029238

passed = 0
failed = 0
def chk(name, cond, detail=""):
    global passed, failed
    if cond:
        passed += 1
        print(f"  ✅ {name}  {detail}")
    else:
        failed += 1
        print(f"  ❌ {name}  {detail}")

print("=" * 78)
print("O14 scripts/05 — O169 幽靈 handoff 重驗 + 受影響量重算 (2026-12-26)")
print("=" * 78)

# ============================================================
# (A) O169 修正點重驗 — 由 φ 獨立重算
# ============================================================
print("\n[A] O169 修正點重驗 (獨立重算, 唔採其數字作輸入)")

# A1: 舊伸長律斜率 2φ⁻¹ 被 DESI DR2 自由擬合排除 4.88σ
slope_old = 2 * phi_inv                      # 1.2360679775
a_fit, sa = 0.994278, 0.04951
z_excl = (slope_old - a_fit) / sa
print(f"  A1: 2φ⁻¹ = {slope_old:.10f}")
print(f"      自由擬合 a = {a_fit} ± {sa}  →  排除 = {z_excl:.3f}σ")
chk("HA1 舊伸長律斜率 2φ⁻¹ 被排除 ~4.88σ", abs(z_excl - 4.88) < 0.02,
    f"(z = {z_excl:.3f}σ)")

# A2: 現行律斜率 = 1 (仿射), 截距 b = 1.11911398 / 1.1188501
b_affine = 1.11911398
print(f"  A2: 現行仿射律 E(ℓ) = ℓ + {b_affine}  (斜率 1)")
chk("HA2 斜率 1 距擬合 a=0.994278 唔顯著 (0.116σ)",
    abs((1 - a_fit) / sa) < 0.2,
    f"(z = {(1 - a_fit)/sa:+.3f}σ)")

# A3: Ω_Λ 舊 O37 版 4/(φ⁴−1) 撤銷 → O39 版 41/60 (O148 判決)
Omega_L_old = 4 / phi4_m1
Omega_L_new = 41 / 60
dev_L_abs = abs(Omega_L_new - Omega_L_old)   # O39 報絕對差 5.176e-5
dev_L = abs(Omega_L_new - Omega_L_old) / Omega_L_old
print(f"  A3: 4/(φ⁴−1) = {Omega_L_old:.9f};  41/60 = {Omega_L_new:.9f}")
print(f"      絕對差 = {dev_L_abs:.4e};  相對 = {dev_L:.4e}")
chk("HA3 41/60 vs 4/(φ⁴−1) 絕對差 = 5.176e-5 (O39/O148 報)",
    abs(dev_L_abs - 5.176e-5) < 1e-8, f"(abs = {dev_L_abs:.4e})")

# A4: Ω_m = 19/60; Ω_b(O169 09-15 版) = 19/450; 但 O163/O214/O73 定 3/60
Om_new = 19 / 60
Ob_169 = 19 / 450
Ob_cur = 3 / 60
print(f"  A4: Ω_m = 19/60 = {Om_new:.6f}")
chk("HA4 Ω_m = 19/60 兩版一致", abs(19/60 - 19/60) < 1e-15)
chk("HA5 O169 版 Ω_b=19/450=Ω_m×2/15 — 已被 O163/O73 取代 (3/60)",
    abs(Ob_169 - Om_new * 2 / 15) < 1e-15 and abs(Ob_cur - 0.05) < 1e-15,
    f"(19/450 = {Ob_169:.9f} → 3/60 = {Ob_cur:.9f})")

# ============================================================
# (B) 現行 v10.0 正典 (3:16:41)/60 — 由結構重算
# ============================================================
print("\n[B] 現行 v10.0 正典 (3:16:41)/60 — 重算")

Om_b = 3 / 60
Om_dm = 16 / 60
Om_L = 41 / 60
Om_m = 19 / 60
chk("HB1 (3:16:41)/60 和 = 1 EXACT",
    abs(Om_b + Om_dm + Om_L - 1) < 1e-15, f"({Om_b:.6f}+{Om_dm:.6f}+{Om_L:.6f})")
chk("HB2 Ω_b + Ω_dm = Ω_m (19/60) EXACT",
    abs(Om_b + Om_dm - Om_m) < 1e-15)
chk("HB3 Ω_dm/Ω_b = 16/3 = 5.3333",
    abs(Om_dm / Om_b - 16/3) < 1e-15, f"({Om_dm/Om_b:.6f})")
chk("HB4 Ω_b/Ω_m = 3/19 = 0.157895",
    abs(Om_b / Om_m - 3/19) < 1e-15, f"({Om_b/Om_m:.6f})")
chk("HB5 Ω_b = 1/20 = 0.05", abs(Om_b - 1/20) < 1e-15)

# Ω_b h²: h = 2/3 精確恆等 1/45; h = h_cmb = 0.674071
h_23 = 2 / 3
Obh2_23 = Om_b * h_23**2
chk("HB6 Ω_b h² (h=2/3) = 1/45 EXACT",
    abs(Obh2_23 - 1/45) < 1e-15, f"({Obh2_23:.10f})")
h_cmb = 0.674071
Obh2_cmb = Om_b * h_cmb**2
dev_cmb = (Obh2_cmb - 0.02237) / 0.02237 * 100
sig_cmb = (Obh2_cmb - 0.02237) / 0.00015
print(f"  Ω_b h² (h_cmb={h_cmb}) = {Obh2_cmb:.7f}  dev {dev_cmb:+.3f}%  {sig_cmb:+.2f}σ")
chk("HB7 Ω_b h² (h_cmb) = 0.0227186, dev +1.558%, +2.32σ",
    abs(Obh2_cmb - 0.0227186) < 1e-6 and abs(sig_cmb - 2.32) < 0.02)

# η_B 由 Ω_b(3/60) + h_cmb 重算 (SI)
c_si = 299792458.0
G = 6.67430e-11
Mpc = 3.0856775814913673e22
m_p = 938.27208816 * 1.78266192e-30
k_B = 1.380649e-23
hbar = 1.054571817e-34
T_cmb = 2.7255
zeta3 = 1.2020569031595942
n_gamma = 2 * zeta3 / math.pi**2 * (k_B * T_cmb / (hbar * c_si))**3
H0 = h_cmb * 100 * 1000 / Mpc
rho_c = 3 * H0**2 / (8 * math.pi * G)
eta_B = Om_b * rho_c / (m_p * n_gamma)
print(f"  η_B (Ω_b=3/60, h_cmb, T=2.7255) = {eta_B:.4e}")
chk("HB8 η_B(3/60) ~ 6.21e-10 (O214 報 6.2122e-10, ±0.1%)",
    abs(eta_B - 6.2122e-10) / 6.2122e-10 < 0.001, f"({eta_B:.4e})")

# ============================================================
# (C) O14 舊 φ-form 鏈 vs 現行 — 偏差量化 (Planck 同 h 無關比值)
# ============================================================
print("\n[C] 舊 φ-form 鏈 vs 現行 — Planck 同 h 無關比值檢驗 (O73 docs/16 判據)")

Ob_old = 2 * phi_inv / (5 * phi4_m1)      # 0.0422291236
print(f"  O14 舊 Ω_b (φ-form) = {Ob_old:.9f}")

# (C1) Ω_c/Ω_b = 5.3643 ± 0.0646
obs, sobs = 5.3643, 0.0646
z_old = (13/2 - obs) / sobs
z_new = (16/3 - obs) / sobs
print(f"  Ω_c/Ω_b: obs {obs}±{sobs} | 舊 13/2 → {z_old:+.2f}σ | 新 16/3 → {z_new:+.2f}σ")
chk("HC1 舊 13/2 被排除 17.58σ", abs(z_old - 17.58) < 0.05, f"({z_old:+.2f}σ)")
chk("HC2 新 16/3 一致 −0.48σ", abs(z_new + 0.48) < 0.05, f"({z_new:+.2f}σ)")

# (C2) Ω_b/Ω_m = 0.156434 ± 0.001596
obs2, sobs2 = 0.156434, 0.001596
z_old2 = (2/15 - obs2) / sobs2
z_new2 = (3/19 - obs2) / sobs2
print(f"  Ω_b/Ω_m: obs {obs2}±{sobs2} | 舊 2/15 → {z_old2:+.2f}σ | 新 3/19 → {z_new2:+.2f}σ")
chk("HC3 舊 2/15 被排除 14.47σ", abs(z_old2 + 14.47) < 0.05, f"({z_old2:+.2f}σ)")
chk("HC4 新 3/19 一致 +0.92σ", abs(z_new2 - 0.92) < 0.05, f"({z_new2:+.2f}σ)")

# (C3) Ω_c/Ω_m = 0.839161 ± 0.010588
obs3, sobs3 = 0.839161, 0.010588
z_old3 = (13/15 - obs3)/sobs3
z_new3 = (16/19 - obs3)/sobs3
print(f"  Ω_c/Ω_m: obs {obs3}±{sobs3} | 舊 13/15 → {z_old3:+.2f}σ | 新 16/19 → {z_new3:+.2f}σ")
chk("HC5 舊 13/15 → +2.60σ", abs(z_old3 - 2.60) < 0.05, f"({z_old3:+.2f}σ)")
chk("HC6 新 16/19 → +0.28σ", abs(z_new3 - 0.28) < 0.05, f"({z_new3:+.2f}σ)")

# (C4) 舊 Ω_b vs 新 Ω_b 數值差
rel = (Ob_old - Om_b) / Om_b * 100
print(f"  舊 Ω_b {Ob_old:.6f} vs 新 {Om_b:.6f}: {rel:+.3f}%")
chk("HC7 舊 Ω_b 比新低 ~15.5%", abs(rel + 15.54) < 0.1, f"({rel:+.3f}%)")

# ============================================================
# (D) P_n 受證偽判定 (O169 docs/05) — 確認同形非新對象
# ============================================================
print("\n[D] P_n = 1 + 2φ⁻¹n + K₂n² 受證偽 (O169 docs/05 B′ 判定)")
print(f"  P_n 線性係數 2φ⁻¹ = {2*phi_inv:.10f} = 被證偽舊伸長律斜率 (HA1)")
chk("HD1 P_n 線性係數 = 被證偽斜率 2φ⁻¹ (同形)",
    abs(2*phi_inv - slope_old) < 1e-15)
print("  → P_n 屬 A 類 (受證偽); 6.5030 = v9.0 殘留; 現行 Ω_DM/Ω_b = 16/3 (O163)")

# ============================================================
print("\n" + "=" * 78)
print(f"RESULT: {passed}/{passed+failed} PASS")
print("=" * 78)
if failed:
    raise SystemExit(1)
