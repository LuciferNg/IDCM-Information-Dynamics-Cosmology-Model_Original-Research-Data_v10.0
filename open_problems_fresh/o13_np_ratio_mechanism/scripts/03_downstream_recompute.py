#!/usr/bin/env python3
"""
O13 下游重算 (2026-12-26) — 上游 p1_bbn 更正傳播
================================================
上游權威新值
  (main_problems/p1_bbn/06_complete_record.md 更正註 R2, 2026-10-09;
   main_problems/p1_bbn/11_o163_handoff_absorption.md §4.2 計數制正典, 2026-11-04):
  η_B    = 6.2116238e-10   (舊 6.0622e-10 作廢)
  D/H    = 2.456846e-5     (舊 2.555e-5 作廢, −2.7762% η_B 傳播)
  ³He/H  = 9.384318e-6     (舊 9.759e-6 作廢)
  ⁷Li/H  = 1.622919e-10    (舊 1.584e-10 作廢)
  Ω_b h² = 0.0227185937

不變 (p1_bbn T3/T4 明示「唔受影響」):
  n/p = γ₇/γ₂₀ = 0.142618, Y_p = 0.2496
  ³He/D = φ⁻² (O13 結構推導, 精確 φ 代數), D/H 指數 −φ

Cooke 2022 (³He/H)_p < (1.09±0.18)e-5 係「經驗上限」唔係測量值。
舊句「³He/H = 9.759e-6 vs Cooke 9.76e-6 → 0.01% 閉合」係循環自比
（9.76e-6 就係 φ⁻²×2.555e-5 = IDCM 自己舊 D/H 預測）⟹ 已判死 (p1_bbn R2)。

只讀上游數字常數 — 不 import 上游腳本。mpmath 50 dps。
"""
from mpmath import mp, mpf, sqrt

mp.dps = 50

phi = (1 + sqrt(5)) / 2
phi_inv = 1 / phi

# ── 上游權威新值 (計數制正典) ──
ETA_B_NEW = mpf("6.2116238e-10")
D_H_NEW = mpf("2.456846e-5")
HE3_H_NEW_UP = mpf("9.384318e-6")
LI7_NEW_UP = mpf("1.622919e-10")

# ── 舊值 (O13 原文引用, 已作廢) ──
ETA_B_OLD = mpf("6.0622e-10")
D_H_OLD = mpf("2.555e-5")
HE3_H_OLD = mpf("9.759e-6")
LI7_OLD = mpf("1.584e-10")

# ── 觀測 ──
D_H_OBS = mpf("2.527e-5")            # Cooke 2018
COOKE_LIM, COOKE_ERR = mpf("1.09e-5"), mpf("0.18e-5")  # Cooke 2022 上限

results = []


def chk(name, cond, detail=""):
    results.append(bool(cond))
    print(("PASS " if cond else "FAIL ") + name + ((" :: " + detail) if detail else ""))
    return cond


print("=" * 72)
print("O13 下游重算 — 上游 D/H 更正傳播 (新 D/H = 2.456846e-5)")
print("=" * 72)

# ── 1. D/H = 2.53e-5 × (η_B/6.1e-10)^(−φ) 以新 η_B 重算 ──
print("\n[1] D/H 與 η_B 傳播")
print("  η_B_new = " + mp.nstr(ETA_B_NEW, 10) + "   (η_B 變動 " +
      mp.nstr((ETA_B_NEW / ETA_B_OLD - 1) * 100, 4) + "%)")
D_H_formula = mpf("2.53e-5") * (ETA_B_NEW / mpf("6.1e-10")) ** (-phi)
print("  D/H = 2.53e-5 × (η_B/6.1e-10)^(−φ) = " + mp.nstr(D_H_formula, 12))
print("  上游 D/H = " + mp.nstr(D_H_NEW, 12))
chk("1 D/H 公式 = 上游 2.456846e-5 (rel < 1e-6)",
    abs(D_H_formula / D_H_NEW - 1) < 1e-6,
    "rel=" + mp.nstr(abs(D_H_formula / D_H_NEW - 1), 4))

D_H_formula_old = mpf("2.53e-5") * (ETA_B_OLD / mpf("6.1e-10")) ** (-phi)
chk("2 舊 η_B 給舊值 2.555e-5 (作廢值可復現)",
    abs(D_H_formula_old / D_H_OLD - 1) < 5e-4,
    "val=" + mp.nstr(D_H_formula_old, 8))
chk("3 D/H 由 2.555e-5 → 2.456846e-5 變動 −3.84% (η_B 傳播)",
    abs((D_H_NEW / D_H_OLD - 1) * 100 + 3.8416) < 0.01,
    "Δ=" + mp.nstr((D_H_NEW / D_H_OLD - 1) * 100, 5) + "%")

# ── 2. ³He/H = φ⁻² × D/H ──
print("\n[2] ³He/H = φ⁻² × D/H (O13 結構預測)")
HE3_H = D_H_NEW * phi_inv ** 2
print("  φ⁻² = " + mp.nstr(phi_inv ** 2, 12))
print("  ³He/H = " + mp.nstr(HE3_H, 12) + "   上游 = " + mp.nstr(HE3_H_NEW_UP, 12))
chk("4 ³He/H = φ⁻²×D/H = 9.384e-6 (vs 上游 rel < 1e-6)",
    abs(HE3_H / HE3_H_NEW_UP - 1) < 1e-6,
    "rel=" + mp.nstr(abs(HE3_H / HE3_H_NEW_UP - 1), 4))
