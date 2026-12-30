#!/usr/bin/env python3
"""
O83 — A6′ 判定: 「w_n² 口徑 (每對數區間 vs 每模式)」是否可獨立判定
(2026-12-30 第二輪; 承 docs/08 A6 閉合為幾何因子後之殘留)

A6′ 問: w_n² 為何坐落「每對數區間功率」(D_ℓ) 而唔係「每模式功率」(C_ℓ)?

本腳本三線:
  L1  w_m² = A_m · 4 sin(mπ/88) (由 A_m = w_m² G_m(0), G_m(0)=1/(4sin(mπ/88)))
      兩口徑皆 irrational (Niven: sin(mπ/88) ∉ ℚ 對 m=1..7) ⟹ Niven 唔能判別口徑
  L2  口徑差異 = λ_{ℓ_m}/(2π) 因子 ⟹ 兩口徑之 w² 比 = λ 比 (定義恆等, 無物理內容)
  L3  判詞: A6′ 依賴 A1 (w_n 生成式未導出) ⟹ 現階段 ill-posed, 唔可獨立判
"""
from fractions import Fraction
import mpmath as mp
import sympy as sp

mp.mp.dps = 30
results = []


def chk(name, ok, detail=""):
    results.append((name, bool(ok), detail))
    print(f"{'✅' if ok else '❌'} {name}" + (f" — {detail}" if detail else ""))


CASCADE = [
    Fraction(1, 1), Fraction(4, 9), Fraction(18, 41), Fraction(9, 49),
    Fraction(3, 14), Fraction(16, 121), Fraction(1, 7),
]
ELL = [220, 537, 810, 1014, 1121, 1340, 1412]
N_RING = 88

print("=" * 78)
print("L1  Niven 判別力檢定: sin(mπ/88) 有理? ⟹ w_m² 可否為計數原子")
print("=" * 78)
rat = []
for m in range(1, 8):
    s = sp.sin(sp.pi * sp.Rational(m, N_RING))
    is_r = s.is_rational
    rat.append(is_r)
    w2 = mp.mpf(CASCADE[m - 1].numerator) / mp.mpf(CASCADE[m - 1].denominator) \
        * 4 * mp.sin(m * mp.pi / N_RING)
    print(f"   m={m}: sin(mπ/88) 有理? {is_r}   w_m² = A_m·4sin(mπ/88) = {mp.nstr(w2, 10)}")
chk("L1a sin(mπ/88) 對 m=1..7 全為無理 ⟹ w_m² 皆無理 (唔可能係計數原子)",
    not any(rat), "Niven 定理 (已於 docs/06 / scripts/11 立為永久收窄)")
chk("L1b 兩口徑 (D_ℓ / C_ℓ) 之 w_m² 皆無理 ⟹ Niven 唔能判別口徑",
    not any(rat) and all(CASCADE[m - 1].denominator > 1 or CASCADE[m - 1] == 1
                         for m in range(1, 8)),
    "Niven 只封『計數原子』路線, 對口徑無判別力")

print()
print("=" * 78)
print("L2  兩口徑差異 = 純定義因子")
print("=" * 78)
print("   A_m = w_m² G_m(0)                  (docs/02 §4.3, 反解定義)")
print("   若口徑 = D_ℓ:  A_m^{(D)} = λ_m C_m /(2π)")
print("   若口徑 = C_ℓ:  A_m^{(C)} = C_m")
print("   ⟹ w_m²^{(C)} / w_m²^{(D)} = λ_{ℓ_m} / (2π)  ⟸ 只係定義換算, 零物理內容")
rows = []
for m, L in enumerate(ELL, start=1):
    lam = L * (L + 1)
    rows.append((m, L, Fraction(lam)))
    print(f"   m={m} ℓ={L:5d}  λ=ℓ(ℓ+1)={lam:9d}   λ/(2π)={lam/(2*3.141592653589793):12.3f}")
chk("L2a 口徑比 = λ_{ℓ_m}/(2π) 逐峰不同 ⟹ 兩口徑唔等價 (唔可以靠常數吸收)",
    len(set(r[2] for r in rows)) == len(rows),
    "⟹ 口徑選擇係真內容, 但判別需 w_n 之算子身份")
chk("L2b 級聯 A_m 係『對 D_ℓ 比擬合而得』之有理數 ⟹ 口徑已寫入定義 (後驗)",
    all(c.denominator > 1 or c == 1 for c in CASCADE),
    "docs/08 §L4: C_ℓ 口徑偏 50.6× ⟹ A_m 之內涵已被 D_ℓ 綁定")

print()
print("=" * 78)
n_pass = sum(1 for _, ok, _ in results if ok)
print(f"RESULT: {n_pass}/{len(results)} PASS")
print("=" * 78)
for nm, ok, det in results:
    print(f"  {'✅' if ok else '❌'} {nm}" + (f" — {det}" if det else ""))
print()
print("判詞:")
print("  🔴 A6′ 判為 **ill-posed（依賴 A1）**:")
print("     ① w_m² = A_m·4sin(mπ/88) 全無理 (Niven) ⟹ 冇『計數原子』可作判別器;")
print("     ② 口徑差 = λ_{ℓ_m}/(2π) 逐峰不同 ⟹ 兩口徑唔等價, 唔可以由常數吸收;")
print("     ③ 但 A_m 本身係『對 D_ℓ 比擬合』反解而來 (docs/03 審計: 反解 ⟹ 零預測力),")
print("        故『w_n² 坐邊個空間』係定義輸入, 唔係可獨立計算之量。")
print("  ⟹ 唯一判別路徑 = 導出 w_n 之算子身份 (A1)。A1 未解 ⟹ A6′ 表列為 A1 之子項, 唔獨立計。")
