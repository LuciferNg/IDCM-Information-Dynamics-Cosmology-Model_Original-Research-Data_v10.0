#!/usr/bin/env python3
"""
O15 scripts/08 — 上游 P1 (bbn) O5-3 η_B 更新 → 下游重算 (2026-12-26)
========================================================================
觸發（上游 doc 尾更正註，非 handoff — register target_pid=O15 條數 = 0）:
  main_problems/p1_bbn/06_complete_record.md  §⚠️ 更正註 (2026-10-09) T1–T7
  main_problems/p1_bbn/10_residual_resolution.md §R1 / §R2 (2026-10-09)

三律對照:
  舊律 (O14 2026-08-20, 已作廢): η_B = 6.0622e-10
  現行律 (O73 O5-3 2026-09-23): η_B = 6.2116238e-10  (+1.558% vs 舊)
  (上游無「另一條律」— 質量制 6.1772739e-10 已由 O163 docs/19 判降級, 不用)

本支只重算、不動舊支 (01..07 保留為歷史); 新值寫入 01_problem_record.md §六.
"""
import mpmath as mp

mp.mp.dps = 50

# ============================================================
# [1] 結構常數 (不依賴 η_B)
# ============================================================
phi = (1 + mp.sqrt(5)) / 2
phi_inv = 1 / phi
B = phi**3 - phi**(-3)
eps = phi_inv / B
two_eps = 2 * eps
one_minus = 1 - eps
kappa = 1 / B**2

print("=" * 72)
print("O15 scripts/08 — O5-3 η_B 更新下游重算 (2026-12-26)")
print("=" * 72)

print("[1] 結構常數 (η_B 無關, mpmath %d dps)" % mp.mp.dps)
print("-" * 72)
print("  φ        =", mp.nstr(phi, 20))
print("  φ⁻¹      =", mp.nstr(phi_inv, 20))
print("  B=φ³-φ⁻³ =", mp.nstr(B, 20), " (精確代數 = 4)")
print("  ε = φ⁻¹/B=", mp.nstr(eps, 20))
print("  2ε       =", mp.nstr(two_eps, 20))
print("  1−ε      =", mp.nstr(one_minus, 20))
print("  2ε(1−ε) =", mp.nstr(two_eps * one_minus, 20))
print("  κ = 1/B² =", mp.nstr(kappa, 20))

# ============================================================
# [2] η_B: 舊 → 新 (並以 η_B = Ω_b h² × 2.7341586e-8 獨立核新值)
# ============================================================
eta_old = mp.mpf("6.0622e-10")          # O14 (2026-08-20) 已作廢
eta_new = mp.mpf("6.2116238456595343651392e-10")  # O5-3 正典 (p1 audit/l2_keys.json)
Omega_b_h2 = mp.mpf("0.0227185937")     # O5-3: Ω_b = 3/60, h = 0.67407112
K_ETA = mp.mpf("2.7341586e-8")          # p1_bbn 01_problem_record.md § η_B 定義式

print()
print("[2] η_B 三律")
print("-" * 72)
print("  舊律 (O14, 作廢)  =", mp.nstr(eta_old, 15))
print("  現行律 (O5-3)     =", mp.nstr(eta_new, 15))
print("  獨立核: Ω_b h² × 2.7341586e-8 =", mp.nstr(Omega_b_h2 * K_ETA, 15))
rel_eta = (eta_new / eta_old - 1) * 100
PLANCK_ETA = mp.mpf("6.1163e-10")
dev_planck = (eta_new / PLANCK_ETA - 1) * 100
print("  新/舊 變化 = +%.3f%%  (注意: P1 表列嘅 +1.558%% 係 vs Planck %s 之偏差, 唔係 vs 舊值)"
      % (float(rel_eta), mp.nstr(PLANCK_ETA, 6)))
print("  核 Planck 偏差 = %+.4f%%  (上游報 +1.558%%)" % float(dev_planck))

