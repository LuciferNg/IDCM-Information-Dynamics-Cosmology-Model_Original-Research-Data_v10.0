#!/usr/bin/env python3
"""P1 scripts/03 — 首推結果 LEGACY 鏈重現 (2026-08-15)
======================================================
用途: 歷史推導可重現 — 重現 2026-08-15 首推所用嘅舊鏈全部數值,
      並同現行權威值對照。**全部舊值已作廢 (O73 O5-1/O5-3)**,
      本腳本只作審計/時序證據, 唔可作為現行結論引用。

舊鏈 (已作廢):
  Ω_Λ = 4/(φ⁴−1) → Ω_m = 1−Ω_Λ → Ω_b = Ω_m/(1+6.5030) → Ω_b h² → η_B
  D/H = 2.53e-5 × (η_B/6.1e-10)^(−1.6)   [ΛCDM 經驗指數]
  ⁷Li/H = η_B × 2ε(1−ε); ³He/H = φ⁻² × D/H
"""
from mpmath import mp, mpf, sqrt

mp.dps = 50
phi = (1+sqrt(5))/2
phi_inv = 1/phi
eps = phi_inv/4
two_eps = 2*eps
one_minus = 1-eps

print("="*76)
print("P1 03 — 首推 LEGACY 鏈重現 (2026-08-15; 全部舊值已作廢)")
print("="*76)

# ── 舊 η_B 鏈 ───────────────────────────────────────────────
OL = 4/(phi**4 - 1)
Om = 1 - OL
ODM_Ob_old = mpf("6.5030")
Ob_old = Om/(1+ODM_Ob_old)
h_old = mpf("0.7259")
Obh2_old = Ob_old*h_old**2
eta_old = Obh2_old*mpf("2.7341586e-8")

print("\n[1] 舊 η_B 鏈 (Ω_Λ = 4/(φ⁴−1))")
print(f"  Ω_Λ      = 4/(φ⁴−1) = {float(OL):.8f}")
print(f"  Ω_m      = 1−Ω_Λ    = {float(Om):.8f}")
print(f"  Ω_b      = Ω_m/(1+{ODM_Ob_old}) = {float(Ob_old):.8f}")
print(f"  h (裸ω_ring fit) = {float(h_old)}")
print(f"  Ω_b h²   = {float(Obh2_old):.8f}   (舊文檔 0.02224)")
print(f"  η_B      = {float(eta_old):.6e}   (舊文檔 6.0622e-10)")

# ── 舊豐度 ─────────────────────────────────────────────────
np_ratio = 4*mp.sin(mp.pi*7/88)**2 / (4*mp.sin(mp.pi*20/88)**2)
Yp = 2*np_ratio/(1+np_ratio)
D_H_old = mpf("2.53e-5")*(eta_old/mpf("6.1e-10"))**(-mpf("1.6"))
He3_old = phi_inv**2*D_H_old
Li7_old = eta_old*two_eps*one_minus

print("\n[2] 舊豐度鏈 (指數 −1.6)")
print(f"  n/p   = γ₇/γ₂₀ = {float(np_ratio):.8f}")
print(f"  Y_p   = {float(Yp):.8f}   (舊文檔 0.2496)")
print(f"  D/H   = {float(D_H_old):.6e}   (舊文檔 2.555e-5)")
print(f"  ³He/H = φ⁻²×D/H = {float(He3_old):.6e}   (舊文檔 9.759e-6)")
print(f"  ⁷Li/H = η_B·2ε(1−ε) = {float(Li7_old):.6e}   (舊文檔 1.5839e-10)")

# ── 現行權威對照 ───────────────────────────────────────────
print("\n[3] 舊文檔記錄值 vs 本腳本重現 (η 係數版本差異)")
DOC_OLD = {
    "η_B": 6.0622e-10, "D/H": 2.555e-5, "³He/H": 9.759e-6, "⁷Li/H": 1.5839e-10,
}
for k, dv in DOC_OLD.items():
    cur = {"η_B": eta_old, "D/H": D_H_old, "³He/H": He3_old, "⁷Li/H": Li7_old}[k]
    print(f"  {k:7s} 舊文檔 {dv:.4e} | 本腳本(O73 η係數) {float(cur):.4e} | 差 {float((cur-mpf(dv))/mpf(dv)*100):+.3f}%")
print("  ⚠️ 差異來源 = 歷史 η 係數版本 (舊文檔 ~2.7255e-8 vs O73 2.7341586e-8)")
print("     本腳本用 O73 係數重現舊 Ω_b/h 鏈; 舊文檔絕對值以文檔記錄為準 (歷史)。")

print("\n[4] 現行權威 (O73 O5-1/O5-3) 對照")
print("  Ω_b = 3/60 = 0.05; Ω_b h² = 0.0227185937; η_B = 6.2116238e-10")
print("  D/H = 2.4568e-5 (−φ); ³He = 9.3843e-6; ⁷Li = 1.6229e-10")
print("  H₀ = 67.407112 (h_cmb×100) — 舊 72.59 已作廢")

print("\n" + "="*76)
print("⚠️ LEGACY: 本腳本輸出全部屬已作廢舊鏈, 只作時序/審計證據。")
print("   現行結論見 scripts/02,04,07 及 final_result.md。")
print("="*76)