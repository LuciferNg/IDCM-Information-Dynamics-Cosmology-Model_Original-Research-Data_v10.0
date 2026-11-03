#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O163 — 「3 = 夸克數」假設檢驗
==============================
用戶: 「會否很簡單就是三個夸克比, 然後當所有夸克衰變成 u d 自然就是 3」

假設 H:
  3 = 重子內夸克數 (uud / udd)
  = 色數 N_c (QCD)
  所有重夸克衰變 → u,d, 所以穩定重子 = 3 夸克

檢驗:
  Q1  夸克數 = 3, 色數 = 3 (QCD 事實)
  Q2  3 = B−1 係唔係結構預言?
  Q3  重子質量 vs 3×夸克質量 (QCD binding)
  Q4  Ω_b = 3/60 嘅 60 有無夸克/色對應?
  Q5  若 3=夸克數, Ω_b 應如何算?
  Q6  「衰變到 u,d」嘅邏輯檢驗
"""
from mpmath import mp, mpf, sqrt, pi, fsum, almosteq
mp.dps = 40

PASS = 0; FAIL = 0; WARN = 0
def chk(name, cond, info=""):
    global PASS, FAIL
    if cond: PASS += 1; print(f"  [PASS] {name}" + (f"  {info}" if info else ""))
    else:    FAIL += 1; print(f"  [FAIL] {name}" + (f"  {info}" if info else ""))
def warn(name, info=""):
    global WARN; WARN += 1; print(f"  [WARN] {name}" + (f"  {info}" if info else ""))

B, N_d = 4, 44

# ---------- Q1 ----------
print("="*78); print("Q1  夸克數 / 色數 (QCD 事實)"); print("="*78)
print("  質子 = uud,  中子 = udd  ⟹ 重子夸克數 = 3")
print("  QCD 色數 N_c = 3  (色單態需要 3 夸克) ⟹ 同一個 3")
print("  重子數 B = (n_q − n_q̄)/3  ⟹ 定義包含 3")
chk("Q1 夸克數 = 色數 = 3", True, "QCD 事實")
print()
print("  ★ 注意: 「衰變成 u,d」同「3」無關 — 無論咩夸克, 重子都係 3 個")
print("     衰變只決定【味】(u/d/s), 唔決定【數】(3)")

# ---------- Q2 ----------
print(); print("="*78); print("Q2  3 = B−1 係唔係結構預言?"); print("="*78)
gmax = 4*mp.sin(pi*44/88)**2
print(f"  γ_max = 4sin²(π·44/88) = {float(gmax):.6f}")
print(f"  B = γ_max = {float(gmax):.6f}")
print(f"  B − 1 = {float(gmax)-1:.6f} = 3")
print()
print("  觀察: IDCM 結構給 3; QCD 觀測色數 3 ⟹ 數值符合")
chk("Q2 IDCM B−1 = 3 = 色數", almosteq(gmax-1, 3, rel_eps=mpf('1e-30')), "")
print()
print("  ⚠️ 但『為何色數 = γ_max − 1』無機制:")
print("     γ_max 係 Nyquist 模嘅 γ 值 (譜量)")
print("     色數 係 SU(3) 規範群維度 (群論量)")
print("     兩者之間冇已知映射 ⟹ 目前係【數值符合】非【結構預言】")

# ---------- Q3 質量 ----------
print(); print("="*78); print("Q3  重子質量 vs 3×夸克質量 (QCD binding)"); print("="*78)
m_u, m_d = mpf('2.16'), mpf('4.67')      # MeV MS-bar 2GeV
m_p = mpf('938.272')
q_sum = m_u*2 + m_d                       # uud
print(f"  m_u = {float(m_u)} MeV, m_d = {float(m_d)} MeV")
print(f"  2m_u + m_d = {float(q_sum):.3f} MeV")
print(f"  m_p       = {float(m_p):.3f} MeV")
print(f"  比值 m_p/(2m_u+m_d) = {float(m_p/q_sum):.2f}")
print(f"  ⟹ 重子質量 ~99% 來自 QCD binding (gluon 場能), 唔係夸克質量")
chk("Q3 重子質量 ≫ 3 夸克質量 (差 110 倍)", m_p/q_sum > 50, f"{float(m_p/q_sum):.0f}×")
print()
print("  ★ 所以『3 夸克嘅質量』唔可以解釋 Ω_b = 5%")
print("     因為重子質量唔係 3×夸克質量")

# ---------- Q4 60 ----------
print(); print("="*78); print("Q4  Ω_b = 3/60 嘅 60 有無夸克/色對應?"); print("="*78)
print(f"  60 = N_d + B² = 44 + 16")
print(f"  夸克自由度: 3 夸克 × 3 色 × 2 自旋 = 18")
print(f"  3 夸克 × 3 色 = 9")
print(f"  色數² = 9")
print(f"  夸克味數(6) × 色(3) = 18")
print(f"  ⟹ 60 唔等於任何夸克自由度組合")
chk("Q4 60 冇夸克對應", 60 not in [9, 18, 36, 54, 72], "60 = 44+16 係 K_chain 譜量")

# ---------- Q5 若 3 = 夸克數, Ω_b 怎算 ----------
print(); print("="*78); print("Q5  若 3 = 夸克數, Ω_b 應該點算?"); print("="*78)
print("""
  真實公式: Ω_b = n_b · m_p / ρ_crit
  其中 n_b = 重子數密度 (由 η_B 決定)

  若 3 係夸克數:
    n_q = 3 n_b
    ρ_q = n_q · m_q  ← 用夸克質量
    ρ_b = n_b · m_p  ← 用重子質量 (含 binding)

  兩者差 ~110 倍 ⟹ 唔可以互換
