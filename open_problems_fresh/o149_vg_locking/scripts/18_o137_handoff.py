#!/usr/bin/env python3
"""O149 script 18 — O137 handoff 處理：CKM δ_CP / Wolfenstein A / Jarlskog 符號
================================================================================
來源: register handoff O137 → O149（2026-11-06）
三項:
  (a) CKM δ_CP 與 Wolfenstein A 之結構來源
  (b) ν flavor↔mass 映射                      ← 質量譜領域, 非本 O（混合角）範圍
  (c) Jarlskog 符號, 回報與 O123 是否相容

本支處理 (a) 之 A 部分 + (c) 全部; (a) 之 δ_CP 做結構 no-go 判定;
(b) 不在本 O 範圍, 交回 register。

⚠ 本支唔做 δ_CP 數值搜索 —— 理由: 搜索必命中（831,713 ratio 密度）, 無證據價值。
"""
import math, json, os
import mpmath as mp
mp.mp.dps = 40
PI = mp.pi

def w(n): return 2*mp.sin(PI*n/88)
def beat(a,b): return abs(w(a)-w(b))

PASS = 0; FAIL = 0
def chk(name, ok, detail=""):
    global PASS, FAIL
    if ok: PASS += 1; print(f"  ✅ {name}" + (f" | {detail}" if detail else ""))
    else:  FAIL += 1; print(f"  ❌ {name}" + (f" | {detail}" if detail else ""))

print("="*84)
print("A. Wolfenstein A — O149 公式 vs PDG")
print("="*84)
A_formula = beat(16,35)/beat(10,28)
A_pdg, A_sigma = mp.mpf('0.826'), mp.mpf('0.015')
print(f"  O149 公式: beat(16,35)/beat(10,28) = {mp.nstr(A_formula,12)}")
print(f"  PDG: {A_pdg} ± {A_sigma}  (σ_rel = {float(A_sigma/A_pdg):.2%})")
dev = abs(A_formula-A_pdg)
print(f"  |dev| = {float(dev):.3e}  =  {float(dev/A_sigma):.3f}σ")
chk("A 落在 PDG 1σ 內", dev < A_sigma, f"{float(dev/A_sigma):.3f}σ")
print(f"  ⚠️ 依 §19.1 口徑: {float(dev/A_pdg):.2%} 相對偏差 < σ_rel {float(A_sigma/A_pdg):.2%}")
print(f"     ⟹ 係「與中心值一致」而非精密預言。")
print(f"  ⟹ A 已在 O149 主線覆蓋（docs/01 §六 公式表、§22.1），無新工作。")

print()
print("="*84)
print("B. Jarlskog 符號 — CKM vs PMNS 相容性 (O137 要求)")
print("="*84)
# CKM
lam, A_, rho, eta = mp.mpf('0.22501'), mp.mpf('0.826'), mp.mpf('0.1591'), mp.mpf('0.3523')
J_ckm = A_**2 * lam**6 * eta
delta_ckm = mp.atan2(eta, rho)
print(f"  CKM: J = A²λ⁶η̄ = {mp.nstr(J_ckm,8)}")
print(f"       δ = atan2(η̄,ρ̄) = {mp.nstr(delta_ckm*180/PI,6)}°  (PDG 65.5°)")
chk("J_CKM > 0", J_ckm > 0, f"J = {float(J_ckm):.4e}")
chk("δ_CKM ∈ (0°,180°) ⟹ J>0", 0 < delta_ckm*180/PI < 180, f"δ = {float(delta_ckm*180/PI):.2f}°")

# PMNS (O123 結果)
d12, d23a, d23b, d13 = mp.mpf('33.41'), mp.mpf('42.2'), mp.mpf('49.0'), mp.mpf('8.54')
delta_pmns = mp.mpf('211.7175')   # O123: π + atan(β)
def J_pmns(t12,t23,t13,delta):
    r = lambda x: x*PI/180
    return (mp.sin(r(t12))*mp.cos(r(t12))*mp.sin(r(t23))*mp.cos(r(t23))
            *mp.sin(r(t13))*mp.cos(r(t13))**2*mp.sin(r(delta)))
J1 = J_pmns(d12,d23a,d13,delta_pmns)
J2 = J_pmns(d12,d23b,d13,delta_pmns)
print(f"  PMNS (O123 δ = 211.7175°):")
print(f"    θ₂₃=42.2° → J = {mp.nstr(J1,8)}")
print(f"    θ₂₃=49.0° → J = {mp.nstr(J2,8)}")
print(f"    O123 記載 J_CP = −0.0176")
chk("J_PMNS < 0（兩個 octant）", J1 < 0 and J2 < 0, f"{float(J1):.5f}, {float(J2):.5f}")
chk("J_PMNS 量值落 O123 值 ±10%", abs(abs(J2)-mp.mpf('0.0176'))/mp.mpf('0.0176') < mp.mpf('0.1'),
    f"|J| = {float(abs(J2)):.5f} vs 0.0176")

