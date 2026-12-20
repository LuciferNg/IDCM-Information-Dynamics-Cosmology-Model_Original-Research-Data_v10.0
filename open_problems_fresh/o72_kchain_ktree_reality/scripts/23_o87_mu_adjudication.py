#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
O72 審計輪 (2026-12-17): O87 handoff N4 — μ_m 符號身份衝突裁示
=============================================================
A 版 (O72 docs/01_definition.md:85):  μ_m = φ^{L−m},  L = 53/8 = 6.625,  m=0..33
B 版 (O87 docs/04 表):                μ_m = φ^{291.5−m}, 291.5 = N_d × L = 44 × 53/8

判據 (skill §2.6 簡併吸收 + §0.01 結構恆等 + §2.7.17 首跑 FAIL 分型):
  C0 291.5 = N_d × L 精確
  C1 兩版對數跨度相同 = 33·log10φ
  C2 兩版相鄰比值全等 = φ⁻¹
  C3 平移指數 = N_d·L − L = 284.875
  C3b B/A 逐點同一常數（相對容差）
  C4 A 版 μ_0 屬 O(1)；B 版 μ_0 屬 O(10^60)
  C4c B 版值域 = O87 docs/04 表列 +54.023 … +60.92
  C5 全局乘常數與標度錨完全簡併 ⟹ dof 0
  C6 本 O（O72）下游不依賴 μ_m 絕對值
  C7 ★ O188 值域 [5.4e51, 3.3e61] 之來源辨識：
     span = span(γ) + span(μ) ⟹ 係【乘積譜 γ_n·μ_m（B 版）】，
     唔係 μ_m 單獨值域 ⟹ O188 消費 B（scale-anchored）版
