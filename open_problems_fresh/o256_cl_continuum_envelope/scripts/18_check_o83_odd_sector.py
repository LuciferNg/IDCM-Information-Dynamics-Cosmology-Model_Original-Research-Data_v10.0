#!/usr/bin/env python3
"""
O256 — Script 18: 核查 O83 A3′ 44 奇模扇區 vs O256 44 模態 (2026-12-30 handoff)
=====================================================================
O83 2026-12-30 handoff 問: 「O83 已導出 44 奇模扇區 ℓ_n=44(n+½)=22(2n+1),
n=0..43, 全部 ≡22 mod 44 ⟹ 同你『44 模態權重 43.8% 未兌現』可能係同一扇區, 請核。」

本 script 核:
  A. O256 44 模態 = 88-ring 週期扇區 γ_n = 4sin²(nπ/88), n=1..44 (script 05 定義)
  B. O83 A3′ 44 奇模 = 反週期扇區 γ_k = 4sin²((2k+1)π/176), k=0..43
  C. 兩集互斥 (exact: 2n even vs ±(2k+1) odd mod 176)
  D. 合共 88 distinct = 176-ring 全譜 (k=1..88) = 2N_d
  E. A3′ ℓ set {22,66,...,1914} ≡ 22 mod 44
  F. TT 7 峰 (O48/O83 rung law) mod 44: 0/7 ≡22 ⟹ 唔在反週期扇區
  G. O83 週期 ℓ 映射 ℓ=44n 對 TT 峰 1/7 命中 (只 220)
  H. 「43.8% 未兌現」n=8..44 全在週期扇區
  I. O20 EE base 7 峰 6/7 在反週期扇區 (n≤43), 第7 n=50 越界
"""
import math, sys

PASS, FAIL, TOTAL = 0, 0, 0
def check(name, cond, detail=""):
    global PASS, FAIL, TOTAL
    TOTAL += 1
    if cond:
        PASS += 1
        print(f"  [PASS] {name} {detail}")
    else:
        FAIL += 1
        print(f"  [FAIL] {name} {detail}")

N_d = 44

print("="*76)
print("A. O256 44 模態 (週期扇區)")
print("="*76)
g_per = [4*math.sin(n*math.pi/88)**2 for n in range(1, 45)]   # γ_n, n=1..44
print(f"  γ_n = 4sin²(nπ/88), n=1..44: {len(g_per)} 值")
check("O256 44 模態 = 44 個 distinct γ", len(set(round(x,12) for x in g_per)) == 44)
G0 = [1/(4*math.sin(n*math.pi/88)) for n in range(1, 45)]
print(f"  G_n(0)=1/(4sin(nπ/88)): Σ={sum(G0):.4f} (script 17 §E) ")

print("\n" + "="*76)
print("B. O83 A3′ 44 奇模 (反週期/半位移扇區)")
print("="*76)
g_anti = [4*math.sin((2*k+1)*math.pi/176)**2 for k in range(44)]  # k=0..43 → odd 1..87
print(f"  γ = 4sin²((2k+1)π/176), k=0..43: {len(g_anti)} 值, "
      f"range [{min(g_anti):.5f}, {max(g_anti):.5f}]")
check("A3′ 44 奇模 distinct", len(set(round(x,12) for x in g_anti)) == 44)

print("\n" + "="*76)
print("C. ★ 兩集互斥 (exact parity) —「同一扇區?」")
print("="*76)
bad = 0
for n in range(1, 45):
    for k in range(44):
        if (2*n - (2*k+1)) % 176 == 0 or (2*n + (2*k+1)) % 176 == 0:
            bad += 1
print(f"  sin² 相等 ⟺ 2n ≡ ±(2k+1) mod 176; 2n even vs odd ⟹ 0 collisions")
check("互斥: 0 collisions (exact)", bad == 0, f"{bad}")
allg = sorted(g_per + g_anti)
ming = min(allg[i+1]-allg[i] for i in range(len(allg)-1))
check("union 88 distinct (numeric min gap > 1e-6)", ming > 1e-6, f"min gap {ming:.3e}")

