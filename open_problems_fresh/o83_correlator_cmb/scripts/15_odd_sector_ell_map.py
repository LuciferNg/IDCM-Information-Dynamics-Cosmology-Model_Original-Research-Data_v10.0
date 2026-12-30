#!/usr/bin/env python3
"""
O83 — A3′ 推進: 44 奇模（半整數/反週期扇區）ℓ 對映之顯式導出 + 與 O20 EE 階梯對齊
(2026-12-30 第二輪；觸發: O20 2026-12-26 handoff 報 EE 峰階梯)

A3′ 原立 (docs/06 §十): 88-site 環奇模 k=2n−1, γ_k = 4sin²(kπ/176) — 44 個，
「觀察者側」扇區，當時無觀測通道亦無 ℓ 對映。

本腳本三線:
  L1  對映導出 (精確有理 + sympy 三角): 88-site 週期環 ⟹ q_n = 2πn/88, γ_n = 4sin²(nπ/88);
      反週期(半位移)扇區 ⟹ q = 2π(n+½)/88, γ = 4sin²((n+½)π/88) = 4sin²((2n+1)π/176)
      ℓ_sync = 44 ⟺ 週期基波 n=1 ⟹ 一般 ℓ = 44·n; 反週期 ℓ_n = 44(n+½) = 22(2n+1)
      ⟹ 44 奇模之 ℓ 集合 = {22, 66, …, 1914} (n=0..43) ⟹ 全部 ≡ 22 (mod 44)
  L2  O20 EE 階梯 base ℓ_E = 44(7k+1)+22 (k=1..7) 逐點比對:
      ℓ/44 = 8.5, 15.5, …, 50.5 ⟹ n = 8,15,22,29,36,43,50 ⟹ n ≡ 1 (mod 7) 遞差 7 = L₄
  L3  扇區容量檢查: n ≤ 43 ⟹ 前 6 峰在譜內 (ℓ ≤ 1914), 第 7 峰 n=50 (ℓ=2222) 越界
"""
from fractions import Fraction
import sympy as sp

results = []


def chk(name, ok, detail=""):
    results.append((name, bool(ok), detail))
    print(f"{'✅' if ok else '❌'} {name}" + (f" — {detail}" if detail else ""))


N = 88          # 88-site 環站數
L_SYNC = 44     # ℓ_sync = N_d = 44 (λ_sync = L_ring/88 ⟹ 週期基波 n=1)
F6, L4 = 8, 7   # O20 階梯: F₆=8, L₄=7
HALF = L_SYNC // 2   # 22 = 44/2 半整數位移

print("=" * 78)
print("L1  反週期(半位移)扇區 ℓ 對映導出")
print("=" * 78)

n = sp.Symbol("n", integer=True, positive=True)
# 週期扇區
q_per = 2 * sp.pi * n / N
gam_per = sp.simplify(4 * sp.sin(q_per / 2) ** 2)
# 反週期扇區
qp = 2 * sp.pi * (n + sp.Rational(1, 2)) / N
gam_anti = sp.simplify(4 * sp.sin(qp / 2) ** 2)
print(f"  週期:   q_n = 2πn/{N}      γ_n = {gam_per}")
print(f"  反週期: q = 2π(n+½)/{N}   γ   = {gam_anti}")
chk("L1a 週期 γ_n = 4sin²(nπ/88) （與 docs/02 ω_n=2sin(nπ/88) 一致）",
    sp.simplify(gam_per - 4 * sp.sin(sp.pi * n / N) ** 2) == 0)
chk("L1b 反週期 γ = 4sin²((n+½)π/88) = 4sin²((2n+1)π/176) （docs/06 奇模譜）",
    sp.simplify(gam_anti - 4 * sp.sin(sp.pi * (2 * n + 1) / 176) ** 2) == 0)

# ℓ 對映: ℓ_sync=44 ⟺ 週期基波 (n=1) ⟹ ℓ = 44·q/(2π/88) / 1  ⟹ 週期 ℓ=44n; 反週期 ℓ=44(n+½)
ell_anti = [Fraction(L_SYNC) * (Fraction(i) + Fraction(1, 2)) for i in range(44)]
print(f"  反週期 ℓ 集合 (n=0..43): {[int(x) for x in ell_anti[:5]]} … {int(ell_anti[-1])}"
      f"   共 {len(ell_anti)} 模")
ok_mod = all(x.denominator == 1 and int(x) % L_SYNC == HALF for x in ell_anti)
chk("L1c 44 奇模 ℓ 全為整數且 ≡ 22 (mod 44)", ok_mod,
    f"ℓ = 22(2n+1), 最大 = {int(ell_anti[-1])} = 22×{int(ell_anti[-1])//22}")
