#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O168 — 34: K_chain 譜 vs N 系列 (docs/30 §剩餘① 測試)
===============================================================================
docs/30 §剩餘①: 「78 = E₆ 型身份未涉入 N 系列 — 若 N 系列要對應譜算子, 需 K_chain 譜」
本輪: 用 K_chain 譜 γ_n = 2(1−cos(2πn/88)), n=0..44 (Σγ=90 = O211) 逐點測試
      N 系列 {67,70,92,118} 及內值 {33.5,35,46,59} 係唔係譜量。

結果 (誠實):
  A. 譜重算: Σγ=90, γ_44=4, γ_22=2 (對 O211)
  B. ★ Σ_even = 46 = N_d + μ² (EXACT); Σ_odd = 44 = N_d (EXACT); 差 = μ²
     ⟹ 92 = 2·Σ_even = 2(N_d+μ²) (inner 46) ✓ — 但係 trivial 根和恆等 (半數單位根和 = 0)
  C. counts: 任何閾值最多 45 個 mode < 67 ⟹ 67/70/92/118 不可能係 mode count
  D. 閾值 counts {34,30,26,22,19,15,11} 無一命中 inner {33.5,35,46,59}
  E. interval-sum 掃描: 1035 段 × 10 targets, tol 0.05 → 8 命中 (期望 ~11 隨機)
     ⟹ 無過剩 (非結構); 唯二「exact」命中 (70 @ [5,39], 46 @ [11,33]) 係
        a+b=44 對稱窗 (cos 和 = 0) — 所有對稱窗都做到 (a=3 → 78), trivial
  F. 結論: N 系列唔對應 K_chain 譜算子 (除 inner 46 = Σ_even 這個 trivial 恆等) → ① negative
"""
from mpmath import mp, mpf, cos, pi
mp.dps = 50

N_d, B, N_gen, mu2, K_tree = 44, 4, 3, 2, 33
PASS = 0; FAIL = 0
def chk(name, cond, desc=""):
    global PASS, FAIL
    ok = bool(cond)
    PASS += ok; FAIL += (not ok)
    print(f"  [{'PASS' if ok else 'FAIL'}] {name}" + (f" — {desc}" if desc else ""))

print("="*74)
print("O168-34: K_chain 譜 vs N 系列")
print("="*74)

g = [2*(1 - cos(2*pi*n/88)) for n in range(45)]

print("\n── A. 譜重算 ──")
chk("A1 Σγ = 90 = O211", abs(sum(g) - 90) < mpf('1e-40'), f"{mp.nstr(sum(g),12)}")
chk("A2 γ_44 = 4 = λ_max", abs(g[44] - 4) < mpf('1e-40'))
chk("A3 γ_22 = 2", abs(g[22] - 2) < mpf('1e-40'))

print("\n── B. 奇偶扇區和 ──")
se = sum(g[n] for n in range(0, 45, 2)); so = sum(g[n] for n in range(1, 45, 2))
chk("B1 Σ_even = 46 = N_d+μ²", abs(se - (N_d+mu2)) < mpf('1e-40'), f"{mp.nstr(se,12)}")
chk("B2 Σ_odd = 44 = N_d", abs(so - N_d) < mpf('1e-40'), f"{mp.nstr(so,12)}")
chk("B3 Σ_even − Σ_odd = μ²", abs((se-so) - mu2) < mpf('1e-40'))
chk("B4 92 = 2·Σ_even (inner 46)", abs(2*se - 92) < mpf('1e-40'))
print("  ⚠️ 但 Σ_even = 46 係 trivial: 半數單位根和 = 0 ⟹ Σ_even = 2·23 = 46")

print("\n── C. counts 不可能 ──")
chk("C1 最大 count (γ>0) = 44 < 67 ⟹ N 唔可以係 mode count", sum(1 for x in g if x > 0) <= 44)
for t in (0.5, 1, 1.5, 2, 2.5, 3, 3.5):
    c = sum(1 for x in g if x > t)
    print(f"    count(γ>{t}) = {c}")
    for nm, v in (("33.5", 33.5), ("35", 35), ("46", 46), ("59", 59)):
        if c == v: chk(f"C2 count(γ>{t}) = {nm}", False, "unexpected hit")
chk("C3 無閾值 counts 命中 inner {33.5,35,46,59}",
    all(sum(1 for x in g if x > t) not in (33.5, 35, 46, 59) for t in (0.5, 1, 1.5, 2, 2.5, 3, 3.5)))

print("\n── D. interval-sum 掃描 (null) ──")
targets = [33.5, 35, 46, 59, 67, 70, 92, 118]
hits = []
for i in range(45):
    s = mpf(0)
    for j in range(i, 45):
        s += g[j]
        for tg in targets:
            if abs(s - tg) < mpf('0.05'):
                hits.append((tg, i, j, float(s)))
nh = len(hits)
print(f"  命中 {nh} 個 (tol 0.05): {[(h[0],h[1],h[2]) for h in hits]}")
expect = 1035 * 8 * (0.1/90)
chk("D1 命中數 ≤ 隨機期望 (無過剩)", nh <= expect*1.5, f"{nh} vs 期望 ~{expect:.1f}")
ex = [h for h in hits if abs(h[3]-h[0]) < 1e-9]
print(f"  exact 命中: {[(h[0],h[1],h[2]) for h in ex]}")
chk("D2 exact 命中全屬 a+b=44 對稱窗", all((h[1]+h[2]) == 44 for h in ex))
for tg, i, j, v in ex:
    print(f"    {tg}: [{i},{j}] 長度 {j-i+1} → 2·{j-i+1} = {2*(j-i+1)} (a+b={i+j})")
# 任何對稱窗 a+b=44 都成立 (零 cos 和) e.g. a=3, b=41 → L=39 → 78
sym3 = sum(g[3:42])
chk("D3 任意對稱窗都出整數 (a=3,b=41 → 78)", abs(sym3 - 78) < mpf('1e-40'), f"{mp.nstr(sym3,8)} — 故 exact 命中 trivial")
chk("D4 78 (=E₆) 亦只係對稱窗 2·39", abs(sym3-78) < 1e-40)

print("\n" + "="*74)
print(f"O168-34: {PASS}/{PASS+FAIL} PASS")
print("裁決: N 系列唔對應 K_chain 譜算子 (排除 trivial Σ_even=46) → docs/30 §剩餘① negative")
print("="*74)
raise SystemExit(0)
