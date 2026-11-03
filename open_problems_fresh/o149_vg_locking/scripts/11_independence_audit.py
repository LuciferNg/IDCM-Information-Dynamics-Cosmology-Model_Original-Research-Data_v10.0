#!/usr/bin/env python3
"""O149 script 11 — 目標獨立性審計（p_joint 嘅隱藏假設）
========================================================
問題: k-ladder 宣稱「2 個受抑制目標 2/2 命中」, p_joint = p1×p2。
      但 CKM 標準參數化中 V_ub = sinθ₁₃ e^{−iδ} ⟹ |V_ub| 同 sinθ₁₃
      係同一個物理參數嘅兩種表示, 唔係獨立事件。
      ⟹ p_joint 嘅獨立乘積假設失效, 要重估有效 p。
"""
import math, json, os
from fractions import Fraction
import mpmath as mp
mp.mp.dps = 40

PI = mp.pi
def w(n):  return 2*mp.sin(PI*n/88)
def beat(a,b): return abs(w(a)-w(b))

print("="*78)
print("1. sinθ₁₃ 與 |V_ub| 嘅關係")
print("="*78)
sin13 = mp.mpf('0.003508')   # PDG CKM θ₁₃
vub   = mp.mpf('0.00369')    # PDG |V_ub|
print(f"  sinθ₁₃(PDG)  = {mp.nstr(sin13,8)}")
print(f"  |V_ub|(PDG)  = {mp.nstr(vub,8)}")
print(f"  比值         = {mp.nstr(vub/sin13,8)}")
print("  標準參數化: V_ub = sinθ₁₃ e^{−iδ}")
print("  ⟹ |V_ub| 同 sinθ₁₃ 係同一參數; 5% 差異 = 測量誤差 (B→Xu lν vs UT fit)")
print("  ⟹ 兩個 k-ladder 目標係同一物理量嘅兩種參數化, 相關性 ≈ 1")

print()
print("="*78)
print("2. k-ladder 生成嘅兩個值")
print("="*78)
g2 = beat(42,43)/beat(10,31)
g3 = beat(41,42)/beat(3,37)
print(f"  k=2 → {mp.nstr(g2,12)}  vs sinθ₁₃ {mp.nstr(sin13,8)}  δ={mp.nstr(abs(g2-sin13)/sin13,4)}")
print(f"  k=3 → {mp.nstr(g3,12)}  vs |V_ub|  {mp.nstr(vub,8)}  δ={mp.nstr(abs(g3-vub)/vub,4)}")
print(f"  規則兩值之比 = {mp.nstr(g3/g2,8)}  (觀測比 = {mp.nstr(vub/sin13,8)})")
print("  ★ 規則生成兩個唔同值而兩者都命中 —— 呢點仍係非平凡結構,")
print("    但『2 個獨立命中』嘅統計框架唔成立。")

print()
print("="*78)
print("3. p 值重估")
print("="*78)
N_all = 831713
B = sorted(float(beat(i,j)) for i in range(1,45) for j in range(i+1,45))
R_all = sorted(b1/b2 for b1 in B for b2 in B if b2 > 1e-6)
R_all = [r for r in R_all if r < 10]
N_all = len(R_all)

def window(t, frac=0.01):
    n = sum(1 for r in R_all if t*(1-frac) < r < t*(1+frac))
    return n, Fraction(n, N_all)

n1,p1 = window(0.003508)
n2,p2 = window(0.00369)
print(f"  獨立假設 (舊): p_joint = {float(p1):.3e} × {float(p2):.3e} = {float(p1*p2):.3e}")
print(f"  相關性修正 (新): 有效獨立目標 = 1 ⟹ p_single ≈ {float(max(p1,p2)):.3e}")
print()
for R,label in [(25,'窄 σ,δ∈[-2,2]'), (49,'中'), (121,'寬 σ,δ∈[-5,5]')]:
    p_old = min(Fraction(1), R*p1*p2)
    p_new = min(Fraction(1), R*max(p1,p2))
    print(f"  R={R:3d} ({label}):")
    print(f"    舊 p_eff (獨立假設) = {float(p_old):.3e}")
    print(f"    新 p_eff (相關修正) = {float(p_new):.3e}  {'✅<0.01' if p_new<Fraction(1,100) else '🔴≥0.01'}")

print()
print("="*78)
print("4. 判定")
print("="*78)
p_new_wide = min(Fraction(1), 121*max(p1,p2))
print(f"""  多重比較 + 相關性雙重修正後 p_eff ≈ {float(p_new_wide):.2e} (寬規則族)。
  → 仍然 < 0.01, 但由『1e-7 極顯著』降為『~1e-3 邊緣顯著』。
  → k-ladder 嘅主要證據由 p 值轉向結構:
     (i) 精確閉式 (幾何恆等, Δ<1e-60)
     (ii) 自然終止 (Fib 超越線性 — 數論必然)
     (iii) 單一自由參數 m=6 (由 3 個選擇收斂)
  → 『2/2 受抑制扇區』應改述為『1 個物理參數 (θ₁₃  sector) 嘅 2 個參數化』。""")

out = os.path.join(os.path.dirname(__file__), "..", "data", "11_independence_audit.json")
with open(out,"w") as f:
    json.dump({"sin13":float(sin13),"vub":float(vub),"ratio":float(vub/sin13),
               "g2":float(g2),"g3":float(g3),"g3_over_g2":float(g3/g2),
               "p_single":float(max(p1,p2)),"p_joint_old":float(p1*p2),
               "p_eff":{f"R{R}":{"old":float(min(Fraction(1),R*p1*p2)),
                                  "new":float(min(Fraction(1),R*max(p1,p2)))} for R in (25,49,121)}},
              f, indent=2)
print(f"\n結果: {out}")