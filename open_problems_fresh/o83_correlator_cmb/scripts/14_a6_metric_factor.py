#!/usr/bin/env python3
"""
O83 — A6 度量因子 ℓ(ℓ+1)/2π 結構來源 (2026-12-30, 承接 P17 handoff 2026-12-23)

問題 (A6): 級聯振幅 A_m = {1, 4/9, 18/41, 9/49, 3/14, 16/121, 1/7} 對 Planck
真譜係吻合 **D_ℓ 比** (RMS 1.85%)，對 C_ℓ 比差 ≥7.17×。
問: 度量因子 D_ℓ = ℓ(ℓ+1)C_ℓ/(2π) 中 ℓ(ℓ+1) 同 2π 嘅結構來源。

本腳本四線 (全精確/機核，零曲線擬合):
  L1  ℓ(ℓ+1) = −∇²_{S²} 特徵值 (sympy 對 ℓ=1,2,3 顯式球諧函數逐個核)
  L2  2π = 4π/2 分解: (2ℓ+1)/(4π) 每極功率 × d/dlnℓ ⟹ 4π 立體角 ÷ 模式計數斜率 2
  L3  精確對數區間方差 L_ℓ vs D_ℓ: L/D = 1 − 1/(2(ℓ+1)) ⟹ |Δ| ≤ 0.227% (ℓ≥220)
  L4  Planck PR3 binned 譜三種口徑 (C_ℓ / D_ℓ / L_ℓ) 對級聯比逐一比對

結論導向: ℓ(ℓ+1) 同 2π 兩者皆為 S² 幾何 + 模式計數強制，**零自由度** ⟹ A6 唔係
IDCM 缺口；真命題收窄為 A6′: w_n² 為何坐落「每對數區間功率」而非「每模式功率」。
"""
import sys
from fractions import Fraction
from pathlib import Path

import mpmath as mp
import numpy as np
import sympy as sp

mp.mp.dps = 40

REPO = Path(__file__).resolve().parents[3]
PLANCK = REPO / "open_problems_fresh/o171_a5_partition_theory/data/planck"
BINNED = PLANCK / "COM_PowerSpect_CMB-TT-binned_R3.01.txt"

# 峰位 (docs/02 §4, 7 峰) 與級聯振幅 (docs/02 §4.1, 原 A_m/A_1)
ELL_PEAK = [220, 537, 810, 1014, 1121, 1340, 1412]
CASCADE = [
    Fraction(1, 1),
    Fraction(4, 9),
    Fraction(18, 41),
    Fraction(9, 49),
    Fraction(3, 14),
    Fraction(16, 121),
    Fraction(1, 7),
]

results = []


def chk(name, ok, detail=""):
    results.append((name, bool(ok), detail))
    print(f"{'✅' if ok else '❌'} {name}" + (f" — {detail}" if detail else ""))


# ─────────────────────────────────────────────────────────────
# L1: ℓ(ℓ+1) = −∇²_{S²} 特徵值 (sympy 顯式球諧)
# ─────────────────────────────────────────────────────────────
print("=" * 78)
print("L1  ℓ(ℓ+1) = −∇²_{S²} 特徵值 (sympy 顯式球諧函數)")
print("=" * 78)

th, ph = sp.symbols("theta phi", real=True)


def laplacian_s2(f):
    """−∇²_{S²} f = −[ (1/sinθ)∂_θ(sinθ ∂_θ f) + (1/sin²θ)∂²_φ f ]"""
    t1 = sp.diff(sp.sin(th) * sp.diff(f, th), th) / sp.sin(th)
    t2 = sp.diff(f, ph, 2) / sp.sin(th) ** 2
    return sp.simplify(-(t1 + t2))


# (ℓ, m, Y) — m=0 帶 Legendre；m=ℓ 極端方位
Y_LIST = [
    (1, 0, sp.cos(th)),
    (1, 1, sp.sin(th) * sp.exp(sp.I * ph)),
    (2, 0, 3 * sp.cos(th) ** 2 - 1),
    (2, 1, sp.sin(th) * sp.cos(th) * sp.exp(sp.I * ph)),
    (2, 2, sp.sin(th) ** 2 * sp.exp(2 * sp.I * ph)),
    (3, 0, 5 * sp.cos(th) ** 3 - 3 * sp.cos(th)),
    (3, 3, sp.sin(th) ** 3 * sp.exp(3 * sp.I * ph)),
    (4, 2, (7 * sp.cos(th) ** 2 - 1) * sp.sin(th) ** 2 * sp.exp(2 * sp.I * ph)),
]
l1_ok = True
l1_rows = []
for l, m, Y in Y_LIST:
    lam = laplacian_s2(Y)
    ratio = sp.simplify(lam / Y)
    want = sp.Integer(l * (l + 1))
    ok = sp.simplify(ratio - want) == 0
    l1_ok &= ok
    l1_rows.append((l, m, want, sp.nsimplify(ratio) if ok else ratio))
    print(f"   Y^{l}_{m}: −∇²Y/Y = {sp.simplify(ratio)!s:>6}   ℓ(ℓ+1) = {want}   {'✓' if ok else '✗'}")

