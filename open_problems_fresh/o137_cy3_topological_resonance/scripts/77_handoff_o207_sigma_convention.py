#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""核 O207 更正：88-site vs 44-site Σγ_even/odd — 精確 mpmath"""
import mpmath as mp
mp.mp.dps = 50

def gam44(n):   # 44-site: γ_n = 4 sin²(nπ/88), n=1..44
    return 4*mp.sin(n*mp.pi/88)**2

def gam88(k):   # 88-site: γ_k = 4 sin²(kπ/176), k=1..88
    return 4*mp.sin(k*mp.pi/176)**2

print("=" * 70)
print("44-site  γ_n = 4sin²(nπ/88), n=1..44")
print("=" * 70)
S44 = sum(gam44(n) for n in range(1, 45))
S44_even = sum(gam44(n) for n in range(2, 45, 2))
S44_odd = sum(gam44(n) for n in range(1, 45, 2))
print(f"Σγ(1..44)     = {mp.nstr(S44, 12)}   (聲稱 90)")
print(f"Σγ_even       = {mp.nstr(S44_even, 12)}   (O207 聲稱 46)")
print(f"Σγ_odd        = {mp.nstr(S44_odd, 12)}   (O207 聲稱 44)")

print()
print("=" * 70)
print("88-site  γ_k = 4sin²(kπ/176), k=1..88")
print("=" * 70)
S88 = sum(gam88(k) for k in range(1, 89))
S88_even = sum(gam88(k) for k in range(2, 89, 2))
S88_odd = sum(gam88(k) for k in range(1, 89, 2))
print(f"Σγ(1..88)     = {mp.nstr(S88, 12)}   (應為 178 = 2×89)")
print(f"Σγ_even       = {mp.nstr(S88_even, 12)}   (O207 聲稱 88)")
print(f"Σγ_odd        = {mp.nstr(S88_odd, 12)}   (O207 聲稱 88)")
print(f"even+odd      = {mp.nstr(S88_even + S88_odd, 12)}")

print()
print("=" * 70)
print("閉式核對")
print("=" * 70)
print(f"4Σ_{{1}}^{{44}}sin²(nπ/88) 閉式: 4·(22.5) = 90       實算 {mp.nstr(S44,10)}")
print(f"4Σ_{{1}}^{{88}}sin²(kπ/176) 閉式: 4·(44.5) = 178     實算 {mp.nstr(S88,10)}")
print(f"B(N_d+1)/2 = 4·45/2 = 90                ⟹ {'✅ 符合 44-site' if abs(S44-90)<1e-30 else '✗'}")

print()
print("=" * 70)
print("★ O207 更正檢定：Σγ_even(88-site) = 88 而非 90？")
print("=" * 70)
print(f"88-site even = {mp.nstr(S88_even, 12)} ⟹ {'✅ O207 正確 (88)' if abs(S88_even-88)<1e-30 else '✗ 唔係 88'}")
print(f"44-site 總和   = {mp.nstr(S44, 12)} ⟹ {'✅ O207 正確 (90)' if abs(S44-90)<1e-30 else '✗'}")
print()
print("結論：若 O137 文檔寫「88-site Σγ_even = 90」則屬錯用 44-site 總和；Σγ=90 本身係 44-site 總和（正確）。")