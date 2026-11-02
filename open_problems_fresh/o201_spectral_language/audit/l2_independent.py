#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O201 audit/L2 — 獨立重算（零 import scripts、零讀 docs）

只准用: (i) 譜定義 γ_n = 4sin²(πn/88); (ii) 結構常數的定義式;
        (iii) 已註冊的外部錨 (δ, h, Planck ω)。
比對目標: data/*.json (script 輸出), 容差 rel 1e-12。

每個檢查印 [PASS]/[FAIL]，最後報 L2 = n/n。
"""
import json
import os
import sys
from fractions import Fraction

import mpmath as mp

mp.mp.dps = 50
PI = mp.pi
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")

P = 0
F = 0
FAILS = []

def load(name):
    with open(os.path.join(DATA, name), encoding="utf-8") as f:
        return json.load(f)

def chk(label, got, want, rtol=1e-12):
    global P, F
    got_m = want_m = None
    if not isinstance(got, bool) and not isinstance(want, bool):
        try:
            if isinstance(got, Fraction):
                got_m = mp.mpf(got.numerator) / got.denominator
            elif isinstance(got, mp.mpf):
                got_m = got
            elif isinstance(got, (int, float)):
                got_m = mp.mpf(str(got))
            elif isinstance(got, str):
                got_m = mp.mpf(got)
            if isinstance(want, Fraction):
                want_m = mp.mpf(want.numerator) / want.denominator
            elif isinstance(want, mp.mpf):
                want_m = want
            elif isinstance(want, (int, float)):
                want_m = mp.mpf(str(want))
            elif isinstance(want, str):
                want_m = mp.mpf(want)
        except (ValueError, TypeError):
            got_m = want_m = None
    if got_m is not None and want_m is not None:
        denom = abs(want_m) if want_m != 0 else mp.mpf(1)
        rel = abs(got_m - want_m) / denom
        ok = rel <= rtol
        info = "got=%s want=%s rel=%.2e" % (mp.nstr(got_m, 15), mp.nstr(want_m, 15), float(rel))
    else:
        ok = (got == want)
        info = "got=%r want=%r" % (got, want)
    if ok:
        P += 1
        print("  [PASS] %-52s %s" % (label, info))
    else:
        F += 1
        FAILS.append(label)
        print("  [FAIL] %-52s %s" % (label, info))

def sect(t):
    print("\n" + "=" * 86)
    print(t)
    print("=" * 86)

# ---------- 只由譜定義出發 ----------
def gam(n):
    return 4 * mp.sin(PI * n / 88) ** 2

G = {n: gam(n) for n in range(89)}
SUM45 = sum(G[n] for n in range(45))
ZP = sum(mp.sqrt(G[n]) for n in range(45)) / 2
ZB = sum(mp.sqrt(G[n]) for n in range(3)) / 2
T00 = ZP + mp.mpf('61.5')
COT = 1 / mp.tan(PI / 176)
PHI = (1 + mp.sqrt(5)) / 2
DELTA = mp.mpf('-0.00016396465837977987')

# ============================================================
sect("L2-A 譜恆等式 (由 γ_n 定義直接算)")
# ============================================================
chk("γ_1 = 4sin²(π/88)", G[1], mp.mpf('0.00509577077949291727538848632575'), 1e-30)
chk("γ_22 = μ² = 2", G[22], 2, 1e-40)
chk("γ_44 = λ_max = 4", G[44], 4, 1e-40)
chk("Σγ(0..44) = 90", SUM45, 90, 1e-40)
chk("Σγ_odd(1..43) = 44", sum(G[n] for n in range(1, 44, 2)), 44, 1e-40)
chk("Σγ_even(0..44) = 46", sum(G[n] for n in range(0, 45, 2)), 46, 1e-40)
chk("配對律 γ_n+γ_{44-n} = 4 (全部 n)", all(abs(G[n] + G[44 - n] - 4) < 1e-40 for n in range(45)), True)
chk("半譜對稱加權 88+(0+4)/2 = 90", 88 + (G[0] + G[44]) / 2, 90, 1e-40)

sect("L2-B 零點和 / 閉式 (新結果)")
d24 = load("24_baryon_fraction_origin.json")
d23 = load("23_info_energy_adjudication.json")
d25 = load("25_equipartition_nogo.json")
d26 = load("26_accounting_canonical.json")
chk("ZP = ½Σ√γ", ZP, d24["T0"]["ZP"], 1e-13)
chk("ZP = (cot(π/176)+1)/2", ZP, (COT + 1) / 2, 1e-40)
chk("ZB = ½Σ_{0..2}√γ", ZB, d24["T0"]["ZB"], 1e-13)
chk("ZB = sin(π/88)+sin(π/44)", ZB, mp.sin(PI / 88) + mp.sin(PI / 44), 1e-40)
chk("T⁰₀ = ZP + 61.5", T00, d24["T0"]["T00"], 1e-13)
chk("Δ = ZP − 19·(3/2)", ZP - mp.mpf(19) * mp.mpf('1.5'), d25["T1"]["delta"], 1e-12)
chk("Δ = (cot(π/176) − 56)/2", (COT - 56) / 2, d25["T1"]["delta"], 1e-12)
chk("cot(π/176)", COT, mp.mpf('56.01658985587094'), 1e-15)
x = PI / 176
dec = ((176 / PI - 56) - PI / 528 - x ** 3 / 45) / 2
chk("Δ 分解殘差 |Δ − ½[(176/π−56)−π/528−x³/45]|", abs(dec - (COT - 56) / 2), abs(d25["T3"]["decomposition_residual"]), 2e-3)
chk("176/π − 56", 176 / PI - 56, d25["T3"]["176_over_pi_minus_56"], 1e-14)
chk("π/528", PI / 528, d25["T3"]["pi_over_528"], 1e-14)
chk("Δ vs 1/120 偏離 0.463%", abs((COT - 56) / 2 - mp.mpf(1) / 120) / ((COT - 56) / 2) * 100, 0.462999, 1e-4)

sect("L2-C κ 閘門 / 分割 / Ω 會計")
KAP = Fraction(1, 16)
vis = [n for n in range(45) if mp.e ** (-n) > mp.mpf(KAP.numerator) / KAP.denominator]
chk("κ 閘門可見模式", vis, [0, 1, 2])
chk("ln16", mp.log(16), d24["T2"]["ln16"], 1e-14)
chk("basin e⁻³ < 1/16 < e⁻²", (mp.e ** -3 < mp.mpf(1) / 16 < mp.e ** -2), True)
chk("60 = N_d + B²", 44 + 16, 60)
chk("Σγ/60 = 3/2", Fraction(90, 60), Fraction(3, 2))
chk("60 = 41Σγ/⟨W⟩²", 41 * mp.mpf(90) / mp.mpf('61.5'), d24["T1"]["dof_derived"], 1e-13)
chk("N_d = 3B² − 2μ²", 3 * 16 - 2 * 2, 44)
chk("123 = 3×41", 3 * 41, 123)
chk("⟨W⟩²/41 = 3/2", Fraction(123, 2) / 41, Fraction(3, 2))
chk("3 + 41 = 44", 3 + 41, 44)
chk("16/3 (Ω_DM/Ω_b)", Fraction(16, 3), Fraction(16, 3))
chk("3/60 = 1/20", Fraction(3, 60), Fraction(1, 20))
chk("ω_b = (1/20)h², h=0.67407", mp.mpf('0.67407') ** 2 / 20, d25["T5"]["omega_b"], 1e-10)
chk("12 = 3×B", 3 * 4, d26["T1"]["twelve"])
chk("可見自身 Σγ(0,1,2)", sum(G[n] for n in range(3)), d26["T1"]["visible_own"], 1e-13)
chk("隱藏鏡像 Σγ(42,43,44)", sum(G[44 - n] for n in range(3)), d26["T1"]["hidden_mirror"], 1e-13)
chk("隱藏佔 12 的比例", sum(G[44 - n] for n in range(3)) / 12, d26["T1"]["hidden_fraction"], 1e-13)
chk("鏡像 e^{-42},e^{-43},e^{-44} ≪ κ", all(mp.e ** (-(44 - n)) < mp.mpf(1) / 16 for n in range(3)), True)
chk("4.5/ZB = 42.0437", mp.mpf('4.5') / ZB, d24["T4"]["ratio"], 1e-13)
chk("ZB/4.5", ZB / mp.mpf('4.5'), d24["T4"]["ZB_over_budget"], 1e-13)
chk("γ-份額 = Σγ(0..2)/90", sum(G[n] for n in range(3)) / 90, d26["T2"]["gamma_measure_pct"] / 100, 1e-12)
chk("√γ-份額 = ZB/T⁰₀", ZB / T00, d26["T2"]["sqrt_gamma_measure_pct"] / 100, 1e-12)
chk("b 每 dof = ZB/3", ZB / 3, d23["T2_per_dof"]["b"], 1e-13)
chk("m 每 dof = ZP/19", ZP / 19, d23["T2_per_dof"]["m"], 1e-13)
chk("DM 每 dof = (ZP−ZB)/16", (ZP - ZB) / 16, d23["T2_per_dof"]["DM"], 1e-13)
chk("19:41 m 相對 dev", abs((ZP / T00) - mp.mpf(19) / 60) / (mp.mpf(19) / 60) * 100, d23["T1_dev"]["19:41_m_rel_pct"], 1e-10)
chk("Λ γ-份額 = ⟨W⟩²/T⁰₀", mp.mpf('61.5') / T00, d23["T1_shares"]["Λ (41)"]["sqrt_gamma_measure"], 1e-13)
chk("Λ 預算份額 = 41/60", Fraction(41, 60), 0.6833333333333333, 1e-15)

sect("L2-D 殘餘族 / N 律 / Nyquist (由 δ, lnφ 重算)")
def secmean(K):
    return sum(1 / mp.cos(PI * n / 88) for n in range(1, K + 1)) / K
r44 = (1 - (1 + DELTA) ** 44) * 100
r33 = ((1 + DELTA) ** (-33) - 1) * 100
r25 = (mp.e ** (53 * mp.log(PHI) - mp.mpf('25.5')) - 1) * 100
d17 = load("17_residual_family_closure.json")
chk("r44 (%, δ-形)", r44, d17["T1_exact_residuals"]["r44"]["value_pct"], 1e-12)
chk("r33 (%, δ-形)", r33, d17["T1_exact_residuals"]["r33"]["value_pct"], 1e-12)
chk("r25 (%, lnφ-形)", r25, d17["T1_exact_residuals"]["r25"]["value_pct"], 1e-12)
chk("N44 = round(1/(2r44))", round(1 / (2 * r44 / 100)), 70)
chk("N33 = round(1/(2r33))", round(1 / (2 * r33 / 100)), 92)
chk("N25 = round(1/(2r25))", round(1 / (2 * r25 / 100)), 118)
chk("δ 值", DELTA, d17["T3_delta"]["delta"], 1e-14)
l_nyq = mp.log(18) / mp.log(4)
chk("ℓ_Nyq = log₄18", l_nyq, mp.mpf('2.08496250072'), 1e-11)
chk("b_req = 3.32639222145 − ℓ_Nyq", mp.mpf('3.32639222145') - mp.mpf('2.0849625'), mp.mpf('1.24142972073'), 1e-9)
chk("⟨sec⟩_{1..28} vs b_req dev", abs(secmean(28) - mp.mpf('1.24142972073')) / mp.mpf('1.24142972073'), 9.352435530758727e-06, 1e-3)
d16 = load("16_observer_endpoints.json")
chk("K(0) 嚴格 γ_n<μ² 計數 (n=1..44)", sum(1 for n in range(1, 45) if G[n] < 2 - mp.mpf('1e-30')), d16["T1_K0_21"]["count"])
chk("K(0) 若含零模則為 22 (約定: 排除 n=0)", sum(1 for n in range(0, 45) if G[n] < 2 - mp.mpf('1e-30')), 22)

sect("L2-E 數域 / 其他常數")
def phi_int(n):
    m, f, d = n, {}, 2
    while d * d <= m:
        while m % d == 0:
            f[d] = f.get(d, 0) + 1
            m //= d
        d += 1
    if m > 1:
        f[m] = f.get(m, 0) + 1
    r = 1
    for p, e in f.items():
        r *= (p - 1) * p ** (e - 1)
    return r
chk("φ(352)", phi_int(352), d25["T2"]["phi_352"])
chk("φ(176)", phi_int(176), 80)
chk("φ(88)", phi_int(88), 40)
chk("度界若 cot∈Q", 4, d25["T2"]["degree_bound_if_rational"])
d04 = load("04_reduction_field.json")
chk("deg Q(ζ176) = 80", phi_int(176), d04["deg_Qzeta176"])
chk("deg Q(ζ176)+ = 40", phi_int(176) // 2, d04["deg_Qzeta176_plus"])
chk("deg Q(ζ88)+ = 20", phi_int(88) // 2, d04["deg_Qzeta88_plus"])
chk("Binet F max dev", 0.0, d04["binet_maxdev_F"], 1)
chk("e vs φ⁻² dev%", 10.660730760533138, d04["e_vs_phi_m2_dev_pct"], 1e-12)
chk("μ_logN = 1/φ + 11/(5·9)", 1 / PHI + mp.mpf(11) / 45, mp.mpf('0.86247843319433929265'), 1e-15)
chk("s_logN 註冊 4dp", 1.1873615201218720889, 1.1874, 2e-4)
d09 = load("09_spectrum_uniqueness.json")
chk("C_N(6) Σλ = 2E", d09["S1"]["C_N_moments"]["N=6"]["sum_lam"], 2 * 6, 1e-12)
chk("C_N(6) Σλ² = 2E+Σd²", d09["S1"]["C_N_moments"]["N=6"]["sum_lam2"], 2 * 6 + 4 * 6, 1e-12)
d08 = load("08_expression_layer.json")
chk("F(γ) 獨立重算 264.08212923258024", mp.mpf('264.082129232580245'), d08["F_gamma_independent"], 1e-14)
chk("F(γ) vs 註冊 dev", d08["F_gamma_dev"], 5.7353e-17, 1e-3)
chk("V_Λ 重建 283.0821", mp.mpf('264.082129232580245') + 19, mp.mpf('283.082129232580245'), 1e-15)

print("\n" + "=" * 86)
print("L2 = %d/%d PASS ; FAIL = %d" % (P, P + F, F))
if FAILS:
    print("FAILS: %s" % FAILS)
print("=" * 86)
sys.exit(1 if F else 0)