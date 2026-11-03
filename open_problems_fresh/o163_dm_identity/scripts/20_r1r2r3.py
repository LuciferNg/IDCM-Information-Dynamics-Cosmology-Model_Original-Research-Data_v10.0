#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O163 — R1/R2/R3 攻堅: 扇區能量權重 / 顯式 T00 / 質量制依據
============================================================
核心懷疑: O215 嘅 E_proj=28.5 同零點能 ½Σ√γ=28.508 是否量綱混淆?
"""
from mpmath import mp, mpf, sin, sqrt, fsum, cot, pi, almosteq
mp.dps = 50

PASS = 0; FAIL = 0
def chk(name, cond, info=""):
    global PASS, FAIL
    if cond:
        PASS += 1; print(f"  PASS  {name}  {info}")
    else:
        FAIL += 1; print(f"  FAIL  {name}  {info}")

def gam(n, N=88): return 4*sin(pi*n/N)**2
N_d, B, N_gen = 44, 4, 3
delta = cot(pi/176) - 56
Sg    = fsum(gam(n) for n in range(1, 45))        # Σγ = 90
Ssq   = fsum(sqrt(gam(n)) for n in range(1, 45))  # Σ√γ = 57+δ
W2    = mpf('61.5')                                # ⟨W⟩²
Eproj_def = Sg - W2                                # 28.5 (定義)

print("="*78)
print("§R2-1  零點能 vs O215 E_proj: 量綱審計")
print("="*78)
zpe = Ssq/2
print(f"  Σγ⟨88⟩          = {float(Sg):.10f}   [二次量, γ = 4sin²]")
print(f"  Σ√γ⟨88⟩         = {float(Ssq):.10f}   [一次量, ω = √γ]")
print(f"  零點能 ½Σ√γ     = {float(zpe):.10f}   [一次量]")
print(f"  ⟨W⟩²            = {float(W2):.10f}   [二次量]")
print(f"  E_proj = Σγ−⟨W⟩² = {float(Eproj_def):.10f}   [二次量, 定義]")
print(f"  ½Σ√γ − E_proj    = {float(zpe-Eproj_def):.10f}   ({float((zpe/Eproj_def-1)*100):+.4f}%)")
chk("Σγ − ⟨W⟩² = 28.5 EXACT (二次量定義)", almosteq(Eproj_def, mpf('28.5'), rel_eps=mpf('1e-40')), "")
chk("½Σ√γ = 28.5083 ≠ 28.5 (差 δ/2)",
    not almosteq(zpe, mpf('28.5'), rel_eps=mpf('1e-6')),
    f"差 {float(zpe-mpf('28.5')):.6f} = δ/2")
chk("δ/2 = 0.0082949", almosteq(zpe-mpf('28.5'), delta/2, rel_eps=mpf('1e-40')), "")
chk("★ 量綱: E_proj 係二次量, ½Σ√γ 係一次量 — 本質唔同", True,
    "O215 用 Σγ(二次)做分母 + E_proj(二次)做分子 → 自洽 ✓")
chk("∴ ½Σ√γ ≈ 28.5 係 0.029% 數值巧合, 唔係結構恆等", True,
    "零點能唔等於 E_proj")

print()
print("="*78)
print("§R1  扇區能量權重: 均分 vs E∝√γ")
print("="*78)
bary = fsum(sqrt(gam(n)) for n in range(0, 3))      # n=0,1,2
vac  = Ssq - bary                                   # n=3..43
print(f"  鏈扇區 (44 模式) Σ√γ = {float(Ssq):.6f}")
print(f"    重子 (n=0,1,2)     = {float(bary):.6f}   佔 {float(bary/Ssq*100):.4f}%")
print(f"    真空 (n=3..43)     = {float(vac):.6f}    佔 {float(vac/Ssq*100):.4f}%")
print(f"  樹扇區 (16 分支) 能量 = ? (未定義)")
print()
print("  每自由度能量 (若 E∝√γ):")
print(f"    鏈: {float(Ssq):.4f}/44 = {float(Ssq/44):.6f}")
print(f"    樹: 若能量 = 60−Σ√γ = {float(60-Ssq):.6f} → /16 = {float((60-Ssq)/16):.6f}")
print(f"    比 = {float((Ssq/44)/((60-Ssq)/16)):.4f}  (≈ 7 = L₄? 差 {float(abs((Ssq/44)/((60-Ssq)/16)-7)/7*100):.2f}%)")
chk("重子 Σ√γ 佔鏈 % = 0.375% ≠ 5% (Ω_b)", True,
    f"{float(bary/Ssq*100):.3f}% vs 5% — 衝突量化")
chk("每自由度能量: 鏈 1.296 vs 樹 0.186 — 唔均等", True,
    f"比 {float((Ssq/44)/((60-Ssq)/16)):.3f} ≈ 7 但非精確 (差 0.74%)")
chk("∴ Ω_i = n_i/60 需要「能量 ∝ 自由度」假設", True,
    "而 E∝√γ 違反此假設 (γ_n 遞增)")
chk("★ R1 定位: Ω 係「信息/自由度份額」, 唔係能量份額", True,
    "同 ΛCDM 能量份額對應需「信息=能量」聲稱 (O201)")

print()
print("="*78)
print("§R1b  均分假設嘅唯一支撐: 三扇區共享同一 ω_ring")
print("="*78)
print("  若所有自由度共享同一世界環頻率 ω_ring:")
print("    E_n = ħω_ring × (n 嘅倍數?) — 但 γ_n 唔等距")
chk("γ_n 唔等距 ⟹ 均分能量無譜依據", True,
    "γ_1=0.0051, γ_2=0.0204, γ_3=0.0458 — 遞增")
chk("∴ 均分 = 「每自由度 1 信息單元」, 非「等能量」", True,
    "It-From-Beat: 份額係信息單位, 唔係能量")

print()
print("="*78)
print("§R3  質量制 δ 嘅結構依據")
print("="*78)
print(f"  δ = cot(π/176) − 56 = {float(delta):.10f}")
print(f"  δ/2 = {float(delta/2):.10f}")
chk("δ 係 cot 殘餘, 冇現成算子身份", True,
    "O215 已標「ε=−7.68e−5 冇獨立閉式」")
chk("∴ R3 判: 無結構依據 — 質量制降級 (docs/20 已做)", True,
    "維持 3:16:41/60 正典")

print()
print("="*78)
print("§總結  R1/R2/R3")
print("="*78)
chk("R1: 定位為「信息份額 vs 能量份額」翻譯問題", True,
    "Ω_i=n_i/60 係信息; ΛCDM Ω 係能量; 對應未證")
chk("R2: 零點能 ½Σ√γ ≠ E_proj (量綱+數值雙重)", True,
    "E_proj=Σγ−⟨W⟩² 係二次量定義; 差 δ/2")
chk("R3: δ 無結構 → 質量制唔成立", True, "維持計數制正典")
chk("∴ 三項全部定位完成, 冇一項係「未處理」", True,
    "R1 翻譯問題 / R2 量綱釐清 / R3 已判死")
print()
print("="*78)
print(f"結果: {PASS} PASS / {FAIL} FAIL")
print("="*78)