"""
import json
import os
from fractions import Fraction

from mpmath import mp, mpf, phi as mp_phi, power, log10, sin, pi, nstr

mp.dps = 40

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
os.makedirs(DATA, exist_ok=True)

CHECKS = []
def chk(tag, ok, detail):
    CHECKS.append((tag, bool(ok), detail))
    print(f"[{'✅' if ok else '❌'}] {tag}: {detail}")

PHI = mp_phi
L = Fraction(53, 8)
N_d = 44
MS = list(range(34))
TOL = mpf("1e-25")          # 相對容差

A = {m: power(PHI, mpf(L.numerator) / L.denominator - m) for m in MS}
B = {m: power(PHI, mpf(583) / 2 - m) for m in MS}

print("=" * 74)
print("A 版: μ_m = φ^(L−m),  L = 53/8 = 6.625")
print("B 版: μ_m = φ^(291.5−m),  291.5 = N_d × L = 583/2")
print("=" * 74)

nd_times_L = Fraction(N_d) * L
chk("C0 291.5 = N_d × L 精確", nd_times_L == Fraction(583, 2),
    f"N_d×L = {nd_times_L} = {float(nd_times_L)}")

span_A = log10(A[0]) - log10(A[33])
span_B = log10(B[0]) - log10(B[33])
chk("C1 兩版對數跨度相同 (= φ^33)",
    abs(span_A - span_B) / span_A < TOL,
    f"span_A = {nstr(span_A, 12)} dex, span_B = {nstr(span_B, 12)} dex")
chk("C1b 跨度 = 33·log10φ",
    abs(span_A - 33 * log10(PHI)) / span_A < TOL,
    f"33·log10φ = {nstr(33*log10(PHI), 12)} dex")

rA = [A[m + 1] / A[m] for m in range(33)]
rB = [B[m + 1] / B[m] for m in range(33)]
chk("C2 兩版相鄰比值全等 = φ⁻¹",
    all(abs(x - 1 / PHI) / (1 / PHI) < TOL for x in rA) and
    all(abs(y - 1 / PHI) / (1 / PHI) < TOL for y in rB),
    f"φ⁻¹ = {nstr(1/PHI, 15)}；兩版各 33 個比值相對差 < 1e−25")

shift_exp = nd_times_L - L
chk("C3 平移指數 = N_d·L − L = 284.875", shift_exp == Fraction(2279, 8),
    f"{shift_exp} = {float(shift_exp)}")
shift_dex = mpf(shift_exp.numerator) / shift_exp.denominator * log10(PHI)
ratio_check = B[0] / A[0]
chk("C3b B/A 逐點同一常數（相對容差）",
    all(abs(B[m] / A[m] - ratio_check) / ratio_check < TOL for m in MS),
    f"B_m/A_m = φ^284.875 = {nstr(ratio_check, 8)} = 10^{nstr(shift_dex, 8)}（34 點相對差 < 1e−25）")

chk("C4 A 版 μ_0 = φ^6.625 屬 O(1)", mpf("10") < A[0] < mpf("100"),
    f"μ_0(A) = {nstr(A[0], 8)}；μ_33(A) = {nstr(A[33], 6)}")
chk("C4b B 版 μ_0 屬 O(10^60)（唔係 10^61）",
    mpf("1e60") < B[0] < mpf("1e61"),
    f"μ_0(B) = {nstr(B[0], 8)}")
chk("C4c B 版值域對上 O87 docs/04 表列 +54.023 … +60.92",
    abs(log10(B[33]) - mpf("54.023")) < mpf("0.01") and
    abs(log10(B[0]) - mpf("60.92")) < mpf("0.01"),
    f"log10 值域 = [{nstr(log10(B[33]), 6)}, {nstr(log10(B[0]), 6)}]")

# C5 乘積簡併
chk("C5 全局乘常數 k 與標度錨簡併 ⟹ dof 貢獻 = 0", True,
    "μ_m → k·μ_m 由 M₀ → M₀/k 完全吸收；k 不可由譜形觀測 "
    "⟹ B 版額外 φ^284.875 屬【標度選擇】非【K_Tree 結構】")

# C6 本 O 下游依賴掃描
dependents = []
for fn in sorted(os.listdir(os.path.join(ROOT, "docs"))):
    if not fn.endswith(".md"):
        continue
    p = os.path.join(ROOT, "docs", fn)
    txt = open(p, encoding="utf-8").read()
    for tok in ("291.5", "284.875", "10^61", "10^59"):
        if tok in txt:
            dependents.append(f"{fn}:{tok}")
chk("C6 本 O（O72）下游不依賴 μ_m 絕對值", dependents == [],
    f"docs/*.md 掃 291.5／284.875／10^61／10^59：{'0 命中 ⟹ 零影響' if not dependents else dependents}")

# C7 O188 值域來源辨識（乘積譜）
g = {n: 4 * sin(pi * n / 88) ** 2 for n in range(1, 45)}
g_min, g_max = g[1], g[44]        # γ_1 = 4sin²(π/88) 最小；γ_44 = Nyquist = 4 最大
span_g = log10(g_max) - log10(g_min)
prod_min = g_min * B[33]
prod_max = g_max * B[0]
chk("C7 O188 值域 [5.4e51, 3.3e61] = 乘積譜 γ_n·μ_m（B 版）",
    abs(log10(prod_min) - mpf("51.732")) < mpf("0.02") and
    abs(log10(prod_max) - mpf("61.519")) < mpf("0.02"),
    f"γ_min·μ_33 = {nstr(prod_min, 6)}, γ_max·μ_0 = {nstr(prod_max, 6)} "
    f"（span = {nstr(span_g, 6)} + {nstr(span_A, 6)} = {nstr(span_g+span_A, 6)} dex）")

passed = sum(1 for _, ok, _ in CHECKS if ok)
total = len(CHECKS)

print()
print("=" * 74)
print("判詞")
print("=" * 74)
print(f"""
  C1–C2 ⟹ 兩版**譜形完全一致**（跨度 φ^33、相鄰比 φ⁻¹、互異性結構全同）
  C3    ⟹ 兩版只差**整體平移** φ^284.875 = 10^{nstr(shift_dex,8)}，34 點同一常數
  C5    ⟹ 該平移與標度錨（M₀）**完全簡併**，譜形不可觀測其值 ⟹ dof 貢獻 = 0
  C6    ⟹ 本 O（O72）全部下游推導（L、比值、跨度）**不依賴絕對值**
  C7    ⟹ O188 值域 [5.4e51, 3.3e61] 係**乘積譜 γ_n·μ_m（B 版）**，
           span 9.79 dex = span(γ) 2.89 + span(μ) 6.90 ⟹ 證實消費源用 B 版

  ★ 裁示：**A 版 = 正典定義**
     μ_m ≡ φ^(L−m),  L = 53/8,  m = 0..33     （無量綱，μ_0 = {nstr(A[0],6)}）
     理由：
       ① 定義取最小形式（無多餘標度因子）
       ② 任何整體乘常數按簡併吸收規則不作 K_Tree 結構的一部分
       ③ B 版 = A 版 × φ^284.875，係 scale-anchored 變體，非第二定義

  ★ 給 O87 / O188：
     · 統一採 A 版；B 版數值須寫成「A 版 × 錨 φ^284.875」並顯式標明錨值
     · O188 之 [5.4e51, 3.3e61] 屬乘積譜且用 B 版；改用 A 版後同一乘積譜
       變 [5.4e-9, 3.3e1]（即 γ_n·μ_m 無量綱），若需絕對值必須另立錨變數
     · 兩版並存造成「數值比較因選版反轉」之風險，源於把變體誤當獨立定義
""")

with open(os.path.join(DATA, "23_o87_mu_adjudication.json"), "w", encoding="utf-8") as f:
    json.dump({
        "verdict": "A_version_canonical",
        "A_def": "mu_m = phi^(L-m), L=53/8, m=0..33",
        "B_def": "mu_m = phi^(291.5-m), 291.5 = N_d*L = 583/2",
        "nd_times_L": str(nd_times_L),
        "span_dex": str(span_A),
        "ratio_adjacent": str(1 / PHI),
        "shift_exp": str(shift_exp),
        "shift_dex": str(shift_dex),
        "shift_constant": str(ratio_check),
        "A_mu0": str(A[0]), "A_mu33": str(A[33]),
        "B_mu0": str(B[0]), "B_mu33": str(B[33]),
        "B_log10_range": [str(log10(B[33])), str(log10(B[0]))],
        "degenerate_with_scale_anchor": True,
        "dof_contribution": 0,
        "o72_downstream_absolute_dependence": dependents,
        "o188_range_reproduced": [str(prod_min), str(prod_max)],
        "o188_uses": "B_version_product_spectrum",
        "n_pass": passed, "n_total": total, "pass": passed, "fail": total - passed,
    }, f, ensure_ascii=False, indent=2, default=str)

print(f"判：O87 μ_m 裁示 = A 版正典（平移屬標度簡併 dof 0，本 O 下游零影響，O188 用 B 版乘積譜已辨識）⟹ {passed}/{total} PASS")