chk("L1 −∇²_{S²}Y_ℓm = ℓ(ℓ+1)Y_ℓm  (8 個顯式球諧全中)", l1_ok,
    f"ℓ=1..4 共 {len(Y_LIST)} 個 (含 m=0 及 m=ℓ)")

# ─────────────────────────────────────────────────────────────
# L2: 2π = 4π/2 分解
# ─────────────────────────────────────────────────────────────
print()
print("=" * 78)
print("L2  2π 分解: 4π 立體角 ÷ 模式計數斜率 2")
print("=" * 78)
# 加法定理: ⟨δT(Ω)δT(Ω')⟩ = Σ (2ℓ+1)/(4π) C_ℓ P_ℓ(cosθ)
# ⟹ 每極累積方差 V(ℓ) = Σ_{ℓ'≤ℓ} (2ℓ'+1)C_{ℓ'}/(4π)
# ⟹ 每對數區間方差 dV/dlnℓ = ℓ(2ℓ+1)C_ℓ/(4π)
# ℓ(2ℓ+1) = 2ℓ²+ℓ ⟹ 主階 2ℓ² ⟹ 2π = 4π/2，其中 4π = |S²|，2 = lim (2ℓ+1)/ℓ
l = sp.Symbol("ell", positive=True)
slope = sp.limit((2 * l + 1) / l, l, sp.oo)
lead = sp.simplify(sp.series(l * (2 * l + 1) / (4 * sp.pi), l, sp.oo, 4).removeO())
print(f"   lim_(ℓ→∞) (2ℓ+1)/ℓ = {slope}")
print(f"   ℓ(2ℓ+1)/(4π) 主階 = {lead}  = ℓ²/(2π)  ⟸ 2π = 4π / {slope}")
chk("L2a 模式計數斜率 lim (2ℓ+1)/ℓ = 2", slope == 2)
chk("L2b ℓ(2ℓ+1)/(4π) 主階 = ℓ²/(2π)  ⟹ 2π = 4π/2",
    sp.simplify(sp.limit(l * (2 * l + 1) / (4 * sp.pi) / (l ** 2 / (2 * sp.pi)), l, sp.oo) - 1) == 0,
    "4π = |S²| (立體角), 分母 2 = 模式計數斜率")

# ─────────────────────────────────────────────────────────────
# L3: 精確對數區間方差 vs D_ℓ
# ─────────────────────────────────────────────────────────────
print()
print("=" * 78)
print("L3  精確對數區間方差 L_ℓ vs 慣例 D_ℓ")
print("=" * 78)
# L_ℓ ≡ ℓ(2ℓ+1)C_ℓ/(4π)  (精確, 用離散模式計數 2ℓ+1)
# D_ℓ ≡ ℓ(ℓ+1)C_ℓ/(2π)   (慣例, 用 λ_ℓ = ℓ(ℓ+1) 代替 ℓ²)
# L/D = [ℓ(2ℓ+1)/(4π)] / [ℓ(ℓ+1)/(2π)] = (2ℓ+1)/(2(ℓ+1)) = 1 − 1/(2(ℓ+1))
L3_rows = []
l3_ok = True
for L in ELL_PEAK:
    r = Fraction(2 * L + 1, 2 * (L + 1))
    want = 1 - Fraction(1, 2 * (L + 1))
    ok = (r == want) and (r < 1)
    l3_ok &= ok
    dev = float(want - 1) * 100
    L3_rows.append((L, r, dev))
    print(f"   ℓ={L:5d}: L/D = {r} = 1 − 1/{2*(L+1)} = {float(r):.8f}   dev = {dev:+.4f}%")
chk("L3 L/D = 1 − 1/(2(ℓ+1)) 精確有理，恆 <1", l3_ok)
max_dev = max(abs(d) for _, _, d in L3_rows)
chk(f"L3b 兩口徑最大差 {max_dev:.4f}% ≪ 級聯擬合 RMS 1.85%", max_dev < 0.25,
    f"ℓ≥{min(ELL_PEAK)} ⟹ 兩口徑不可區分 (差 {max_dev:.3f}% vs 1.85%)")

# ─────────────────────────────────────────────────────────────
# L4: Planck PR3 binned 真譜 — 三種口徑對級聯比
# ─────────────────────────────────────────────────────────────
print()
print("=" * 78)
print("L4  Planck PR3 binned 真譜: C_ℓ / D_ℓ / L_ℓ 三種口徑 vs 級聯 A_m/A_1")
print("=" * 78)