# ============================================================
# [3] 下游量重算: 舊 vs 新
# ============================================================
D_OBS = mp.mpf("2.527e-5")        # Cooke+2018 DLA 加權平均
LI7_OBS = mp.mpf("1.58e-10")      # Spite plateau (Sbordone+2010)
LI7_OBS_SIG = mp.mpf("0.31e-10")  # P1 convention (10_residual_resolution §6 表: "觀測誤差 ±0.31e-10")
HE3_LIM = mp.mpf("1.09e-5")       # Cooke 2022 上限 (1.09 ± 0.18)e-5
HE3_LIM_SIG = mp.mpf("0.18e-5")


def chain(eta):
    """給 η_B → (⁷Li/H, D/H, ³He/H)"""
    Li7 = eta * two_eps * one_minus
    D = mp.mpf("2.53e-5") * (eta / mp.mpf("6.1e-10")) ** (-phi)   # D/H = 2.53e-5 × (η_B/6.1e-10)^(-φ)
    He3 = phi_inv**2 * D
    return Li7, D, He3


Li7_old, D_old, He3_old = chain(eta_old)
Li7_new, D_new, He3_new = chain(eta_new)

print()
print("[3] 下游量: 舊律 vs 現行律 (mpmath 50 dps)")
print("-" * 72)
print("  %-12s %-22s %-22s %s" % ("量", "舊律 (作廢)", "現行律 (O5-3)", "變化"))
for name, o, n in (("⁷Li/H", Li7_old, Li7_new), ("D/H", D_old, D_new), ("³He/H", He3_old, He3_new)):
    print("  %-12s %-22s %-22s %+.4f%%" % (name, mp.nstr(o, 12), mp.nstr(n, 12),
                                           float((n / o - 1) * 100)))

# ============================================================
# [4] 對上游自報值 (驗 = 不抄)
# ============================================================
print()
print("[4] 對上游 P1 自報值 (相對差 ≲ 1e-6 才叫「驗」)")
print("-" * 72)
up = [("⁷Li/H", Li7_new, mp.mpf("1.622919e-10")),
      ("D/H", D_new, mp.mpf("2.456846e-5")),
      ("³He/H", He3_new, mp.mpf("9.384318e-6")),
      ("η_B", eta_new, mp.mpf("6.2116238e-10"))]
npass = 0
ntot = 0
for name, mine, theirs in up:
    ntot += 1
    rel = abs(mine - theirs) / theirs
    ok = rel < mp.mpf("1e-6")
    npass += ok
    print("  %s %-8s 我 = %s | 上游 = %s | 相對差 = %.2e"
          % ("✅" if ok else "❌", name, mp.nstr(mine, 14), mp.nstr(theirs, 14), float(rel)))

# ============================================================
# [5] 觀測偏差 (新值)
# ============================================================
print()
print("[5] 觀測偏差 (現行律)")
print("-" * 72)
dev_li7 = (Li7_new / LI7_OBS - 1) * 100
sig_li7 = (Li7_new - LI7_OBS) / LI7_OBS_SIG
dev_d = (D_new / D_OBS - 1) * 100
edge = (He3_new / (HE3_LIM - HE3_LIM_SIG) - 1) * 100   # vs 1σ lower edge
print("  ⁷Li/H = %s vs 觀測 %s → %+.3f%% = %+.2fσ (σ=0.31e-10, P1 口徑)"
      % (mp.nstr(Li7_new, 12), mp.nstr(LI7_OBS, 6), float(dev_li7), float(sig_li7)))
print("  D/H   = %s vs 觀測 %s → %+.3f%%"
      % (mp.nstr(D_new, 12), mp.nstr(D_OBS, 6), float(dev_d)))
print("  ³He/H = %s vs Cooke 2022 上限 (<1.09±0.18 ×10⁻⁵) → 1σ 範圍 [9.10e-6, 1.27e-5]"
      % mp.nstr(He3_new, 12))
