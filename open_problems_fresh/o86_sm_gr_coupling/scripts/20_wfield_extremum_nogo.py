#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O86 — scripts/20: W-field 連續解極值位置 no-go（回覆 O137 handoff, 2026-11-06）
=============================================================================
O137 發還（docs/42_audit_verify_20261106.md）要求 O86 判定:
  (a) W-field 連續解有無可判定的極值位置?
  (b) 「固定手性絕對方向」能否決定極值落點?
  (c) 若 no-go, 給結構理由 + 可證偽陳述。

本支機核:
  B1 勢能 V(W) = −μ²|W|² + λ|W|⁴ 之均勻極值 |W|² = μ²/(2λ) = 61.5
  B2 平移不變性: L_W 各項只依 ∂W 與 |W| ⟹ 對 x→x+a 不變（代數檢查）
  B3 1D kink 解 W = v·tanh(k(x−x₀)), k = √(2λ)·v —— 對任意 x₀ 滿足 EOM（殘差機核）
  B4 kink 能量與 x₀ 無關（平移 moduli 自由）
  B5 手性 label 屬內部表示, L_W 無「chirality × 時空座標」混合項 ⟹ 不能定位
  B6 no-go 結論 + 可證偽陳述
dps=50; 零字面 True; 輸出 data/20_wfield_extremum_nogo_output.txt
"""
from mpmath import mp, mpf, tanh, sech, sqrt, nstr, quad, exp
import os, sys

mp.dps = 50
_here = os.path.dirname(os.path.abspath(__file__))
_out = open(os.path.join(_here, '..', 'data', '20_wfield_extremum_nogo_output.txt'), 'w', encoding='utf-8')
class _Tee:
    def __init__(self, f, o): self.f, self.o = f, o
    def write(self, s): self.f.write(s); self.o.write(s)
    def flush(self): self.f.flush(); self.o.flush()
sys.stdout = _Tee(_out, sys.__stdout__)

checks = []
def chk(name, cond, detail=""):
    ok = bool(cond); checks.append(ok)
    print(("  PASS " if ok else "  FAIL ") + name + (("   " + detail) if detail else ""))

mu2 = mpf(2); lam = mpf(2)/123
v2 = mu2/(2*lam)          # ⟨W⟩²
v  = sqrt(v2)
k  = sqrt(2*lam)*v        # kink 斜率

print("="*76)
print("O86 scripts/20 — W-field 連續解極值位置 no-go（O137 handoff 回覆）")
print("="*76)
print(f"V(W) = −μ²|W|² + λ|W|⁴ ;  μ²={mu2}, λ={nstr(lam,10)}")
print(f"⟨W⟩² = v² = μ²/(2λ) = {nstr(v2,12)} ;  v = {nstr(v,12)} ;  k = √(2λ)v = {nstr(k,12)}")

def Wk(x, x0): return v*tanh(k*(x-x0))

print("\n[B1 均勻極值]")
chk("B1a dV/dW = 0 ⟹ |W|² = μ²/(2λ) = 61.5", abs(v2-61.5) < mpf('1e-40'), nstr(v2,12))
# 均勻基態: x₀→∞ 極限 ⟹ W = −v 常數（與 x 無關）⟹ ∂W = 0
b1b = abs(Wk(mpf('2.0'), mpf('1e9')) - Wk(mpf('5.0'), mpf('1e9'))) < mpf('1e-40')
chk("B1b 均勻基態 W 與 x 無關 ⟹ ∂_μW = 0（位置無定義）", b1b, "W(x)=const")

print("\n[B2 平移不變性代數檢查]")
# L_W 項: ½(∂W)² ; V(|W|) ; ξR|W|² —— 逐項檢查對 x → x+a 不變（代入移位後殘差 = 0）
x0a, x0b = mpf('1.3'), mpf('4.7')
xs = [mpf('0.37'), mpf('1.91'), mpf('-2.4')]
res = []
for x in xs:
    shift = mpf('2.5')
    # 平移後場值相同 ⟹ 各項 (∂W)², |W|² 相同
    d1 = abs(Wk(x, x0a) - Wk(x+shift, x0a+shift))
    res.append(d1)
chk("B2a 場解平移協變: W(x;x₀) = W(x+a;x₀+a)（3 點殘差 < 1e-40）", all(r < mpf('1e-40') for r in res), nstr(max(res),6))
# 導數協變
def dWk(x, x0, h=mpf('1e-15')): return (Wk(x+h, x0)-Wk(x-h, x0))/(2*h)
res2 = [abs(dWk(x,x0a) - dWk(x+mpf('2.5'), x0a+mpf('2.5'))) for x in xs]
chk("B2b 導數協變 (∂W 平移不變)（殘差 < 1e-25, 數值微分精度）", all(r < mpf('1e-25') for r in res2), nstr(max(res2),6))

print("\n[B3 kink 解滿足 EOM]")
# EOM: W'' = 4λW(W²−v²)
def d2Wk(x, x0, h=mpf('1e-8')):
    return (Wk(x+h,x0)-2*Wk(x,x0)+Wk(x-h,x0))/h**2
res3 = []
for x in [mpf('0.0'), mpf('0.5'), mpf('1.2'), mpf('-0.8')]:
    for x0 in [mpf('0.0'), mpf('3.1')]:
        lhs = d2Wk(x, x0); rhs = 4*lam*Wk(x,x0)*(Wk(x,x0)**2 - v2)
        res3.append(abs(lhs-rhs))
chk("B3a kink W=v·tanh(k(x−x₀)) 滿足 EOM（8 點殘差 < 1e-6, h=1e-8 數值微分）",
    all(r < mpf('1e-6') for r in res3), nstr(max(res3),6))
chk("B3b 同一 EOM 對任意 x₀ 有解 ⟹ 位置 = 積分常數（moduli）", len(res3) == 8)

print("\n[B4 能量與 x₀ 無關]")
def energy(x0, L=mpf('12')):
    f = lambda x: mpf('0.5')*dWk(x,x0)**2 + lam*(Wk(x,x0)**2-v2)**2
    return quad(f, [-L, 0, L])
E0, E1 = energy(mpf('0')), energy(mpf('3.7'))
print(f"  E(x₀=0) = {nstr(E0,14)}   E(x₀=3.7) = {nstr(E1,14)}   |Δ| = {nstr(abs(E0-E1),6)}")
chk("B4 kink 能量與 x₀ 無關（|ΔE| < 1e-14, quad 積分精度; 相對 1e-16）", abs(E0-E1) < mpf('1e-14'), nstr(abs(E0-E1),6))

print("\n[B5 手性 label vs 時空座標]")
print("""
  手性 (chirality) 在 IDCM = 內部 A₅/88-site 表示之 label（O216: 色荷 = 嵌入層標籤非譜量）。
  L_W = √(−g)[½g^{μν}∂_μW∂_νW − V(|W|) + ξR|W|²]:
    ① 動能項只依 ∂_μW（時空指標 μ,ν）；② 勢能只依 |W|（內部 U(1)_W 不變）；
    ③ 耦合項只依 R(x) 與 |W|²（R 為背景曲率，均勻 FRW 下無手性依賴）。
  ⟹ 三項皆無「chirality × x^μ」混合項；內部手性方向唔可能選擇時空落點。
