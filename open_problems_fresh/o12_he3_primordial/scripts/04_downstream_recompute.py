#!/usr/bin/env python3
"""
O12 下游重算 (2026-12-26) — 上游 p1_bbn 更正註 R2 傳播
========================================================
上游權威新值 (p1_bbn/06_complete_record.md 更正註 R2, 2026-10-09;
             p1_bbn/11_o163_handoff_absorption.md §4.2 計數制正典, 2026-11-04):
  D/H = 2.456846e-5  (舊 2.555e-5 作廢, −2.7762%)
  η_B = 6.2116238e-10
  ³He/H = 9.384318e-6 (計數制正典)
  ³He/D = φ⁻² (O13 結構推導, 精確 φ 代數)

任務: 用新 D/H 重算 O12 全部下游數字 (³He/H, σ, ³He/⁴He, 分辨力)。
只讀上游數字常數 — 不 import 上游腳本。
"""
import math

phi = (1 + 5**0.5) / 2
phi_inv = 1 / phi

# ── 上游權威新值 ──
D_H_NEW = 2.456846e-5      # p1_bbn 11_o163 §4.2 計數制正典
D_H_OLD = 2.555e-5         # O12 舊值 (作廢)
HE3_H_UPSTREAM = 9.384318e-6   # p1_bbn 11_o163 §4.2
ETA_B = 6.2116238e-10
Yp_IDCM = 0.2496
Yp_obs = 0.2453

# ── 文獻值 (不變) ──
HE3_H_LCDM = 1.04e-5
cooke_lim, cooke_err = 1.09e-5, 0.18e-5
s209, s209_err = 1.10e-5, 0.28e-5
sm_he3he4, sm_err = 1.257e-4, 0.017e-4
gce_he3he4, gce_err = 1.043e-4, 0.089e-4

print("=" * 72)
print("O12 下游重算 — 新 D/H = 2.456846e-5 (上游 R2 更正傳播)")
print("=" * 72)

# ── 1. ³He/H 新值 ──
He3_H_NEW = D_H_NEW * phi_inv**2
print(f"\n[1] ³He/H = φ⁻² × D/H")
print(f"  φ⁻² = {phi_inv**2:.10f}")
print(f"  D/H_new = {D_H_NEW:.6e}")
print(f"  ³He/H_new = {He3_H_NEW:.6e}")
print(f"  上游 11_o163 值 = {HE3_H_UPSTREAM:.6e}")
rel = abs(He3_H_NEW - HE3_H_UPSTREAM) / HE3_H_UPSTREAM
print(f"  相對差 = {rel:.3e}  {'OK (同源一致)' if rel < 2e-5 else 'MISMATCH'}")
print(f"  (舊 O12 值 {D_H_OLD*phi_inv**2:.6e} 作廢; D/H −2.7762% × φ⁻² = 同 % 下降)")

# ── 2. 模型差距 ──
gap = abs(HE3_H_LCDM - He3_H_NEW) / HE3_H_LCDM * 100
gap_old = abs(HE3_H_LCDM - D_H_OLD*phi_inv**2) / HE3_H_LCDM * 100
print(f"\n[2] 模型差距 IDCM vs ΛCDM (1.04e-5)")
print(f"  新: {gap:.2f}%   (舊: {gap_old:.2f}%)")
print(f"  需要 <{gap/2:.2f}% 誤差先可以 2σ 分辨 (舊 <{gap_old/2:.2f}%)")

