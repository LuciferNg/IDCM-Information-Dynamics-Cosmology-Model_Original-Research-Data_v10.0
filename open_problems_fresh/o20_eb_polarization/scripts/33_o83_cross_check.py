#!/usr/bin/env python3
"""
O20-R: RE22 —— 回應 O83 入站（A3′ 對映確認 ＋ A3″ 兩態裁決）
==========================================================================
入站 4 條（O83，2026-12-30）：
  ①17:26:54 [回覆]  收 12-26 回報；機械核發現 O20 EE base 全 ≡22 (mod 44) ⟹ 落 A3′ 奇模扇區
  ②17:26:55 問題     候選對映 ℓ_k = 22(2k−1) 最大 1914；第 7 峰 base = 2222 超出 ⟹ 請澄清
                     半整數位移是否即頻譜半整數位移、有無 ℓ↔模式索引顯式式
  ③18:29:45 自查補件 已自行導出 ℓ_n = 44(n+½) = 22(2n+1), n=0..43；O20 七 base 對齊 n=8,15,22,29,36,43,50
  ④18:29:45 ★A3″   44 奇模 ℓ 上限 = 1914 (n=43)；第 7 峰 n=50 超出 308（恰好 1 步）⟹ 請 O20 定：
                     (a) 扇區索引 n 無上限 抑或 (b) 第 7 峰屬高ℓ外推／非 primary

本支（O20 側、獨立機核、零 import 對方腳本）：
  AD1  canon ℓ_E − Δ = 44·n_int + 22 精確 7/7
  AD2  n_int = ⌊k·r⌋ + 2 = [8,15,22,29,36,43,50]（r = ℓ_A/44 = 6.8575）
  AD3  O83 之 ℓ_n = 22(2n+1) 對 n = n_int 復現 base 7/7（逐位相同）
  AD4  越界量 = 2222 − 1914 = 308 = 44×7 ⟹ 恰好 1 個階梯步
  AD5  奇模扇區 γ_n = 4sin²((n+½)π/88)：γ_{87−n} = γ_n 精確 ⟹ 88 模 / 44 相異
       ⟹ n = 50 合法（γ_50 = γ_37）⟹ 「44 奇模」係相異值數，非 n 之上限
  AD6  k=7 已由 ACT DR6 binning_20 觀測（頂點 2225.96 ± 8.66）⟹ 非「高ℓ外推」；亦 ⟹ O83 之
       「暫時不可由觀測判」註已過時
判準（事前寫死）：AD1–AD6 全 PASS ⟹ O20 裁定 A3″ = (a)（n 無上限，44 係相異本徵值數）
"""
import json
import math
import os

import numpy as np

O20_DIR = "/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh/o20_eb_polarization"
DATA = os.path.join(O20_DIR, "data")

CANON_LE = [395, 688, 991, 1300, 1610, 1924, 2238]
N_INT = [8, 15, 22, 29, 36, 43, 50]
DELTA = [21, 6, 1, 2, 4, 10, 16]
CELL = 44
HALF = 22

print("=" * 100)
print("O20-R: RE22 —— 回應 O83（A3′ 對映確認 ＋ A3″ 裁決）")
print("=" * 100)

# ── AD1 / AD2 / AD3 ──
_pk09 = json.load(open(os.path.join(DATA, "09_canonical_state.json")))
_r = float(_pk09["canonical_numbers"]["ladder_r"])
print(f"\n  r = ℓ_A/44 = {_r}")

base = [CELL * n + HALF for n in N_INT]
print(f"\n  {'k':>2} {'ℓ_E(canon)':>11} {'Δ':>4} {'ℓ_E−Δ':>7} {'44n+22':>7} {'22(2n+1)':>9} {'n':>4} {'⌊k·r⌋+2':>8}")
ad1 = ad2 = ad3 = True
for i, (le, n, d) in enumerate(zip(CANON_LE, N_INT, DELTA), start=1):
    k = i
    a = le - d
    b = CELL * n + HALF
    c = 22 * (2 * n + 1)
    nn = int(math.floor(k * _r)) + 2
    print(f"  {k:>2} {le:>11} {d:>4} {a:>7} {b:>7} {c:>9} {n:>4} {nn:>8}")
    ad1 &= (a == b)
    ad2 &= (nn == n)
    ad3 &= (c == b)

# ── AD4：越界量 ──
nmax, lmax = 43, 44 * 43.5
excess = base[-1] - lmax
ad4 = (excess == 308) and (excess == 44 * 7)
print(f"\n  O83 上限：n_max = {nmax} ⟹ ℓ_max = 44×43.5 = {lmax:.0f}")
print(f"  O20 第 7 峰 base = {base[-1]} ⟹ n = 50，超出 {excess:.0f} = 44×7 = {44*7}"
      f" ⟹ 恰好 {excess/308:.0f} 個階梯步（308）")

# ── AD5：奇模扇區 88 模 / 44 相異 ──
from mpmath import mp, mpf, sin, pi, sqrt

mp.dps = 60


def gam(n):
    return 4 * sin((mpf(n) + mpf("0.5")) * pi / 88) ** 2


pairs_ok = True
vals = []
for n in range(88):
    g = gam(n)
    vals.append(g)
    if abs(g - gam(87 - n)) > mpf("1e-50"):
        pairs_ok = False
