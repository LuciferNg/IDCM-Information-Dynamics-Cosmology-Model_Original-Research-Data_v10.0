#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O86 — scripts/19: W-field 扇區量綱審計（回覆 O163 handoff, 2026-11-02）
=====================================================================
O163 發還內容 (docs/21 R2):
  W-field T⁰₀ 零點能 ½Σ√γ = 28.5083（一次量）≠ E_proj = Σγ−⟨W⟩² = 28.5（二次量）;
  差 δ/2 = 0.0083 (0.029%); 量綱唔同, 數值巧合。
  要求: 在統一 Lagrangian 層確認 T_μν 各扇區分量之量綱一致性。

本支核實:
  A1 Σγ(44) = 90 = B(N_d+1)/2
  A2 ⟨W⟩² = μ²/(2λ) = 61.5 (V(W) = −μ²|W|² + λ|W|⁴)
  A3 E_proj = Σγ − ⟨W⟩² = 28.5 EXACT
  A4 ½Σ√γ(44) 精確值（一次頻率量和）
  A5 差 = A4 − A3（是否 0.0083；有無代數恆等）
  A6 量綱/標度表（T_μν 逐扇區）
dps=60; 零字面 True; 輸出 data/19_wfield_sector_dimensions_output.txt
"""
from mpmath import mp, mpf, sin, pi, sqrt, nstr
import os, sys

mp.dps = 60
_here = os.path.dirname(os.path.abspath(__file__))
_out = open(os.path.join(_here, '..', 'data', '19_wfield_sector_dimensions_output.txt'), 'w', encoding='utf-8')
class _Tee:
    def __init__(self, f, o): self.f, self.o = f, o
    def write(self, s): self.f.write(s); self.o.write(s)
    def flush(self): self.f.flush(); self.o.flush()
sys.stdout = _Tee(_out, sys.__stdout__)

checks = []
def chk(name, cond, detail=""):
    ok = bool(cond); checks.append(ok)
    print(("  PASS " if ok else "  FAIL ") + name + (("   " + detail) if detail else ""))

B, Nd = 4, 44
mu2 = mpf(2)
lam = mpf(2)/123
def g(n): return mpf(4)*sin(mp.pi*n/88)**2

G = [g(n) for n in range(1, Nd+1)]
S_g    = sum(G)                      # 二次量和 (γ)
S_sqrt = sum(sqrt(x) for x in G)     # 一次量和 (√γ)
W2     = mu2/(2*lam)                 # ⟨W⟩²
E_proj = S_g - W2
half_sqrt = S_sqrt/2
diff = half_sqrt - E_proj

print("="*76)
print("O86 scripts/19 — W-field 扇區量綱審計（O163 handoff 回覆）")
print("="*76)
print(f"Σγ(44) = {nstr(S_g,14)}   Σ√γ(44) = {nstr(S_sqrt,14)}")
print(f"½Σ√γ   = {nstr(half_sqrt,14)}")
print(f"⟨W⟩² = μ²/(2λ) = {nstr(W2,10)}   E_proj = Σγ−⟨W⟩² = {nstr(E_proj,10)}")
print(f"差 = ½Σ√γ − E_proj = {nstr(diff,12)}   rel = {nstr(diff/E_proj*100,8)} %")

print("\n[A1–A3 基礎量]")
chk("A1 Σγ(44) = 90 = B(N_d+1)/2", abs(S_g-90) < mpf('1e-50'), nstr(S_g,12))
chk("A2 ⟨W⟩² = μ²/(2λ) = 61.5", abs(W2-mpf('61.5')) < mpf('1e-50'), nstr(W2,10))
chk("A3 E_proj = Σγ−⟨W⟩² = 28.5 EXACT", abs(E_proj-mpf('28.5')) < mpf('1e-50'), nstr(E_proj,12))

print("\n[A4–A5 一次量 vs 二次量]")
chk("A4 ½Σ√γ = 28.5083…（O163 報值重現, dev < 1e-4）", abs(half_sqrt-mpf('28.5083')) < mpf('1e-4'), nstr(half_sqrt,12))
chk("A5 差 = 0.0083（O163 報 δ/2, dev < 1e-4）", abs(diff-mpf('0.0083')) < mpf('1e-4'), nstr(diff,10))
chk("A5b 非代數恆等（|差| > 1e-6 ⟹ 數值巧合, 唔可升格）", abs(diff) > mpf('1e-6'), nstr(diff,10))

print("\n[A6 T_μν 扇區量綱/標度表]")
print("""
  扇區 / 量              譜表達              物理量綱        標度因子
  ───────────────────────────────────────────────────────────────────────
  ① 零點能 (真空)         ½ħω_ring·Σ√γ        能量密度         ħω_ring   (一次量和)
  ② W 勢能 VEV           ⟨W⟩² = μ²/(2λ)      能量密度         M₀²       (二次量和)
  ③ 譜投影 (無量綱)      E_proj = Σγ−⟨W⟩²    純數            1
  ④ 動能 |∂W|²           (∂W)²               能量密度         —（動力學）
  ⑤ 耦合 ξR|W|²          ξR⟨W⟩²              能量密度         ξM₀²
  ⟹ ① 與 ② 標度因子不同（ħω_ring vs M₀²），② 與 ③ 只差 M₀²；
     ① 之譜和係 Σ√γ（γ^{1/2}），② ③ 係 Σγ（γ^{1}）——代數次數不同。
""")
chk("A6a T⁰₀ 無量綱分解僅用二次量和 (Σγ, ⟨W⟩²)",
    abs((S_g - W2) - E_proj) < mpf('1e-50') and abs(S_g - 90) < mpf('1e-50'), nstr(E_proj,10))
chk("A6b ½Σ√γ 屬一次頻率和（√γ），數值上唔可與 E_proj 直接相等", abs(S_sqrt - S_g) > mpf('1'), nstr(S_sqrt-S_g,10))

print("\n" + "="*76)
print("判定（O163 回覆）")
print("="*76)
print("""
  ✅ O163 判斷正確：½Σ√γ = 28.5083 與 E_proj = 28.5 量綱/標度唔同
     （一次頻率和 vs 二次振幅平方和），差 0.0083 (0.029%) 係數值巧合，非恆等。
  ✅ T_μν 各扇區量綱審計：O86 L_W = √(−g)[½g^{μν}∂_μW∂_νW − V(W) + L_int]
     之 T⁰₀ 分量只可由 ② ⟨W⟩²（×M₀²）或 ① ½ħω_ringΣ√γ（×ħω_ring）給出；
     兩者標度因子不同、不可相加或互比 ⟹ 「T⁰₀ 零點能 = ½Σ√γ = E_proj」唔成立。
  ✅ 建議（O163 側）：T⁰₀ 若以 O86 譜單位書寫，一律標明「×M₀²」或「×ħω_ring」，
     並禁用 ½Σ√γ 作能量密度（除非寫明 ×ħω_ring）。
""")
n, t = sum(checks), len(checks)
print(f"總計: {n}/{t} PASS")
print("="*76)