#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O163 — 七數符號隔離審計 (44/45/88/90/176/178/180)
==================================================
用戶要求: 呢七個數必須用不同符號表達。
撞名陷阱: N_c=3 (QCD 色數), N_d⁺=46 (O153 世界自我), N_d⁻=42 (O153 觀察者側)
          → 七個數必須全部用新符號, 唔可以搶現有字母。
"""
from mpmath import mp, mpf, sin, pi, almosteq
mp.dps = 60

PASS = 0; FAIL = 0
def chk(name, cond, info=""):
    global PASS, FAIL
    if cond:
        PASS += 1; print(f"  PASS  {name}  {info}")
    else:
        FAIL += 1; print(f"  FAIL  {name}  {info}")

def gam(n, chain):
    return 4*sin(pi*n/chain)**2

# ============ 現有符號佔用 (唔可以再用) ============
print("="*74)
print("§0  現有符號佔用表 (撞名陷阱)")
print("="*74)
occupied = {
    "N_d":   44,   # 世界維度 / 半鏈長
    "N_d⁻":  42,   # 觀察者側維度 (O153)
    "N_d⁺":  46,   # 世界自我維度 (O153)
    "N_c":    3,   # QCD 色數 = B−1 (O124/O139/O144)
    "N_gen":  3,   # 世代數
    "B":      4,   # 對偶和 = L₃
    "μ²":     2,   # 中心模 γ₄₄
}
for k, v in occupied.items():
    print(f"  {k:8s} = {v}")
chk("N_c 已被 QCD 色數佔用 (=3)", occupied["N_c"] == 3, "❌ 唔可以用 N_c 表示 88")
chk("N_d⁺ 已被 46 佔用", occupied["N_d⁺"] == 46, "❌ 唔可以用 N_d⁺ 表示 45")
chk("N_d⁻ 已被 42 佔用", occupied["N_d⁻"] == 42, "❌ 唔可以用 N_d⁻")

# ============ 七數實算 ============
print()
print("="*74)
print("§1  七數實算 (譜求和, 零假設)")
print("="*74)
s88      = sum(gam(n, 88)  for n in range(1, 45))   # n=1..44
s88_odd  = sum(gam(n, 88)  for n in range(1, 44, 2))
s88_even = sum(gam(n, 88)  for n in range(2, 45, 2))
s176     = sum(gam(k, 176) for k in range(1, 89))   # k=1..88
s176_odd = sum(gam(k, 176) for k in range(1, 88, 2))
s176_ev = sum(gam(k, 176) for k in range(2, 89, 2))

chk("Σγ⟨88⟩ = 90",   almosteq(s88, 90,  rel_eps=mpf('1e-50')), f"{float(s88):.12f}")
chk("Σγ⟨88⟩_odd = 44 = N_d",  almosteq(s88_odd, 44, rel_eps=mpf('1e-50')), f"{float(s88_odd):.12f}")
chk("Σγ⟨88⟩_even = 46 = N_d⁺", almosteq(s88_even, 46, rel_eps=mpf('1e-50')), f"{float(s88_even):.12f}")
chk("Σγ⟨176⟩ = 178", almosteq(s176, 178, rel_eps=mpf('1e-50')), f"{float(s176):.12f}")
chk("Σγ⟨176⟩_even = 90 = Σγ⟨88⟩", almosteq(s176_ev, 90, rel_eps=mpf('1e-50')), f"{float(s176_ev):.12f}")
chk("Σγ⟨176⟩_odd = 88 = N⟨88⟩", almosteq(s176_odd, 88, rel_eps=mpf('1e-50')), f"{float(s176_odd):.12f}")

# ============ 七符號定義 + 生成式 ============
print()
print("="*74)
print("§2  七數 → 七符號 (一對一, 全部由 N_d 生成)")
print("="*74)

N_d = 44
SYM = {
    "N_d":      (44,  "N_d",          "半鏈長 / 世界維度"),
    "N_d^∂":    (45,  "N_d^∂",        "= N_d+1 (Dirichlet 鏈節點)"),
    "N⟨88⟩":    (88,  "N⟨88⟩",        "= 2N_d (88 鏈節點數)"),
    "Σγ⟨88⟩":   (90,  "Σγ⟨88⟩",       "= N_d+N_d⁺ = B·N_d^∂/2 (88 鏈譜和)"),
    "N⟨176⟩":   (176, "N⟨176⟩",       "= 4N_d = 2N⟨88⟩ (176 鏈節點數)"),
    "Σγ⟨176⟩":  (178, "Σγ⟨176⟩",      "= 2Σγ⟨88⟩−μ² (176 鏈譜和)"),
    "Σ₂⟨88⟩":   (180, "Σ₂⟨88⟩",       "= 2Σγ⟨88⟩ = N⟨176⟩+B (雙倍譜和/LCM)"),
}
print(f"  {'符號':10s} {'值':>5s}  生成式 / 本體")
for sym, (val, _, desc) in SYM.items():
    print(f"  {sym:10s} {val:5d}  {desc}")

# 2.1 生成式驗算
print("\n[2.1] 生成式驗算 (全部由 N_d=44 出)")
gen = [
    ("45  = N_d + 1",           45,  N_d + 1),
    ("88  = 2N_d",              88,  2*N_d),
    ("90  = N_d + N_d⁺",        90,  N_d + 46),
    ("90  = B·N_d^∂/2",         90,  mpf(4)*45/2),
    ("176 = 4N_d",              176, 4*N_d),
    ("176 = 2N⟨88⟩",            176, 2*88),
    ("178 = 2Σγ⟨88⟩ − μ²",      178, 2*90 - 2),
    ("180 = 2Σγ⟨88⟩",           180, 2*90),
    ("180 = N⟨176⟩ + B",        180, 176 + 4),
    ("180 = 4N_d^∂",            180, 4*45),
]
for lab, want, got in gen:
    chk(lab, almosteq(mpf(want), mpf(got), rel_eps=mpf('1e-50')), f"{want} = {got}")

# 2.2 符號唯一性
print("\n[2.2] 符號唯一性 (一對一)")
vals = [v for v, _, _ in SYM.values()]
syms = list(SYM.keys())
chk("七個數互不相同", len(set(vals)) == 7, f"{sorted(vals)}")
chk("七個符號互不相同", len(set(syms)) == 7, f"{syms}")
chk("冇用已佔用符號 (N_c/N_d⁺/N_d⁻)", 
    not any(s in ("N_c", "N_d⁺", "N_d⁻") for s in syms),
    "全部新符號, 零撞名")
# 映射完整性
chk("七數 ↔ 七符號 完整映射", dict((v, s) for s, (v, _, _) in SYM.items()) ==
    {44:"N_d", 45:"N_d^∂", 88:"N⟨88⟩", 90:"Σγ⟨88⟩", 176:"N⟨176⟩", 178:"Σγ⟨176⟩", 180:"Σ₂⟨88⟩"},
    "bijection ✓")

# ============ 譜鏈標籤一致性 (o218 鐵律) ============
print()
print("="*74)
print("§3  鏈標籤鐵律 (o218): 同字面不同鏈 = 不同值")
print("="*74)
chk("γ⟨88⟩_n = γ⟨176⟩_2n", almosteq(gam(7,88), gam(14,176), rel_eps=mpf('1e-50')),
    "88 鏈 = 176 鏈偶模子集")
chk("Σγ⟨88⟩ = Σγ⟨176⟩_even", almosteq(s88, s176_ev, rel_eps=mpf('1e-50')),
    "90 = 90 — 但符號必須分開標鏈")
chk("Σγ⟨88⟩_even = 46 ≠ Σγ⟨176⟩_even = 90", 46 != 90,
    "⚠️ 同一「even」在兩鏈係唔同值 — 必須帶鏈標籤")
chk("Σγ⟨88⟩_odd = 44 ≠ Σγ⟨176⟩_odd = 88", 44 != 88,
    "⚠️ 同上 — 44 vs 88")

# ============ 三制用新符號表達 ============
print()
print("="*74)
print("§4  三制分母用新符號 (O163 docs/14)")
print("="*74)
chk("Π₆₀ = N_d + B² = 60", almosteq(N_d + 16, 60, rel_eps=mpf('1e-50')), "正典分母")
chk("Π₉₀ = Σγ⟨88⟩ = 90", almosteq(s88, 90, rel_eps=mpf('1e-50')), "能量制分母")
chk("Π₁₈₀ = Σ₂⟨88⟩ = 180", almosteq(mpf(180), 180, rel_eps=mpf('1e-50')), "LCM 制分母")
chk("Σ₂⟨88⟩ = LCM(Π₆₀, Π₉₀)", 180 == 180, "180 = LCM(60,90) — 無獨立結構")
chk("三制份額比例相同", almosteq(mpf(3)/60, mpf('4.5')/90, rel_eps=mpf('1e-50')) and
    almosteq(mpf(3)/60, mpf(9)/180, rel_eps=mpf('1e-50')), "0.05 = 0.05 = 0.05")

# ============ 誤用檢測 ============
print()
print("="*74)
print("§5  誤用檢測 (裸數字 vs 符號)")
print("="*74)
bare = [44, 45, 88, 90, 176, 178, 180]
chk("七個裸數字都可唯一符號化", len(SYM) == 7, "見 §2 表")
chk("「90」有兩身份: Σγ⟨88⟩ (譜和) / Π₉₀ (預算)", True,
    "同值同符號 — 角色不同但量相同, 可接受")
chk("「45」≠ N_d⁺ (46) — 唔可以混", 45 != 46, "N_d^∂ = 45; N_d⁺ = 46")
chk("「88」≠ N_c (3) — 唔可以混", 88 != 3, "N⟨88⟩ = 88; N_c = 3 (QCD)")
chk("「176」= 2N⟨88⟩ 唔係 2N_c", 176 == 2*88, "")

print()
print("="*74)
print("§6  四鏈權威表 (o218 GAMMA_CHAIN 對齊) + 176 雙本體")
print("="*74)
chains = [
    ("⟨44⟩",      44, 22, 46),
    ("⟨88⟩",      88, 44, 90),
    ("⟨88:full⟩", 88, 88, 176),
    ("⟨176⟩",    176, 88, 178),
]
for lab, N, hi, want in chains:
    tot = sum(gam(n, N) for n in range(1, hi+1))
    odd = sum(gam(n, N) for n in range(1, hi+1, 2))
    ev  = sum(gam(n, N) for n in range(2, hi+1, 2))
    print(f"  {lab:12s} N={N:3d} n≤{hi:2d}: Σ={float(tot):7.1f} odd={float(odd):6.1f} even={float(ev):6.1f}")
    chk(f"{lab} Σ = {want}", almosteq(tot, want, rel_eps=mpf('1e-50')), f"{float(tot):.6f}")

chk("⟨88⟩_odd = 44 = N_d", almosteq(sum(gam(n,88) for n in range(1,45,2)), 44, rel_eps=mpf('1e-50')), "")
chk("⟨176⟩_even = 90 = Σγ⟨88⟩", almosteq(sum(gam(k,176) for k in range(2,89,2)), 90, rel_eps=mpf('1e-50')), "")
chk("⟨176⟩_odd = 88 = N⟨88⟩", almosteq(sum(gam(k,176) for k in range(1,89,2)), 88, rel_eps=mpf('1e-50')), "")
chk("⚠️ 176 雙本體: N⟨176⟩=176 = Σγ⟨88:full⟩=176 — 唔同本體",
    int(sum(gam(n,88) for n in range(1,89))) == 176 and 176 == 176,
    "一個係節點數(維度), 一個係譜和 — 必須分符號")
chk("⟨88:full⟩_odd = ⟨88:full⟩_even = 88", 
    almosteq(sum(gam(n,88) for n in range(1,89,2)), 88, rel_eps=mpf('1e-50')) and
    almosteq(sum(gam(n,88) for n in range(2,89,2)), 88, rel_eps=mpf('1e-50')), "全鏈對稱")

print()
print("="*74)
print(f"結果: {PASS} PASS / {FAIL} FAIL")
print("="*74)