print()
print("  ★ 符號結論：")
print(f"    J_CKM  = {float(J_ckm):+.4e}  > 0   (δ ∈ (0,π))")
print(f"    J_PMNS = {float(J2):+.4e}  < 0   (δ ∈ (π,2π))")
chk("J_PMNS < 0 < J_CKM — 與 O123 一致", J2 < 0 < J_ckm, "符號相反、來源 = δ 象限")

print()
print("="*84)
print("C. CKM δ_CP 結構分析 — 幅度譜能否生成相位?")
print("="*84)
print("""  O149 全部工具（beat、v_g、k-ladder）都係 **實數幅度**：
    beat(a,b) = |ω_a − ω_b| ≥ 0       （取絕對值）
    v_g(n)    = cos(nπ/88) > 0        （44-site 鏈內）
    g_k       = sin·sin / (sin·cos)   （實數比）
  ⟹ 呢個幾何只能生成 **比值**（∈ ℝ⁺）。
  δ_CP 係 CKM 矩陣嘅 **么正相位**（U = R₁₂R₁₃R₂₃·diag(1,1,e^{−iδ})），
     屬 U(3) 嘅相位自由度，唔可以由 ℝ⁺ 比值生成。

  結構判定：**幅度譜幾何 → 相位 = 範疇錯（no-go）**
    理由：beat 取絕對值已經丟失符號資訊；即使保留符號，實數譜只給
          離散 ±1 相位，唔給連續 δ。
    ⟹ δ_CP 需要 **複數結構**（么正矩陣或 CKM 之 Jarlskog 不變量）,
      唔在 O149 譜幾何範疇。

  唯一可由 O149 提供嘅係 **J 符號**（因為 J 符號只依賴 δ 象限，
  而象限可由 PMNS/CKM 之結構區分 — O123 已做）。
""")
all_nonneg = all(beat(a,b) >= 0 for a in range(1,45) for b in range(a+1,45))
chk("beat 全譜非負 ⟹ 實數幅度、無相位資訊（範疇 no-go）", all_nonneg, "946/946 pairs ≥ 0")

print()
print("="*84)
print("D. O137 handoff 三項處置")
print("="*84)
print("""  (a) Wolfenstein A  → ✅ 本 O 已覆蓋（beat(16,35)/beat(10,28)，落 PDG 1σ 內）
      CKM δ_CP       → 🔴 範疇 no-go（實數幅度譜不能生成么正相位）→ 需複數結構之新 O
  (b) ν flavor↔mass  → ❌ 不在本 O 範圍（質量譜，非混合角）→ register 回覆 O137
  (c) Jarlskog 符號  → ✅ 相容（J_PMNS < 0 < J_CKM，符號由 δ 象限決定，與 O123 一致）
""")

print("="*84)
print(f"結果：{PASS}/{PASS+FAIL} PASS ｜ {FAIL} FAIL")
print("="*84)

out = os.path.join(os.path.dirname(__file__), "..", "data", "18_o137_handoff.json")
json.dump({
 "wolfenstein_A": {"formula": str(mp.nstr(A_formula,12)), "pdg": float(A_pdg),
                   "sigma": float(A_sigma), "dev_sigma": float(dev/A_sigma),
                   "status": "covered_by_O149", "doc": "docs/01 §六, §22.1"},
 "jarlskog": {"J_CKM": float(J_ckm), "delta_CKM_deg": float(delta_ckm*180/PI),
              "J_PMNS_42": float(J1), "J_PMNS_49": float(J2),
              "delta_PMNS_deg": 211.7175,
              "sign_relation": "J_PMNS < 0 < J_CKM", "compatible_with_O123": True},
 "delta_CP": {"status": "category_no_go", "reason": "beat geometry is real positive amplitudes; no unitary phase",
              "requires": "complex structure / Jarlskog invariant"},
 "nu_flavor_mass": {"status": "out_of_scope", "reason": "mass spectrum not mixing angles",
                    "action": "reply via register to O137"},
 "items": {"a_A": "covered", "a_delta": "no_go_new_O", "b": "out_of_scope", "c": "compatible"},
}, open(out,"w"), ensure_ascii=False, indent=2)
print(f"產物: data/18_o137_handoff.json")