print("\n" + "="*76)
print("D. 合共 = 176-ring 全譜 (88 distinct = 2N_d)")
print("="*76)
g176 = sorted(4*math.sin(k*math.pi/176)**2 for k in range(1, 89))
maxdiff = max(abs(a-b) for a,b in zip(allg, g176))
print(f"  union vs 176-ring k=1..88: maxdiff = {maxdiff:.2e}")
check("union = 176-ring 全譜", maxdiff < 1e-12)
check("88 = 2N_d 個 distinct γ", len(set(round(x,12) for x in allg)) == 88)

print("\n" + "="*76)
print("E. A3′ ℓ set ≡22 mod 44")
print("="*76)
ells = [22*(2*n+1) for n in range(44)]
print(f"  ℓ = 22(2n+1): {ells[0]}..{ells[-1]}, n=0..43, 44 值")
check("ℓ set 22..1914 共 44 值", ells[0] == 22 and ells[-1] == 1914 and len(ells) == 44)
check("全部 ≡ 22 mod 44", all(e % 44 == 22 for e in ells))

print("\n" + "="*76)
print("F. ★ TT 7 峰 (rung law) mod 44 — 落唔落反週期扇區?")
print("="*76)
M, F6, F8 = 33, 8, 21
def peak_pos(m):
    if m == 5:
        return 44*(M-F6) + F8
    return 44*(M - math.comb(9-m, 2)) + ((m-1)*9 % 25)
pk = [peak_pos(m) for m in range(1, 8)]
mods = [p % 44 for p in pk]
print(f"  rung law 7 峰: {pk}")
print(f"   mod 44:        {mods}")
check("TT 7 峰 0/7 ≡22 mod 44 (唔在反週期扇區)", all(mm != 22 for mm in mods), f"{mods}")
# 另一套 TT 峰記號 (O48 峰集) 同樣唔落
pk48 = [221, 527, 815, 1121, 1409]
m48 = [p % 44 for p in pk48]
print(f"  O48 峰集 mod44: {m48}")
check("O48 峰集 0/5 ≡22 mod 44", all(mm != 22 for mm in m48), f"{m48}")

print("\n" + "="*76)
print("G. O83 週期 ℓ 映射 ℓ=44n 對 TT 峰 (對照)")
print("="*76)
hits = [p for p in pk if p % 44 == 0]
print(f"  ℓ=44n 命中 TT 峰: {hits} / {pk}")
check("ℓ=44n 對 TT 峰 1/7 (只 220)", len(hits) == 1 and hits[0] == 220, f"{len(hits)}/7")
print("  ⟹ O83 A3′ ℓ 對映 (EE 對齊) 唔可直接做 O256 嘅 γ→ℓ 密度映射")

print("\n" + "="*76)
print("H. 「43.8% 未兌現」模態屬邊個扇區")
print("="*76)
frac = sum(G0[7:])/sum(G0)*100
print(f"  n=8..44 (37 模態) ΣG/ΣG_all = {frac:.1f}%")
check("n=8..44 屬週期扇區 (by construction n∈1..44) ⟹ 43.8%", abs(frac-43.8) < 0.5,
      f"{frac:.1f}%")
print("  ⟹ 「未兌現 43.8%」= 週期扇區; O83 A3′ 係反週期扇區 (互補, 唔同一)")

print("\n" + "="*76)
print("I. O20 EE base 7 峰 vs 反週期扇區 (O83 docs/09 §2 數字核)")
print("="*76)
ok = 0
for k in range(1, 8):
    ell = 44*(7*k+1) + 22
    n_idx = (ell-22)//44
    inside = (ell % 44 == 22) and n_idx <= 43
    ok += 1 if inside else 0
print(f"  ℓ_E = 44(7k+1)+22, k=1..7: 扇區內 {ok}/7")
check("O20 EE 6/7 在扇區內 (n≤43), 第7 n=50 越界", ok == 6 and (2222-22)//44 == 50)

print("\n" + "="*76)
print(f"RESULT: {PASS}/{TOTAL} PASS (FAIL={FAIL})")
print("答 O83: 唔係同一扇區 — O256 44 模態=週期扇區(γ=4sin²(nπ/88),n=1..44);")
print("        O83 A3′=反週期扇區(γ=4sin²((2k+1)π/176)); 互斥, union=176-ring 全譜=2N_d=88。")
sys.exit(0 if FAIL == 0 else 1)
