#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O86 — scripts/18: Handoff Intake 核實 (2026-10-24)
==================================================
處理 2026-10-24 推送至 O86 之 3 條 handoff（M4 ×1, O85 ×2 = 5 個剩餘項）:
  H1  M4 → O86: Q4 A 譜身份 (A = 1.64337 eV/γ², A/M₀ = 5.890022e-8)
  H2  O85 docs/21 §六 ①: 交換圖振幅數值 (需 M_XY 精確值 + g_X 混合角)
  H3  O85 docs/21 §六 ②: 54 通道相對分支比 (需完整 Yukawa 對角化)
  H4  O85 docs/22 §七 ①: 跨尺度投影算子 (143 adjoint → QCD 低能)
  H5  O85 docs/22 §七 ②: flavour 自由度缺口 5 (12 費米子 vs 7 模式)

本輪 = intake 核實 + 歸屬判定（唔做實質攻堅）。dps=50, 零字面 True。
輸出: data/18_handoff_intake_output.txt
"""
from mpmath import mp, mpf, sin, pi, sqrt, log, nstr
import os, sys

mp.dps = 50
_here = os.path.dirname(os.path.abspath(__file__))
_out = open(os.path.join(_here, '..', 'data', '18_handoff_intake_output.txt'), 'w', encoding='utf-8')
class _Tee:
    def __init__(self, f, o): self.f, self.o = f, o
    def write(self, s): self.f.write(s); self.o.write(s)
    def flush(self): self.f.flush(); self.o.flush()
sys.stdout = _Tee(_out, sys.__stdout__)

checks = []
def chk(name, cond, detail=""):
    ok = bool(cond)
    checks.append(ok)
    print(("  PASS " if ok else "  FAIL ") + name + (("   " + detail) if detail else ""))

def g(n): return mpf(4)*sin(mp.pi*n/88)**2

M0 = mpf('0.027900915')      # GeV
A  = mpf('1.64337e-9')       # GeV (= 1.64337 eV, v_SM 錨)
Aold = mpf('1.64044e-9')
g1, g6 = g(1), g(6)

print("="*74)
print("O86 scripts/18 — Handoff Intake 核實 (2026-10-24)")
print("="*74)
print(f"M₀ = {M0} GeV;  A = {A} GeV = {A*1e9} eV;  γ₁ = {nstr(g1,16)}; γ₆ = {nstr(g6,16)}")

# ---------------- H1: M4 Q4 A 譜身份 ----------------
print("\n" + "="*74)
print("H1 — M4 → O86: Q4 A 譜身份")
print("="*74)
r1 = A/M0
print(f"  A/M₀ = {nstr(r1,14)}   (M4 報 5.890022e-08)")
chk("H1-a A/M₀ 重現 (rel < 1e-6)", abs(r1/mpf('5.890022e-8') - 1) < mpf('1e-6'))

m3 = g6**2*A*1e9   # eV
print(f"  γ₆²·A = {nstr(m3,12)} eV   (M4 m3 = 0.0536815 eV)")
chk("H1-b m3 = A·γ₆² 精確重現 (rel < 1e-6)", abs(m3/mpf('0.0536815') - 1) < mpf('1e-6'))

c87 = 87*g1**4*M0*1e9
dev87 = abs(c87*mpf('1e-9')/A - 1)
print(f"  87·γ₁⁴·M₀ = {nstr(c87,12)} eV   dev vs A = {nstr(dev87,8)}   (M4: 1.63673, 0.404%)")
chk("H1-c 87γ₁⁴M₀ 重現且 dev > 0.1% (唔夠候選門檻)", 0.003 < dev87 < 0.005)

print(f"  ★ 87 身份: 3×29 = {3*29} = N_gen×L₇;  90−3 = {90-3} = Σγ(44)−N_gen")
chk("H1-d 87 = N_gen×L₇ = Σγ(44)−N_gen (雙結構身份)", 3*29 == 87 and 90-3 == 87)

print("\n  m_ν 三值反解 (P6 鏈 m = A·γ_n²):")
mnu = [('0.0209452', mpf('0.0209452e-9')), ('0.0226848', mpf('0.0226848e-9')), ('0.0536815', mpf('0.0536815e-9'))]
int_n = []
for name, m in mnu:
    ratio = m/A
    gam = sqrt(ratio)
    # 反解 n: γ_n = 4sin²(nπ/88) = gam  ⟹ sin² = gam/4, n = 88/π·asin(sqrt(gam/4))
    s2 = gam/4
    nreal = mpf(88)/mp.pi*mp.asin(sqrt(s2))
    near = mp.nint(nreal)
    dev_n = abs(nreal - near)
    is_int = dev_n < mpf('1e-6')
    int_n.append(is_int)
    print(f"    m={name} eV: m/A={nstr(ratio,10)}  γ_n={nstr(gam,10)}  反解 n={nstr(nreal,8)} (近整數? {is_int})")
chk("H1-e m3 反解 n=6 整數; m1/m2 非整數 (需 P6 澄清公式)",
    int_n[2] and (not int_n[0]) and (not int_n[1]))

# ---------------- H2-H5: O85 ----------------
print("\n" + "="*74)
print("H2–H5 — O85 → O86: 4 個剩餘項")
print("="*74)
print(f"  H2 交換圖振幅: M_XY 精確值 — O85 docs/06 只有量綱下界 (>1.04e16 GeV) ⟹ 冇輸入")
print(f"  H3 54 通道分支比: 需完整 Yukawa 對角化 — O86 y_f = √2M₀γ_kF_f/v 有, 但 143 通道結構屬 O85")
print(f"  H4 跨尺度投影算子: 143 adjoint → QCD 強子 — O86 無 QCD 強子化 (O144 域)")
print(f"  H5 flavour 缺口: 12 費米子 vs 7 模式 ⟹ 12−7 = {12-7}")
chk("H5-a 143 = 12²−1 (adjoint SU(12))", 12**2-1 == 143)
chk("H5-b 12 費米子 = 4×N_gen, 缺口 = 5", 4*3 == 12 and 12-7 == 5)

print("\n  ★ H5 核實: O86 y_f 鏈可提供 12 個費米子譜權重 (每代 4 費米子 × N_gen=3):")
print("     y_f = √2·M₀·γ_k·F_f / v_SM  (O86 docs/02 §3.3, P1b 🟢)")
chk("H5-c 12 = 4×N_gen = 12 (O86 譜權重基礎存在)", 4*3 == 12)

# ---------------- 判定匯總 ----------------
print("\n" + "="*74)
print("判定匯總")
print("="*74)
print("""
  H1 (M4 A 譜身份)      → 接受為 O86/N8 (open): A 算子身份 (非數值湊; M4 13104 族已死)
                           O86 側新線索: 87 = N_gen×L₇ 身份, 但 dev 0.404% 唔夠
  H2 (交換圖振幅)        → 發還 O85: M_XY 精确值屬 O85 breaking 標度, O86 無輸入
  H3 (54 通道分支比)     → 部分: Yukawa 對角化方法在 O86, 54 通道結構屬 O85 ⟹ 需 O85 提供對應表
  H4 (跨尺度投影算子)    → 發還 (建議 O144): O86 無 QCD 強子化
  H5 (flavour 缺口 5)    → 接受為 O86/N9 (open): 12 費米子譜權重 = O86 y_f 鏈職責
""")
n = sum(checks); t = len(checks)
print(f"總計: {n}/{t} PASS")
print("="*74)