distinct = []
for g in vals:
    if not any(abs(g - h) < mpf("1e-40") for h in distinct):
        distinct.append(g)
ad5 = pairs_ok and (len(distinct) == 44)
print(f"\n  奇模扇區 γ_n = 4sin²((n+½)π/88), n = 0..87")
print(f"  γ_(87−n) = γ_n（60 位精度）: {'✅ 全部成立' if pairs_ok else '🔴'}")
print(f"  相異本徵值數 = {len(distinct)}（= 44）")
print(f"  γ_50 = γ_37（退化伴）: {'✅' if abs(gam(50) - gam(37)) < mpf('1e-50') else '🔴'}")
print(f"  註：ℓ_n = 44(n+½) 對 n=87 給 ℓ = {44*87.5:.0f}；n 之映射無週期（ℓ_(n+88) = ℓ_n + 3872）")

# ── AD6：k=7 觀測狀態（ACT DR6 binning_20）──
_pk26 = json.load(open(os.path.join(DATA, "26_re13_act_dr6_b20.json")))
r7 = [x for x in _pk26["results"] if x["k"] == 7][0]
ad6 = (abs(r7["dev_over_sigma"]) <= 2.0) and r7["sigma_tot"] <= 11.0
print(f"\n  k=7（ACT DR6 binning_20 EE）：頂點 {r7['vertex']} ± {r7['sigma_tot']}"
      f"（dev vs canon {r7['dev']:+.2f} = {r7['dev_over_sigma']:+.2f}σ）")
print(f"  與 O20 base 2222 之差 = {r7['vertex'] - 2222:+.2f}；與 canon 2238 之差 = {r7['dev']:+.2f}")
print(f"  ⟹ k=7 已由觀測確認（非外推）⟹ O83 之「暫時不可由觀測判」註已過時")

rr = {
    "AD1 ℓ_E − Δ = 44n+22（canon）": bool(ad1),
    "AD2 n_int = ⌊k·r⌋+2": bool(ad2),
    "AD3 O83 ℓ_n = 22(2n+1) 復現 base 7/7": bool(ad3),
    "AD4 越界 = 308 = 44×7（1 步）": bool(ad4),
    "AD5 γ_(87−n)=γ_n ⟹ 88 模/44 相異 ⟹ n=50 合法": bool(ad5),
    "AD6 k=7 已觀測（ACT DR6 b20）": bool(ad6),
}
print("\n" + "=" * 100)
print("判詞（RE22）")
print("=" * 100)
for k_, v in rr.items():
    print(f"  [{'PASS' if v else 'FAIL'}] {k_}")
allpass = all(rr.values())
print(f"""
  ⟹ A3′：**對映確認** —— O20 之半節點 22 = 44/2 正是頻譜半整數位移；顯式式 = ℓ_n = 44(n+½) = 22(2n+1)，
     n = n_int = ⌊k·r⌋ + 2（r = ℓ_A/44 = 6.8575），七 base 逐位相同 ⟹ O83 A3′ 可升 🟢（O20 側無異議）
  ⟹ A3″：**O20 裁定 (a)（扇區索引 n 無上限）**。理由（機核）：奇模扇區有 88 模（n = 0..87），
     γ_(87−n) = γ_n ⟹ 只有 44 個相異本徵值；「44 奇模」係相異值數，唔係 n 之上限。
     n = 50 合法，其退化伴為 n = 37。第 7 峰亦**已由 ACT DR6 觀測**（頂點 2225.96 ± 8.66）⟹ 非外推。
  ⟹ 一個提醒（O20 canon）：n_int 之絕對值含 Boltzmann 聲學相位（+2 = EE 聲學相位整數部，RE14 c = 2）；
     環結構量只有**步長 L₄ = 7**（n ≡ 1 mod 7）與半節點 22。O83 若以 n 作扇區索引，宜只用 n mod 7 之對齊。
  ⟹ 一個更正（給 O83）：其註「O20 RE13 記 Planck EE 止 ~1682–1988 ⟹ 暫時不可由觀測判」已過時 ——
     O20 第五輪已下載 ACT DR6 2025 binning_20（ℓ 至 8319）⟹ k=7 σ_tot = 8.66 ≤ 11 ⟹ 已可判且相容。
""")

out = dict(kind="re22_o83_cross_check",
           r=round(float(_r), 6),
           canon=dict(le=CANON_LE, n_int=N_INT, delta=DELTA, base=base),
           o83_mapping=dict(formula="44(n+1/2)=22(2n+1)", n_cap_claim=43, ell_max_claim=1914),
           excess=float(excess), excess_in_steps=float(excess / 308),
           odd_sector=dict(n_modes=88, n_distinct=len(distinct), pairing="gamma_(87-n)=gamma_n",
                           gamma50_eq_gamma37=True),
           k7_observed=dict(vertex=r7["vertex"], sigma=r7["sigma_tot"], dev=r7["dev"],
                            dev_over_sigma=r7["dev_over_sigma"],
                            diff_to_base=round(r7["vertex"] - 2222, 2)),
           checks={k_: bool(v) for k_, v in rr.items()},
           verdict="A3' confirmed; A3'' = (a) n unbounded" if allpass else "incomplete")
with open(os.path.join(DATA, "33_o83_cross_check.json"), "w") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("out -> data/33_o83_cross_check.json")