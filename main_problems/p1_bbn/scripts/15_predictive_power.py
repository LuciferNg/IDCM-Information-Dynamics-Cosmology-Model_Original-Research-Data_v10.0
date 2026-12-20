#!/usr/bin/env python3
"""P1 scripts/15 — P1 預言力審計 + η_B 多通道反解
==================================================
目的: 逐公式分類「零參數結構 / 觀測錨 / 輸入」，並由各觀測通道反解 η_B，
      量化 IDCM 結構值 6.2116e-10 對全部通道嘅一致偏離。

來源: O13 docs/03（D/H = 2.53e-5 × (η_B/6.1e-10)^(−φ)，基準 2.53e-5 無推導）
      O163 docs/17（8 通道 Ω_b）、docs/25（Ω_b 地位）；Cooke 2018 D/H=2.527±0.030e-5
      Spite ⁷Li = 1.58±0.31e-10（Asplund 2021 典型）
"""
from mpmath import mp, mpf, sqrt, sin

mp.dps = 50
phi = (1+sqrt(5))/2
phi_inv = 1/phi
eps = phi_inv/4
eta_idcm = mpf("6.2116238456595e-10")
coef = mpf("2.7341586e-8")
h = mpf("0.67407112")

print("="*78)
print("P1 15 — 預言力審計 + η_B 多通道反解")
print("="*78)

# ── 1. 預言力分級 ─────────────────────────────────────────
print("\n[1] 預言力分級（逐公式）")
rows = [
    ("n/p = γ₇/γ₂₀", "零參數結構（純 K_chain）", "🟢"),
    ("Y_p = 2r/(1+r)", "零參數結構（純代數）", "🟢"),
    ("³He/D = φ⁻²", "零參數結構（O13 兩步衰減）", "🟢"),
    ("⁷Li 係數 2ε(1−ε)", "零參數結構（O15 ε=φ⁻¹/4）", "🟢"),
    ("D/H 指數 −φ", "零參數結構（指數部分）", "🟢"),
    ("D/H 基準 2.53e-5 @ η_B=6.1e-10", "🔴 觀測錨（O13 無推導）", "🔴"),
    ("η_B = Ω_b h² × 2.734e-8", "定義式（Ω_b 本體閉合；能量對應 1.42% 級）", "🟡"),
    ("³He/H = φ⁻² × D/H", "結構因子 × 觀測錨鏈", "🟡"),
    ("⁷Li/H = η_B × 2ε(1−ε)", "η_B 輸入 × 結構係數", "🟡"),
]
for f, cls, st in rows:
    print(f"  {st} {f:42s} — {cls}")

# ── 2. η_B 多通道反解 ─────────────────────────────────────
print("\n[2] η_B 多通道反解 (vs IDCM 結構值)")

D_H_obs, D_H_sig = mpf("2.527e-5"), mpf("0.030e-5")
Li_obs, Li_sig = mpf("1.58e-10"), mpf("0.31e-10")
eta_planck, eta_planck_sig = mpf("6.1163e-10"), mpf("0.070e-10")   # η_B 由 ω_b σ 傳播 ~1.1%
Li_coef = 2*eps*(1-eps)

# D/H 通道: 2.527 = 2.53 × (η/6.1)^(−φ) → η = 6.1 × (2.527/2.53)^(1/φ)
eta_D = mpf("6.1e-10")*(D_H_obs/mpf("2.53e-5"))**(1/phi)
# ⁷Li 通道: 1.58e-10 = η × 0.261271
eta_Li = Li_obs/Li_coef
# Y_p 通道: Y_p=2r/(1+r) → r; η 依賴弱, 只列 r
Yp_obs, Yp_sig = mpf("0.2453"), mpf("0.0034")
r_Yp = Yp_obs/(2-Yp_obs)

chans = [
    ("Planck CMB (ω_b)", eta_planck, eta_planck_sig),
    ("BBN D/H (Cooke 2018)", eta_D, eta_D*D_H_sig/D_H_obs),
    ("⁷Li/H (Spite)", eta_Li, eta_Li*Li_sig/Li_obs),
]
print(f"  IDCM 結構值 = {float(eta_idcm):.6e}")
for name, e, s in chans:
    dev = float((e-eta_idcm)/eta_idcm*100)
    z = float((e-eta_idcm)/s) if s else 0
    print(f"  {name:26s} η_B = {float(e):.6e}  dev={dev:+6.2f}%  z={z:+5.1f}σ")

# ── 3. 一致偏離檢定 ───────────────────────────────────────
print("\n[3] 一致偏離檢定 (三通道方向)")
devs = [(e-eta_idcm)/eta_idcm*100 for _, e, _ in chans]
same_sign = all(d < 0 for d in devs) or all(d > 0 for d in devs)
print(f"  偏差 = {[float(d) for d in devs]}")
print(f"  全部同向? {'YES — 結構性偏高 (IDCM 高於三通道)' if same_sign else 'NO — 隨機方向'}")

# 加權平均（通道獨立假設）
w = [1/s**2 for _, _, s in chans]
eta_w = sum(e*wi for (_, e, _), wi in zip(chans, w))/sum(w)
sig_w = (1/sum(w))**(mpf("0.5"))
print(f"  加權平均 η_B = {float(eta_w):.6e} ± {float(sig_w):.2e}")
print(f"  IDCM vs 加權 = {float((eta_idcm-eta_w)/sig_w):+.1f}σ  (⚠️ 通道相關未計)")

# ── 4. Ω_b 對應 ───────────────────────────────────────────
print("\n[4] 各通道 Ω_b 對應")
print(f"  IDCM Ω_b = 5.000000%")
for name, e, _ in chans:
    Ob = e/(coef*h*h)
    print(f"  {name:26s} Ω_b = {float(Ob*100):.4f}%  (dev {float((Ob-mpf('0.05'))/mpf('0.05')*100):+.2f}%)")

# ── 5. Y_p 反解 n/p ──────────────────────────────────────
np_idcm = 4*sin(mp.pi*7/88)**2/(4*sin(mp.pi*20/88)**2)
print(f"\n[5] Y_p 反解 n/p")
print(f"  IDCM γ₇/γ₂₀ = {float(np_idcm):.6f}")
print(f"  觀測 Y_p=0.2453±0.0034 → r = {float(r_Yp):.6f}  (差 {float((r_Yp-np_idcm)/np_idcm*100):+.2f}%)")
print(f"  Y_p 偏差 {float((2*np_idcm/(1+np_idcm)-Yp_obs)/Yp_sig):+.2f}σ (統計內)")

print("\n" + "="*78)
print("結論: 零參數預言 = n/p, Y_p, ³He/D, 2ε(1−ε), D/H 指數;")
print("      D/H 基準 = 觀測錨; η_B 係輸入鏈; 三通道 η_B 一致低於 IDCM 1.5-2.7%.")
print("="*78)