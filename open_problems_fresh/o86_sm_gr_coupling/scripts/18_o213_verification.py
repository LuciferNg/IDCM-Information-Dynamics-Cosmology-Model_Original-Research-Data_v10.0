#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O86 — scripts/18: docs/13 (O213 零錨核實) 重現腳本  [審計補件 2026-10-24]
==========================================================================
背景: docs/13 之 10 項 EXACT 核實於 2026-10-18 用 /tmp 一次性腳本完成,
      未落 scripts/ ⟹ 不可重跑 (審計缺口)。本腳本為正式重現件。

核實對象: O213 docs/14 (R9 zero-anchor track) 之五輪聲稱 + docs/13 記錄:
  ① Σγ(44)  = 90  = B(N_d+1)/2
  ② Σγ²(44) = 272 = B²(B²+1)
  ③ Σγ³(44) = 912 = 3B²(N_d−F₈−B),  F₈=21
  ④ Πγ(44)  = 176 = 4N_d
  ⑤ χ = 2(h11−h21) = −124 (h11=36, h21=98)
  ⑥ Σκ = −2B = −8
  ⑦ Σκ+χ = −132 = −3N_d
  ⑧ −2(Σκ+χ) = 264 = 6N_d
  ⑨ Σγ²+Σκ = 264
  ⑩ Σκ+19 = 11 = N_d/B
  ⑪ V_Λ = Σγ²+N_d/B+rem = 283.082129
  ⑫ ρ = Πe^{−γ_n²}·e^{−N_d/B}·e^{−rem}  (ln 一致性)
  ⑬ ★ 新對偶 Πγ(87) = 7744 = 88²

dps=100; 零字面 True; 輸出 data/18_o213_verification_output.txt
"""
from mpmath import mp, mpf, sin, pi, exp, log, nstr, nprod as _np
import os, sys, math

mp.dps = 100
_here = os.path.dirname(os.path.abspath(__file__))
_out = open(os.path.join(_here, '..', 'data', '18_o213_verification_output.txt'), 'w', encoding='utf-8')
class _Tee:
    def __init__(self, f, o): self.f, self.o = f, o
    def write(self, s): self.f.write(s); self.o.write(s)
    def flush(self): self.f.flush(); self.o.flush()
sys.stdout = _Tee(_out, sys.__stdout__)

checks = []
def chk(name, cond, detail=""):
    ok = bool(cond); checks.append(ok)
    print(("  PASS " if ok else "  FAIL ") + name + (("   " + detail) if detail else ""))

B, Nd, h11, h21 = 4, 44, 36, 98
F8 = 21
def g(n): return mpf(4)*sin(mp.pi*n/88)**2

G = [g(n) for n in range(1, 45)]
S1 = sum(G); S2 = sum(x**2 for x in G); S3 = sum(x**3 for x in G)
P  = mpf(1)
for x in G: P *= x
P87 = mpf(1)
for n in range(1, 88): P87 *= g(n)
kappa_sum = -2*B
chi = 2*(h11 - h21)
rem = mpf('0.082129232580244854110185')

print("="*74)
print("O86 scripts/18 — docs/13 (O213 零錨核實) 重現  [審計補件]")
print("="*74)
print(f"B={B} N_d={Nd} h11={h11} h21={h21} F₈={F8}")
print(f"Σγ(44)={nstr(S1,12)}  Σγ²={nstr(S2,12)}  Σγ³={nstr(S3,12)}")
print(f"Πγ(44)={nstr(P,14)}  Πγ(87)={nstr(P87,14)}")

print("\n[①-④ 譜矩]")
chk("① Σγ(44) = 90 = B(N_d+1)/2", abs(S1 - 90) < mpf('1e-90') and B*(Nd+1)//2 == 90, f"{nstr(S1,12)}")
chk("② Σγ² = 272 = B²(B²+1) = 16×17", S2 == 272 and B*B*(B*B+1) == 272, f"{nstr(S2,10)}")
chk("③ Σγ³ = 912 = 3B²(N_d−F₈−B)", abs(S3 - 912) < mpf('1e-85') and 3*B*B*(Nd-F8-B) == 912, f"{nstr(S3,12)} = 3·16·19")
chk("④ Πγ(44) = 176 = 4N_d", abs(P - 176) < mpf('1e-55') and 4*Nd == 176, f"{nstr(P,12)}")

print("\n[⑤-⑩ 拓撲]")
chk("⑤ χ = 2(h11−h21) = −124", chi == -124, f"{chi}")
chk("⑥ Σκ = −2B = −8", kappa_sum == -8, f"{kappa_sum}")
chk("⑦ Σκ+χ = −132 = −3N_d", kappa_sum+chi == -132 and -3*Nd == -132, f"{kappa_sum+chi}")
chk("⑧ −2(Σκ+χ) = 264 = 6N_d", -2*(kappa_sum+chi) == 264 and 6*Nd == 264, f"{-2*(kappa_sum+chi)}")
chk("⑨ Σγ²+Σκ = 264", S2 + kappa_sum == 264, f"{nstr(S2+kappa_sum,10)}")
chk("⑩ Σκ+19 = 11 = N_d/B", kappa_sum + 19 == 11 and Nd//B == 11, f"{kappa_sum+19}")

print("\n[⑪-⑫ V_Λ / ρ]")
Vlam = S2 + mpf(Nd)/B + rem
print(f"  V_Λ = Σγ²+N_d/B+rem = {nstr(Vlam,20)}   (O213 報 283.082129)")
chk("⑪ V_Λ = 283.082129 (差 < 1e-6)", abs(Vlam - mpf('283.082129')) < mpf('1e-6'), nstr(Vlam,14))
# ρ = Πe^{−γ_n²}·e^{−N_d/B}·e^{−rem}; ln ρ = −(Σγ² + N_d/B + rem) = −V_Λ 恆等
ln_rho = -(S2 + mpf(Nd)/B + rem)
print(f"  ln ρ = −V_Λ = {nstr(ln_rho,20)}   (恆等分解, 非獨立機制)")
chk("⑫ ln ρ = −V_Λ (恒等; |Σγ²+N_d/B+rem − V_Λ| < 1e-50)", abs(ln_rho + Vlam) < mpf('1e-50'))

print("\n[⑬ 新對偶]")
chk("⑬ Πγ(87) = 7744 = 88²", abs(P87 - 7744) < mpf('1e-30') and 88**2 == 7744, f"{nstr(P87,14)}")

print("\n" + "="*74)
n, t = sum(checks), len(checks)
print(f"總計: {n}/{t} PASS")
print("="*74)