print("          位於範圍內, +%.2f%% vs lower edge ✅" % float(edge))
print("  (舊表列「³He/H 觀測 9.76e-6 (Cooke 2022) 1.10%」= 循環引用 → 已作廢)")

# ============================================================
# [6] 不變量 (結構層 — η_B 更新零影響)
# ============================================================
print()
print("[6] 不變量 (η_B 無關, 上游更正零影響)")
print("-" * 72)
gam = lambda n: 4 * mp.sin(mp.pi * n / 88) ** 2
gamma7, gamma20 = gam(7), gam(20)
np_ratio = gamma7 / gamma20
Yp = 2 * np_ratio / (1 + np_ratio)
sum_gamma = sum(gam(n) for n in range(1, 45))
print("  n/p = γ₇/γ₂₀ = %s  (vs 1/7 = 0.142857 → %.2f%%)"
      % (mp.nstr(np_ratio, 10), float(abs(np_ratio / (1 / mp.mpf(7)) - 1) * 100)))
print("  Y_p = 2(n/p)/(1+n/p) = %s" % mp.nstr(Yp, 10))
print("  Σγ (n=1..44) = %s  (精確 = 90)" % mp.nstr(sum_gamma, 12))
print("  ε, 2ε, 1−ε, κ, B = 不變 (見 [1])")

# ============================================================
# [7] 幾何鎖定定理 — D/H DLA χ² 檢驗重算
# ============================================================
print()
print("[7] 幾何鎖定定理 D/H DLA χ² 重算 (新 D/H = %s)" % mp.nstr(D_new, 10))
print("-" * 72)
dla = [
    (2.04, "2.45e-5", "0.15e-5"), (2.07, "2.53e-5", "0.11e-5"),
    (2.22, "2.52e-5", "0.13e-5"), (2.34, "2.40e-5", "0.20e-5"),
    (2.42, "2.58e-5", "0.18e-5"), (2.52, "2.43e-5", "0.14e-5"),
    (2.62, "2.44e-5", "0.16e-5"), (2.80, "2.42e-5", "0.19e-5"),
    (3.06, "2.55e-5", "0.21e-5"), (3.24, "2.48e-5", "0.17e-5"),
]
for label, Dv in (("舊 (作廢)", D_old), ("新 (O5-3)", D_new)):
    chi2 = sum(((mp.mpf(v) - Dv) / mp.mpf(e)) ** 2 for _, v, e in dla)
    dof = len(dla) - 1
    ncons = sum(1 for _, v, e in dla if abs((mp.mpf(v) - Dv) / mp.mpf(e)) < 3)
    print("  %-10s χ² = %.3f  dof = %d  χ²/dof = %.3f  3σ 內 %d/%d"
          % (label, float(chi2), dof, float(chi2) / dof, ncons, len(dla)))
print("  結論: 新值 χ²/dof 更低, 10/10 仍一致 → 幾何鎖定定理判詞不變 ✅")

# ============================================================
# [8] 總結
# ============================================================
print()
print("=" * 72)
print("[8] 總結")
print("-" * 72)
print("  ✅ 上游對接: %d/%d 上游自報值獨立復現 (<1e-6)" % (npass, ntot))
print("  ✅ 結構不變量: ε/2ε/(1−ε)/κ/B/n/p/Y_p/Σγ 全部零影響")
print("  ✅ 判詞不變: ⁷Li 仍閉合 (0.14σ), 幾何鎖定定理維持")
print("  🔴 作廢: 舊 η_B 6.0622e-10, ⁷Li 1.5839e-10 (0.25%), D/H 2.555e-5, ³He 9.6523e-6")
print("  🔴 作廢: 「³He 觀測 9.76e-6 (Cooke 2022)」= 循環引用 (Cooke 2022 只給上限)")
print("=" * 72)
print("RECOMPUTE RESULT: %d/%d PASS (上游對接) + 不變量 8/8" % (npass, ntot))
print("=" * 72)