# ── 3. σ 對比 ──
print(f"\n[3] σ 對比")
z_cooke = abs(He3_H_NEW - cooke_lim) / cooke_err
z_cooke_lcdm = abs(HE3_H_LCDM - cooke_lim) / cooke_err
z_s209 = abs(He3_H_NEW - s209) / s209_err
z_s209_lcdm = abs(HE3_H_LCDM - s209) / s209_err
print(f"  IDCM vs Cooke limit (1.09±0.18)e-5 : {z_cooke:.2f}σ  (舊 0.63σ)")
print(f"  ΛCDM vs Cooke limit                 : {z_cooke_lcdm:.2f}σ (不變)")
print(f"  IDCM vs S209 (1.10±0.28)e-5         : {z_s209:.2f}σ  (舊 0.44σ)")
print(f"  ΛCDM vs S209                        : {z_s209_lcdm:.2f}σ (不變)")
print(f"  IDCM 3He/H 喺 Cooke 1σ range [9.10e-6, 1.27e-5]? "
      f"{'✅' if cooke_lim-cooke_err <= He3_H_NEW <= cooke_lim+cooke_err else '❌'}")

# ── 4. ³He/⁴He 推導 ──
He4_H_IDCM = Yp_IDCM / (4 * (1 - Yp_IDCM))
He4_H_obs = Yp_obs / (4 * (1 - Yp_obs))
He3_He4_NEW = He3_H_NEW / He4_H_IDCM
He3_He4_OLD = D_H_OLD * phi_inv**2 / He4_H_IDCM
He3_He4_LCDM = HE3_H_LCDM / He4_H_obs
print(f"\n[4] ³He/⁴He 推導")
print(f"  ⁴He/H (Y_p=0.2496) = {He4_H_IDCM:.6f}")
print(f"  ³He/⁴He IDCM_new = {He3_He4_NEW:.4e}  (舊 {He3_He4_OLD:.4e})")
print(f"  ³He/⁴He ΛCDM     = {He3_He4_LCDM:.4e}")

for name, val, err in [("SM", sm_he3he4, sm_err), ("GCE fit", gce_he3he4, gce_err)]:
    s = abs(He3_He4_NEW - val) / err
    pct = abs(He3_He4_NEW - val) / val * 100
    s_l = abs(He3_He4_LCDM - val) / err
    print(f"  IDCM_new vs {name}: {pct:.1f}% / {s:.1f}σ ; ΛCDM vs {name}: {s_l:.1f}σ")

# 系統誤差組合 (Y_p ~1.4% + D/H ~1.1% → ~2.5%)
comb_err = math.sqrt(sm_err**2 + (0.025 * He3_He4_NEW)**2)
z_sys = abs(He3_He4_NEW - sm_he3he4) / comb_err
print(f"  系統修正 (quadrature): {z_sys:.2f}σ (舊 2.46σ)")

# ── 5. 匯總表 ──
print(f"\n[5] 新舊對照")
print(f"  {'量':28s} {'舊':>14s} {'新':>14s}")
print(f"  D/H                          {D_H_OLD:14.4e} {D_H_NEW:14.6e}")
print(f"  ³He/H                        {D_H_OLD*phi_inv**2:14.4e} {He3_H_NEW:14.6e}")
print(f"  模型差距 %                   {gap_old:14.2f} {gap:14.2f}")
print(f"  需要 2σ 分辨誤差 %           {gap_old/2:14.2f} {gap/2:14.2f}")
print(f"  IDCM vs Cooke σ              {0.6338:14.2f} {z_cooke:14.2f}")
print(f"  IDCM vs S209 σ               {0.4431:14.2f} {z_s209:14.2f}")
print(f"  ³He/⁴He IDCM                 {He3_He4_OLD:14.4e} {He3_He4_NEW:14.4e}")

print(f"\n[6] 結論不變: 🟡 分辨唔到 (新 9.38e-6 仍喺 Cooke 1σ 內, 0.84σ)")
print(f"    3He/⁴He 張力加大: 名義 {abs(He3_He4_NEW-sm_he3he4)/sm_err:.1f}σ (舊 4.9σ), 系統修正 {z_sys:.1f}σ (舊 2.5σ)")

# ── 7. 一致性 assert vs 上游 ──
assert rel < 2e-5, f"3He/H 與上游 9.384318e-6 不一致: rel={rel}"
assert cooke_lim - cooke_err <= He3_H_NEW <= cooke_lim + cooke_err, "新 ³He/H 出 Cooke 1σ"
print("\n✅ 所有上游一致性檢查通過")
