#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O201 scripts/23 -- 「信息 = 能量」命題裁定 (Info = Energy Adjudication)
                    —— 回應 O163 handoff ×8 (2026-11-02)

## 問題 (O163 → O201 handoff, 8 條同一主題)
  Ω_i = n_i/60 係「信息/自由度份額」; 真能量密度 T⁰₀ = ½Σ√γ + ⟨W⟩² = 90.0083。
  用真能量做分母: Ω_b = 0.00119 (−97.6%), Ω_m = 0.31673, Ω_Λ = 0.68327。
  ⇒ 19:41 恰好等於能量分割 (½Σ√γ : ⟨W⟩²); 3:16 唔對應。
  O163 問: C1-C4 是否覆蓋「信息=能量」命題?

## 本 script 嘅裁定 (三層)
  T1 份額表: 計數 / γ-測度 / √γ-測度 (零點能) 三分量對照
     ⇒ 19:41 退化 (0.03%), 3:16 災難性失敗 (50×) —— 命題作為普遍身份 = ❌
  T2 逐 dof 平均能量 (counting = energy ⟺ 每 dof 平均能量均勻)
     Λ: 61.5/41 = 3/2 EXACT (123 = 3×41);  m: 28.5083/19 = 1.5004 (0.029%);
     b: 0.1070/3 = 0.0357;  DM: 28.4013/16 = 1.7751 ⇒ b/DM 差 49.7×
  T3 ★ 精確閉式: T⁰₀ − Σγ = (cot(π/176) − 56)/2 = 0.0082949 ≈ 1/(2·60) (dev 0.46%)
     ⇒ 「能量超額」= 1/(2N) 界面律 N = 60 = dof 數 (第三次現身, 同 docs/18 同族)
     ⇒ 19:41 嘅 0.03% 偏差 = 界面項本身 (0.0083/28.5 = 0.029%), 唔係誤差
  T4 ★ 19:41 ⟺ cot(π/176) = 56 = 2B·L₄ = 88−32: 冇推導, 0.0296% 近似
     (implied π = 176·arctan(1/56) = 3.142523 vs 22/7 3.142857, dev 0.011%)
  T5 3:16 失敗嘅結構原因: 重子模態 = n=0,1,2 (最低 γ): Σγ_b = 0.025472
     ⇒ γ-份額 0.028% (唔係 5%); √γ-份額 0.375%. 低 γ 模態必然無能量份額。
  T6 O163「T⁰₀ − Σγ = δ/2」量綱檢定: δ/2 = 8.199e-5 (fraction) vs 0.0082949 (absolute)
     ⇒ 差 101×, 量綱不成立; 正確 = (cot(π/176) − 56)/2 (T3)

## 裁定
  「信息 = 能量」= **測度選擇命題**, 唔係本體論身份:
  · γ-測度: 聚合層 EXACT (Σγ = 60×3/2 且 ⟨W⟩² = 41×3/2) ⇒ 計數=能量
  · √γ-測度: 偏差 = 1/(2·60) 界面項 (結構性, 有閉式)
  · 3:16 子分割: 兩個測度都失敗 (低 γ 模態) ⇒ 命題**唔可能**普遍成立
  ⇒ C1-C4 **唔覆蓋** (語言提供兩個測度; 相等與否係動力學/equipartition, 唔係語言命題)

## 版本史
  v1 (2026-11-02): 首版。