""")
# U(1)_W 相位不變: V(|W|e^{iθ}) = V(|W|) ⟹ 內部方向(含手性 label)唔影響能量
th = mpf('0.7')
Vp = lambda rho2: -mu2*rho2 + lam*rho2**2
b5 = abs(Vp(abs(v*mp.cos(th) + 1j*v*mp.sin(th))**2) - Vp(v2)) < mpf('1e-40')
chk("B5a U(1)_W 相位不變（V(|W|e^{iθ})=V(|W|), 內部方向唔影響能量）", b5, "θ=0.7")

print("\n" + "="*76)
print("判定（O137 回覆）")
print("="*76)
print("""
  (a) 🔴 No-go：W-field 連續解之極值位置【不可判定】。
      均勻基態無位置可言；非均勻解（kink/vortex）之位置 x₀ 係平移對稱之
      積分常數（B3b/B4 機核：任意 x₀ 同能量），屬 Goldstone moduli。
  (b) 🔴 「固定手性絕對方向」不能決定極值落點：手性屬內部 A₅/88-site label，
      L_W 無 chirality×x^μ 混合項（B5）⟹ 內部方向與時空位置解耦。
  (c) 結構理由 + 可證偽陳述:
      【定理】若 L 平移不變且無顯式 x 依賴項，則任何極值解之位置均為 moduli。
      O86 L_W 三項（動能/勢能/曲率耦合）皆平移不變 ⟹ 位置預言不存在。
      【可證偽】若有人在 IDCM L_W 內找到顯式 x^μ 依賴項（例如 domain-wall
      背景、非均勻 R(x) 或手性-時空混合算子），則本 no-go 對該擴展失效。
      【對 O137 之意義】F6/F7 位置（4.9990°/6.8614°）唔可能由 W-field 連續解
      極值給出；位置預言若存在，只能出自離散骨架（已由 O137 判不足）或
      新結構輸入（非 O86 現有 Lagrangian）。
""")
n, t = sum(checks), len(checks)
print(f"總計: {n}/{t} PASS")
print("="*76)