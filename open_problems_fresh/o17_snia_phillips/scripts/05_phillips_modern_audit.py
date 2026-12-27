#!/usr/bin/env python3
"""
O17: Phillips α/β — 現代精確觀測重判 (2026-12-26)
==================================================
外部輸入（唯讀，文獻）:
  DES-SN5YR  Abbott+2024 (arXiv:2401.02929; ApJL 973 L14):
      α = 0.161 ± 0.001, β = 3.12 ± 0.03, σ_gray = 0.04, RMS = 0.168
      變體 α ∈ [0.137, 0.171], β ∈ [2.90, 3.34]（Table 5）
  Pantheon+  Brout+2022 (ApJ 938 110; Table 2, BS21):
      α = 0.148 ± 0.004, β = 3.09 ± 0.04, rms = 0.171
      （Scolnic+2022 名義：α = 0.148, β = 3.112）

判據（先寫死）:
  T1 α_pred = ε·φ⁻¹ = (φ⁻¹/4)·φ⁻¹ = φ⁻²/4 vs DES
  T2 同 α vs Pantheon+
  T3 α 系統變體最低 0.137±0.008 仍 ≥5σ ⟹ 穩健排除
  T4 β_pred = 2φ vs DES
  T5 β_pred vs Pantheon+
  T6 殘差 σ_pred = φ⁻²/4 vs DES RMS / σ_gray
  T7 ε 溯源：ε = φ⁻¹/4 係 O10 之 CMB 參數，O17 無獨立推導 ⟹ 非結構
分級（residual-significance-gating §1）: z≥5 排除；3≤z<5 張力；z<3 不足
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
phi = (1 + 5 ** 0.5) / 2
phi_inv = 1 / phi

alpha_pred = phi_inv ** 2 / 4       # = ε·φ⁻¹, ε = φ⁻¹/4
beta_pred = 2 * phi
eps = phi_inv / 4

DES_A, DES_AS = 0.161, 0.001
DES_B, DES_BS = 3.12, 0.03
DES_RMS, DES_SGRAY = 0.168, 0.04
PP_A, PP_AS = 0.148, 0.004
PP_B, PP_BS = 3.09, 0.04
DES_A_LO, DES_A_LO_S = 0.137, 0.008
DES_B_LO, DES_B_LO_S = 2.90, 0.10

def z(pred, obs, sig):
    return abs(pred - obs) / sig

print("=" * 74)
print("O17: Phillips α/β 現代精確觀測重判 (2026-12-26)")
print("=" * 74)
print(f"α_pred = φ⁻²/4 = {alpha_pred:.7f}   (ε=φ⁻¹/4={eps:.6f}, ×φ⁻¹)")
print(f"β_pred = 2φ     = {beta_pred:.6f}")
print("-" * 74)

checks = []

def ck(name, ok, detail):
    checks.append({"name": name, "pass": bool(ok), "detail": detail})
    print(f"  {'PASS' if ok else 'FAIL'}  {name}: {detail}")

# T1
z1 = z(alpha_pred, DES_A, DES_AS)
ck("T1 α vs DES-SN5YR", z1 >= 5,
   f"|{alpha_pred:.5f}−{DES_A}±{DES_AS}| = {z1:.1f}σ ⟹ 排除 (z≥5)")
print(f"       dev = {abs(alpha_pred-DES_A)/DES_A*100:.1f}%")

# T2
z2 = z(alpha_pred, PP_A, PP_AS)
ck("T2 α vs Pantheon+", z2 >= 5,
   f"|{alpha_pred:.5f}−{PP_A}±{PP_AS}| = {z2:.1f}σ ⟹ 排除")

# T3
z3 = z(alpha_pred, DES_A_LO, DES_A_LO_S)
ck("T3 α vs DES 系統變體最低", z3 >= 5,
   f"|{alpha_pred:.5f}−{DES_A_LO}±{DES_A_LO_S}| = {z3:.1f}σ ⟹ 變體亦排除")

# T4
z4 = z(beta_pred, DES_B, DES_BS)
ck("T4 β vs DES-SN5YR", 3 <= z4 < 5,
   f"|{beta_pred:.4f}−{DES_B}±{DES_BS}| = {z4:.2f}σ ⟹ 張力 (3≤z<5)")

# T5
z5 = z(beta_pred, PP_B, PP_BS)
ck("T5 β vs Pantheon+", 3 <= z5 < 5,
   f"|{beta_pred:.4f}−{PP_B}±{PP_BS}| = {z5:.2f}σ ⟹ 張力")

# T6
res_pred = alpha_pred
dev_rms = abs(res_pred - DES_RMS) / DES_RMS * 100
ratio_sg = res_pred / DES_SGRAY
ck("T6 殘差 vs DES RMS/σ_gray", dev_rms > 10 and ratio_sg > 2,
   f"pred={res_pred:.4f} vs RMS={DES_RMS} (dev {dev_rms:.1f}%) ; vs σ_gray={DES_SGRAY} (×{ratio_sg:.2f})")

# T7
ck("T7 ε 溯源 = O10 CMB 參數", abs(eps - 0.1545085) < 1e-6,
   f"ε=φ⁻¹/4={eps:.6f}；O17 內無 ε 推導（只出現在 α 式）⟹ α 式非結構推導")

print("-" * 74)
print(f"α_pred 舊判 🟡 31%（vs ~0.14）→ 今判 🔴 排除：DES {z1:.1f}σ / Pantheon+ {z2:.1f}σ")
print(f"β_pred 舊判 🟡 4.4%（vs ~3.1）→ 今判 🔴 張力：DES {z4:.2f}σ / Pantheon+ {z5:.2f}σ")
print(f"殘差舊判 ✅（vs ~0.10 mag）→ 今判 🔴：DES RMS=0.168（dev {dev_rms:.1f}%）、σ_gray=0.04（×{ratio_sg:.2f}）")
n = len(checks); p = sum(c["pass"] for c in checks)
print("\n" + "=" * 74)
print(f"通過: {p}/{n}")
print("=" * 74)

(ROOT / "data").mkdir(exist_ok=True)
(ROOT / "data" / "05_phillips_modern.json").write_text(json.dumps({
    "script": "scripts/05_phillips_modern_audit.py",
    "generated": "2026-12-26",
    "alpha_pred": alpha_pred, "beta_pred": beta_pred, "eps": eps,
    "z": {"alpha_des": z1, "alpha_pp": z2, "alpha_des_lo": z3,
          "beta_des": z4, "beta_pp": z5},
    "res": {"pred": res_pred, "des_rms": DES_RMS, "des_sgray": DES_SGRAY,
            "dev_rms_pct": dev_rms, "ratio_sgray": ratio_sg},
    "verdict": {"alpha": "refuted (z>=5)", "beta": "tension (3<=z<5)",
                "residual": "refuted"},
    "inputs": {
        "DES-SN5YR": {"cite": "Abbott+2024 arXiv:2401.02929", "alpha": [0.161, 0.001],
                      "beta": [3.12, 0.03], "sigma_gray": 0.04, "rms": 0.168},
        "Pantheon+": {"cite": "Brout+2022 ApJ 938 110 Table 2 (BS21)", "alpha": [0.148, 0.004],
                      "beta": [3.09, 0.04], "rms": 0.171}},
    "checks": checks, "passed": p, "total": n,
}, ensure_ascii=False, indent=1), encoding="utf-8")
raise SystemExit(0 if p == n else 1)