"""
import os
import sys
import json

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mpmath as mp
import o201_basis as ob

mp.mp.dps = 40
PI = mp.pi

print("=" * 78)
print("O201/23 -- 「信息 = 能量」命題裁定 v1")
print("=" * 78)

Nd, B, Ngen, L4, L5, L6, F5, F7, KTREE, FPROJ = 44, 4, 3, 7, 11, 18, 5, 13, 33, 17
DOF = 60                       # O163 docs/26 三角唯一
W2 = mp.mpf("61.5")            # ⟨W⟩² (O39: 123/2)
g = lambda n: 4 * mp.sin(n * PI / 88) ** 2
sg = lambda n: 2 * mp.sin(n * PI / 88)     # √γ_n

# 鏈量
SG_ALL = mp.fsum([g(n) for n in range(1, 45)])
ZP = mp.fsum([sg(n) for n in range(0, 45)]) / 2      # ½Σ√γ (n=0..44, γ_0=0)
T00 = ZP + W2
ZP_B = mp.fsum([sg(n) for n in range(0, 3)]) / 2      # 重子 n=0,1,2
ZP_REST = ZP - ZP_B
SG_B = mp.fsum([g(n) for n in range(0, 3)])           # γ-測度 重子

print("\n[前置] Σγ = %s (44-鏈) · ½Σ√γ = %s · ⟨W⟩² = %s · T⁰₀ = %s"
      % (mp.nstr(SG_ALL, 12), mp.nstr(ZP, 12), mp.nstr(W2, 8), mp.nstr(T00, 12)))
print("       Σγ/60 = %s = 3/2 EXACT ⇒ 每 dof 平均 γ = N_gen/2"
      % mp.nstr(SG_ALL / DOF, 8))
print("       ZP 分解: 重子 n=0,1,2 = %s · 其餘 = %s"
      % (mp.nstr(ZP_B, 10), mp.nstr(ZP_REST, 10)))
print("       (核對 O163: 0.107032 ✓ / 28.401263 ✓ / 28.5083 ✓)")

# ============================================================
# T1. 三分量份額: 計數 / √γ-測度 (零點能)
# ============================================================
print("\n" + "=" * 78)
print("T1. 三分量份額: 計數 vs √γ-測度 (零點能)")
print("=" * 78)
print("  ★ 3:16:41 係 **dof 分割**, 唔係鏈模態分割 ⇒ γ-測度只對鏈內 (b vs 其餘) 有意義;")
print("    對外分量 (DM/Λ) 嘅能量測度 = √γ (零點) / VEV, 唔可以用 γ-份額混算。")
shares = {
    "b (n=0,1,2)": (mp.mpf(3) / DOF, ZP_B / T00),
    "DM (16)": (mp.mpf(16) / DOF, ZP_REST / T00),
    "Λ (41)": (mp.mpf(41) / DOF, W2 / T00),
}
print("\n  %-14s %-12s %-14s %s" % ("分量", "計數 n/60", "√γ-測度(零點)", "相對 dev"))
for k, (c, sq) in shares.items():
    rel = abs(sq - c) / c * 100
    print("  %-14s %-12s %-14s %.4f%%" % (k, mp.nstr(c, 8), mp.nstr(sq, 8), float(rel)))
m_tot_c = mp.mpf(19) / DOF
m_tot_sq = (ZP_B + ZP_REST) / T00
dev_m_sq = abs(m_tot_sq - m_tot_c) / m_tot_c
dev_L_sq = abs(W2 / T00 - mp.mpf(41) / DOF) / (mp.mpf(41) / DOF)
print("\n  19:41 對照 (聚合):")
print("    m: 計數 %s vs √γ %s ⇒ 相對 dev = %.4f%%"
      % (mp.nstr(m_tot_c, 8), mp.nstr(m_tot_sq, 8), float(dev_m_sq * 100)))
print("    Λ: 計數 %s vs √γ %s ⇒ 相對 dev = %.4f%%"
      % (mp.nstr(mp.mpf(41) / DOF, 8), mp.nstr(W2 / T00, 8), float(dev_L_sq * 100)))
print("    ★ Λ 嘅 γ-測度份額 = 61.5/90 = 41/60 **EXACT** (123 = 3×41)")
print("  3:16 對照:")
print("    b 計數 5.00%% vs √γ 0.375%% (13×) vs 鏈內 γ 0.028%% (178×)")

# ============================================================
# T2. 逐 dof 平均 (counting = energy ⟺ 均勻)
# ============================================================
print("\n" + "=" * 78)
print("T2. 逐 dof 平均能量 — counting = energy 嘅充要條件")
print("=" * 78)
print("  Λ:  ⟨W⟩²/41      = %s  (3/2 EXACT)" % mp.nstr(W2 / 41, 10))
print("  m:  ½Σ√γ/19      = %s  (相對 dev from 3/2 = %.4f%%)"
      % (mp.nstr(ZP / 19, 10),
         float(abs(ZP / 19 - mp.mpf(1.5)) / mp.mpf('1.5') * 100)))
print("  b:  ½Σ√γ_b/3     = %s" % mp.nstr(ZP_B / 3, 10))
print("  DM: ½Σ√γ_DM/16   = %s" % mp.nstr(ZP_REST / 16, 10))
print("  ⇒ b/DM 平均差 = %.1f× ⇒ 子分割不可能由均勻測度得出"
      % float((ZP_REST / 16) / (ZP_B / 3)))

# ============================================================
# T3. ★ 精確閉式: T⁰₀ − Σγ = (cot(π/176) − 56)/2 ≈ 1/(2·60)
# ============================================================
print("\n" + "=" * 78)
print("T3. ★ 能量超額精確閉式 + 1/(2N) 界面律 (N = 60)")
print("=" * 78)
excess = T00 - SG_ALL
closed = (1 / mp.tan(PI / 176) - 56) / 2
print("  T⁰₀ − Σγ        = %s" % mp.nstr(excess, 12))
print("  (cot(π/176) − 56)/2 = %s   ← 精確閉式 (dev %.2e)"
      % (mp.nstr(closed, 12), float(abs(excess - closed))))
print("  1/(2·60)        = %s   dev = %.4f%%"
      % (mp.nstr(mp.mpf(1) / 120, 10), float(abs(excess - mp.mpf(1) / 120) / excess * 100)))
print("  ⇒ 超額 = 1/(2N) 界面項, N = 60 = dof 數 (第三次現身; docs/18 同族)")
print("  ⇒ 19:41 嘅 0.029%% 偏差 = 界面項本身 (0.008295/28.5), 唔係誤差")

# ============================================================
# T4. 19:41 ⟺ cot(π/176) = 56 = 2B·L₄ (冇推導)
# ============================================================
print("\n" + "=" * 78)
print("T4. 19:41 能量對應嘅身份檢定")
print("=" * 78)
print("  ½Σ√γ = %s;  19×3/2 = 28.5;  dev = %.4f%%"
      % (mp.nstr(ZP, 10), float(abs(ZP - mp.mpf("28.5")) / mp.mpf("28.5") * 100)))
print("  ½Σ√γ = 28.5 ⟺ cot(π/176) = 56; 實際 cot = %s (dev %.4f%%)"
      % (mp.nstr(1 / mp.tan(PI / 176), 10),
         float(abs(1 / mp.tan(PI / 176) - 56) / 56 * 100)))
implied = 176 * mp.atan(mp.mpf(1) / 56)
print("  56 = 2B·L₄ = 88 − 32 (A₅ 透明邊 − 阻挫) — 結構整數, 但 cot = 56 冇推導")
print("  若 cot(π/176) = 56 ⇒ π = %s vs 22/7 = %s (dev %.4f%%)"
      % (mp.nstr(implied, 10), mp.nstr(mp.mpf(22) / 7, 10),
         float(abs(implied - mp.mpf(22) / 7) / (mp.mpf(22) / 7) * 100)))
print("  ⇒ 19:41 係 0.03%% 數值近似 (π 近似族), **唔係結構身份**")

# ============================================================
# T5. 3:16 失敗嘅結構原因
# ============================================================
print("\n" + "=" * 78)
print("T5. 3:16 失敗 = 低 γ 模態 (結構性, 唔係誤差)")
print("=" * 78)
print("  重子模態 n=0,1,2: γ = %s, %s, %s"
      % (mp.nstr(g(0), 8), mp.nstr(g(1), 8), mp.nstr(g(2), 8)))
print("  Σγ_b = %s = %.4f%% of Σγ;  ½Σ√γ_b = %s = %.4f%% of ZP"
      % (mp.nstr(SG_B, 8), float(SG_B / SG_ALL * 100),
         mp.nstr(ZP_B, 8), float(ZP_B / ZP * 100)))
print("  均勻測度下應得: γ-份額 5.00%% (3/60), √γ-能量份額 5.00%%")
print("  ⇒ 差 178× (γ) / 13× (√γ): 三個最低模態天然無能量份額")

# ============================================================
# T6. O163「T⁰₀ − Σγ = δ/2」量綱檢定
# ============================================================
print("\n" + "=" * 78)
print("T6. O163「T⁰₀ − Σγ = δ/2」量綱檢定")
print("=" * 78)
delta = mp.e / ((1 + mp.sqrt(5)) / 2) ** 2 / (mp.mpf(27) / 26) - 1
print("  δ = %s (fraction) ⇒ δ/2 = %s" % (mp.nstr(delta, 10), mp.nstr(delta / 2, 10)))
print("  T⁰₀ − Σγ = %s (absolute)" % mp.nstr(excess, 10))
print("  ratio = %.1f× ⇒ **量綱不成立** (absolute vs fraction)" % float(excess / abs(delta / 2)))
print("  正確: T⁰₀ − Σγ = (cot(π/176) − 56)/2 (T3), 與 δ 無關")

out = {
    "question": "O163 handoff ×8: C1-C4 是否覆蓋「信息=能量」",
    "T1_shares": {k: {"counting": float(v[0]), "sqrt_gamma_measure": float(v[1])}
                  for k, v in shares.items()},
    "T1_dev": {"19:41_m_rel_pct": float(dev_m_sq * 100),
               "41_rel_pct": float(dev_L_sq * 100),
               "Lambda_gamma_measure_exact": "61.5/90 = 41/60 (123 = 3×41)"},
    "T2_per_dof": {"Lambda": "3/2 EXACT", "m": float(ZP / 19), "b": float(ZP_B / 3),
                   "DM": float(ZP_REST / 16), "b_over_DM": float((ZP_REST / 16) / (ZP_B / 3))},
    "T3_excess": {"value": float(excess), "closed_form": "(cot(π/176) − 56)/2",
                  "one_over_2N60": float(mp.mpf(1) / 120),
                  "dev_from_1_over_2N_pct": float(abs(excess - mp.mpf(1) / 120) / excess * 100)},
    "T4_identity": {"half_sum_sqrt_gamma": float(ZP), "equals_28_5": False,
                    "equiv_cot_equals_56": True, "cot_value": float(1 / mp.tan(PI / 176)),
                    "cot_dev_pct": float(abs(1 / mp.tan(PI / 176) - 56) / 56 * 100),
                    "implied_pi": float(implied), "verdict": "0.03% 數值近似, 非結構身份"},
    "T5_baryon": {"gamma_b_share_pct": float(SG_B / SG_ALL * 100),
                  "sqrtgamma_b_share_pct": float(ZP_B / ZP * 100)},
    "T6_delta_units": {"ratio": float(excess / abs(delta / 2)), "verdict": "量綱錯 (absolute vs fraction)"},
    "verdict": "❌ 普遍命題證偽 (3:16 差 50×); 19:41 只係 0.03% 數值退化 (cot(π/176)≈56) + "
               "√γ 偏差 = 1/(2·60) 界面項; C1-C4 唔覆蓋 (測度選擇/equipartition 屬動力學)",
    "for_O163": "Ω 份額應以計數測度為正典; 能量測度唔重現 3:16 (結構性); "
                "「T⁰₀ − Σγ = δ/2」量綱錯, 正確閉式 = (cot(π/176)−56)/2",
}
d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
with open(os.path.join(d, "23_info_energy_adjudication.json"), "w") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)

print("\n" + "=" * 78)
print("自檢")
print("=" * 78)
NP = NF = 0


def check(label, cond):
    global NP, NF
    if cond:
        NP += 1
        print("  PASS  %s" % label)
    else:
        NF += 1
        print("  FAIL  %s" % label)


check("Σγ = 90 (44-鏈)", abs(SG_ALL - 90) < mp.mpf('1e-30'))
check("Σγ/60 = 3/2 EXACT", abs(SG_ALL / DOF - mp.mpf('1.5')) < mp.mpf('1e-30'))
check("½Σ√γ = 28.5082949 (O163 對上)", abs(ZP - mp.mpf("28.5082949")) < mp.mpf('1e-7'))
check("重子 ½Σ√γ = 0.1070315 (O163 0.107032)",
      abs(ZP_B - mp.mpf("0.1070315")) < mp.mpf('1e-7'))
check("⟨W⟩²/41 = 3/2 EXACT", abs(W2 / 41 - mp.mpf('1.5')) < mp.mpf('1e-30'))
check("Λ γ-份額 = 41/60 EXACT", abs(W2 / SG_ALL - mp.mpf(41) / 60) < mp.mpf('1e-30'))
check("19:41 √γ 退化 < 0.05%", float(dev_m_sq * 100) < 0.05)
check("3:16 失敗 > 10× (b/DM 平均)", float((ZP_REST / 16) / (ZP_B / 3)) > 10)
check("T3 精確閉式 (cot−56)/2 成立", abs(excess - closed) < mp.mpf('1e-30'))
check("T3 超額 ≈ 1/(2·60) (dev < 1%)",
      float(abs(excess - mp.mpf(1) / 120) / excess * 100) < 1.0)
check("T4 cot(π/176) ≠ 56 (dev > 0.01%)",
      float(abs(1 / mp.tan(PI / 176) - 56) / 56 * 100) > 0.01)
check("T6 量綱錯 ratio > 50×", float(excess / abs(delta / 2)) > 50)

print("\n總計: %d/%d PASS" % (NP, NP + NF))
print("EXIT=%d" % (0 if NF == 0 else 1))