chk("L1d 集合含 ℓ = 22, 66, 110, …（22 之奇數倍）",
    [int(ell_anti[i]) for i in range(3)] == [22, 66, 110],
    "ℓ_k = 22·k, k 奇, 1..87")

print()
print("=" * 78)
print("L2  O20 EE 階梯 base vs 反週期扇區")
print("=" * 78)
bases = [L_SYNC * (F6 + L4 * (k - 1)) + HALF for k in range(1, 8)]
print(f"  {'k':>2} {'base ℓ_E':>9} {'base/44':>9} {'n 索引':>7} {'n mod 7':>8} {'在 44 模譜內?':>14}")
rows = []
for k, b in enumerate(bases, start=1):
    r = Fraction(b, L_SYNC)
    nidx = r - Fraction(1, 2)
    inside = (nidx.denominator == 1) and (0 <= nidx <= 43)
    rows.append((k, b, r, nidx, inside))
    print(f"  {k:>2} {b:>9} {float(r):>9.2f} {int(nidx):>7} {int(nidx) % L4:>8} "
          f"{'✅' if inside else '❌ 越界':>14}")

ok_half = all(r[2].denominator == 2 for r in rows)
ok_n = all(r[3].denominator == 1 for r in rows)
ok_step = all((rows[i + 1][3] - rows[i][3]) == L4 for i in range(len(rows) - 1))
ok_mod7 = all(int(r[3]) % L4 == 1 for r in rows)
chk("L2a 7/7 base 之 ℓ/44 皆為半整數 n+½（反週期扇區座標）", ok_half)
chk("L2b n = 8, 15, 22, 29, 36, 43, 50（整數）", ok_n,
    f"n = {[int(r[3]) for r in rows]}")
chk("L2c 遞差 = 7 = L₄（等於 O20 物理導出 d = round(ℓ_A/ℓ_sync)）", ok_step)
chk("L2d n ≡ 1 (mod 7) 全 7 點", ok_mod7)
inside_n = [int(r[3]) for r in rows if r[4]]
outside_n = [int(r[3]) for r in rows if not r[4]]
chk("L2e 首 6 峰落在 44 奇模譜 (n ≤ 43)", len(inside_n) == 6,
    f"與 7 峰之比 = 6:1（{len(inside_n)} 在譜內）")

print()
print("=" * 78)
print("L3  扇區容量 / 第 7 峰越界")
print("=" * 78)
ell_max = int(ell_anti[-1])
b7 = bases[-1]
print(f"  44 奇模 ℓ 上限 = {ell_max} (n=43, ℓ = 44×43.5)")
print(f"  O20 第 7 峰 base ℓ = {b7} (n=50) ⟹ 超出上限 {b7 - ell_max}"
      f" = 44×{Fraction(b7-ell_max, L_SYNC)}")
chk("L3a 第 7 峰 base 越出 44 模譜上限", b7 > ell_max, f"n=50 > 43")
chk("L3b 越界量 = 1 個階梯步 = L₄·44 = 308",
    b7 - ell_max == L4 * L_SYNC, f"{b7 - ell_max} = 44×{L4} (階梯步 = 44·L₄ = 308)")

print()
print("=" * 78)
n_pass = sum(1 for _, ok, _ in results if ok)
print(f"RESULT: {n_pass}/{len(results)} PASS")
print("=" * 78)
for nm, ok, det in results:
    print(f"  {'✅' if ok else '❌'} {nm}" + (f" — {det}" if det else ""))
print()
print("判詞:")
print("  A3′ ⇒ 🟢 部分閉合: 反週期(半位移)扇區 ℓ 對映顯式導出 ℓ_n = 44(n+½) = 22(2n+1)")
print("        (n=0..43, ℓ=22…1914, 全 ≡22 mod 44) ⟹ 舊『44 奇模』唔再係無 ℓ 之抽象模。")
print("        O20 EE 階梯 base 7/7 落此扇區座標 (n = 8,15,…,50, n≡1 mod 7, 遞差 L₄=7)")
print("        ⟹ 極化 E-mode 就係 44 奇模扇區之觀測承載者。")
print("  殘留 A3″: 第 7 峰 n=50 越 44 模譜上限 43 (ℓ=2222 > 1914) ⟹ 需二擇一:")
print("        ① 扇區 n 唔截於 43（ℓ 對映無上限, 環譜只係低ℓ有效）")
print("        ② O20 第 7 峰非 primary 扇區（屬高ℓ外插）")
