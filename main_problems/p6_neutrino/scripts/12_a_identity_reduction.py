#!/usr/bin/env python3
"""
P6 scripts/12 — A 譜身份問題歸約（A 身份 ⟺ M_comp 身份）
============================================================
背景：M4/O142/O86 三輪掃「A 直接由譜常數族表達」全部 negative
      (M4: 13104 組合 0 命中, 密度 5.21%; O142: σ橋殘距 0.373; O86: 87γ₁⁴M₀ dev 0.404%)

本輪論證（唔掃族，做歸約）：
  A = v²/M_comp × 1e9
  ⟹ A/v² = 1e9/M_comp  （恆等）
  ⟹ 「A 嘅譜身份」等價於「M_comp 嘅譜身份」——同一個問題，唔係兩個
  ⟹ M_comp 身份 = O66 1/γ₆（量級）+ 1/76（O257 falsified ⟹ 機制唔存在）
  ⟹ A 身份 = 已判死方向嘅重新包裝；三輪掃描全滅係必然（look-elsewhere 三次）

並做精度預算：δA/A 由邊個主導（v vs M_comp）
"""
import math
from fractions import Fraction

PASS = FAIL = 0
def chk(name, got, want, tol=1e-9):
    global PASS, FAIL
    ok = abs(got-want) <= tol*max(1.0, abs(want))
    if ok: PASS += 1
    else: FAIL += 1
    print(f"[{'PASS' if ok else 'FAIL'}] {name}: {got:.12g} (want {want:.12g})")

N = 88
def g(n): return 4*math.sin(n*math.pi/N)**2
phi = (1+math.sqrt(5))/2
M_pl = 1.220910e19
v_sm = 246.2196
g4,g5,g6 = g(4),g(5),g(6)
D = g5-g4
L9 = phi**9-phi**(-9)
M_comp = M_pl*10**(-(1/g6-1/76))
A = v_sm**2/M_comp*1e9

print("="*80)
print("P6 scripts/12 — A 身份歸約驗證")
print("="*80)

print("\n[1] 恆等式：A/v² = 1e9/M_comp")
chk("A/v²", A/v_sm**2, 1e9/M_comp, 1e-12)
print(f"    A/v²      = {A/v_sm**2:.10e}")
print(f"    1e9/M_comp= {1e9/M_comp:.10e}  ⟹ 恆等（代數必然，非巧合）")

print("\n[2] 反向：由 M_comp 唯一確定 A（零額外自由度）")
A_from_M = v_sm**2*(1e9/M_comp)
chk("A(M_comp)", A_from_M, A, 1e-14)

print("\n[3] 精度預算：δA/A = 2δv/v + δM_comp/M_comp")
dv_rel = 5e-7      # v_SM 由 G_F 定義: δG_F/G_F ~ 5e-7 ⟹ δv/v = 半
dM_rel = 3e-2      # M_comp 量級 (O257; O57 92 十六期 2.96%)
dA = 2*dv_rel + dM_rel
print(f"    2δv/v          = {2*dv_rel:.2e}  (G_F 精度, 可忽略)")
print(f"    δM_comp/M_comp = {dM_rel:.2e}  (量級, O257)")
print(f"    ⟹ δA/A ≈ {dA*100:.2f}%  ——  100% 由 M_comp 貢獻, v 貢獻 {2*dv_rel/dA*100:.6f}%")
chk("δA/A 由 M_comp 主導（>99.9%）", dM_rel/dA, 1.0, 1e-3)

print("\n[4] v_SM 嘅地位（O142 自述）")
print("    O142 docs/01 自由度表: 「v = 246 GeV | 實驗輸入 | 1」")
print("    O142 開放項 #2: 「v = 246 GeV 的 IDCM 推導 — Higgs VEV 的幾何源」★★★（未推）")
print("    O142 docs/02_audit: 「冇結構鏈接到 v = 246 GeV」")
print("    ⟹ v 係繼承輸入（非 P6 引入參數）；A 含 1 個外部因子")

print("\n[5] 結論結構")
print("    A 身份 ≡ M_comp 身份  （代數等價，同一問題）")
print("    M_comp 身份: 主項 1/γ₆ 量級 + 1/76 修正 (O257 R1-R6 falsified, 機制唔存在)")
print("    ⟹ 「A 譜身份」唔係獨立開放問題，係 M_comp 問題嘅重新包裝")
print("    ⟹ M4(13104/0命中) + O142(σ橋) + O86(87γ₁⁴M₀) 三輪全滅 = look-elsewhere 必然")
print("    ⟹ P6 質量譜地位: 比值精確(零參數) / 絕對標度量級±3%(繼承 v + M_comp 量級)")

print("\n[6] 若 M_comp 有精確機制（未來），A 自動精確——無需另推 A")
print(f"    A 嘅「不可約精度」= δM_comp = {dM_rel*100:.0f}%  ⟹ m_i 絕對值同樣 ±3%")

print("\n" + "="*80)
print(f"RESULT: {PASS}/{PASS+FAIL} PASS")
print("="*80)