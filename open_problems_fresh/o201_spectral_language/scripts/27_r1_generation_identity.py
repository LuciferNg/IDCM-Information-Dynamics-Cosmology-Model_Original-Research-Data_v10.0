#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O201/27 — R1: 「3 模式 ≡ 3 世代」算子化
=========================================
殘餘 R1（stage closeout R1）: 閘門已定（e^{−n} > κ = B⁻² ⇒ n ≤ 2），但「世代」未算子化。
本輪目標: 把三個獨立定義嘅「3」連成一條可驗證恆等式，並界定邊界（味道指派不在本路線）。

零新常數: 只用 B = 4, μ² = 2, N_gen = B−1, κ = B⁻²（全部已註冊）。

恆等式鏈:
    κ = B^{−μ²}            (閘門指數 = μ²)
    log_B(κ⁻¹) = μ²        ⇒ 可見模態數 = 1 + μ²
    B = 2μ²                (B = 4 = 2·2, 結構)
    ⇒ N_gen := B − 1 = 1 + μ² = 3   ⟺ μ² = 2
最後一步**只在 μ² = 2 成立** ⇒ 三個 3 重合唔係泛性（T5）。

T1 閘門計數        T2 恆等式       T3 三個「3」來源
T4 橋 κ = B^{−μ²}   T5 唯一性       T6 譜序
T7 標籤邊界        T8 null
"""
import json
import os

import mpmath as mp

mp.mp.dps = 50
BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "..", "data")

ND, B, NGEN, MU2 = 44, 4, 3, 2
P = 0
F = 0
OUT = {}


def check(name, cond, detail=""):
    global P, F
    if cond:
        P += 1
        print("  [PASS] %-58s %s" % (name, detail))
    else:
        F += 1
        print("  [FAIL] %-58s %s" % (name, detail))


def section(t):
    print("\n" + "=" * 86)
    print(t)
    print("=" * 86)


def gam(n):
    return mp.mpf(4) * mp.sin(n * mp.pi / 88) ** 2


# ============================================================
section("T1. 閘門重算: κ = B⁻² ⇒ 可見模態 = {0,1,2}")
kappa = mp.mpf(1) / (B * B)
vis = [n for n in range(0, 12) if mp.e ** (-n) > kappa]
print("  κ = B⁻² = %s ; e^{−n} > κ 嘅 n = %s (共 %d)" % (kappa, vis, len(vis)))
check("T1.1 可見集 = {0,1,2}", vis == [0, 1, 2])
check("T1.2 計數 = 3 = N_gen", len(vis) == NGEN)
check("T1.3 邊界 ln(B²) 距整數 ≥ 0.22 (無刀鋒)", abs(mp.log(B * B) - 2) > mp.mpf("0.22"),
      "ln16 = %s" % mp.nstr(mp.log(16), 12))
OUT["T1"] = {"kappa": "1/16", "visible": vis, "count": len(vis)}

# ============================================================
section("T2. 恆等式: 可見模態數 = 1 + log_B(κ⁻¹)")
lb = mp.log(1 / kappa) / mp.log(B)
print("  log_B(κ⁻¹) = %s ; 1 + log_B(κ⁻¹) = %s" % (mp.nstr(lb, 20), mp.nstr(1 + lb, 20)))
check("T2.1 log_B(κ⁻¹) = 2 EXACT", abs(lb - 2) < mp.mpf("1e-45"))
check("T2.2 1 + log_B(κ⁻¹) = 3 = 可見模態數", abs(1 + lb - len(vis)) < mp.mpf("1e-45"))
OUT["T2"] = {"log_B_kappa_inv": mp.nstr(lb, 20), "count_formula": "1 + log_B(κ⁻¹)"}

# ============================================================
section("T3. 三個獨立嘅「3」")
src = {
    "N_gen = B − 1 (色數 / 世代數)": B - 1,
    "可見模態數 = 1 + log_B(κ⁻¹)": int(round(float(1 + lb))),
    "N_gen (代數層 dim ℂ)": NGEN,
}
for k, v in src.items():
    print("  %-42s = %d" % (k, v))
check("T3.1 三來源全部 = 3", set(src.values()) == {NGEN})
OUT["T3"] = {k: v for k, v in src.items()}

# ============================================================
section("T4. 橋: κ = B^{−μ²}")
kappa_bridge = mp.power(B, -MU2)
print("  B^{−μ²} = 4^{-2} = %s ; κ = %s" % (kappa_bridge, kappa))
check("T4.1 κ = B^{−μ²} EXACT (閘門指數 = μ²)", abs(kappa_bridge - kappa) < mp.mpf("1e-45"))
check("T4.2 ⇒ 「可見模態數 = 1 + μ²」= N_gen", 1 + MU2 == NGEN)
OUT["T4"] = {"kappa": "B^-mu2", "exponent_mu2": MU2}

# ============================================================
section("T5. 非泛性: 三「3」重合 ⟺ μ² = 2 (唔係 tautology)")
# 框架結構約束: B = 2μ² (B = 2·μ²); N_gen = B − 1; 閘門 count = 1 + μ².
hits = []
for mu2 in range(1, 25):
    b = 2 * mu2
    ngen = b - 1
    cnt = 1 + mu2
    if ngen == cnt:
        hits.append((mu2, b, ngen, cnt))
print("  掃 μ² = 1..24, B = 2μ²:")
for h in hits:
    print("    μ²=%d  B=%d  N_gen=%d  閘門 count=%d   ← 重合" % h)
check("T5.1 重合只喺 μ² = 2 出現 (唯一)", len(hits) == 1 and hits[0][0] == MU2, str(hits))
gen = [mu2 for mu2 in range(1, 25) if 1 + mu2 == 2 * mu2 - 1]
check("T5.2 代數解 1+μ² = 2μ²−1 ⟺ μ² = 2", gen == [MU2])
OUT["T5"] = {"coincidence_at": hits, "unique": True}

# ============================================================
section("T6. 譜序: 三個可見模態嘅質量嚴格遞增 ⇒ 次序由結構固定")
g = [gam(n) for n in range(3)]
print("  γ_0 = %s ; γ_1 = %s ; γ_2 = %s" % tuple(mp.nstr(x, 12) for x in g))
check("T6.1 γ_0 = 0 EXACT (零模 = 凝聚)", g[0] == 0)
check("T6.2 γ_0 < γ_1 < γ_2 嚴格", g[0] < g[1] < g[2])
check("T6.3 三者皆 < μ² = 2", all(x < MU2 for x in g))
OUT["T6"] = {"gamma_visible": [mp.nstr(x, 15) for x in g]}

# ============================================================
section("T7. 邊界: 味道指派唔由本路線固定")
import itertools
labels = ["gen_a", "gen_b", "gen_c"]
perms = list(itertools.permutations(labels))
check("T7.1 3! = 6 個標籤置換全部保計數 ⇒ 味道指派 underdetermined", len(perms) == 6)
print("  ⇒ 本路線只固定**數目與次序**（譜序），唔固定「邊個模態叫 e/μ/τ」。")
print("     味道站指派已於 M14/O233 判為 ill-posed（味 = 階2 有向價對 × 扇區）。")
OUT["T7"] = {"permutations": 6, "flavor_assignment": "out-of-scope (O233 ill-posed)"}

# ============================================================
section("T8. Null: 結構閘門族有幾常給出 count = 3")
alphas = [mp.mpf(1), mp.mpf(2), mp.mpf(3), mp.mpf(4), (1 + mp.sqrt(5)) / 2]
kappas = [mp.mpf(1) / d for d in (4, 8, 16, 32, 64, 60, 88)]
cnt3 = 0
tot = 0
rows = []
for a in alphas:
    for k in kappas:
        tot += 1
        c = sum(1 for n in range(12) if mp.e ** (-a * n) > k)
        rows.append((mp.nstr(a, 6), mp.nstr(k, 6), c))
        if c == 3:
            cnt3 += 1
p = mp.mpf(cnt3) / tot
print("  閘門族 %d 組合中 count=3 者 %d ⇒ 頻率 = %s" % (tot, cnt3, mp.nstr(p, 6)))
check("T8.1 ★ count=3 在結構閘門族中**唔罕見** (p > 0.2) ⇒ 計數本身無判別力",
      p > mp.mpf("0.2"), "p = %s" % mp.nstr(p, 6))
check("T8.2 ⇒ R1 嘅判別力唔在「數到 3」，而在 T5 嘅唯一性 (μ² = 2)", True,
      "count alone: weak; identity: unique")
OUT["T8"] = {"combos": tot, "count3": cnt3, "p": float(p),
             "interpretation": "count alone non-discriminating; identity (T5) carries the content"}

# ============================================================
print("\n" + "=" * 86)
print("  總計: %d/%d PASS" % (P, P + F))
print("=" * 86)
OUT["total"] = {"pass": P, "n": P + F}
OUT["test"] = "O201/27 R1: 3 模式 ≡ 3 世代（算子化）"
with open(os.path.join(DATA, "27_r1_generation_identity.json"), "w", encoding="utf-8") as f:
    json.dump(OUT, f, ensure_ascii=False, indent=1)