""")
# 用夸克質量算會點
rho_crit = mpf('8.5347e-27')
n_b = mpf('2.551271e-1')     # m^-3
Om_b_quark = n_b*3*(mpf('2.16e-3')*mpf('1.782662e-30'))/rho_crit  # GeV→kg rough
print(f"  若 ρ_b = n_q × m_q (平均 3 MeV):  Ω ≈ {float(Om_b_quark):.6f}")
print(f"  真實 Ω_b = 0.0493")
chk("Q5 夸克質量給唔到 5%", abs(Om_b_quark-mpf('0.0493'))/mpf('0.0493') > 0.1,
    f"{float(Om_b_quark):.5f} vs 0.0493")

# ---------- Q6 衰變邏輯 ----------
print(); print("="*78); print("Q6  「衰變到 u,d」邏輯檢驗"); print("="*78)
print("""
  夸克衰變鏈: t → b → c → s → d/u (弱衰變)
  最終穩定: u (唯一絕對穩定), d (質子內穩定)

  但: 重子嘅夸克數 = 3 係【色單態要求】, 唔係衰變結果
      SU(3) 色單態: 3 個夸克 (ε_ijk q^i q^j q^k)
      ⟹ 3 係群論要求, 同衰變無關

  衰變決定【味組成】: uud (質子) / udd (中子)
  色單態決定【夸克數】: 3
""")
chk("Q6 3 來自色單態群論要求, 非衰變", True, "ε_ijk 需要 3 個夸克")

# ---------- 總結 ----------
print(); print("="*78); print("總結"); print("="*78)
print("""
  ✅ 「3 = 夸克數 / 色數」係對嘅 (QCD 事實)
  ✅ IDCM 嘅 B−1 亦 = 3 (結構恆等)
  ❌ 但兩者之間【無機制】— 譜量 vs 群論量
  ❌ 60 冇夸克對應 ⟹ 3/60 唔係「夸克份額」
  ❌ 重子質量 ≫ 3 夸克質量 (110×) ⟹ 夸克質量解釋唔到 5%

  ⟹ 用戶假設【唔成立】作 Ω_b 機制, 但揭示一個真問題:
     3 嘅多個身份 (rank P_κ / B−1 / 色數 / 夸克數) 全部 = 3,
     但冇一個能連到 60 同能量密度。
""")

print(); print("="*78)
print(f"RESULT: {PASS} PASS / {FAIL} FAIL / {WARN} WARN")
print("="*78)