if not BINNED.exists():
    print(f"❌ 譜檔失蹤: {BINNED}")
    sys.exit(1)

dat = np.loadtxt(BINNED)
ell_b, D_b = dat[:, 0], dat[:, 1]
print(f"   譜檔: {BINNED.name}   {len(ell_b)} bins   ℓ = {ell_b[0]:.2f} … {ell_b[-1]:.2f}")

picked = []
for L in ELL_PEAK:
    i = int(np.argmin(np.abs(ell_b - L)))
    picked.append((L, ell_b[i], D_b[i]))

C_vals, D_vals, L_vals, V_vals = [], [], [], []
for L, lb, Db in picked:
    Cb = 2 * np.pi * Db / (lb * (lb + 1))          # C_ℓ = 2π D_ℓ / λ_ℓ
    Lb = lb * (2 * lb + 1) * Cb / (4 * np.pi)      # 精確每對數區間方差
    Vb = (2 * lb + 1) * Cb / (4 * np.pi)           # 每極總方差 (非對數)
    C_vals.append(Cb); D_vals.append(Db); L_vals.append(Lb); V_vals.append(Vb)
    print(f"   ℓ_peak={L:5d} → bin ℓ={lb:8.2f}  D_ℓ={Db:9.2f}  C_ℓ={Cb:10.3f}"
          f"  L_ℓ={Lb:9.2f}  V_ℓ={Vb:9.3f}")

conv = {"C_ℓ": C_vals, "D_ℓ": D_vals, "L_ℓ": L_vals, "V_ℓ(每極)": V_vals}
print()
print(f"   {'口徑':<12} {'RMS dev vs 級聯':>16}   {'m=2 比 (觀測/級聯 4/9)':>24}")
rms_map = {}
for name, vals in conv.items():
    ratios = [Fraction(vals[i] / vals[0]) for i in range(len(vals))]
    devs = []
    for i, A in enumerate(CASCADE):
        obs = ratios[i]
        dev = float(obs - A) / float(A) * 100
        devs.append(dev)
    rms = float(np.sqrt(np.mean(np.square(devs))))
    rms_map[name] = rms
    print(f"   {name:<12} {rms:>15.3f}%   {float(ratios[1]):>12.4f} vs {float(CASCADE[1]):.4f}"
          f"  ({devs[1]:+.2f}%)")

chk("L4a D_ℓ 口徑 RMS < 5% (級聯係 D_ℓ 空間)", rms_map["D_ℓ"] < 5.0,
    f"RMS = {rms_map['D_ℓ']:.3f}%")
chk("L4b C_ℓ 口徑明顯劣於 D_ℓ (差 >5×)",
    rms_map["C_ℓ"] > 5 * rms_map["D_ℓ"],
    f"C_ℓ RMS = {rms_map['C_ℓ']:.2f}% vs D_ℓ RMS = {rms_map['D_ℓ']:.3f}%"
    f"  ({rms_map['C_ℓ']/rms_map['D_ℓ']:.1f}×)")
chk("L4c D_ℓ 與 L_ℓ 兩口徑 RMS 差 < 0.5 百分點 (不可區分)",
    abs(rms_map["D_ℓ"] - rms_map["L_ℓ"]) < 0.5,
    f"ΔRMS = {abs(rms_map['D_ℓ']-rms_map['L_ℓ']):.3f} 百分點")

# ─────────────────────────────────────────────────────────────
print()
print("=" * 78)
n_pass = sum(1 for _, ok, _ in results if ok)
print(f"RESULT: {n_pass}/{len(results)} PASS")
print("=" * 78)
for name, ok, detail in results:
    print(f"  {'✅' if ok else '❌'} {name}")
print()
print("判詞:")
print("  A6 ⇒ 🟢 幾何因子, 零自由度 — ℓ(ℓ+1) = −∇²_{S²} 特徵值 (L1), 2π = 4π/2")
print("        (4π = |S²|, 2 = 模式計數斜率, L2); 慣例 D_ℓ 與精確對數區間方差 L_ℓ")
print("        只差 1/(2(ℓ+1)) ≤ 0.227% ⟹ 口徑無關 (L3/L4c)。")
print("  A6 唔係 IDCM 缺口: 兩因子皆由球面幾何 + 模式計數強制, 唔含可調參數。")
print("  ⟹ 真命題收窄為 A6′: w_n² 為何坐落「每對數區間功率」而唔係「每模式功率」")
print("        (C_ℓ 口徑差 "
      f"{rms_map['C_ℓ']/rms_map['D_ℓ']:.1f}×)。已在 root 01 §三 立 A6′。")
sys.exit(0)