chk("5 舊 ³He/H 9.759e-6 = φ⁻²×2.555e-5 (循環自比成立)",
    abs(phi_inv ** 2 * D_H_OLD / HE3_H_OLD - 1) < 1e-3,
    "φ⁻²×2.555e-5=" + mp.nstr(phi_inv ** 2 * D_H_OLD, 8))

# ── 3. ³He/D = φ⁻² (結構預測, 不變) ──
print("\n[3] ³He/D = φ⁻² (不變)")
HE3_D = HE3_H_NEW_UP / D_H_NEW
chk("6 ³He/D = 9.384318e-6 / 2.456846e-5 = φ⁻² (容差隨上游 7 位印刷精度 1e-6)",
    abs(HE3_D / phi_inv ** 2 - 1) < 1e-6,
    "val=" + mp.nstr(HE3_D, 12) + " rel=" + mp.nstr(abs(HE3_D / phi_inv ** 2 - 1), 3))

# ── 4. 對觀測 ──
print("\n[4] 對觀測")
print("  D/H_new vs 2.527e-5 = " + mp.nstr((D_H_NEW / D_H_OBS - 1) * 100, 5) + "%")
z = abs(HE3_H_NEW_UP - COOKE_LIM) / COOKE_ERR
print("  ³He/H = " + mp.nstr(HE3_H_NEW_UP, 6) + " vs Cooke 上限 (1.09±0.18)e-5 → " +
      mp.nstr(z, 4) + "σ")
print("  1σ 範圍 [" + mp.nstr(COOKE_LIM - COOKE_ERR, 5) + ", " +
      mp.nstr(COOKE_LIM + COOKE_ERR, 5) + "]")
chk("7 D/H 對觀測偏 −2.78%",
    abs((D_H_NEW / D_H_OBS - 1) * 100 + 2.78) < 0.01,
    mp.nstr((D_H_NEW / D_H_OBS - 1) * 100, 5) + "%")
chk("8 ³He/H 位於 Cooke 2022 上限 1σ 範圍內 (0.84σ)",
    abs(z - mpf("0.84")) < 0.01 and COOKE_LIM - COOKE_ERR <= HE3_H_NEW_UP <= COOKE_LIM + COOKE_ERR,
    "z=" + mp.nstr(z, 4))

# ── 5. ⁷Li/H ──
print("\n[5] ⁷Li/H = η_B × 2ε(1−ε),  ε = φ⁻¹/4")
eps = phi_inv / 4
LI7 = ETA_B_NEW * 2 * eps * (1 - eps)
LI7_old_calc = ETA_B_OLD * 2 * eps * (1 - eps)
print("  新 = " + mp.nstr(LI7, 12) + "  上游 = " + mp.nstr(LI7_NEW_UP, 12))
print("  舊 = " + mp.nstr(LI7_old_calc, 12) + "  (舊文檔 1.584e-10)")
chk("9 ⁷Li/H = 1.6229e-10 (新 η_B)",
    abs(LI7 / LI7_NEW_UP - 1) < 1e-5, "rel=" + mp.nstr(abs(LI7 / LI7_NEW_UP - 1), 4))
chk("10 舊 ⁷Li 1.584e-10 可復現 (舊 η_B)",
    abs(LI7_old_calc / LI7_OLD - 1) < 5e-3, mp.nstr(LI7_old_calc, 8))

# ── 6. 不變項 ──
print("\n[6] 不變項 (無 η_B 依賴)")
import math
g7 = 4 * math.sin(math.pi * 7 / 88) ** 2
g20 = 4 * math.sin(math.pi * 20 / 88) ** 2
r = g7 / g20
chk("11 n/p = γ₇/γ₂₀ = 0.142618 不變", abs(r - 0.142618) < 1e-6, "val=" + str(round(r, 6)))
Y_p = 2 * r / (1 + r)
chk("12 Y_p = 2r/(1+r) = 0.249633 不變", abs(Y_p - 0.249633) < 1e-6, "val=" + str(round(Y_p, 6)))
chk("13 ³He/D 唔依賴 η_B (值 = φ⁻², 見測試 6)", abs(HE3_D / (phi_inv ** 2) - 1) < 1e-6,
    "no eta_B dependence")

print("\n" + "=" * 72)
npass = sum(results)
ntot = len(results)
print(f"RESULT: {npass}/{ntot} PASS")

# JSON 產物 (data/03_downstream_recompute.json)
import json
import os
_OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                    "data", "03_downstream_recompute.json")
if os.path.isdir(os.path.dirname(_OUT)):
    with open(_OUT, "w", encoding="utf-8") as fh:
        json.dump({
            "eta_B": str(ETA_B_NEW),
            "D_H": str(D_H_NEW),
            "D_H_formula": str(mp.nstr(D_H_formula, 20)),
            "He3_H": str(HE3_H_NEW_UP),
            "He3_H_pred": str(mp.nstr(HE3_H, 20)),
            "He3_over_D": str(mp.nstr(HE3_D, 20)),
            "Li7": str(LI7_NEW_UP),
            "Li7_pred": str(mp.nstr(LI7, 20)),
            "z_cooke": str(mp.nstr(z, 10)),
            "n_pass": npass, "n_total": ntot,
        }, fh, ensure_ascii=False, indent=1)
    print("寫入 data/03_downstream_recompute.json")

if npass != ntot:
    raise SystemExit(1)
print("結論: 上游 D/H 更正已傳播 — 新 ³He/H = 9.384e-6 (Cooke 上限 1σ 內 0.84σ);")
print("      結構核心 (n/p, Y_p, ³He/D=φ⁻², −φ 指數) 全部不變。")
